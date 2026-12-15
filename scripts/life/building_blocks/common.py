"""Shared validation and sample-accurate timing for the unpublished new course."""
from __future__ import annotations

import array
import hashlib
import json
import re
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BUILD = ROOT / "artifacts/building-blocks"
PLAN = ROOT / "assets/data/life_building_blocks_plan.json"
RATE = 44100
TARGET_FRAMES = 30 * 60 * RATE
LEAD_FRAMES = 900 * RATE // 1000
VOICE_REVISION = "supertonic3-v1"
PAD_HEAD = round(.55 * RATE)
PAD_TAIL = round(.18 * RATE)
PRACTICE_ROLES = {"prompt", "respond", "repeat"}
SAFE_ID = re.compile(r"[a-z0-9][a-z0-9-]*\Z")
HANGUL = re.compile(r"[가-힣ㄱ-ㅎㅏ-ㅣ]")


class CourseError(ValueError):
    pass


class TimingError(CourseError):
    def __init__(self, message: str, report: dict):
        self.report = report
        super().__init__(f"{message} Timing: {json.dumps(report)}")


def digest_json(value) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def clip_key(text: str, language: str, speaker: int = 0) -> str:
    speed = "0.90" if language == "ko" else "1.00"
    return hashlib.sha256(
        f"{VOICE_REVISION}|{speaker}|{speed}|{language}|{text.strip()}".encode()
    ).hexdigest()


def pause_bounds(event: dict) -> tuple[int, int, int]:
    base = event.get("pauseMs")
    if type(base) is not int or base < 0:
        raise CourseError("Every event needs a nonnegative integer pauseMs")
    practice = event.get("role") in PRACTICE_ROLES
    minimum = event.get("minPauseMs", 4500 if practice else base)
    maximum = event.get("maxPauseMs", min(15000, max(base, 9000)) if practice else base)
    if any(type(value) is not int for value in (minimum, maximum)):
        raise CourseError("Pause bounds must be integer milliseconds")
    if not 0 <= minimum <= base <= maximum <= 15000:
        raise CourseError(f"Invalid pause bounds {minimum} <= {base} <= {maximum}")
    if practice and minimum < 4500:
        raise CourseError("A spoken recall/repetition turn needs at least 4500ms")
    if not practice and maximum > 2000:
        raise CourseError("Non-practice gaps may not become silent duration filler")
    return minimum, base, maximum


def validate_lesson(lesson: dict) -> None:
    number = lesson.get("number")
    if type(number) is not int or not 1 <= number <= 30 or lesson.get("id") != f"bb-{number:02}":
        raise CourseError("Only new bb-01..bb-30 lesson identities are allowed")
    if lesson.get("available") is not True:
        raise CourseError(f"{lesson['id']} has not been marked authored")
    for key in ("title", "outcome", "patterns"):
        if not isinstance(lesson.get(key), str) or not lesson[key].strip():
            raise CourseError(f"Missing {lesson['id']} {key}")
    if lesson.get("targetMinutes", 30) != 30:
        raise CourseError("Every main lesson must target thirty minutes")
    refs = lesson.get("references", [])
    ref_ids = set()
    for ref in refs:
        rid = ref.get("id", "")
        if not SAFE_ID.fullmatch(rid) or rid in ref_ids:
            raise CourseError(f"Unsafe or repeated reference ID: {rid}")
        ref_ids.add(rid)
        if not ref.get("ko", "").strip() or not ref.get("en", "").strip():
            raise CourseError(f"Missing bilingual reference: {rid}")
    if not refs or not lesson.get("grammar"):
        raise CourseError("Each lesson needs usable references and grammar notes")
    for grammar in lesson["grammar"]:
        if not set(grammar.get("examples", [])) <= ref_ids:
            raise CourseError("Grammar examples must refer to this lesson's reference IDs")
    events = lesson.get("events", [])
    if not events:
        raise CourseError("An authored lesson cannot have an empty script")
    chapters = []
    for index, event in enumerate(events):
        text = event.get("text", "")
        language = event.get("language")
        if not isinstance(text, str) or not text.strip() or language not in {"en", "ko"}:
            raise CourseError(f"Invalid speech event {index}")
        if language == "en" and HANGUL.search(text):
            raise CourseError(f"Event {index}: Hangul must be spoken by the Korean voice")
        if language == "ko" and re.search(r"[A-Za-z]", text):
            raise CourseError(f"Event {index}: English coaching must use the English voice")
        if type(event.get("speaker")) is not int or event["speaker"] not in {0, 5}:
            raise CourseError(f"Event {index}: expected reviewed voice 0 or 5")
        for field in ("chapterId", "chapter", "role", "ko", "en", "refId"):
            if not isinstance(event.get(field), str):
                raise CourseError(f"Event {index} needs string {field}")
        if not SAFE_ID.fullmatch(event["chapterId"]) or not event["chapter"].strip():
            raise CourseError(f"Invalid chapter in event {index}")
        if event["refId"] and event["refId"] not in ref_ids:
            raise CourseError(f"Unknown reference in event {index}: {event['refId']}")
        if type(event.get("recall")) is not bool:
            raise CourseError(f"Event {index} needs a recall flag")
        pause_bounds(event)
        if not chapters or chapters[-1] != event["chapterId"]:
            if event["chapterId"] in chapters:
                raise CourseError("Chapter audio must be contiguous")
            chapters.append(event["chapterId"])
    required = ["listen", "roleplay", "switch", "recall", "closing"]
    if chapters[-5:] != required:
        raise CourseError(f"Final chapters must be contiguous: {' → '.join(required)}")
    if not any(e["role"] in PRACTICE_ROLES for e in events if e["chapterId"] == "recall"):
        raise CourseError("Short review needs real active-recall turns")
    review = lesson.get("reviewLessons", [])
    if any(type(n) is not int or not 1 <= n < number for n in review):
        raise CourseError("Review may only draw on earlier new-course lessons")


