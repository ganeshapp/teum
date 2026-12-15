#!/usr/bin/env python3
"""Compose the versioned catalogue only from locally verified new audio packs."""
import argparse
import hashlib
import json
from pathlib import Path
from common import digest_json

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / 'artifacts/building-blocks'
OUT = ROOT / 'assets/data/life_course_v2.json'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_legacy():
    baseline = json.loads(Path(__file__).with_name('legacy_manifest.json').read_text())
    for name, expected in baseline['files'].items():
        assert digest(ROOT / name) == expected, f'Original content changed: {name}'
    old = json.loads((ROOT / 'assets/data/life_course.json').read_text())
    assert [{k: p[k] for k in ['id','revision','sha256','url']} for p in old['packs']] == baseline['bonusPacks']
    return old


def compose(complete=True):
    old = validate_legacy()
    plan = json.loads((ROOT / 'assets/data/life_building_blocks_plan.json').read_text())
    sources = {l['id']: l for l in plan['lessons']}
    verified = {}
    for report in WORK.glob('verification-*.json'):
        for lesson in json.loads(report.read_text())['lessons']:
            if lesson.get('allAudioDecoded') and lesson.get('minutes') == 30:
                verified[(lesson['id'], lesson['sha256'], lesson.get('packMetadataSha256'))] = lesson
    packs = []
    for number in range(1, 31):
        lesson_id = f'bb-{number:02}'
        metadata = WORK / 'metadata' / f'{lesson_id}.json'
        if not metadata.exists():
            if complete:
                raise AssertionError(f'Missing verified audio: {lesson_id}')
            break
        pack = json.loads(metadata.read_text())
        assert pack['id'] == lesson_id and pack['revision'] == 1
        assert (lesson_id, pack['sha256'], digest_json(pack)) in verified, f'No matching full decode audit for current metadata: {lesson_id}'
        assert digest(WORK / f'{lesson_id}-r1.zip') == pack['sha256']
        assert pack['course']['sourceUnit'] == sources[lesson_id]['sourceUnit'], f'Audio source is stale: {lesson_id}'
        assert pack['course']['production']['sourcePlanSha256'] == digest_json(sources[lesson_id]), f'Compiled audio is stale: {lesson_id}'
        assert pack['course']['durationMs'] == 1800000
        packs.append(pack)
    if complete:
        assert len(sources) == len(packs) == 30
    keys = ['id','number','track','title','outcome','patterns','available','durationMs','targetMinutes','reviewLessons','primaryPatternId','prerequisitePatternIds']
    outlines = [{k: p['course'][k] for k in keys} for p in packs]
    return dict(schema=old['schema'], voiceRevision=old['voiceRevision'],
                title='Life in Korea', course=outlines + old['course'], packs=packs + old['packs'])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--allow-partial', action='store_true')
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    value = compose(complete=not args.allow_partial)
    text = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    if args.check:
        assert OUT.read_text() == text, 'Catalogue is stale.'
    else:
        OUT.write_text(text)
    print(f'{len(value["packs"]) - 30} new lessons + 30 preserved Bonus lessons')
