"""Meaningful unit checks for language isolation, exact timings, and audio pads."""
import array
import copy
import json
import tempfile
import unittest
from unittest.mock import patch
import wave
from pathlib import Path

from common import (CourseError, TimingError, LEAD_FRAMES, PAD_HEAD, PAD_TAIL,
                    RATE, TARGET_FRAMES, allocate_pauses, clip_key, read_pcm,
                    validate_lesson, digest_json, VOICE_REVISION)
import package as packager


def event(chapter="recall", role="prompt", text="Say that you want to go.", language="en"):
    return dict(text=text, language=language, speaker=0, pauseMs=6000 if role == "prompt" else 500,
                chapter=chapter.title(), chapterId=chapter, ko="", en="", refId="",
                role=role, recall=role == "prompt")


def lesson():
    return dict(id="bb-01", number=1, title="Build a first thought", outcome="Say what you want to do",
                patterns="stem + ending", available=True, targetMinutes=30, reviewLessons=[],
                references=[dict(id="go", ko="가", en="go")], grammar=[dict(examples=["go"])],
                events=[event("opening", "guide"), event("listen", "model", "가", "ko"),
                        event("roleplay"), event("switch"), event("recall"), event("closing", "guide")])


class PipelineTests(unittest.TestCase):
    def test_sample_exact_duration_and_gap_bounds_without_omissions(self):
        events = [event("opening", "guide")] + [event() for _ in range(300)]
        frames = [2 * RATE] + [RATE + i % 11 for i in range(300)]
        pauses, report = allocate_pauses(events, frames)
        self.assertEqual(sum(frames) + sum(pauses) + LEAD_FRAMES, TARGET_FRAMES)
        self.assertEqual(pauses[0], RATE // 2)
        self.assertTrue(all(round(4.5 * RATE) <= p <= 9 * RATE for p in pauses[1:]))
        self.assertEqual(report["omittedEvents"], 0)
        self.assertEqual(len(pauses), len(events))

    def test_impossible_lessons_require_content_edits_not_filler_or_trimming(self):
        for count in (1, 500):
            with self.assertRaises(TimingError) as caught:
                allocate_pauses([event() for _ in range(count)], [RATE] * count)
            self.assertEqual(caught.exception.report["events"], count)

    def test_routes_korean_tokens_to_korean_voice_and_protects_old_ids(self):
        validate_lesson(lesson())
        for field, value in [("id", "life-01"), ("available", False)]:
            altered = lesson()
            altered[field] = value
            with self.assertRaises(CourseError):
                validate_lesson(altered)
        mixed = lesson()
        mixed["events"][0]["text"] = "The stem is 가."
        with self.assertRaises(CourseError):
            validate_lesson(mixed)
        mixed["events"][1]["text"] = "Korean 가"
        with self.assertRaises(CourseError):
            validate_lesson(mixed)

    def test_chapter_windows_and_reference_paths_cannot_be_ambiguous(self):
        altered = lesson()
        altered["events"][-2]["chapterId"] = "opening"
        with self.assertRaises(CourseError):
            validate_lesson(altered)
        altered = lesson()
        altered["references"][0]["id"] = "../../old-course"
        with self.assertRaises(CourseError):
            validate_lesson(altered)
        altered = lesson()
        altered["events"][2]["minPauseMs"] = 200
        with self.assertRaises(CourseError):
            validate_lesson(altered)

    def test_only_known_synthetic_padding_is_removed(self):
        samples = array.array("h", [0] * PAD_HEAD + [2000, -2000] * 1000 + [0] * PAD_TAIL)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "clip.wav"
            with wave.open(str(path), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(RATE)
                output.writeframes(samples.tobytes())
            self.assertEqual(read_pcm(path), array.array("h", [2000, -2000] * 1000).tobytes())
            self.assertEqual(read_pcm(path, continuous=False), samples.tobytes())

    def test_cache_identity_distinguishes_language_and_conversation_voice(self):
        self.assertEqual(clip_key(" 가 ", "ko"), clip_key("가", "ko"))
        self.assertNotEqual(clip_key("가", "ko", 0), clip_key("가", "ko", 5))
        self.assertNotEqual(clip_key("go", "en"), clip_key("go", "ko"))

    def test_truncated_wav_cannot_silently_shorten_a_spoken_model(self):
        samples = array.array('h', [0] * PAD_HEAD + [2000, -2000] * RATE + [0] * PAD_TAIL)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'damaged.wav'
            with wave.open(str(path), 'wb') as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(RATE)
                output.writeframes(samples.tobytes())
            path.write_bytes(path.read_bytes()[:-RATE])
            with self.assertRaisesRegex(CourseError, 'Incomplete WAV frames'):
                read_pcm(path)

    def test_new_voice_revision_cannot_reuse_a_staged_recording(self):
        authored = lesson()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'metadata').mkdir()
            archive = root / 'bb-01-r1.zip'
            archive.write_bytes(b'unpublished draft')
            previous = {'sha256': packager.sha(archive),
                        'url': 'https://example.test/bb-01-r1.zip',
                        'course': {'production': {'sourcePlanSha256': digest_json(authored),
                                                  'voiceRevision': 'a-previous-voice'}}}
            (root / 'metadata/bb-01.json').write_text(json.dumps(previous))
            with patch.object(packager, 'BUILD', root):
                with self.assertRaisesRegex(CourseError, 'staging differs'):
                    packager.stage(authored, 'https://example.test')

    def test_explicit_replacement_rebuilds_a_missing_staging_folder(self):
        authored = lesson()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'metadata').mkdir()
            archive = root / 'bb-01-r1.zip'
            archive.write_bytes(b'intact unpublished archive')
            previous = {'sha256': packager.sha(archive),
                        'url': 'https://example.test/bb-01-r1.zip',
                        'files': {'lesson.m4a': 3}, 'fileSha256': {'lesson.m4a': '0' * 64},
                        'course': {'production': {'sourcePlanSha256': digest_json(authored),
                                                  'voiceRevision': VOICE_REVISION}}}
            (root / 'metadata/bb-01.json').write_text(json.dumps(previous))
            with patch.object(packager, 'BUILD', root):
                with self.assertRaisesRegex(CourseError, 'staging differs'):
                    packager.stage(authored, 'https://example.test')
                with patch.object(packager, 'measured', side_effect=CourseError('rebuilding from source')):
                    with self.assertRaisesRegex(CourseError, 'rebuilding from source'):
                        packager.stage(authored, 'https://example.test', replace_staged=True)


if __name__ == "__main__":
    unittest.main()