def selected_lessons(path: Path = PLAN, first: int = 1, last: int = 30) -> list[dict]:
    plan = json.loads(path.read_text())
    if plan.get("schema") != 1 or not 1 <= first <= last <= 30:
        raise CourseError("Invalid plan schema or lesson range")
    lessons = [lesson for lesson in plan["lessons"] if first <= lesson["number"] <= last]
    if sorted(lesson["number"] for lesson in lessons) != list(range(first, last + 1)):
        raise CourseError("Selected range must contain every lesson exactly once")
    for lesson in lessons:
        validate_lesson(lesson)
    return sorted(lessons, key=lambda lesson: lesson["number"])


def read_pcm(path: Path, *, continuous: bool = True) -> bytes:
    with wave.open(str(path), "rb") as stream:
        if (stream.getframerate(), stream.getnchannels(), stream.getsampwidth()) != (RATE, 1, 2):
            raise CourseError(f"Unexpected WAV format: {path}")
        expected_frames = stream.getnframes()
        pcm = stream.readframes(expected_frames)
        if len(pcm) != expected_frames * stream.getnchannels() * stream.getsampwidth():
            raise CourseError(f"Incomplete WAV frames: {path}")
    samples = array.array("h", pcm)
    if sys.byteorder != "little":
        samples.byteswap()
    if len(samples) <= PAD_HEAD + PAD_TAIL or max(map(abs, samples), default=0) <= 100:
        raise CourseError(f"Empty or silent speech clip: {path}")
    if continuous:
        # These are only the known synthetic pads added by NeuralVoice.render.
        # Never trim speech heuristically or change its speed to reach a duration.
        pcm = pcm[PAD_HEAD * 2:len(pcm) - PAD_TAIL * 2]
    return pcm


def allocate_pauses(events: list[dict], spoken_frames: list[int]) -> tuple[list[int], dict]:
    """Fit thirty minutes by adjusting only authored gap headroom, in samples."""
    if len(events) != len(spoken_frames) or any(n <= 0 for n in spoken_frames):
        raise CourseError("Every event needs a measured nonempty speech clip")
    bounds = [tuple(round(ms * RATE / 1000) for ms in pause_bounds(event)) for event in events]
    minimum, base, maximum = (sum(values[i] for values in bounds) for i in range(3))
    speech = sum(spoken_frames)
    needed = TARGET_FRAMES - LEAD_FRAMES - speech
    report = {
        "events": len(events), "targetMs": 1800000,
        "speechMs": round(speech * 1000 / RATE),
        "minimumTotalMs": round((LEAD_FRAMES + speech + minimum) * 1000 / RATE),
        "authoredTotalMs": round((LEAD_FRAMES + speech + base) * 1000 / RATE),
        "maximumTotalMs": round((LEAD_FRAMES + speech + maximum) * 1000 / RATE),
        "practiceTurns": sum(event["role"] in PRACTICE_ROLES for event in events),
    }
    if not minimum <= needed <= maximum:
        change = "reduce speech or practice" if needed < minimum else "add substantive teaching or practice"
        raise TimingError(f"Script cannot fit thirty minutes; {change}.", report)
    pauses = [values[1] for values in bounds]
    delta = needed - base
    if delta:
        direction = 1 if delta > 0 else -1
        room = [hi - middle if direction > 0 else middle - lo for lo, middle, hi in bounds]
        capacity = sum(room)
        adjustment = abs(delta)
        amounts = [adjustment * value // capacity for value in room]
        remainder = adjustment - sum(amounts)
        order = sorted(range(len(events)), key=lambda i: (adjustment * room[i] % capacity, -i), reverse=True)
        for index in order:
            if remainder and amounts[index] < room[index]:
                amounts[index] += 1
                remainder -= 1
        if remainder:
            raise CourseError("Could not distribute the final timing samples")
        pauses = [pause + direction * amount for pause, amount in zip(pauses, amounts)]
    assert sum(pauses) + speech + LEAD_FRAMES == TARGET_FRAMES
    assert all(lo <= pause <= hi for pause, (lo, _, hi) in zip(pauses, bounds))
    report.update(exactPcmFrames=TARGET_FRAMES, omittedEvents=0,
                  maximumPauseMs=round(max(pauses) * 1000 / RATE),
                  minimumPracticePauseMs=min(round(pause * 1000 / RATE) for pause, event in zip(pauses, events)
                                            if event["role"] in PRACTICE_ROLES))
    return pauses, report


def atomic_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix(path.suffix + ".pending")
    pending.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    pending.replace(path)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Validate new-course speech routing and packaging inputs")
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--first", type=int, default=1)
    parser.add_argument("--last", type=int, default=30)
    args = parser.parse_args()
    lessons = selected_lessons(args.plan, args.first, args.last)
    jobs = {clip_key(e["text"], e["language"], e["speaker"])
            for lesson in lessons for e in lesson["events"]}
    jobs.update(clip_key(ref["ko"], "ko") for lesson in lessons for ref in lesson["references"])
    print(json.dumps({"lessons": len(lessons), "events": sum(len(l["events"]) for l in lessons),
                      "uniqueModels": len(jobs), "languageRoutingValidated": True}))
