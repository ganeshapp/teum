"""Offline performances. Only create WAVs under artifacts/v3."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, re, sys, subprocess, time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORK = ROOT / "artifacts/v3"
CLIPS = WORK / "clips"
STORIES = HERE / "stories"
DART = Path.home() / "development/flutter/bin/cache/dart-sdk/bin/dart"
for f in (CLIPS, WORK / "logs", WORK / "packs"):
    f.mkdir(exist_ok=True, parents=True)
ROLES = {
    "host": (9, 1.0, -20.4),
    "soft": (9, 0.92, -20.8),
    "aside": (9, 1.07, -21.5),
    "ask": (9, 0.96, -19.7),
    "mark": (9, 0.89, -19.5),
    "cue": (9, 1.03, -20.7),
    "j": (0, 0.97, -19.7),
    "m": (5, 0.96, -19.7),
    "b": (3, 0.95, -19.7),
    "J": (0, 0.73, -19.1),
    "M": (5, 0.74, -19.1),
    "B": (3, 0.75, -19.1),
    "slow": (0, 0.70, -18.9),
    "model": (0, 0.86, -19.3),
}


def say(role, text):
    voice, speed, level = ROLES[role]
    lang = "en" if voice == 9 else "ko"
    text = text.strip().replace("…", "...").replace("’", "'")
    assert text and (lang == "ko") == bool(re.search("[가-힣]", text)), text
    assert not (lang == "ko" and re.search("[a-zA-Z0-9]", text)), text
    key = hashlib.sha256(f"v3-1|{voice}|{speed:.2f}|{lang}|{text}".encode()).hexdigest()[:24]
    return dict(key=key, text=text, voice=voice, lang=lang, speed=speed, level=level, actor=role)


def story(n):
    lines = [s.strip() for s in (STORIES / f"{n:02}.txt").read_text().splitlines() if s.strip()]
    assert len(lines) == 22, (n, len(lines))

    def fields(line, count):
        parts = [p.strip() for p in line.split("|")]
        assert len(parts) == count and all(parts), (n, line)
        return parts

    meta = fields(lines[0], 5)
    acts = []
    for a in range(3):
        head = lines[1 + 7 * a]
        assert head.startswith("# "), head
        title, scene, pattern, note, check, solution, tip = fields(head[2:], 7)
        rows = []
        for k in range(6):
            ko, en, prompt, word, gloss, coach = fields(lines[2 + 7 * a + k], 6)
            voice = "j" if k % 2 == 0 else ("b" if a == 1 else "m")
            rows.append(
                dict(
                    id=f"s{a*6+k+1:02}",
                    ko=ko,
                    en=en,
                    prompt=prompt,
                    word=word,
                    gloss=gloss,
                    coach=coach,
                    voice=voice,
                )
            )
        acts.append(
            dict(
                title=title,
                scene=scene,
                pattern=pattern,
                note=note,
                check=check,
                solution=solution,
                tip=tip,
                rows=rows,
            )
        )
    return meta, acts


def punct(t):
    return t if t[-1] in ".?!…" else t + "."


def note_parts(text):
    return re.split(r"(?<=[.?!]) +(?=[A-Z])", text)


def render(items, name):
    items = list({e["key"]: e for e in items if not (CLIPS / (e["key"] + ".wav")).exists()}.values())
    if not items:
        return
    count = min(4, len(items))
    groups = [[] for _ in range(count)]
    cost = [0] * count

    def effort(e):
        return (len(e["text"]) * (2.6 if e["lang"] == "ko" else 1) + 6) / e["speed"]

    for e in sorted(items, key=effort, reverse=True):
        i = cost.index(min(cost))
        groups[i].append(e)
        cost[i] += effort(e)
    print("Recording", name, len(items), "takes", time.strftime("%H:%M:%S"), flush=True)

    def worker(i):
        tasks = WORK / "logs" / f"{name}-{i}.json"
        tasks.write_text(json.dumps(groups[i], ensure_ascii=False))
        with tasks.with_suffix(".log").open("w") as f:
            subprocess.run(
                [
                    str(DART),
                    "--packages=.dart_tool/package_config.json",
                    str(HERE / "render.dart"),
                    str(tasks),
                ],
                cwd=ROOT,
                stdout=f,
                stderr=subprocess.STDOUT,
                check=True,
            )

    with ThreadPoolExecutor(max_workers=count) as pool:
        list(pool.map(worker, range(count)))
    assert all((CLIPS / (e["key"] + ".wav")).exists() for e in items)
    print("Recorded", name, time.strftime("%H:%M:%S"), flush=True)


def performances(n):
    from script import compose

    # Smaller edits select subsets of the optional exchanges. Keep the
    # additional pickups in the same content-addressed voice cache.
    for edition in (0, 12):
        yield from compose(n, edition)


if __name__ == "__main__":
    for n in list(map(int, sys.argv[1:])) or range(2, 31):
        assert 2 <= n <= 30
        render(performances(n), f"lesson-{n:02}")
    print("ALL STORIES RECORDED", flush=True)
