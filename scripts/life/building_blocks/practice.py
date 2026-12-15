#!/usr/bin/env python3
"""Build compact off-audio practice from the same reviewed lesson references."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PLAN = ROOT / 'assets/data/life_building_blocks_plan.json'
OUT = ROOT / 'assets/data/life_building_blocks_practice.json'


def normal(text):
    return re.sub(r'[^a-z0-9]', '', text.lower())


def compact(text):
    return re.sub(r'\s+', '', text)


def listening_hints(heard, unit):
    intention = ('The speaker is asking a question. Listen for what information they want.'
                 if heard['ko'].rstrip().endswith('?') else
                 'The speaker is giving a reply or observation. Listen for what they are telling you.')
    verb_id = heard.get('verbRefId', '').removeprefix('v-')
    verb = next((v for v in unit['verbs'] if v['id'] == verb_id), None)
    if verb:
        cue = f'The action or describing word comes from {verb["lemma"]}: {verb["en"]}. The ending tells you how the speaker is using it.'
    else:
        cues = [('언제', 'The question asks about time.'), ('어디', 'The question asks about a place.'),
                ('누구', 'The question asks about a person.'), ('왜', 'The question asks for a reason.'),
                ('뭐', 'Listen for what the speaker wants you to identify.'),
                ('몇', 'The question asks for a number or time.'),
                ('괜찮', 'The speaker is saying that something is okay.'),
                ('고마', 'This is a response of thanks.'), ('좋아', 'This expresses a positive response.'),
                ('아니', 'Listen for the negative or correction.'), ('네', 'Notice the affirmative response.')]
        cue = next((text for token, text in cues if token in heard['ko']),
                   'Compare the action, time, and question or statement in the choices. Choose the whole message, not just a familiar word.')
    return [dict(label='Notice the intention', text=intention),
            dict(label='Find a useful clue', text=cue)]


def lesson_practice(lesson):
    unit = lesson['sourceUnit']
    refs = {r['id']: r for r in lesson['references']}
    verbs = {v['id']: v for v in unit['verbs']}
    exercises = []
    heard_ids = list(dict.fromkeys('r-' + pair['heard'] for pair in unit['listening']))
    # Two distinct turns; prefer the first and the midpoint of the authored set.
    chosen = [heard_ids[0], heard_ids[len(heard_ids) // 2]]
    for index, ref_id in enumerate(chosen):
        heard = refs[ref_id]
        seen = {normal(heard['en'])}
        distractors = []
        for candidate_id in heard_ids + [r['id'] for r in refs.values() if r['kind'] == 'sentence']:
            candidate = refs[candidate_id]
            key = normal(candidate['en'])
            if key in seen:
                continue
            seen.add(key)
            distractors.append(candidate)
            if len(distractors) == 2:
                break
        assert len(distractors) == 2
        choices = [dict(id='meaning', text=heard['en'], correct=True,
                        feedback='Yes. That is the meaning of the line you heard.')]
        choices.extend(dict(id=f'other-{i+1}', text=r['en'], correct=False,
                            feedback=f'That is a different message. Here the speaker means: {heard["en"]}')
                       for i, r in enumerate(distractors))
        # Stable variation in answer position; independent of attempts or user data.
        shift = (lesson['number'] + index) % 3
        choices = choices[shift:] + choices[:shift]
        exercises.append(dict(id=f'{lesson["id"]}-reply-{index+1}', kind='reply',
            title='Follow the conversation',
            prompt='Listen to the other person. Which meaning fits what they say?',
            sourceRefId=ref_id, answerRefId=ref_id,
            hints=listening_hints(heard, unit),
            choices=choices,
            explanation=f'{heard["ko"]} means “{heard["en"]}” Listen again, then say a short reply that fits.'))
    model_ids = ['r-' + k for block in unit['blocks'] for k in block['models']]
    assert len(unit['transfers']) == len(lesson['transferChecks'])
    for index, (transfer, check) in enumerate(zip(unit['transfers'], lesson['transferChecks'])):
        answer = refs[check['answerRefId']]
        verb = verbs[transfer['verb']]
        assert check['answerRefId'] == 'r-' + transfer['answer']
        assert check['verbRefId'] == 'v-' + transfer['verb']
        explicit = transfer.get('base')
        if explicit:
            # A construction heard after an earlier guided build is a valid
            # base too; inspect actual preceding speech, not just block labels.
            assert any(event['language'] == 'ko' and event['role'] == 'model'
                       and event.get('refId') == 'r-' + explicit
                       for event in lesson['events'][:check['promptEventIndex']]), (
                lesson['id'], transfer['id'], 'base must be a taught model')
        candidates = [refs['r-' + explicit]] if explicit else [refs[k] for k in model_ids]
        candidates = [r for r in candidates if r['id'] != answer['id']]
        matching = [r for r in candidates if r.get('patternId') == check['patternId']]
        assert matching, (lesson['id'], transfer['id'], 'needs a taught base model for this pattern')
        base = matching[0]
        prompt = f'{transfer["prompt"]}\n\nNew action: {verb["lemma"]} — {verb["en"]}. Stem: {verb["stem"]}.'
        # A supplied lexical joining change is part of the task, just as it is
        # in the audio lesson; it must not disappear when practising separately.
        if verb.get('note'):
            prompt += '\n' + verb['note']
        exercise = dict(id=f'{lesson["id"]}-change-{index+1}', kind='change',
            title='Make it your own',
            prompt=prompt,
            sourceRefId=base['id'], baseRefId=base['id'], answerRefId=answer['id'],
            verbRefId=check['verbRefId'],
            hints=[dict(label='Build from the stem', text=transfer['coaching']),
                   dict(label='Keep the pattern', text=f'The model uses {base["ko"]} Change the action and any details needed for your situation; keep the same construction.')],
            explanation=f'{answer["ko"]}\n{answer["en"]}\nCompare the ending with the earlier model. The new action changes; the pattern keeps its job. Other natural answers can also fit the situation.')
        before_reveal = [exercise['prompt'], base['ko'], base['en'],
                         *(hint['text'] for hint in exercise['hints'])]
        target = compact(check['targetForm'])
        assert target and not any(target in compact(text) for text in before_reveal), (
            lesson['id'], transfer['id'], 'answer exposed before reveal')
        exercises.append(exercise)
    return dict(lessonId=lesson['id'], exercises=exercises)


def build(plan, complete=True):
    lessons = plan['lessons']
    if complete:
        assert [l['number'] for l in lessons] == list(range(1, 31))
    return dict(schema=1, title='Life in Korea: building-block practice',
                lessons=[lesson_practice(lesson) for lesson in lessons])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--allow-partial', action='store_true')
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    value = build(json.loads(PLAN.read_text()), complete=not args.allow_partial)
    text = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    if args.check:
        assert OUT.read_text() == text, 'Practice asset is stale.'
    else:
        OUT.write_text(text)
    print(f'{len(value["lessons"])} lessons, {sum(len(l["exercises"]) for l in value["lessons"])} practice activities')
