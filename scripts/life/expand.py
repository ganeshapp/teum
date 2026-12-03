"""Compile the authored units into structured, cumulative speaking lessons."""
import copy,json
from pathlib import Path
import course_content as base
from units import UNITS
ROOT=Path(__file__).resolve().parents[2]

class LessonScript(base.Script):
    def teach(self,id,explanation=''):
        r=self.refs[id];self.model(id);self.guide(r['en'])
        if explanation:self.guide(explanation)
        parts=r['parts']
        if not parts:
            tokens=r['ko'].split()
            parts=[' '.join(tokens[-2:]),r['ko']] if len(tokens)>2 else [r['ko']]
        for part in dict.fromkeys(parts):
            self.say(part,'ko',pause=max(4500,len(part)*260),ko=part,en=r['en'] if part==r['ko'] else '',role='repeat')
        self.ask(id,r.get('task','Say: '+r['en']))
    def ask(self,id,prompt=None,speaker=0):
        super().ask(id,prompt or self.refs[id].get('task') or 'Say: '+self.refs[id]['en'],speaker)

def rid(n,id): return f'r{n:02}-'+(f's{id:02}' if isinstance(id,int) else id)
course=copy.deepcopy(base.course)
lookup={1:{r['id']:r for r in base.R1},2:{r['id']:r for r in base.R2+base.R1}}
for n,u in sorted(UNITS.items()):
    refs=[]
    for i,v in enumerate(u['sentences'],1):
        refs.append(dict(id=f's{i:02}',kind='sentence',**v))
    for i,w in enumerate(u['words'],1):
        refs.append(base.ref(f'w{i:02}',w[0],w[1],'word',w[2] if len(w)>2 else ''))
    core=[r['id'] for r in refs if r['kind']=='sentence']
    reviews=[]
    for prev,id in u['review']:
        key=f's{id:02}' if isinstance(id,int) else id
        r=copy.deepcopy(lookup[prev][key]);r['id']=rid(prev,id)
        r['note']=f'Review from lesson {prev}. '+r.get('note','')
        r.pop('review',None);r.pop('audio',None);r.pop('atMs',None)
        refs.append(r);reviews.append(r['id'])
    assert len({r['id'] for r in refs})==len(refs),(n,'duplicate reference')
    lookup[n]={r['id']:r for r in refs}
    grammar=[]
    for i,g in enumerate(u['grammar'],1):
        grammar.append(dict(id=f'pattern-{i}',**{k:v for k,v in g.items() if k!='examples'},examples=[f's{x:02}' for x in g['examples']]))
    script=LessonScript(n,refs)
    def section(id,title):script.section(id,title)
    def drill(ids, variant=False):
        for id in ids:
            r=script.refs[id]
            script.ask(id,'Say: '+r['en'] if variant else r.get('task','Say: '+r['en']))
    dialog=[f's{x:02}' if isinstance(x,int) else x for x in u['dialogue']]
    for id in dialog:assert id in script.refs,(n,id)
    section('opening','A conversation to grow into')
    script.guide(f'Life in Korea. Lesson {n}. {course[n-1]["title"]}. {u["scene"]} Listen to the conversation first.')
    script.dialog(dialog)
    section('review','Bring familiar patterns with you')
    script.guide('Start with a few useful pieces from earlier lessons. Try to answer before you hear the Korean.')
    drill(reviews[:8])
    section('first','Make the first move')
    script.guide(grammar[0]['explanation'])
    for id in core[:4]:script.teach(id)
    section('first-practice','Make small changes')
    drill(core[:4]+reviews[:2]+list(reversed(core[:4])),True)
    section('second','Build the next part')
    script.guide(grammar[1]['explanation'])
    for id in core[4:8]:script.teach(id)
    section('mix','Choose the right response')
    drill([core[0],core[4],core[1],core[5],core[2],core[6],core[3],core[7]]+reviews[2:4])
    section('halfway','A useful stopping point')
    script.guide('This is a useful place to pause if you want a shorter sitting. Your place is saved. Next, put the pieces into longer exchanges.')
    drill(reviews[4:8],True)
    section('third','Keep the exchange going')
    script.guide(grammar[2]['explanation'])
    for id in core[8:]:script.teach(id)
    section('words','A few words to keep')
    # Four lexical anchors explicitly connect word-level reference entries to the spoken lesson.
    for r in [x for x in refs if x['kind']=='word'][:4]:
        script.model(r['id']);script.guide(r['en']);script.ask(r['id'],'What is the Korean for '+r['en']+'?')
    section('build','Build from a situation')
    drill(core[::2]+reviews[:3]+core[1::2])
    section('listen','Hear the question, form a reply')
    for heard,answer in u['pairs']:
        h=f's{heard:02}' if isinstance(heard,int) else heard
        a=f's{answer:02}' if isinstance(answer,int) else answer
        script.respond(h,a,script.refs[a].get('task','Reply: '+script.refs[a]['en']))
    section('roleplay','Take your part')
    script.guide('Take the first speaker’s part. Use the English situation to form your line, then hear a possible answer. Listen to the other person’s reply.')
    for i,id in enumerate(dialog):
        if i%2==0:script.ask(id,script.refs[id].get('task','Say: '+script.refs[id]['en']))
        else:script.model(id,5,pause=1000)
    section('switch','Try the other side')
    script.guide('Change roles. This time you take the second speaker’s part.')
    for i,id in enumerate(dialog):
        if i%2:script.ask(id,script.refs[id].get('task','Reply: '+script.refs[id]['en']))
        else:script.model(id,5,pause=1000)
    section('recall','Make it your own')
    # Optional, useful extra retrieval is selected by measured audio length. No long filler silence.
    for i,id in enumerate(core[2::3]+reviews[::2]+core[1::3]+reviews[1::2]+core[::3]):
        begin=len(script.events);script.ask(id,'Say: '+script.refs[id]['en'])
        for e in script.events[begin:]:e['optionalGroup']=f'recall-{i:02}'
    section('closing','Hear what has become familiar')
    script.guide('Listen to the opening exchange again. Notice the pieces you can now follow without translating every word.')
    script.dialog(dialog)
    script.guide(u['challenge']+' The sentences, words, and pattern notes are in the lesson reference whenever you need them.')
    course[n-1].update(available=True,references=refs,grammar=grammar,events=script.events,reviewLessons=sorted({p for p,_ in u['review']}))
    print(n,len(script.events),'events;',len(refs),'references')
(ROOT/'assets/data/life_course_plan.json.pending').write_text(json.dumps(dict(schema=1,title='Life in Korea',lessons=course),ensure_ascii=False,indent=2)+'\n')
(ROOT/'assets/data/life_course_plan.json.pending').replace(ROOT/'assets/data/life_course_plan.json')
