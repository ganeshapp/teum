"""Audit the complete course. Optional flags check local media and published assets."""
import argparse
import hashlib
import io
import json
import subprocess
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / 'artifacts/life-build'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--media', action='store_true', help='Decode all locally rendered audio')
parser.add_argument('--remote', action='store_true', help='Verify GitHub digests and anonymously download samples')
args = parser.parse_args()
catalog = json.loads((ROOT / 'assets/data/life_course.json').read_text())
plan = json.loads((ROOT / 'assets/data/life_course_plan.json').read_text())
packs = catalog['packs']
assert len(packs) == 30
assert [p['course']['number'] for p in packs] == list(range(1, 31))
assert all(l['available'] for l in catalog['course'])
assert all(l['available'] for l in plan['lessons'])
original = json.loads(subprocess.check_output(
    ['git', 'show', 'v1.4.0:assets/data/life_course.json'], cwd=ROOT, text=True))
assert packs[:2] == original['packs'], 'Approved pilot metadata must stay unchanged'
assert len((ROOT / 'assets/data/life_course.json').read_bytes()) < 32000000

media = []
for pack, authored in zip(packs, plan['lessons']):
    lesson = pack['course']
    assert abs(lesson['durationMs'] - 1800000) <= 100
    assert lesson['reviewLessons'] == authored['reviewLessons']
    assert all(n < lesson['number'] for n in lesson['reviewLessons'])
    assert len(lesson['grammar']) >= 3
    assert sum(pack['files'].values()) == pack['installedBytes']
    ids = {r['id'] for r in lesson['references']}
    assert len(ids) == len(lesson['references'])
    for grammar in lesson['grammar']:
        assert set(grammar['examples']) <= ids
    for ref in lesson['references']:
        assert ref['audio'] in pack['files'] and ref['ko'] and ref['en']
    end = 900
    for step in lesson['timeline']:
        assert abs(step['startMs'] - end) <= 1
        assert step['speechEndMs'] > step['startMs']
        gap = step['endMs'] - step['speechEndMs']
        assert 0 < gap <= 15000
        if step['role'] in ('prompt', 'respond') or (lesson['number'] > 2 and step['role'] == 'repeat'):
            assert gap >= 4500
        end = step['endMs']
    assert end == lesson['durationMs']
    if args.media and lesson['number'] > 2:
        folder = BUILD / pack['id']
        actual = {str(p.relative_to(folder)): p.stat().st_size for p in folder.rglob('*') if p.is_file()}
        assert actual == pack['files'], (pack['id'], 'Local file manifest differs')
        notes = json.loads((folder / 'reference.json').read_text())
        assert notes == {k: v for k, v in lesson.items() if k != 'timeline'}
        media.extend((folder / name, lesson['durationMs'] if name == 'lesson.m4a' else None)
                     for name in pack['files'] if name.endswith('.m4a'))


def check_media(item):
    path, expected = item
    probe = json.loads(subprocess.check_output([
        '/opt/homebrew/bin/ffprobe', '-v', 'error', '-show_streams', '-show_format',
        '-of', 'json', str(path)], text=True))
    stream = probe['streams'][0]
    assert stream['codec_name'] == 'aac' and stream['channels'] == 1
    assert stream['sample_rate'] == '44100'
    duration = float(probe['format']['duration'])
    assert duration > .75
    if expected is not None:
        assert abs(duration * 1000 - expected) < 100
    subprocess.run(['/opt/homebrew/bin/ffmpeg', '-nostdin', '-v', 'error', '-xerror',
                    '-i', str(path), '-f', 'null', '-'], check=True, capture_output=True)
    return str(path.relative_to(BUILD))

if args.media:
    with ThreadPoolExecutor(max_workers=4) as pool:
        checked = list(pool.map(check_media, media))
    print(f'Decoded {len(checked)} local AAC files; every lesson and reference matches its manifest.', flush=True)

report = dict(lessons=30, minutes=900, pilotMetadataUnchanged=True,
              localMediaChecked=len(media), downloadBytes=sum(p['downloadBytes'] for p in packs))
if args.remote:
    release = json.loads(subprocess.check_output([
        '/opt/homebrew/bin/gh', 'api',
        'repos/ganeshapp/teum-assets/releases/tags/life-in-korea-v1'], text=True))
    assets = {a['name']: a for a in release['assets']}
    for pack in packs:
        asset = assets[pack['url'].rsplit('/', 1)[1]]
        assert asset['size'] == pack['downloadBytes']
        assert asset['digest'] == 'sha256:' + pack['sha256']
    with urllib.request.urlopen(
        'https://raw.githubusercontent.com/ganeshapp/teum-assets/main/life-course.json', timeout=60
    ) as response:
        assert json.load(response) == catalog
    for pack in (packs[2], packs[-1]):
        with urllib.request.urlopen(pack['url'], timeout=60) as response:
            data = response.read()
        assert len(data) == pack['downloadBytes']
        assert hashlib.sha256(data).hexdigest() == pack['sha256']
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            assert archive.testzip() is None
            assert {i.filename: i.file_size for i in archive.infolist()} == pack['files']
            assert json.loads(archive.read('reference.json')) == {
                k: v for k, v in pack['course'].items() if k != 'timeline'}
    report.update(remoteDigestsChecked=30, anonymousDownloadSamples=['life-03', 'life-30'])
    print('Verified all 30 published SHA-256 digests; lessons 3 and 30 download without sign-in.', flush=True)
BUILD.mkdir(parents=True, exist_ok=True)
(BUILD / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
