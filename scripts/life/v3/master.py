"""Assemble sample-accurate dialogue, pauses and reference clips from local takes."""

import array
import audioop
from functools import lru_cache
import math
import re
import subprocess
import wave
from voices import CLIPS
from script import compose, syllables

RATE = 44100
GOAL = 1800 * RATE
LEAD = round(0.9 * RATE)
FF = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror", "-y"]
FILTER = "highpass=f=55,volume=2.3dB,alimiter=limit=0.87:attack=5:release=65:level=0:latency=1"


@lru_cache(maxsize=150)
def take(key):
    with wave.open(str(CLIPS / (key + ".wav")), "rb") as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate()) == (1, 2, RATE)
        data = f.readframes(f.getnframes())[round(RATE * 0.55) * 2 : -round(RATE * 0.18) * 2]
    hop = 441 * 2
    blocks = [audioop.rms(data[i : i + hop], 2) for i in range(0, len(data), hop)]
    peak = max(blocks)
    assert peak > 250, key
    active = [i for i, x in enumerate(blocks) if x > max(26, peak * 0.005)]
    lo = max(0, active[0] - 7)
    hi = min(len(blocks), active[-1] + 11)
    data = data[lo * hop : hi * hop]
    active_rms = [v for v in blocks[lo:hi] if v > peak * 0.08]
    rms = math.sqrt(sum(v * v for v in active_rms) / len(active_rms))
    return data, 20 * math.log10(rms / 32768)


@lru_cache(maxsize=None)
def frames(key):
    return len(take(key)[0]) // 2


def emphasize(d, e):
    # Only ride levels in a deliberately slower model of a short Korean line.
    # Project the focus word onto the syllable rhythm, with soft shoulders.
    focus = e.get("focus")
    if not focus or focus not in e["text"]:
        return d
    left, _, right = e["text"].partition(focus)
    total = syllables(e["text"])
    if not 4 <= total <= 16 or syllables(focus) > 0.75 * total:
        return d
    pcm = array.array("h", d)
    start = int(0.06 * RATE)
    length = len(pcm) - int(0.16 * RATE)
    first = start + round(length * syllables(left) / total)
    last = start + round(length * (1 - syllables(right) / total))
    ramp = round(0.09 * RATE)
    for i in range(max(first - ramp, 0), min(len(pcm), last + ramp)):
        frac = max(first - i, 0, i - last) / ramp
        gain = 1 + 0.115 * (1 + math.cos(math.pi * frac))
        pcm[i] = min(32400, max(-32400, round(pcm[i] * gain)))
    return pcm.tobytes()


def mix(e):
    d, level = take(e["key"])
    d = emphasize(d, e)
    gain = min(10 ** ((e["level"] - level) / 20), 29000 / max(audioop.max(d, 2), 1))
    a = array.array("h", audioop.mul(d, 2, gain))
    for i in range(220):
        a[i] = round(a[i] * i / 220)
        a[-1 - i] = round(a[-1 - i] * i / 220)
    assert len(a) > 0.105 * RATE and max(a) > 500, e
    return a.tobytes()


def timing(events, estimate=False):
    gaps = []
    lengths = []
    weights = []
    missing = set()
    for e in events:
        if not estimate or (CLIPS / (e["key"] + ".wav")).is_file():
            length = frames(e["key"])
        else:
            length = round(
                RATE
                * (
                    (len(e["text"].split()) / 2.73 + 0.15)
                    if e["lang"] == "en"
                    else syllables(e["text"]) / 5.4 + 0.09
                )
                / e["speed"]
            )
            missing.add(e["key"])
        lengths.append(length)
        gaps.append(round(e["gap"] * RATE))
        weights.append((e["gap"] - 0.5) if e["tag"] and e["gap"] < 12.5 else 0)
    diff = GOAL - LEAD - sum(lengths) - sum(gaps)
    adjust = diff / (RATE * sum(weights))
    changed = [round(diff * w / sum(weights)) for w in weights]
    changed[weights.index(max(weights))] += diff - sum(changed)
    current = LEAD
    for e, length, g, c in zip(events, lengths, gaps, changed):
        end = current + length
        e.update(start=current, end=end, pause=g + c)
        current = end + g + c
    assert current == GOAL
    return abs(adjust), dict(
        adjust=round(adjust, 4),
        natural=round((GOAL - diff) / RATE, 1),
        speech=round(sum(lengths) / RATE, 1),
        turns=sum(bool(e["tag"]) for e in events),
        clips=len(events),
        missing=len(missing),
    )


def direct(n, estimate=False):
    # Add entire optional exchanges before making fine adjustments. Neither
    # speech nor conversational beats are stretched or truncated to hit 30 min.
    editions = []
    for version in range(13):
        ev = compose(n, version)
        cost, report = timing(ev, estimate)
        editions.append((cost, version, ev, report))
    cost, version, ev, report = min(editions)
    report["edition"] = version
    if not estimate:
        assert cost <= 0.18, (n, report)
        assert all((not e["tag"] or e["pause"] > RATE * 2.3) and e["pause"] >= 0.36 * RATE for e in ev)
    return ev, report


def ms(frames):
    return round(1000 * frames / RATE)


def encode(wav, dest, metadata, bitrate="96k"):
    subprocess.run(
        FF
        + [
            "-i",
            str(wav),
            "-i",
            str(metadata),
            "-map",
            "0:a",
            "-map_metadata",
            "1",
            "-map_chapters",
            "1",
            "-af",
            FILTER,
            "-c:a",
            "aac",
            "-b:a",
            bitrate,
            "-ar",
            str(RATE),
            "-threads",
            "1",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        check=True,
    )


def assemble(n, title, events, folder):
    wav = folder / "audio.wav"
    info = folder / "chapters.txt"
    sections = []
    with wave.open(str(wav), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframesraw(bytes(2 * LEAD))
        for e in events:
            if not sections or sections[-1][0] != e["section"][1]:
                sections.append((e["section"][1], e["start"] if sections else 0))
            d = mix(e)
            assert len(d) // 2 == e["end"] - e["start"]
            out.writeframesraw(d)
            out.writeframesraw(bytes(e["pause"] * 2))
        assert out.getnframes() == GOAL
    lines = [
        ";FFMETADATA1",
        "title=" + title,
        "album=Life in Korea • Everyday",
        "artist=gapp",
        f"track={n}/30",
    ]
    for i, (name, start) in enumerate(sections):
        end = sections[i + 1][1] if i + 1 < len(sections) else GOAL
        lines += ["[CHAPTER]", f"TIMEBASE=1/{RATE}", f"START={start}", f"END={end}", "title=" + name]
    info.write_text("\n".join(lines) + "\n")
    encode(wav, folder / "lesson.m4a", info)
    wav.unlink()
    info.unlink()


def reference(data, dest, mastered=False):
    args = FF + ["-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "pipe:0"]
    if not mastered:
        args += ["-af", FILTER]
    args += ["-c:a", "aac", "-b:a", "80k", "-threads", "1", "-movflags", "+faststart", str(dest)]
    # Leave the Bluetooth path time to open, even on isolated reference taps.
    subprocess.run(
        args, input=bytes(2 * round(0.52 * RATE)) + data + bytes(2 * round(0.28 * RATE)), check=True
    )


if __name__ == "__main__":
    import sys

    for n in list(map(int, sys.argv[1:])) or range(2, 31):
        print(n, direct(n, True)[1], flush=True)
