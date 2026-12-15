"""Summarize current packs using their bound full-decode evidence; no re-decoding."""
import argparse
import json
from pathlib import Path

from common import (BUILD, PLAN, TARGET_FRAMES, VOICE_REVISION, CourseError,
                    atomic_json, digest_json, selected_lessons)
from package import sha


def summarize(lessons: list[dict], directory: Path = BUILD) -> dict:
    decoded = {}
    for path in sorted(directory.glob('verification-*.json')):
        for report in json.loads(path.read_text())['lessons']:
            if report.get('allAudioDecoded') is True and report.get('minutes') == 30:
                decoded[(report['id'], report['sha256'], report.get('packMetadataSha256'))] = report
    results = []
    for lesson in lessons:
        lid = lesson['id']
        pack = json.loads((directory / 'metadata' / f'{lid}.json').read_text())
        course = pack['course']
        production = course['production']
        archive = directory / f'{lid}-r1.zip'
        if (pack['id'], pack['revision'], pack['kind'], course['track']) != (lid, 1, 'course', 'building-blocks'):
            raise CourseError(f'Unexpected pack identity: {lid}')
        if production['sourcePlanSha256'] != digest_json(lesson):
            raise CourseError(f'Compiled source has changed since recording: {lid}')
        if production['voiceRevision'] != VOICE_REVISION:
            raise CourseError(f'Voice revision has changed: {lid}')
        metadata_sha = digest_json(pack)
        record = decoded.get((lid, pack['sha256'], metadata_sha))
        if record is None:
            raise CourseError(f'No full-decode report bound to the current archive and metadata: {lid}')
        if archive.stat().st_size != pack['downloadBytes'] or sha(archive) != pack['sha256']:
            raise CourseError(f'Archive changed after its decode audit: {lid}')
        audio_files = sum(name.endswith('.m4a') for name in pack['files'])
        if (record['audioFiles'] != audio_files or record['events'] != len(course['timeline'])
                or course['durationMs'] != 1800000 or production['exactPcmFrames'] != TARGET_FRAMES
                or production['omittedEvents'] != 0):
            raise CourseError(f'Inconsistent verification totals: {lid}')
        results.append(dict(id=lid, title=course['title'], durationMs=course['durationMs'],
                            minutes=30, audioFiles=audio_files, events=record['events'],
                            downloadBytes=pack['downloadBytes'], installedBytes=pack['installedBytes'],
                            sha256=pack['sha256'], packMetadataSha256=metadata_sha,
                            sourcePlanSha256=production['sourcePlanSha256'],
                            speechMs=production['speechMs'],
                            minimumTotalMs=production['minimumTotalMs'],
                            authoredTotalMs=production['authoredTotalMs'],
                            practiceTurns=production['practiceTurns'],
                            minimumPracticePauseMs=production['minimumPracticePauseMs'],
                            maximumPauseMs=production['maximumPauseMs'],
                            rehearsalMs=record['rehearsalMs'], reviewMs=record['reviewMs']))
    def bounds(key):
        return dict(min=min(row[key] for row in results), max=max(row[key] for row in results))
    return dict(schema=1, scope='Current local staged packs; no network actions',
                voiceRevision=VOICE_REVISION, lessonCount=len(results),
                totalMinutes=sum(row['minutes'] for row in results),
                totalAudioFiles=sum(row['audioFiles'] for row in results),
                totalReferenceAudioFiles=sum(row['audioFiles'] - 1 for row in results),
                totalEvents=sum(row['events'] for row in results),
                totalPracticeTurns=sum(row['practiceTurns'] for row in results),
                totalDownloadBytes=sum(row['downloadBytes'] for row in results),
                totalInstalledBytes=sum(row['installedBytes'] for row in results),
                exactPcmFramesPerLesson=TARGET_FRAMES, allAudioPreviouslyDecoded=True,
                currentSourceMetadataAndArchiveHashesChecked=True,
                timingRangesMs={key: bounds(key) for key in (
                    'speechMs', 'minimumTotalMs', 'authoredTotalMs',
                    'minimumPracticePauseMs', 'maximumPauseMs', 'rehearsalMs', 'reviewMs')},
                lessons=results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, default=PLAN)
    parser.add_argument('--first', type=int, default=1)
    parser.add_argument('--last', type=int, default=30)
    args = parser.parse_args()
    result = summarize(selected_lessons(args.plan, args.first, args.last))
    result['compiledPlanFileSha256'] = sha(args.plan)
    output = BUILD / f'course-summary-{args.first}-{args.last}.json'
    atomic_json(output, result)
    print(json.dumps({key: value for key, value in result.items() if key != 'lessons'}, indent=2))
    print(output)
