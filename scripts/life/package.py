"""Assemble unpublished lessons, exact timings, and independently playable references."""
import array, hashlib, json, subprocess, wave, zipfile, sys
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BUILD=ROOT/'artifacts/life-build'
RATE=44100
FF='/opt/homebrew/bin/ffmpeg'

def key(text,lang,speaker=0):
    # Dart toStringAsFixed includes a leading zero.
    speed='0.90' if lang=='ko' else '1.00'
    return hashlib.sha256(f'supertonic3-v1|{speaker}|{speed}|{lang}|{text.strip()}'.encode()).hexdigest()
def encode(src,dst):
    subprocess.run([FF,'-nostdin','-y','-v','error','-i',str(src),'-c:a','aac','-b:a','64k','-movflags','+faststart',str(dst)],check=True)
@lru_cache(maxsize=64)
def readclip(text,lang,speaker=0):
    path=BUILD/'clips'/f'{key(text,lang,speaker)}.wav'
    with wave.open(str(path),'rb') as w:
        assert w.getframerate()==RATE and w.getnchannels()==1
        pcm=w.readframes(w.getnframes())
    a=array.array('h',pcm)
    assert len(a)>RATE*.75 and max(abs(x) for x in a)>100, path
    return pcm
plan=json.loads((ROOT/'assets/data/life_course_plan.json').read_text())
packs=[]
selected={int(n) for n in sys.argv[1:]}
if not selected: raise SystemExit('Specify unpublished lesson numbers; published pilots are immutable.')
for lesson in plan['lessons']:
    if lesson['number'] not in selected: continue
    if lesson['number'] < 3: raise SystemExit('The approved pilots must not be regenerated.')
    if not lesson['available']: raise SystemExit('Lesson has not been authored.')
    lid=lesson['id']; folder=BUILD/lid; folder.mkdir(exist_ok=True)
    audio=folder/'lesson.m4a'; wav=BUILD/f'{lid}.wav'
    timeline=[]; frames=0
    # Target a real half hour by modestly adjusting pauses, never by speeding up speech.
    # Every answer/repetition gap remains at least 4.5s (shorter base gaps keep their original floor).
    events=lesson['events']
    # Retain every teaching step and dialogue; trim only optional retrieval groups if needed.
    def minimum(events):
        speech=sum(len(readclip(e['text'],e['language'],e['speaker']))//2 for e in events)*1000/RATE
        gaps=sum(4500 if e['pauseMs']>=4500 else min(e['pauseMs'],300) for e in events)
        return speech+gaps+900
    groups=list(dict.fromkeys(e['optionalGroup'] for e in events if 'optionalGroup' in e))
    removed=[]
    while minimum(events)>1795000 and groups:
        group=groups.pop();removed.append(group)
        events=[e for e in events if e.get('optionalGroup')!=group]
    spoken_frames=sum(len(readclip(e['text'],e['language'],e['speaker']))//2 for e in events)
    budget=1800000-900-round(spoken_frames*1000/RATE)
    floors=[4500 if e['pauseMs']>=4500 else min(e['pauseMs'],300) for e in events]
    assert sum(floors)<budget, 'Script needs editing: too much speech for a comfortable half hour'
    lo,hi=0.0,3.0
    for _ in range(40):
        scale=(lo+hi)/2
        if sum(max(f,round(e['pauseMs']*scale)) for f,e in zip(floors,events))>budget:hi=scale
        else:lo=scale
    pauses=[max(f,round(e['pauseMs']*lo)) for f,e in zip(floors,events)]
    pauses[-1]+=budget-sum(pauses)
    assert all(p<=15000 for p in pauses), 'Unexpected long filler pause'
    print(lid,'pause scale',round(lo,3),'minimum response gap',min(p for p,e in zip(pauses,events) if e['pauseMs']>=4500),flush=True)
    with wave.open(str(wav),'wb') as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(RATE)
        def silence(ms):
            global frames
            n=round(ms*RATE/1000); out.writeframesraw(b'\0'*(n*2));frames+=n
        silence(900)
        for event,pause in zip(events,pauses):
            pcm=readclip(event['text'],event['language'],event['speaker'])
            start=round(frames*1000/RATE);out.writeframesraw(pcm);frames+=len(pcm)//2
            speech_end=round(frames*1000/RATE);silence(pause)
            timeline.append(dict(startMs=start,speechEndMs=speech_end,endMs=round(frames*1000/RATE),
                label=event['chapter'],chapterId=event['chapterId'],korean=event['ko'],english=event['en'],
                text=event['text'],language=event['language'],lessonKey=lid,repeat=event['role'] in ('repeat','respond'),recall=event['recall'],role=event['role'],refId=event['refId']))
    encode(wav,audio); wav.unlink()
    refsdir=folder/'reference';refsdir.mkdir(exist_ok=True)
    for ref in lesson['references']:
        dest=refsdir/(ref['id']+'.m4a');encode(BUILD/'clips'/f"{key(ref['ko'],'ko')}.wav",dest)
        ref['audio']='reference/'+ref['id']+'.m4a'
        ref['atMs']=next((t['startMs'] for t in timeline if t['refId']==ref['id']),None)
    lesson['timeline']=timeline;lesson['durationMs']=round(frames*1000/RATE)
    lesson['chapters']=[]
    for t in timeline:
        if not lesson['chapters'] or lesson['chapters'][-1]['id']!=t['chapterId']:
            lesson['chapters'].append(dict(id=t['chapterId'],title=t['label'],startMs=t['startMs']))
    lesson.pop('events',None)
    lesson['production']={'targetMs':1800000,'minResponseMs':4500,'trimmedOptionalRecallGroups':removed}
    # Keep the reference usable outside Teum, too.
    (folder/'reference.json').write_text(json.dumps({k:v for k,v in lesson.items() if k!='timeline'},ensure_ascii=False,indent=2)+'\n')
    files={str(p.relative_to(folder)):p.stat().st_size for p in sorted(folder.rglob('*')) if p.is_file()}
    archive=BUILD/f'{lid}-v1.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name in files:z.write(folder/name,name)
    packs.append(dict(id=lid,revision=1,kind='course',title=lesson['title'],description=lesson['outcome'],
        url=f'https://github.com/ganeshapp/teum-assets/releases/download/life-in-korea-v1/{archive.name}',
        sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),downloadBytes=archive.stat().st_size,
        installedBytes=sum(files.values()),files=files,lessons=[],course=lesson))
    print(lid,round(lesson['durationMs']/60000,2),'minutes;',len(timeline),'events;',archive.stat().st_size,'bytes',flush=True)
    (BUILD/'metadata').mkdir(exist_ok=True)
    (BUILD/'metadata'/f'{lid}.json').write_text(json.dumps(packs[-1],ensure_ascii=False,indent=2)+'\n')
