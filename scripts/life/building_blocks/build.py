#!/usr/bin/env python3
"""Compile original, auditable building-block lessons; never mutate the bonus course."""
import argparse
import copy
import importlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'assets/data/life_building_blocks_plan.json'

# The capstone learner already knows the practice procedure. Keep the same
# instruction events and response windows, using concise reminders rather than
# reciting the complete procedure again. All authored teaching is unchanged.
CAPSTONE_GUIDANCE = {
    'During the lesson, say your answer aloud before the model. There is no voice grading. A pause to think is part of the lesson. When you hear a different answer, compare the meaning and the pieces you chose.':
        'Try each answer aloud before the model, then compare meaning and structure. This is self-practice, without voice grading.',
    'Now use the pattern with actions whose answers you have not heard in this lesson. You will hear the new dictionary form and its meaning. Make the new combination yourself before the answer is played.':
        'Hear the new verb and meaning, then build its new combination before the model.',
    'Compare your construction with the model. Keep the useful ending, and check the new action. If your first answer was different, say the corrected thought once now.':
        'Compare the ending and new action. If needed, correct your answer now.',
    'The next situations mix actions, people, times, and questions. There is no fixed order to imitate. Decide what you mean first. Some answers use the new actions; some bring back earlier pieces.':
        'Mix familiar and new patterns. Choose each ending for the meaning you intend.',
    'Listen to the other person before forming your reply. The situation tells you your own intention, but the Korean tells you what the other person actually asked or said. Keep your reply relevant to that turn.':
        'Listen to the whole turn, then answer using the supplied situation.',
    'Take your turn after each partner line. Use the situation to choose a reply, then compare it with one possible model. When you ask a question, listen to what the other person does with it.':
        'Take your turn after each partner line, then compare the model. Listen for their response.',
    'One last mixed return. The earlier explanations are gone. Build a useful thought from the situation, and let the model come afterwards.':
        'Build from the situation before the model, without hints.',
}


def language_segments(text):
    if re.search('[ㄱ-ㅎㅏ-ㅣ]', text):
        raise ValueError('Do not send isolated jamo or grammar notation to speech: '+text)
    for part in re.split(r'([가-힣]+(?:[ ,·]*[가-힣]+)*)', text):
        part = part.strip()
        if not re.search(r'[A-Za-z가-힣0-9]',part):
            continue
        lang = 'ko' if re.fullmatch(r'[가-힣 ,·]+',part) else 'en'
        yield lang, part


