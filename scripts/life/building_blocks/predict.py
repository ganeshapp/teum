#!/usr/bin/env python3
"""Estimate timing headroom from completed local speech clips before synthesis.

This is only an authoring preflight. Measured sample-accurate timing and full
media verification remain mandatory for every produced lesson.
"""
import argparse
import json
import statistics
import wave
from pathlib import Path
from common import BUILD, PLAN, RATE, PAD_HEAD, PAD_TAIL, clip_key


def estimate(plan):
    points = {'en': {}, 'ko': {}}
    for lesson in plan['lessons']:
        for event in lesson['events']:
            language = event['language']
            key = clip_key(event['text'], language, event['speaker'])
            if key in points[language]:
                continue
            path = BUILD / 'clips' / f'{key}.wav'
            if not path.exists():
                continue
            try:
                with wave.open(str(path)) as w:
                    if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (RATE, 1, 2):
                        continue
                    n = w.getnframes()
                    w.setpos(n - 1)
                    if len(w.readframes(1)) != 2:
                        continue
                seconds = (n - PAD_HEAD - PAD_TAIL) / RATE
                units = len(event['text'].split()) if language == 'en' else len(event['text'].replace(' ', ''))
                if seconds > 0:
                    points[language][key] = (units, seconds)
            except (EOFError, wave.Error, ValueError):
                continue
    fits = {}
    for language, samples in points.items():
        assert len(samples) >= 30, f'Need more measured {language} clips for a useful estimate.'
        x, y = zip(*samples.values())
        slope, intercept = statistics.linear_regression(x, y)
        fits[language] = dict(samples=len(samples), slope=slope, intercept=intercept)
    results = []
    for lesson in plan['lessons']:
        speech, known, minimum, maximum = 0.9, 0, 0, 0
        for event in lesson['events']:
            language = event['language']
            key = clip_key(event['text'], language, event['speaker'])
            if key in points[language]:
                duration = points[language][key][1]
                known += 1
            else:
                units = len(event['text'].split()) if language == 'en' else len(event['text'].replace(' ', ''))
                fit = fits[language]
                duration = max(.1, fit['slope'] * units + fit['intercept'])
            speech += duration
            minimum += event['minPauseMs'] / 1000
            maximum += event['maxPauseMs'] / 1000
        results.append(dict(id=lesson['id'], speechMinutes=round(speech / 60, 2),
                            minimumMinutes=round((speech + minimum) / 60, 2),
                            maximumMinutes=round((speech + maximum) / 60, 2),
                            knownEvents=known, events=len(lesson['events']),
                            englishWords=sum(len(e['text'].split()) for e in lesson['events'] if e['language']=='en')))
    return dict(estimated=True, fits=fits, lessons=results)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan', type=Path, default=PLAN)
    p.add_argument('--first', type=int, default=1)
    p.add_argument('--last', type=int, default=30)
    p.add_argument('--json', action='store_true')
    args = p.parse_args()
    report = estimate(json.loads(args.plan.read_text()))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for lesson in report['lessons']:
            number = int(lesson['id'].split('-')[1])
            if args.first <= number <= args.last:
                print(f'{lesson["id"]}: estimated min {lesson["minimumMinutes"]:.2f}m; max {lesson["maximumMinutes"]:.2f}m; {lesson["englishWords"]} English words; {lesson["knownEvents"]}/{lesson["events"]} measured events')
