"""Independently verify staged new-course archives, timings, and playable media."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

from common import (BUILD, PLAN, RATE, TARGET_FRAMES, VOICE_REVISION, CourseError, atomic_json,
                    digest_json, pause_bounds, selected_lessons)
from package import media, sha


def verify(lesson: dict, *, decode: bool = True) -> dict:
    lid = lesson["id"]
    pack = json.loads((BUILD / "metadata" / f"{lid}.json").read_text())
    course = pack["course"]
    archive = BUILD / f"{lid}-r1.zip"
    folder = BUILD / "lessons" / f"{lid}-r1"
    assert pack["id"] == lid and pack["revision"] == 1 and pack["kind"] == "course"
    assert course["track"] == "building-blocks" and course["durationMs"] == 1800000
    assert course["production"]["sourcePlanSha256"] == digest_json(lesson)
    assert course["production"]["voiceRevision"] == VOICE_REVISION
    assert course["production"]["exactPcmFrames"] == TARGET_FRAMES == 1800 * RATE
    assert course["production"]["omittedEvents"] == 0
    assert archive.stat().st_size == pack["downloadBytes"] and sha(archive) == pack["sha256"]
    expected_files = {"lesson.m4a", "reference.json"} | {
        f"reference/{reference['id']}.m4a" for reference in lesson["references"]}
    assert set(pack["files"]) == expected_files, "Missing or unexpected course audio files"
    assert sum(pack["files"].values()) == pack["installedBytes"]
    assert set(pack["fileSha256"]) == set(pack["files"])
    assert {str(path.relative_to(folder)) for path in folder.rglob("*") if path.is_file()} == set(pack["files"])
    with zipfile.ZipFile(archive) as source:
        assert source.testzip() is None
        assert len(source.infolist()) == len(pack["files"]), "Duplicate ZIP entries"
        assert {entry.filename: entry.file_size for entry in source.infolist()} == pack["files"]
        for name, size in pack["files"].items():
            assert name in {"lesson.m4a", "reference.json"} or name.startswith("reference/") and name.endswith(".m4a")
            assert ".." not in Path(name).parts and not Path(name).is_absolute()
            assert (folder / name).stat().st_size == size
            assert sha(folder / name) == pack["fileSha256"][name]
            assert hashlib.sha256(source.read(name)).hexdigest() == pack["fileSha256"][name]
        notes = json.loads(source.read("reference.json"))
    assert notes == {key: value for key, value in course.items() if key != "timeline"}
    assert len(course["timeline"]) == len(lesson["events"])
    end = 900
    chapters = []
    for event, step in zip(lesson["events"], course["timeline"]):
        assert step["startMs"] == end
        assert step["startMs"] < step["speechEndMs"] <= step["endMs"]
        assert step["text"] == event["text"] and step["language"] == event["language"]
        assert step["chapterId"] == event["chapterId"] and step["label"] == event["chapter"]
        assert step["role"] == event["role"] and step["refId"] == event["refId"]
        assert step["korean"] == event["ko"] and step["english"] == event["en"]
        assert step["recall"] == event["recall"] and step["lessonKey"] == lid
        minimum, _, maximum = pause_bounds(event)
        assert minimum - 1 <= step["endMs"] - step["speechEndMs"] <= maximum + 1
        end = step["endMs"]
        if not chapters or chapters[-1]["id"] != step["chapterId"]:
            chapters.append(dict(id=step["chapterId"], title=step["label"], startMs=step["startMs"]))
    assert end == 1800000 and chapters == course["chapters"]
    starts = {chapter["id"]: chapter["startMs"] for chapter in chapters}
    assert starts["listen"] < starts["roleplay"] < starts["switch"] < starts["recall"] < starts["closing"]
    for start, finish in [(starts["listen"], starts["recall"]), (starts["recall"], starts["closing"])]:
        steps = [step for step in course["timeline"] if start <= step["startMs"] < finish]
        assert steps[0]["startMs"] == start and steps[-1]["endMs"] == finish
    refs = {reference["id"]: reference for reference in course["references"]}
    assert len(refs) == len(lesson["references"])
    for original in lesson["references"]:
        reference = refs[original["id"]]
        assert reference["ko"] == original["ko"] and reference["en"] == original["en"]
        assert reference["audio"] == f"reference/{original['id']}.m4a"
        assert reference["audio"] in pack["files"]
    checked = 0
    for name in pack["files"]:
        if name.endswith(".m4a"):
            actual = media(folder / name, 1800000 if name == "lesson.m4a" else None, decode=decode)
            if name == "lesson.m4a":
                assert course["production"]["continuousAudio"] == actual, "Full-track metadata differs from the recording"
            checked += 1
    return dict(id=lid, events=len(course["timeline"]), minutes=30, audioFiles=checked,
                allAudioDecoded=decode, downloadBytes=pack["downloadBytes"], sha256=pack["sha256"],
                packMetadataSha256=digest_json(pack),
                rehearsalMs=starts["recall"] - starts["listen"], reviewMs=starts["closing"] - starts["recall"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--first", type=int, default=1)
    parser.add_argument("--last", type=int, default=30)
    parser.add_argument("--metadata-only", action="store_true", help="Skip only full media decoding")
    args = parser.parse_args()
    reports = []
    for lesson in selected_lessons(args.plan, args.first, args.last):
        report = verify(lesson, decode=not args.metadata_only)
        reports.append(report)
        print(json.dumps(report), flush=True)
    atomic_json(BUILD / f"verification-{args.first}-{args.last}.json",
                {"lessons": reports, "totalMinutes": sum(r["minutes"] for r in reports), "published": False})