class Compiler:
    def __init__(self, unit, earlier):
        self.u=unit
        self.earlier=earlier
        self.refs={r['id']:copy.deepcopy(r) for r in unit['refs']}
        self.verbs={v['id']:v for v in unit['verbs']}
        self.events=[]
        self.transfers=[]
        self.chapter=''; self.chapter_id=''
        self.reviews=[]

    def section(self,id,title):
        self.chapter_id=id; self.chapter=title

    def emit(self,text,lang='en',role='guide',ref='',pause=600,minimum=None,maximum=None,
             ko='',en='',speaker=0,recall=False,**extra):
        assert text.strip() and not re.search('[ㄱ-ㅎㅏ-ㅣ]',text)
        if lang=='en': assert not re.search('[가-힣]',text),text
        event=dict(id=f'{self.u["id"]}-event-{len(self.events):04}',text=text,language=lang,
            speaker=speaker,pauseMs=pause,minPauseMs=pause if minimum is None else minimum,
            maxPauseMs=pause if maximum is None else maximum,chapterId=self.chapter_id,
            chapter=self.chapter,role=role,refId=ref,ko=ko,en=en,recall=recall,**extra)
        self.events.append(event)
        return event

    def guide(self,text):
        if self.u['id'] == 'bb-30':
            text = CAPSTONE_GUIDANCE.get(text, text)
        parts=list(language_segments(text))
        for i,(lang,part) in enumerate(parts):
            self.emit(part,lang,pause=650 if i==len(parts)-1 else 90)

    def model(self,id,speaker=0,pause=1000):
        r=self.refs[id]
        self.emit(r['ko'],'ko','model','r-'+id,pause,ko=r['ko'],en=r['en'],speaker=speaker)

    def ask(self,id,prompt=None,kind='build',minimum=5500,maximum=12000):
        r=self.refs[id]
        # Longer answers receive a longer usable response window, not hidden model text.
        preferred=max(minimum,min(maximum,max(6500,min(10500,4500+len(r['ko'])*180))))
        e=self.emit(prompt or r['task'],role='prompt',ref='r-'+id,pause=preferred,
                    minimum=minimum,maximum=maximum,en=r['en'],recall=True,exerciseType=kind)
        self.model(id,pause=1400)
        return e

    def think(self,q):
        # Spoken Korean, if needed in a question, is separated before the thinking pause.
        segments=list(language_segments(q['prompt']))
        for index,(lang,text) in enumerate(segments):
            last=index==len(segments)-1
            self.emit(text,lang,role='prompt' if last else 'guide',pause=6500 if last else 90,
                      minimum=4500 if last else 90,maximum=10000 if last else 90,
                      recall=last,exerciseType='reasoning')
        self.guide(q['answer'])

    def vocabulary(self):
        held={t['verb'] for t in self.u['transfers']}
        self.guide('First collect the few actions and useful words for this conversation. Listen for the meaning. You will use them to build thoughts, rather than repeat a list of finished sentences.')
        for v in self.u['verbs']:
            if v['id'] in held: continue
            self.guide(f'The dictionary form for {v["en"]} is:')
            self.emit(v['lemma'],'ko',ref='v-'+v['id'],pause=700,ko=v['lemma'],en=v['en'])
            self.guide('Remove the dictionary ending. Keep this stem:')
            self.emit(v['stem'],'ko',ref='v-'+v['id'],pause=700,ko=v['stem'],en=v['en'])
            if v['note']: self.guide(v['note'])
        for w in self.u['words']:
            self.guide(w['en']+'.')
            self.emit(w['ko'],'ko',ref='w-'+w['id'],pause=650,ko=w['ko'],en=w['en'])
            if w['note']: self.guide(w['note'])

    def review(self):
        if not self.earlier: return
        self.section('return','Bring earlier building blocks back')
        self.guide('Answer these earlier situations without being told which ending to choose. Listen to the model only after making your own attempt.')
        selected=[]
        for lag in [1,3,7,14]:
            number=self.u['number']-lag
            previous=next((p for p in self.earlier if p['number']==number),None)
            if previous is None: continue
            candidates=previous['sourceUnit']['recall']
            for key in candidates[:2]:
                old=next(r for r in previous['sourceUnit']['refs'] if r['id']==key)
                newkey=f'review-{number:02}-{key}'
                r=copy.deepcopy(old);r['id']=newkey
                r['note']=f'Review from building-block lesson {number}. '+r.get('note','')
                r['verb']=''  # The source verb belongs to the earlier lesson, not this local lexicon.
                self.refs[newkey]=r
                selected.append(newkey)
        self.reviews=selected
        for key in selected:
            self.ask(key,kind='mixed-review')

    def compile(self):
        u=self.u
        self.section('opening','A conversation to grow into')
        self.guide(f'Life in Korea. Building blocks. Lesson {u["number"]}. {u["title"]}. {u["outcome"]} Listen to a short exchange first. You do not have to understand every word yet.')
        opening=u['dialogues'][0]
        self.guide(opening['context'])
        for i,key in enumerate(opening['turns']):self.model(key,speaker=5 if i%2==0 else 0,pause=650)
        self.guide('During the lesson, say your answer aloud before the model. There is no voice grading. A pause to think is part of the lesson. When you hear a different answer, compare the meaning and the pieces you chose.')
        self.review()
        self.section('pieces','Actions and useful words')
        self.vocabulary()
        for block in u['blocks']:
            self.section(block['id'],block['title'])
            paragraphs=[p.strip() for p in block['coaching'].split('\n') if p.strip()]
            models=list(block['models']); builds=list(block['builds']); questions=list(block.get('questions',[]))
            for i,paragraph in enumerate(paragraphs):
                self.guide(paragraph)
                if i<len(models):
                    self.model(models[i]); self.guide(self.refs[models[i]]['en'])
                if i<len(questions):self.think(questions[i])
                if i<len(builds):self.ask(builds[i])
            for key in models[len(paragraphs):]:self.model(key)
            for q in questions[len(paragraphs):]:self.think(q)
            for key in builds[len(paragraphs):]:self.ask(key)
            self.guide(block['debrief'])
        self.section('transfer','Try the pattern on a new action')
        self.guide('Now use the pattern with actions whose answers you have not heard in this lesson. You will hear the new dictionary form and its meaning. Make the new combination yourself before the answer is played.')
        for transfer in u['transfers']:
            verb=self.verbs[transfer['verb']]
            self.guide(f'The dictionary form for {verb["en"]} is:')
            self.emit(verb['lemma'],'ko',ref='v-'+verb['id'],pause=700,ko=verb['lemma'],en=verb['en'])
            self.guide('Its stem is:')
            self.emit(verb['stem'],'ko',ref='v-'+verb['id'],pause=700,ko=verb['stem'],en=verb['en'])
            if verb['note']: self.guide(verb['note'])
            self.guide(transfer['coaching'])
            before=len(self.events)
            answer=self.refs[transfer['answer']]
            form=transfer.get('form') or answer['ko'].rstrip('.?!')
            for event in self.events:
                if event['language']=='ko':
                    assert re.sub(r'\s','',form) not in re.sub(r'\s','',event['text']), (u['id'],transfer['id'],'answer leaked',event['text'])
            event=self.ask(transfer['answer'],transfer['prompt'],'transfer',minimum=7500,maximum=15000)
            self.transfers.append(dict(id=transfer['id'],verbRefId='v-'+transfer['verb'],
                answerRefId='r-'+transfer['answer'],patternId=transfer.get('pattern') or u['patternId'],
                targetForm=form,promptEventIndex=before,promptEventId=event['id'],
                lemma=verb['lemma'],stem=verb['stem']))
            self.guide('Compare your construction with the model. Keep the useful ending, and check the new action. If your first answer was different, say the corrected thought once now.')
            self.emit(answer['ko'],'ko','repeat','r-'+transfer['answer'],pause=5500,minimum=4500,maximum=8500,
                      ko=answer['ko'],en=answer['en'],recall=True)
        self.section('mix','Choose a meaning before choosing an ending')
        self.guide('The next situations mix actions, people, times, and questions. There is no fixed order to imitate. Decide what you mean first. Some answers use the new actions; some bring back earlier pieces.')
        for i,key in enumerate(u['mixed']):
            self.ask(key,kind='mixed')
            if self.reviews and i in [3,7,11,15]:
                self.ask(self.reviews[(i//4)%len(self.reviews)],kind='mixed-review')
        self.section('listen','Follow the other person')
        self.guide('Listen to the other person before forming your reply. The situation tells you your own intention, but the Korean tells you what the other person actually asked or said. Keep your reply relevant to that turn.')
        for pair in u['listening']:
            self.guide(pair['situation'])
            heard=self.refs[pair['heard']];answer=self.refs[pair['answer']]
            self.emit(heard['ko'],'ko','respond','r-'+pair['heard'],pause=8500,minimum=6500,maximum=14000,
                      ko=heard['ko'],en=heard['en'],speaker=5,recall=True,answerRefId='r-'+pair['answer'],exerciseType='listening')
            self.model(pair['answer'],pause=1300)
        for dialog_index,dialogue in enumerate(u['dialogues']):
            self.section('roleplay' if dialog_index==0 else 'switch',dialogue['title'])
            self.guide(dialogue['context'])
            self.guide('Take your turn after each partner line. Use the situation to choose a reply, then compare it with one possible model. When you ask a question, listen to what the other person does with it.')
            for i,key in enumerate(dialogue['turns']):
                if i%2==0:self.model(key,5,pause=700)
                else:self.ask(key,kind='conversation',minimum=6500,maximum=14000)
        self.section('recall','Build without the scaffolding')
        self.guide('One last mixed return. The earlier explanations are gone. Build a useful thought from the situation, and let the model come afterwards.')
        for key in u['recall']:self.ask(key,kind='later-review',minimum=6500,maximum=14000)
        self.section('closing','Keep the exchange moving')
        self.guide('Hear the final conversation once at a natural pace. Notice how one person’s reply gives the other person something to respond to.')
        for i,key in enumerate(u['dialogues'][-1]['turns']):self.model(key,5 if i%2==0 else 0,pause=650)
        self.guide(u['takeaway'])
        refs=[]
        for r in self.refs.values():
            refs.append(dict(id='r-'+r['id'],kind='sentence',ko=r['ko'],en=r['en'],task=r['task'],
                note=r['note'],parts=r['parts'],verbRefId='v-'+r['verb'] if r['verb'] else '',patternId=r['pattern']))
        for v in u['verbs']:
            refs.append(dict(id='v-'+v['id'],kind='word',ko=v['lemma'],en=v['en'],note=v['note'],parts=[],stem=v['stem']))
        for w in u['words']:
            refs.append(dict(id='w-'+w['id'],kind='word',ko=w['ko'],en=w['en'],note=w['note'],parts=[]))
        held={t['verb'] for t in u['transfers']}
        return dict(id=u['id'],number=u['number'],track='building-blocks',available=True,
            title=u['title'],outcome=u['outcome'],patterns=u['pattern'],targetDurationMs=1800000,
            primaryPatternId=u['patternId'],prerequisitePatternIds=u['prerequisites'],
            learningVerbIds=['v-'+v['id'] for v in u['verbs'] if v['id'] not in held],
            heldoutVerbIds=['v-'+v['id'] for v in u['verbs'] if v['id'] in held],
            references=refs,grammar=[dict(id=u['patternId']+'-'+b['id'],title=b['title'],pattern=u['pattern'],
                explanation=b['coaching']+'\n\n'+b['debrief'],examples=['r-'+k for k in b['models']]) for b in u['blocks']],
            transferChecks=self.transfers,reviewLessons=sorted({int(k.split('-')[1]) for k in self.reviews}),
            events=self.events,sourceUnit=u)


def load_units():
    units=[]
    for name in ['units_01_10','units_11_20','units_11_15','units_16_20','units_21_25','units_21_30','units_26_30']:
        path=Path(__file__).parent/(name+'.py')
        if path.exists():units.extend(importlib.import_module(name).UNITS)
    return sorted(units,key=lambda u:u['number'])


def validate_units(units,complete=True):
    numbers=[u['number'] for u in units]
    assert len(numbers)==len(set(numbers))
    if complete:assert numbers==list(range(1,31)),numbers
    seen=set()
    for u in units:
        assert set(u['prerequisites'])<=seen,(u['id'],'future prerequisite')
        seen.add(u['patternId'])
        refs={r['id']:r for r in u['refs']};verbs={v['id']:v for v in u['verbs']}
        assert len(refs)==len(u['refs']) and len(verbs)==len(u['verbs'])
        assert len(u['transfers'])>=2
        assert len({t['verb'] for t in u['transfers']})>=2
        assert len(u['blocks'])>=2 and len(u['listening'])>=6 and len(u['dialogues'])>=2
        for b in u['blocks']:
            assert len(b['coaching'].split())>=100,(u['id'],b['id'],'needs original reasoning/coaching')
            assert len(b.get('questions',[]))>=2,(u['id'],b['id'],'needs process questions')
            assert set(b['models']+b['builds'])<=refs.keys()
        for t in u['transfers']:
            assert t['verb'] in verbs and t['answer'] in refs
            assert refs[t['answer']]['verb']==t['verb']
        for p in u['listening']:assert p['heard'] in refs and p['answer'] in refs
        for d in u['dialogues']:
            assert len(d['turns'])>=6 and len(d['turns'])%2==0 and set(d['turns'])<=refs.keys()
        assert set(u['mixed']+u['recall'])<=refs.keys()
        assert len(set(u['mixed']))>=12 and len(set(u['recall']))>=6
        for r in u['refs']:
            assert all(r[k].strip() for k in ['ko','en','task'])
            assert not r['verb'] or r['verb'] in verbs


def build(allow_partial=False,check=False):
    units=load_units()
    if allow_partial:
        contiguous=[]
        for unit in units:
            if unit['number'] != len(contiguous)+1: break
            contiguous.append(unit)
        units=contiguous
    validate_units(units,complete=not allow_partial)
    lessons=[]
    for unit in units:
        lessons.append(Compiler(unit,lessons).compile())
    data=dict(schema=1,title='Life in Korea · Building blocks',track='building-blocks',lessons=lessons)
    text=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    if check:assert OUT.read_text()==text,'Rebuild the course plan.'
    else:OUT.write_text(text)
    for l in lessons:
        english=sum(len(e['text'].split()) for e in l['events'] if e['language']=='en')
        print(l['id'],len(l['events']),'events;',len(l['references']),'refs;',english,'English words;',len(l['transferChecks']),'new-verb checks')
    print(OUT)
    return data


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--allow-partial',action='store_true')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    build(args.allow_partial,args.check)
