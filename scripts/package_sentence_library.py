"""Resume, validate, and package the sentence library while speech workers run.

Run with --watch to wait for clips, --upload to upload immutable ZIPs to an
existing release, and --publish to publish each completed batch to teum-assets.
Only uploaded, checksum-verified packs enter the public catalogue. Progress stays
explicit about the number published and the number still being generated.
"""
import argparse
from array import array
from collections import OrderedDict
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts/sentence-library'
ENCODED = OUT / 'encoded'
FFMPEG = '/opt/homebrew/bin/ffmpeg'
GH = '/opt/homebrew/bin/gh'
REPO = 'ganeshapp/teum-assets'
TAG = 'sentence-library-v1'
BASE = f'https://github.com/{REPO}/releases/download/{TAG}'
PUBLIC = ROOT / 'artifacts/teum-assets'
RATE = 44100
LEAD = round(RATE * .55) * 2
TAIL = round(RATE * .18) * 2
GAP = bytes(round(RATE * .16) * 2)


def save(path, value):
    pending = path.with_suffix(path.suffix + '.pending')
    pending.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    pending.replace(path)


def read(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


class Audio:
    def __init__(self):
        self.cache = OrderedDict()
        self.bytes = 0
        self.checked = read(OUT / 'validated.json', {})

    def decode(self, key):
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        path = ENCODED / f'{key}.m4a'
        pcm = subprocess.run([
            FFMPEG, '-nostdin', '-v', 'error', '-xerror', '-i', str(path),
            '-f', 's16le', '-ar', str(RATE), '-ac', '1', '-threads', '1', 'pipe:1',
        ], check=True, capture_output=True).stdout
        duration = len(pcm) / (RATE * 2)
        samples = array('h', pcm)
        peak = max(map(abs, samples), default=0)
        if not .73 < duration < 300 or peak < 128:
            raise ValueError(f'Invalid or silent audio: {key}, {duration}s, peak {peak}')
        self.checked[key] = dict(bytes=path.stat().st_size, sha256=digest(path),
                                 duration=round(duration, 3), peak=peak)
        self.cache[key] = pcm
        self.bytes += len(pcm)
        while self.bytes > 96 * 1024 * 1024 or len(self.cache) > 128:
            _, old = self.cache.popitem(last=False)
            self.bytes -= len(old)
        return pcm

    def verify(self, key):
        path = ENCODED / f'{key}.m4a'
        existing = self.checked.get(key)
        if not existing or existing['bytes'] != path.stat().st_size:
            self.decode(key)

    def compose(self, key, parts):
        clips = [self.decode(part) for part in parts]
        # Keep the Bluetooth lead-in on the first phrase only. Between phrases,
        # replace the explicit padding with a short, natural teaching pause.
        pieces = []
        for i, clip in enumerate(clips):
            start = 0 if i == 0 else LEAD
            end = len(clip) if i == len(clips) - 1 else len(clip) - TAIL
            if end <= start:
                raise ValueError(f'Clip too short for a composite: {parts[i]}')
            pieces.append(clip[start:end])
            if i < len(clips) - 1:
                pieces.append(GAP)
        target = ENCODED / f'{key}.m4a'
        pending = target.with_suffix('.m4a.pending')
        subprocess.run([
            FFMPEG, '-nostdin', '-v', 'error', '-y', '-f', 's16le',
            '-ar', str(RATE), '-ac', '1', '-i', 'pipe:0', '-map_metadata', '-1',
            '-c:a', 'aac', '-b:a', '64k', '-threads', '1', '-movflags',
            '+faststart', '-f', 'ipod', str(pending),
        ], input=b''.join(pieces), capture_output=True, check=True)
        pending.replace(target)
        self.verify(key)


def gh(*args):
    return subprocess.run([GH, *args], check=True, text=True,
                          capture_output=True).stdout


def upload(path, metadata, release):
    assets = json.loads(gh('api', '--paginate', '--slurp',
                          f'repos/{REPO}/releases/{release}/assets?per_page=100'))
    matches = [a for page in assets for a in page if a['name'] == path.name]
    if not matches:
        gh('release', 'upload', TAG, str(path), '--repo', REPO)
        assets = json.loads(gh('api', '--paginate', '--slurp',
                              f'repos/{REPO}/releases/{release}/assets?per_page=100'))
        matches = [a for page in assets for a in page if a['name'] == path.name]
    if len(matches) != 1:
        raise RuntimeError(f'Cannot confirm uploaded asset {path.name}')
    asset = matches[0]
    if asset['size'] != metadata['downloadBytes'] or \
            asset.get('digest') != 'sha256:' + metadata['sha256']:
        raise RuntimeError(f'Remote asset does not match {path.name}; never overwrite it')
    return dict(assetId=asset['id'], sha256=metadata['sha256'], bytes=asset['size'])


def archive(pack):
    files = {f'audio/{key}.m4a': ENCODED / f'{key}.m4a' for key in pack['keys']}
    name = f"{pack['id']}-v1.zip"
    path = OUT / name
    pending = path.with_suffix('.zip.pending')
    with zipfile.ZipFile(pending, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for relative, source in sorted(files.items()):
            info = zipfile.ZipInfo(relative, date_time=(2026, 10, 31, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, source.read_bytes())
    pending.replace(path)
    with zipfile.ZipFile(path) as z:
        if z.testzip() or set(z.namelist()) != set(files):
            raise ValueError(f'Failed ZIP validation: {name}')
    metadata = dict(id=pack['id'], revision=1, kind='lessons', title=pack['title'],
                    description=pack['description'], lessons=pack['lessons'],
                    url=f'{BASE}/{name}', sha256=digest(path),
                    downloadBytes=path.stat().st_size,
                    installedBytes=sum(p.stat().st_size for p in files.values()),
                    files={k: p.stat().st_size for k, p in sorted(files.items())})
    if metadata['downloadBytes'] > 300000000 or metadata['installedBytes'] > 500000000:
        raise ValueError(f'Pack exceeds app limits: {name}')
    return path, metadata


def publish(old_packs, completed, receipts, plan, release):
    """Publish a monotonic catalogue only after its immutable assets exist."""
    ready = [completed[p['id']] for p in plan['packs']
             if p['id'] in completed and p['id'] in receipts]
    if not ready:
        return
    published_ids = OUT / 'published-pack-ids.json'
    if set(receipts).issubset(set(read(published_ids, []))):
        return
    def git(*args):
        return subprocess.run([
            'git', '-c', 'credential.helper=',
            '-c', 'credential.helper=!/opt/homebrew/bin/gh auth git-credential',
            '-C', str(PUBLIC), *args,
        ], check=True, text=True, capture_output=True).stdout
    if git('status', '--porcelain').strip():
        raise RuntimeError('Public repo has uncommitted edits; preserve them and review before publishing')
    git('pull', '--ff-only', 'origin', 'main')
    current = read(PUBLIC / 'catalog.json', {})
    existing = {p['id']: p for p in current.get('packs', [])}
    if any(pid in existing and existing[pid] != p for pid, p in old_packs.items()):
        raise RuntimeError('Original published packs changed; review before continuing')
    for p in ready:
        if p['id'] in existing and existing[p['id']] != p:
            raise RuntimeError(f'Published pack differs from local metadata: {p["id"]}')
    new_ids = [p['id'] for p in ready if p['id'] not in existing]
    if not new_ids:
        # A previous push can have failed after creating the local commit.
        git('push', 'origin', 'main')
        save(published_ids, sorted(receipts))
        save(OUT / 'published-progress.json', read(PUBLIC / 'library-status.json', {}))
        return
    remote = json.loads(gh('api', f'repos/{REPO}/releases/{release}'))
    if remote['draft']:
        gh('release', 'edit', TAG, '--repo', REPO, '--draft=false')
    existing.update(old_packs)
    existing.update({p['id']: p for p in ready})
    packs = sorted(existing.values(), key=lambda p: (p['kind'], p['id']))
    save(PUBLIC / 'catalog.json', dict(schema=2, voiceRevision='supertonic3-v1', packs=packs))
    count = sum(len(p['lessons']) for p in packs)
    pack_count = sum(p['kind'] == 'lessons' for p in packs)
    status = dict(publishedLessons=count, publishedPacks=pack_count,
                  totalLessons=sum(len(p['lessons']) for p in plan['packs']),
                  totalPacks=len(plan['packs']),
                  complete=pack_count == len(plan['packs']),
                  updatedAt=datetime.now(timezone.utc).isoformat(timespec='seconds'))
    save(PUBLIC / 'library-status.json', status)
    readme = PUBLIC / 'README.md'
    text = readme.read_text()
    start, end = '<!-- library-progress:start -->', '<!-- library-progress:end -->'
    section = (f'{start}\n**{count:,} sentence lessons in {pack_count} packs are available now.** '
               f'The full batch covers {status["totalLessons"]:,} lessons in {status["totalPacks"]} packs. '
               + ('Generation is complete.' if status['complete'] else
                  'More packs are being generated and added as they finish.')
               + '\n\nRequires **Teum 1.3 or newer**. Open **Your audio shelf → refresh** in the app '
                 'to see newly published packs. Download only the packs you want to keep offline.\n'
               + end)
    if start in text and end in text:
        text = text[:text.index(start)] + section + text[text.index(end) + len(end):]
    else:
        text += '\n## Sentence library rollout\n\n' + section + '\n'
    readme.write_text(text)
    git('add', 'catalog.json', 'library-status.json', 'README.md')
    git('commit', '--quiet', '-m', f'Add {len(new_ids)} sentence packs; {count} lessons available')
    git('push', 'origin', 'main')
    save(OUT / 'published-progress.json', status)
    save(published_ids, sorted(receipts))
    print(f'Published {pack_count} packs / {count} sentence lessons', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--watch', action='store_true')
    parser.add_argument('--upload', action='store_true')
    parser.add_argument('--publish', action='store_true')
    parser.add_argument('--publish-ready', action='store_true',
                        help='Publish already verified uploads without doing more audio work')
    args = parser.parse_args()
    if args.publish_ready:
        args.publish = True
    if args.publish:
        args.upload = True
    plan = read(OUT / 'plan.json', None)
    jobs = plan['jobs']
    composites = {k: j['parts'] for k, j in jobs.items() if 'parts' in j}
    for key, parts in composites.items():
        if any(p not in jobs or p in composites for p in parts):
            raise ValueError(f'Composite dependency is missing or nested: {key}')
    baseline = OUT / 'original-catalog.json'
    if not baseline.exists():
        save(baseline, read(ROOT / 'assets/data/packs.json', None))
    old = read(baseline, None)
    old_packs = {p['id']: p for p in old['packs']}
    if set(old_packs) != {'work-001', 'voice-supertonic3'}:
        raise ValueError('Baseline must be the original, two-pack catalogue')
    completed = read(OUT / 'pack-metadata.json', {})
    receipts = read(OUT / 'upload-receipts.json', {})
    audio = Audio()
    release = None
    if args.upload:
        release = json.loads(gh('release', 'view', TAG, '--repo', REPO,
                                '--json', 'databaseId'))['databaseId']
    if args.publish_ready:
        publish(old_packs, completed, receipts, plan, release)
        return
    started = time.time()
    while True:
        if shutil.disk_usage(OUT).free < 1_000_000_000:
            raise RuntimeError('Less than 1 GB free; pause packaging until space is available')
        available = {p.stem for p in ENCODED.glob('*.m4a')}
        new_uploads = 0
        for pack in plan['packs'][1:]:
            pid = pack['id']
            if pid not in completed:
                dependencies = {part for key in pack['keys']
                                for part in composites.get(key, [key])}
                if not dependencies.issubset(available):
                    continue
                for key in pack['keys']:
                    if key not in available:
                        audio.compose(key, composites[key])
                        available.add(key)
                    audio.verify(key)
                path, metadata = archive(pack)
                completed[pid] = metadata
                save(OUT / 'pack-metadata.json', completed)
                print(f'Packaged {pid}: {len(pack["lessons"])} lessons, '
                      f'{metadata["downloadBytes"] / 1e6:.1f} MB', flush=True)
            if args.upload and pid not in receipts:
                path = OUT / f'{pid}-v1.zip'
                if not path.exists():
                    path, rebuilt = archive(pack)
                    if rebuilt['sha256'] != completed[pid]['sha256']:
                        raise ValueError(f'Non-reproducible archive: {pid}')
                receipts[pid] = upload(path, completed[pid], release)
                save(OUT / 'upload-receipts.json', receipts)
                path.unlink()  # Reproducible from encoded files; avoid two full copies.
                print(f'Uploaded and verified {pid}', flush=True)
                new_uploads += 1
                if args.publish and new_uploads % 5 == 0:
                    publish(old_packs, completed, receipts, plan, release)
        if args.publish:
            publish(old_packs, completed, receipts, plan, release)
        save(OUT / 'validated.json', audio.checked)
        complete = len(completed) == len(plan['packs']) - 1
        if args.upload:
            complete = complete and len(receipts) == len(completed)
        status = dict(speechReady=sum(k in available for k, j in jobs.items() if 'parts' not in j),
                      speechTotal=len(jobs) - len(composites),
                      compositesReady=sum(k in available for k in composites),
                      compositesTotal=len(composites), packsReady=len(completed) + 1,
                      packsTotal=len(plan['packs']), uploaded=len(receipts),
                      seconds=round(time.time() - started), complete=complete)
        save(OUT / 'packaging-progress.json', status)
        print(json.dumps(status), flush=True)
        if complete:
            catalog = dict(schema=2, voiceRevision=old['voiceRevision'], packs=[
                old_packs['work-001'],
                *[completed[p['id']] for p in plan['packs'][1:]],
                old_packs['voice-supertonic3'],
            ])
            save(OUT / 'catalog.json', catalog)
            print('Complete catalogue is ready for review and publication.', flush=True)
            return
        if not args.watch:
            return
        workers = [read(p, {}) for p in OUT.glob('progress-*.json')]
        if len(workers) == 4 and all(p.get('complete') for p in workers):
            missing = [k for k, j in jobs.items() if 'parts' not in j and k not in available]
            if missing:
                save(OUT / 'missing-clips.json', missing)
                raise RuntimeError(f'Workers finished with {len(missing)} missing clips; rerun them')
        time.sleep(30)


if __name__ == '__main__':
    for attempt in range(5):
        try:
            main()
            break
        except subprocess.CalledProcessError as e:
            if attempt == 4:
                save(OUT / 'packaging-error.json', dict(error=str(e), at=time.time()))
                raise
            print(f'Command failed; retrying from saved progress in 30s: {e}',
                  file=sys.stderr, flush=True)
            time.sleep(30)
        except Exception as e:
            save(OUT / 'packaging-error.json', dict(error=str(e), at=time.time()))
            print(f'Packaging stopped: {e}', file=sys.stderr, flush=True)
            raise
