"""Read-only checks on the local Android packages and the mastered course."""

import audioop
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import zipfile
from pack import PACKS, ROOT, read, sha, validate_archive, check_audio, WORK
from master import RATE
from script import LAGS


def audio_check(n):
    lid = f"v3-{n:02}"
    unit = read(PACKS / (lid + ".json"))
    p = unit["pack"]
    a = PACKS / (lid + "-r1.zip")
    validate_archive(p, a)
    c = p["course"]
    t = c["timeline"]
    assert c["durationMs"] == 1800000 and t[-1]["endMs"] == 1800000
    chapters = {k["id"]: k["startMs"] for k in c["chapters"]}
    assert chapters["listen"] < chapters["recall"] < chapters["closing"]
    assert all(
        any(e["startMs"] == start and e["chapterId"] == key for e in t)
        for key, start in chapters.items()
    )
    refs = {r["id"]: r for r in c["references"]}
    if n > 1:
        for lag, slot in LAGS:
            if n <= lag:
                continue
            sid = f"back-{n-lag:02}-{slot+1}"
            assert refs[sid]["reviewLesson"] == n - lag
            old = read(PACKS / f"v3-{n-lag:02}.json")["pack"]["course"]["references"]
            assert refs[sid]["ko"] in [r["ko"] for r in old]
        for sid in ["bridge"] + [s for s in refs if s.startswith("back-")]:
            i = next(i for i, e in enumerate(t) if e["refId"] == sid)
            cue = t[i - 1]
            assert cue["role"] == "prompt" and cue["korean"] == ""
            assert cue["endMs"] - cue["speechEndMs"] >= 3700
        assert sum(e["role"] == "respond" and e["chapterId"] == "listen" for e in t) == 9
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        with zipfile.ZipFile(a) as z:
            source = z.extract("lesson.m4a", tmp)
        pcm = check_audio(Path(source))
        streams = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "a:0",
                    "-show_entries",
                    "stream=duration,channels,sample_rate,codec_name",
                    "-of",
                    "json",
                    source,
                ]
            )
        )["streams"]
        assert len(streams) == 1
        s = streams[0]
        assert (s["codec_name"], s["channels"], int(s["sample_rate"])) == ("aac", 1, 44100)
        assert abs(float(s["duration"]) - 1800) < 0.02
    assert audioop.max(pcm, 2) < 32767, lid

    def cut(a, b):
        return pcm[2 * round(a * RATE / 1000) : 2 * round(b * RATE / 1000)]

    for e in t:
        begin, end, stop = (e[k] for k in ("startMs", "speechEndMs", "endMs"))
        assert begin < end < stop
        assert audioop.rms(cut(begin, end), 2) > 50, (lid, e["text"])
        if e["recall"] and stop - end >= 1000:
            assert audioop.rms(cut(end + 150, stop - 150), 2) < 25, (lid, begin)
    waits = [e["endMs"] - e["speechEndMs"] for e in t if e["role"] in ("prompt", "respond")]
    return dict(
        lesson=lid,
        seconds=float(s["duration"]),
        responses=len(waits),
        references=len(refs),
        medianWaitMs=statistics.median(waits),
        speechEvents=len(t),
        peak=audioop.max(pcm, 2),
        downloadBytes=p["downloadBytes"],
    )


def apk_check(file, abi, version_code):
    # Reuse Teum's runtime-asset and Android signature verifier.
    sys.path.insert(0, str(ROOT / "scripts/life/building_blocks"))
    from check_apk import check_runtime_assets, certificate

    sdk = Path.home() / "Library/Android/sdk/build-tools/35.0.1"
    cert = certificate(sdk / "apksigner", file)
    assert cert == "993f597526243a6eafc587579b30b0203572fb1dc5e637dbea7c42361cc50e6c"
    b = subprocess.check_output([str(sdk / "aapt"), "dump", "badging", str(file)], text=True)
    assert "name='app.teum.teum'" in b and "versionName='1.7.0'" in b
    assert f"versionCode='{version_code}'" in b and "application-debuggable" not in b
    with zipfile.ZipFile(file) as z:
        names = z.namelist()
        assert len(names) == len(set(names))
        assert not any(
            x.endswith((".onnx", ".wav", "lesson.m4a")) or x.endswith("-r1.zip") for x in names
        )
        native = {x.split("/")[1] for x in names if x.startswith("lib/") and x.endswith(".so")}
        assert native == {abi}
        files = check_runtime_assets(z)
        assert {"assets/data/life_course_v3.json", "assets/data/life_practice_v3.json"} <= files
        assert b"Teum lesson modes" not in z.read(f"lib/{abi}/libapp.so")
    return dict(
        size=file.stat().st_size, abi=abi, sha256=sha(file.read_bytes()), cert=cert, files=len(files)
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["apk"]:
        for name, abi, code in [
            ("teum-1.7.0.apk", "arm64-v8a", 2008),
            ("teum-1.7.0-arm32.apk", "armeabi-v7a", 1008),
        ]:
            print(apk_check(ROOT / "artifacts" / name, abi, code), flush=True)
    else:
        for n in list(map(int, sys.argv[1:])) or range(1, 31):
            print(json.dumps(audio_check(n)), flush=True)
