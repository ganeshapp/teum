"""Publish completed immutable assets first; only then make them available in the app."""
import hashlib,json,subprocess,sys,time,fcntl
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BUILD=ROOT/'artifacts/life-build';REPO=ROOT/'artifacts/teum-assets'
GH='/opt/homebrew/bin/gh'
def run(args,**kw):
    for attempt in range(4):
        try:return subprocess.check_output(args,cwd=ROOT,text=True,**kw)
        except subprocess.CalledProcessError:
            if attempt==3:raise
            time.sleep(5*(attempt+1))
def atomic(path,data):
    p=Path(str(path)+'.pending');p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');p.replace(path)
lock=(BUILD/'publish.lock').open('w')
fcntl.flock(lock,fcntl.LOCK_EX)
for n in map(int,sys.argv[1:]):
    lid=f'life-{n:02}';p=json.loads((BUILD/'metadata'/f'{lid}.json').read_text());archive=BUILD/f'{lid}-v1.zip'
    release=json.loads(run([GH,'api','repos/ganeshapp/teum-assets/releases/tags/life-in-korea-v1']))
    remote=next((a for a in release['assets'] if a['name']==archive.name),None)
    if remote is None:
        assert archive.stat().st_size==p['downloadBytes']
        assert hashlib.sha256(archive.read_bytes()).hexdigest()==p['sha256']
        run([GH,'release','upload','life-in-korea-v1',str(archive),'--repo','ganeshapp/teum-assets'])
        release=json.loads(run([GH,'api','repos/ganeshapp/teum-assets/releases/tags/life-in-korea-v1']))
        remote=next(a for a in release['assets'] if a['name']==archive.name)
    assert remote['size']==p['downloadBytes'] and remote['digest']=='sha256:'+p['sha256'], 'Immutable asset mismatch'
    catalog=json.loads((REPO/'life-course.json').read_text())
    existing=next((x for x in catalog['packs'] if x['id']==lid),None)
    if existing is not None:assert existing==p, 'Refusing to replace a published revision'
    else:catalog['packs'].append(p)
    catalog['packs'].sort(key=lambda x:x['course']['number'])
    for outline in catalog['course']:
        if outline['id']==lid:outline.update(available=True,reviewLessons=p['course']['reviewLessons'])
    atomic(REPO/'life-course.json',catalog)
    status=dict(published=len(catalog['packs']),total=30,minutes=len(catalog['packs'])*30,complete=len(catalog['packs'])==30)
    atomic(REPO/'life-course-status.json',status)
    run(['git','-C',str(REPO),'add','life-course.json','life-course-status.json'])
    staged=run(['git','-C',str(REPO),'diff','--cached','--name-only']).strip()
    if staged:
        run(['git','-C',str(REPO),'commit','--quiet','-m',f'Publish Life in Korea lesson {n}: {p["title"]}'])
    run(['git','-C',str(REPO),'-c','credential.helper=','-c','credential.helper=!/opt/homebrew/bin/gh auth git-credential','push','origin','main'])
    atomic(ROOT/'assets/data/life_course.json',catalog)
    atomic(BUILD/f'{lid}-receipt.json',dict(id=lid,sha256=p['sha256'],bytes=remote['size'],url=remote['browser_download_url']))
    print(lid,'published;',status,flush=True)
    if archive.exists():archive.unlink()
