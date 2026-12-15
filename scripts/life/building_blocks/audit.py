#!/usr/bin/env python3
"""Independent teaching-sequence and immutable-bonus acceptance checks."""
import argparse
import copy
import json
import re
from pathlib import Path

from catalogue import validate_legacy
from common import validate_lesson
from practice import build as build_practice

ROOT = Path(__file__).resolve().parents[3]
PLAN = ROOT / 'assets/data/life_building_blocks_plan.json'


def compact(text):
    return re.sub(r'\s+', '', text)


def audit_plan(plan, complete=True):
    lessons = plan['lessons']
    assert [l['number'] for l in lessons] == list(range(1, len(lessons) + 1))
    if complete:
        assert len(lessons) == 30
    previous_patterns = set()
    earlier_korean = []
    total_transfers = 0
    total_reasoning = 0
    total_replies = 0
    for lesson in lessons:
        validate_lesson(lesson)
        assert lesson['track'] == 'building-blocks'
        assert lesson['targetDurationMs'] == 1800000
        assert set(lesson['prerequisitePatternIds']) <= previous_patterns
        previous_patterns.add(lesson['primaryPatternId'])
        refs = {r['id']: r for r in lesson['references']}
        events = lesson['events']
        event_ids = [e['id'] for e in events]
        assert len(set(event_ids)) == len(event_ids)
        assert not any(re.search('[ㄱ-ㅎㅏ-ㅣ]', e['text']) for e in events)
        checks = lesson['transferChecks']
        assert len(checks) >= 2 and len({c['verbRefId'] for c in checks}) >= 2
        for check in checks:
            index = check['promptEventIndex']
            event = events[index]
            assert event['id'] == check['promptEventId']
            assert event['exerciseType'] == 'transfer' and event['role'] == 'prompt'
            assert event['language'] == 'en' and event['refId'] == check['answerRefId']
            assert event['minPauseMs'] >= 7500
            assert check['verbRefId'] in lesson['heldoutVerbIds']
            assert check['verbRefId'] not in lesson['learningVerbIds']
            answer = refs[check['answerRefId']]
            assert answer['verbRefId'] == check['verbRefId']
            form = compact(check['targetForm'])
            assert form and form in compact(answer['ko'])
            assert not any(form in compact(e['text']) for e in events[:index] if e['language'] == 'ko'), (lesson['id'], check['id'], 'answer exposed before attempt')
            assert not any(form in text for text in earlier_korean), (lesson['id'], check['id'], 'combination already heard in an earlier lesson')
            assert events[index + 1]['language'] == 'ko'
            assert events[index + 1]['text'] == answer['ko']
            assert any(e['text'] == check['lemma'] and e['language'] == 'ko' for e in events[:index])
        reasoning = [e for e in events if e.get('exerciseType') == 'reasoning' and e['role'] == 'prompt']
        replies = [e for e in events if e.get('exerciseType') == 'listening']
        assert len(reasoning) >= 9 and len(replies) >= 8
        for event in replies:
            assert event['answerRefId'] in refs
        for block in lesson['sourceUnit']['blocks']:
            assert len(block['questions']) >= 3
        earlier_korean.extend(compact(e['text']) for e in events if e['language'] == 'ko')
        total_transfers += len(checks)
        total_reasoning += len(reasoning)
        total_replies += len(replies)
    practice = build_practice(plan, complete=complete)
    assert len(practice['lessons']) == len(lessons)
    for lesson, unit in zip(lessons, practice['lessons']):
        ref_ids = {r['id'] for r in lesson['references']}
        assert len(unit['exercises']) == 4
        for activity in unit['exercises']:
            assert activity['sourceRefId'] in ref_ids and activity['answerRefId'] in ref_ids
            assert len(activity['hints']) == 2
            if activity['kind'] == 'reply':
                assert sum(c['correct'] for c in activity['choices']) == 1
                assert len({c['text'] for c in activity['choices']}) == 3
            else:
                assert activity['baseRefId'] == activity['sourceRefId'] != activity['answerRefId']
                assert activity['verbRefId'] in ref_ids
    return dict(lessons=len(lessons), withheldVerbCombinations=total_transfers,
                reasoningQuestions=total_reasoning, listeningReplyTurns=total_replies,
                appPracticeActivities=sum(len(l['exercises']) for l in practice['lessons']))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--allow-partial', action='store_true')
    args = p.parse_args()
    validate_legacy()
    result = audit_plan(json.loads(PLAN.read_text()), complete=not args.allow_partial)
    result['originalCourseUnchanged'] = True
    print(json.dumps(result))
