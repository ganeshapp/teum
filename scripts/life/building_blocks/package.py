"""Stage the new course locally; never publish or rewrite an existing course."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import shutil
import subprocess
import tempfile
import wave
import zipfile
from functools import lru_cache
from pathlib import Path

from common import (BUILD, PLAN, ROOT, RATE, TARGET_FRAMES, LEAD_FRAMES,
                    VOICE_REVISION, CourseError, TimingError, allocate_pauses,
                    atomic_json, clip_key, digest_json, read_pcm, selected_lessons)


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def staged_files_match(folder: Path, pack: dict) -> bool:
    """An intact archive does not imply an intact extracted staging folder."""
    try:
        if not folder.is_dir():
            return False
        paths = {str(path.relative_to(folder)): path for path in folder.rglob('*') if path.is_file()}
        if set(paths) != set(pack['files']) or set(paths) != set(pack['fileSha256']):
            return False
        return all(path.stat().st_size == pack['files'][name] and
                   sha(path) == pack['fileSha256'][name] for name, path in paths.items())
    except (OSError, KeyError):
        return False


def media(path: Path, expected_ms: int | None = None, *, decode: bool = True) -> dict:
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_name,sample_rate,channels", "-of", "json", str(path)
    ], text=True)
    probe = json.loads(raw)
    streams = probe.get("streams", [])
    duration = float(probe["format"]["duration"]) * 1000
    if len(streams) != 1 or (streams[0]["codec_name"], streams[0]["sample_rate"],
                             streams[0]["channels"]) != ("aac", str(RATE), 1):
        raise CourseError(f"Unexpected AAC format: {path}")
    if duration < 500 or expected_ms is not None and abs(duration - expected_ms) > 100:
        raise CourseError(f"Unexpected AAC duration {duration}ms: {path}")
    if decode:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "1",
                        "-i", str(path), "-f", "null", "-"], check=True, capture_output=True)
    return {"durationMs": round(duration), "bytes": path.stat().st_size, "sha256": sha(path)}


def encode(source: Path, output: Path) -> None:
    pending = output.with_name(output.stem + ".pending.m4a")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(source),
                    "-map_metadata", "-1", "-ac", "1", "-ar", str(RATE),
                    "-c:a", "aac", "-b:a", "64k", "-threads", "1",
                    "-movflags", "+faststart", str(pending)], check=True)
    media(pending)
    pending.replace(output)


@lru_cache(maxsize=128)
def speech(key: str) -> bytes:
    path = BUILD / "clips" / f"{key}.wav"
    if not path.exists():
        raise CourseError(f"Missing rendered clip {key}; render the selected lesson first")
    return read_pcm(path)


def measured(lesson: dict) -> tuple[list[int], list[int], dict]:
    events = lesson["events"]
    frames = [len(speech(clip_key(event["text"], event["language"], event["speaker"]))) // 2
              for event in events]
    try:
        pauses, timing = allocate_pauses(events, frames)
    except TimingError as error:
        atomic_json(BUILD / "timing" / f"{lesson['id']}.json",
                    {"id": lesson["id"], "fits": False, **error.report})
        raise
    atomic_json(BUILD / "timing" / f"{lesson['id']}.json",
                {"id": lesson["id"], "fits": True, **timing})
    return frames, pauses, timing


def stage(lesson: dict, base_url: str, *, replace_staged: bool = False) -> dict:
    lid = lesson["id"]
    archive = BUILD / f"{lid}-r1.zip"
    destination = BUILD / "lessons" / f"{lid}-r1"
    metadata = BUILD / "metadata" / f"{lid}.json"
    fingerprint = digest_json(lesson)
    if (BUILD / "receipts" / f"{lid}-r1.json").exists():
        raise CourseError(f"{lid} has a publication receipt; this revision is immutable")
    if metadata.exists():
        previous = json.loads(metadata.read_text())
        if (previous["course"]["production"]["sourcePlanSha256"] == fingerprint
                and previous["course"]["production"].get("voiceRevision") == VOICE_REVISION
                and archive.exists() and sha(archive) == previous["sha256"]
                and staged_files_match(destination, previous)):
            if previous["url"] != f"{base_url.rstrip('/')}/{archive.name}":
                raise CourseError("Staged release URL changed; review the revision before replacing it")
            print(lid, "already staged with the same authored content", flush=True)
            return previous
        if not replace_staged:
            raise CourseError(f"{lid} staging differs; review edits, then explicitly use --replace-staged")
    frames, pauses, timing = measured(lesson)
    (BUILD / ".staging").mkdir(parents=True, exist_ok=True)
    (BUILD / "reference-aac").mkdir(parents=True, exist_ok=True)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f"{lid}-", dir=BUILD / ".staging") as directory:
        temporary = Path(directory)
        folder = temporary / "package"
        folder.mkdir()
        (folder / "reference").mkdir()
        wav = temporary / "lesson.wav"
        timeline, chapters = [], []
        cursor = 0
        with wave.open(str(wav), "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(RATE)
            output.writeframesraw(bytes(LEAD_FRAMES * 2))
            cursor += LEAD_FRAMES
            for event, speech_frames, pause_frames in zip(lesson["events"], frames, pauses):
                start = round(cursor * 1000 / RATE)
                pcm = speech(clip_key(event["text"], event["language"], event["speaker"]))
                output.writeframesraw(pcm)
                cursor += speech_frames
                speech_end = round(cursor * 1000 / RATE)
                output.writeframesraw(bytes(pause_frames * 2))
                cursor += pause_frames
                step = dict(startMs=start, speechEndMs=speech_end, endMs=round(cursor * 1000 / RATE),
                            label=event["chapter"], chapterId=event["chapterId"],
                            korean=event["ko"], english=event["en"], text=event["text"],
                            language=event["language"], lessonKey=lid,
                            repeat=event["role"] in {"repeat", "respond"}, recall=event["recall"],
                            role=event["role"], refId=event["refId"])
                timeline.append(step)
                if not chapters or chapters[-1]["id"] != step["chapterId"]:
                    chapters.append(dict(id=step["chapterId"], title=step["label"], startMs=start))
        assert cursor == TARGET_FRAMES
        encode(wav, folder / "lesson.m4a")
        full_audio = media(folder / "lesson.m4a", 1800000, decode=False)
        wav.unlink()
        course = copy.deepcopy(lesson)
        course.pop("events")
        for reference in course["references"]:
            key = clip_key(reference["ko"], "ko")
            source = BUILD / "clips" / f"{key}.wav"
            # Reference playback keeps the renderer's short start/end padding.
            read_pcm(source, continuous=False)
            encoded = BUILD / "reference-aac" / f"{key}.m4a"
            if not encoded.exists():
                encode(source, encoded)
            else:
                media(encoded, decode=False)
            reference["audio"] = f"reference/{reference['id']}.m4a"
            shutil.copy2(encoded, folder / reference["audio"])
            reference["atMs"] = next((step["startMs"] for step in timeline if
                step["refId"] == reference["id"] or
                step["language"] == "ko" and step["text"].strip() == reference["ko"].strip()), None)
        course.update(track="building-blocks", available=True, targetMinutes=30,
                      durationMs=1800000, timeline=timeline, chapters=chapters,
                      production={**timing, "sourcePlanSha256": fingerprint,
                                  "voiceRevision": VOICE_REVISION, "sampleRate": RATE,
                                  "trimmedOnlyKnownRendererPadding": True,
                                  "continuousAudio": full_audio})
        atomic_json(folder / "reference.json", {k: v for k, v in course.items() if k != "timeline"})
        files = {str(path.relative_to(folder)): path.stat().st_size
                 for path in sorted(folder.rglob("*")) if path.is_file()}
        file_hashes = {name: sha(folder / name) for name in files}
        temporary_zip = temporary / archive.name
        with zipfile.ZipFile(temporary_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as output:
            for name in files:
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                output.writestr(info, (folder / name).read_bytes())
        with zipfile.ZipFile(temporary_zip) as check:
            if check.testzip() is not None:
                raise CourseError(f"Archive integrity failure: {lid}")
        pack = dict(id=lid, revision=1, kind="course", title=course["title"],
                    description=course["outcome"], url=f"{base_url.rstrip('/')}/{archive.name}",
                    sha256=sha(temporary_zip), downloadBytes=temporary_zip.stat().st_size,
                    installedBytes=sum(files.values()), files=files, fileSha256=file_hashes,
                    lessons=[], course=course)
        if destination.exists():
            if not replace_staged:
                raise CourseError(f"Existing staging folder: {destination}")
            shutil.rmtree(destination)
        shutil.move(str(folder), destination)
        temporary_zip.replace(archive)
        atomic_json(metadata, pack)
        print(f"{lid}: 30:00; {len(timeline)} complete events; {pack['downloadBytes']} bytes staged", flush=True)
        return pack


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--first", type=int, default=1)
    parser.add_argument("--last", type=int, default=30)
    parser.add_argument("--measure-only", action="store_true")
    parser.add_argument("--replace-staged", action="store_true")
    parser.add_argument("--asset-base-url", help="Reviewed future release-download directory; no upload occurs")
    args = parser.parse_args()
    if not args.measure_only and not (args.asset_base_url or "").startswith("https://github.com/ganeshapp/teum-assets/releases/download/"):
        parser.error("Supply the reviewed GitHub release asset directory using --asset-base-url")
    failures = []
    for lesson in selected_lessons(args.plan, args.first, args.last):
        try:
            if args.measure_only:
                _, _, timing = measured(lesson)
                print(lesson["id"], json.dumps(timing), flush=True)
            else:
                stage(lesson, args.asset_base_url, replace_staged=args.replace_staged)
        except (CourseError, FileNotFoundError) as error:
            failures.append({"id": lesson["id"], "error": str(error)})
            print(lesson["id"], error, flush=True)
    if failures:
        atomic_json(BUILD / "packaging-errors.json", failures)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
