"""Regression fixtures for archive omissions and installer-incompatible ZIPs."""
import copy
import json
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path
from unittest.mock import patch

from common import TARGET_FRAMES, VOICE_REVISION, digest_json
from package import sha
from test_pipeline import lesson
import verify as verifier


def fixture(root, *, omit_full=False, duplicate=False, wrong_track_metadata=False):
    """Small structurally valid pack; only the media decoder is replaced in tests."""
    authored = lesson()
    folder = root / 'lessons/bb-01-r1'
    (folder / 'reference').mkdir(parents=True)
    (folder / 'lesson.m4a').write_bytes(b'full AAC fixture')
    (folder / 'reference/go.m4a').write_bytes(b'reference AAC fixture')
    full = dict(durationMs=1800000, bytes=(folder / 'lesson.m4a').stat().st_size,
                sha256=sha(folder / 'lesson.m4a'))
    course = copy.deepcopy(authored)
    course.pop('events')
    timeline, chapters = [], []
    cursor = 900
    speech_ms = (1800000 - cursor - sum(e['pauseMs'] for e in authored['events'])) // len(authored['events'])
    for event in authored['events']:
        end_speech = cursor + speech_ms
        end = end_speech + event['pauseMs']
        timeline.append(dict(startMs=cursor, speechEndMs=end_speech, endMs=end,
                             label=event['chapter'], chapterId=event['chapterId'],
                             korean=event['ko'], english=event['en'], text=event['text'],
                             language=event['language'], lessonKey='bb-01',
                             repeat=False, recall=event['recall'], role=event['role'],
                             refId=event['refId']))
        chapters.append(dict(id=event['chapterId'], title=event['chapter'], startMs=cursor))
        cursor = end
    assert cursor == 1800000
    course['references'][0].update(audio='reference/go.m4a', atMs=timeline[1]['startMs'])
    course.update(track='building-blocks', durationMs=1800000, timeline=timeline,
                  chapters=chapters, production=dict(sourcePlanSha256=digest_json(authored),
                  voiceRevision=VOICE_REVISION, exactPcmFrames=TARGET_FRAMES,
                  omittedEvents=0, continuousAudio=full))
    if wrong_track_metadata:
        course['production']['continuousAudio'] = {**full, 'sha256': '0' * 64}
    (folder / 'reference.json').write_text(json.dumps({k: v for k, v in course.items() if k != 'timeline'}))
    if omit_full:
        (folder / 'lesson.m4a').unlink()
    files = {str(p.relative_to(folder)): p.stat().st_size for p in folder.rglob('*') if p.is_file()}
    archive = root / 'bb-01-r1.zip'
    with zipfile.ZipFile(archive, 'w') as target:
        for name in files:
            target.write(folder / name, name)
        if duplicate:
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', UserWarning)
                target.write(folder / 'lesson.m4a', 'lesson.m4a')
    pack = dict(id='bb-01', revision=1, kind='course', course=course, files=files,
                fileSha256={name: sha(folder / name) for name in files},
                installedBytes=sum(files.values()), downloadBytes=archive.stat().st_size,
                sha256=sha(archive))
    (root / 'metadata').mkdir()
    (root / 'metadata/bb-01.json').write_text(json.dumps(pack))
    return authored


def fake_media(path, expected_ms=None, *, decode=True):
    return dict(durationMs=expected_ms or 1000, bytes=path.stat().st_size, sha256=sha(path))


class VerificationTests(unittest.TestCase):
    def check_fixture(self, **options):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            authored = fixture(root, **options)
            with patch.object(verifier, 'BUILD', root), patch.object(verifier, 'media', fake_media):
                return verifier.verify(authored, decode=False)

    def test_complete_fixture_is_valid_and_metadata_is_bound(self):
        result = self.check_fixture()
        self.assertEqual(result['audioFiles'], 2)
        self.assertEqual(len(result['packMetadataSha256']), 64)

    def test_missing_full_lesson_is_rejected_even_with_consistent_manifests(self):
        with self.assertRaisesRegex(AssertionError, 'Missing or unexpected'):
            self.check_fixture(omit_full=True)

    def test_duplicate_entries_are_rejected_like_the_android_installer(self):
        with self.assertRaisesRegex(AssertionError, 'Duplicate ZIP entries'):
            self.check_fixture(duplicate=True)

    def test_continuous_track_metadata_is_bound_to_the_actual_file(self):
        with self.assertRaisesRegex(AssertionError, 'Full-track metadata differs'):
            self.check_fixture(wrong_track_metadata=True)


if __name__ == '__main__':
    unittest.main()
