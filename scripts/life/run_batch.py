"""Finite, resumable render + verify + publish batch. Stays attached until all workers finish."""
import hashlib,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BUILD=ROOT/'artifacts/life-build'
DART='/Users/gapp/development/flutter/bin/dart';PY=sys.executable
first,last=map(int,sys.argv[1:]);plan=json.loads((ROOT/'assets/data/life_course_plan.json').read_text())
lessons=[l for l in plan['lessons'] if first<=l['number']<=last]
assert len(lessons)==last-first+1 and all(l['available'] for l in lessons)
if all((BUILD/f'life-{l["number"]:02}-receipt.json').exists() for l in lessons):
    print('BATCH COMPLETE',first,last,'(already published)',flush=True)
    raise SystemExit(0)
def path(text,lang,speaker):
    speed='0.90' if lang=='ko' else '1.00';key=hashlib.sha256(f'supertonic3-v1|{speaker}|{speed}|{lang}|{text.strip()}'.encode()).hexdigest()
    return BUILD/'clips'/f'{key}.wav'
needs={l['number']:{path(e['text'],e['language'],e['speaker']) for e in l['events']}|{path(r['ko'],'ko',0) for r in l['references']} for l in lessons}
workers=[];logs=[]
for shard in range(4):
    log=(BUILD/f'batch-{first}-{last}-worker-{shard}.log').open('w');logs.append(log)
    workers.append(subprocess.Popen([DART,'run','scripts/life/render.dart',str(shard),'4',str(first),str(last)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT))
pending=set(needs)
try:
    while pending:
        for n in sorted(pending):
            if (BUILD/f'life-{n:02}-receipt.json').exists():pending.remove(n);continue
            if all(p.exists() for p in needs[n]):
                subprocess.run([PY,'scripts/life/package.py',str(n)],cwd=ROOT,check=True)
                subprocess.run([PY,'scripts/life/publish.py',str(n)],cwd=ROOT,check=True)
                pending.remove(n)
        states=[w.poll() for w in workers]
        if all(s is not None for s in states) and pending:
            missing={n:sum(not p.exists() for p in needs[n]) for n in pending}
            # A worker can finish its last clip after the existence check above.
            if any(s != 0 for s in states) or any(missing.values()):
                raise RuntimeError(f'Workers ended {states}; missing clips {missing}')
        if pending:time.sleep(5)
    for w in workers:
        if w.wait()!=0:raise RuntimeError('Speech worker failed')
    print('BATCH COMPLETE',first,last,flush=True)
finally:
    for w in workers:
        if w.poll() is None:w.terminate()
    for log in logs:log.close()
