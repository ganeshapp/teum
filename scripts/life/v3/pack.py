"""Create, validate and stage one archive at a time, without publishing."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile
import time
from voices import ROOT, WORK, CLIPS
from catalog import pilot, info, PILOT_HASH
from master import direct, assemble, reference, mix, FF, GOAL, RATE, take
from practice import practice

TAG = "life-in-korea-v3"
URL = "https://github.com/ganeshapp/teum-assets/releases/download/" + TAG + "/"
PACKS = WORK / "packs"
DATA = ROOT / "assets/data"
PILOT = ROOT / "artifacts/life-v3-pilot/Coffee for two.m4a"


def read(file):
    return json.loads(file.read_text())


def dump(data):
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def write(file, data):
    tmp = file.with_suffix(".tmp")
    tmp.write_bytes(dump(data))
    tmp.replace(file)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check_audio(file):
    # Decode the entire track (including every reference clip). Use decoded
    # sample counts so that chapters cannot inflate the reported duration.
    data = subprocess.check_output(
        FF + ["-i", str(file), "-map", "0:a:0", "-ar", str(RATE), "-ac", "1", "-f", "s16le", "pipe:1"]
    )
    if file.name == "lesson.m4a":
        assert abs(len(data) // 2 - GOAL) <= RATE / 20, (file, len(data) // 2)
    else:
        assert len(data) > RATE * 1.5, (file, len(data))
    return data


def validate_archive(pack, archive):
    assert pack["downloadBytes"] == archive.stat().st_size
    assert pack["sha256"] == sha(archive.read_bytes())
    with zipfile.ZipFile(archive) as z:
        assert len(z.namelist()) == len(pack["files"])
        assert {i.filename: i.file_size for i in z.infolist()} == pack["files"]
        assert {s: sha(z.read(s)) for s in z.namelist()} == pack["fileSha256"]
        c = pack["course"]
        assert json.loads(z.read("reference.json")) == {k: v for k, v in c.items() if k != "timeline"}
        assert {r["audio"] for r in c["references"]} == set(z.namelist()) - {
            "lesson.m4a",
            "reference.json",
        }
        if c["number"] == 1:
            assert pack["fileSha256"]["lesson.m4a"] == PILOT_HASH


def pack(n):
    lid = f"v3-{n:02}"
    archive = PACKS / (lid + "-r1.zip")
    with tempfile.TemporaryDirectory(dir=WORK, prefix=lid + "-") as tmp:
        folder = Path(tmp)
        (folder / "reference").mkdir()
        if n == 1:
            outline, course, audio = pilot()
            assert sha(PILOT.read_bytes()) == PILOT_HASH
            shutil.copyfile(PILOT, folder / "lesson.m4a")
            pcm = check_audio(folder / "lesson.m4a")
            report = dict(source=PILOT_HASH, clips=len(course["timeline"]))
        else:
            ev, report = direct(n)
            outline, course, audio = info(n, ev)
            assemble(n, outline["title"], ev, folder)
            check_audio(folder / "lesson.m4a")
        for ref in course["references"]:
            src = audio[ref["id"]]
            dest = folder / ref["audio"]
            if n == 1:
                data = pcm[src["start"] * 2 : src["end"] * 2]
            else:
                data = mix(src)
            reference(data, dest, n == 1)
            check_audio(dest)
        write(folder / "reference.json", {k: v for k, v in course.items() if k != "timeline"})
        files = {
            str(f.relative_to(folder)): f.stat().st_size
            for f in sorted(folder.rglob("*"))
            if f.is_file()
        }
        hashes = {k: sha((folder / k).read_bytes()) for k in files}
        temp = archive.with_suffix(".tmp")
        with zipfile.ZipFile(temp, "w") as z:
            for name in files:
                f = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                f.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(f, (folder / name).read_bytes(), compresslevel=2)
        p = dict(
            id=lid,
            revision=1,
            kind="course",
            title=outline["title"],
            description=outline["outcome"],
            url=URL + archive.name,
            sha256=sha(temp.read_bytes()),
            downloadBytes=temp.stat().st_size,
            installedBytes=sum(files.values()),
            files=files,
            fileSha256=hashes,
            lessons=[],
            course=course,
        )
        validate_archive(p, temp)
        unit = dict(outline=outline, pack=p, practice=practice(course), timing=report)
        temp.replace(archive)
        write(PACKS / (lid + ".json"), unit)
        print(lid, "verified", p["downloadBytes"], report, time.strftime("%H:%M:%S"), flush=True)
    take.cache_clear()


def merge():
    units = [read(PACKS / f"v3-{n:02}.json") for n in range(1, 31)]
    legacy = read(DATA / "life_course_v2.json")
    assert len(legacy["packs"]) == len(legacy["course"]) == 60
    for i, unit in enumerate(units, 1):
        p = unit["pack"]
        assert p["id"] == f"v3-{i:02}"
        validate_archive(p, PACKS / (p["id"] + "-r1.zip"))
        assert unit["practice"] == practice(p["course"])
        if i == 1:
            outline, c, _ = pilot()
            assert c == p["course"]
        else:
            # Recheck the text against source even on a resumed run.
            from script import compose

            ev = compose(i, unit["timing"]["edition"])
            assert [(e["text"], e["section"][0]) for e in ev] == [
                (e["text"], e["chapterId"]) for e in p["course"]["timeline"]
            ]
    data = dict(
        legacy,
        course=[u["outline"] for u in units] + legacy["course"],
        packs=[u["pack"] for u in units] + legacy["packs"],
    )
    lessons = [u["practice"] for u in units]
    for name in ("life_building_blocks_practice", "life_practice"):
        lessons += read(DATA / (name + ".json"))["lessons"]
    assert len(dump(data)) <= 32000000
    assert len(set(x["lessonId"] for x in lessons)) == 90
    write(DATA / "life_course_v3.json", data)
    write(
        DATA / "life_practice_v3.json",
        dict(schema=1, title="Life in Korea · Put it into practice", lessons=lessons),
    )
    write(
        WORK / "life-v3-plan.json",
        dict(schema=1, title="Life in Korea · Everyday", lessons=data["course"][:30]),
    )
    write(
        WORK / "life-v3-status.json",
        dict(
            track="v3",
            lessons=30,
            ready=30,
            release=TAG,
            durationMs=sum(c["durationMs"] for c in data["course"][:30]),
            downloadBytes=sum(p["downloadBytes"] for p in data["packs"][:30]),
        ),
    )
    print("Combined catalogue", len(dump(data)), "bytes.", read(WORK / "life-v3-status.json"))


def ready(n, folder=PACKS):
    """A previous manifest can outlive its ZIP after local audio cleanup."""
    name = f"v3-{n:02}"
    manifest = folder / (name + ".json")
    archive = folder / (name + "-r1.zip")
    if not (manifest.is_file() and archive.is_file()):
        return False
    validate_archive(read(manifest)["pack"], archive)
    return True


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg == "merge":
            merge()
        elif arg == "remaining":
            for n in range(1, 31):
                if not ready(n):
                    pack(n)
        else:
            pack(int(arg))
