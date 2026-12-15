#!/usr/bin/env python3
"""Publish verified immutable new-course archives, then the versioned catalogue.

No old catalogue or release asset is modified. Run only after the full local
course, app checks, and audio review are complete. Interrupted uploads resume
by comparing GitHub's asset digest; an existing mismatch always stops the job.
"""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from audit import audit_plan
from catalogue import ROOT, WORK, OUT, compose, digest, validate_legacy
from common import atomic_json

REPO = 'ganeshapp/teum-assets'
CHECKOUT = ROOT / 'artifacts/teum-assets'
TAG = 'life-building-blocks-v1'
GH = '/opt/homebrew/bin/gh'
CURL = '/usr/bin/curl'


def run(args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def release():
    return json.loads(run([GH, 'api', f'repos/{REPO}/releases/tags/{TAG}']))


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def validate_publication_checkout(outputs):
    """Resume our exact interrupted writes without accepting unrelated edits."""
    unstaged = set(run(['git', 'diff', '--name-only'], cwd=CHECKOUT).splitlines())
    staged = set(run(['git', 'diff', '--cached', '--name-only'], cwd=CHECKOUT).splitlines())
    untracked = set(run(['git', 'ls-files', '--others', '--exclude-standard'], cwd=CHECKOUT).splitlines())
    changed = unstaged | staged | untracked
    assert changed <= outputs.keys(), f'Unrelated assets checkout changes: {sorted(changed - outputs.keys())}'
    for name in changed:
        path = CHECKOUT / name
        assert path.is_file() and path.read_bytes() == outputs[name], f'Unreviewed publication edit: {name}'
        if name in staged:
            indexed = subprocess.check_output(['git', 'show', ':' + name], cwd=CHECKOUT)
            assert indexed == outputs[name], f'Unreviewed staged publication edit: {name}'


def write_publication_files(outputs):
    # Stage outside the Git checkout: a crash cannot leave a partial tracked
    # file or an unrelated temporary file that prevents the next safe resume.
    with tempfile.TemporaryDirectory(prefix='publication-', dir=WORK) as folder:
        for name, content in outputs.items():
            temporary = Path(folder) / name
            temporary.write_bytes(content)
            temporary.replace(CHECKOUT / name)


def verify_anonymous_download(pack):
    """Use macOS TLS trust and hash the complete public response without auth."""
    url = urlsplit(pack['url'])
    assert url.scheme == 'https' and url.hostname and url.username is None and url.password is None, 'Expected a credential-free HTTPS download URL.'
    # --disable must be first: a personal curlrc must not add credentials,
    # insecure TLS flags, alternate output paths, or unexpected request options.
    args = [CURL, '--disable', '--fail', '--silent', '--show-error', '--location',
            '--proto', '=https', '--proto-redir', '=https', '--max-redirs', '5',
            '--connect-timeout', '20', '--max-time', '180',
            '--user-agent', 'Teum-pack-verification', '--url', pack['url']]
    digest = hashlib.sha256()
    size = 0
    # stderr goes to a file so an error cannot fill a second pipe while stdout
    # is streamed. curl bounds the entire transfer, including redirects.
    with tempfile.TemporaryFile() as errors:
        with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=errors) as process:
            while chunk := process.stdout.read(1024 * 1024):
                digest.update(chunk)
                size += len(chunk)
            code = process.wait()
        if code:
            errors.seek(0)
            message = errors.read(4096).decode('utf-8', errors='replace').strip()
            raise RuntimeError(f'Anonymous download failed (curl exit {code}): {message}')
    assert size == pack['downloadBytes'], f'Anonymous download size mismatch: {pack["id"]}'
    assert digest.hexdigest() == pack['sha256'], f'Anonymous download checksum mismatch: {pack["id"]}'
    return dict(sha256=digest.hexdigest(), downloadBytes=size)


def publish():
    assert run(['git', 'branch', '--show-current'], cwd=CHECKOUT) == 'main', 'Publish from the assets main branch.'
    old = validate_legacy()
    plan = json.loads((ROOT / 'assets/data/life_building_blocks_plan.json').read_text())
    audit_plan(plan)
    catalogue = compose()
    assert json.loads(OUT.read_text()) == catalogue
    status = dict(published=30, total=30, minutes=900, complete=True,
                  bonusLessons=30, catalogue='life-course-v2.json')
    outputs = {'life-course-v2.json': OUT.read_bytes(),
               'life-building-blocks-plan.json': json_bytes(plan),
               'life-building-blocks-status.json': json_bytes(status)}
    assert json.loads((CHECKOUT / 'life-course.json').read_text()) == old
    old_public_hash = digest(CHECKOUT / 'life-course.json')
    validate_publication_checkout(outputs)
    assert run(['git', 'config', 'user.name'], cwd=CHECKOUT) == 'ganeshapp'
    assert run(['git', 'config', 'user.email'], cwd=CHECKOUT) == 'gapp@gapp.in'
    assert run(['git', 'remote', 'get-url', 'origin'], cwd=CHECKOUT).rstrip('/').removesuffix('.git') == 'https://github.com/' + REPO
    lookup = subprocess.run([GH, 'api', f'repos/{REPO}/releases/tags/{TAG}'], capture_output=True, text=True)
    if lookup.returncode:
        assert '404' in lookup.stderr, lookup.stderr
        notes = WORK / 'audio-release-notes.md'
        notes.write_text('''30 original half-hour Korean lessons for everyday conversations with friends and colleagues.

Each lesson explains a reusable pattern, lets the learner apply it to new verbs before hearing the model, and includes connected conversations, active recall, and individual reference recordings. Everyday polite Korean is the default.

Download these packs through Teum 1.6 or later. The original Life in Korea recordings remain available separately as Bonus material. Existing release assets are unchanged.
''')
        run([GH, 'release', 'create', TAG, '--repo', REPO, '--title', 'Life in Korea · Building conversations', '--notes-file', str(notes), '--latest=false'])
    remote = release()
    packs = [p for p in catalogue['packs'] if p['id'].startswith('bb-')]
    receipts = []
    for pack in packs:
        archive = WORK / f'{pack["id"]}-r1.zip'
        assert digest(archive) == pack['sha256'] and archive.stat().st_size == pack['downloadBytes']
        asset = next((a for a in remote['assets'] if a['name'] == archive.name), None)
        if asset is None:
            run([GH, 'release', 'upload', TAG, str(archive), '--repo', REPO])
            remote = release()
            asset = next(a for a in remote['assets'] if a['name'] == archive.name)
        assert asset['size'] == pack['downloadBytes']
        assert asset['digest'] == 'sha256:' + pack['sha256'], f'Immutable asset mismatch: {archive.name}'
        assert asset['browser_download_url'] == pack['url']
        receipt = dict(id=pack['id'], revision=1, sha256=pack['sha256'], bytes=asset['size'], url=pack['url'], assetId=asset['id'])
        atomic_json(WORK / 'receipts' / f'{pack["id"]}-r1.json', receipt)
        receipts.append(receipt)
        print(f'{pack["id"]}: published and checksum verified', flush=True)
    # A credential-free GET proves a normal app can fetch complete sample packs.
    for pack in [packs[0], packs[14], packs[-1]]:
        verify_anonymous_download(pack)
    validate_publication_checkout(outputs)
    write_publication_files(outputs)
    assert json.loads((CHECKOUT / 'life-course.json').read_text()) == old
    assert digest(CHECKOUT / 'life-course.json') == old_public_hash
    paths = list(outputs)
    run(['git', 'add', '--', *paths], cwd=CHECKOUT)
    staged = run(['git', 'diff', '--cached', '--name-only'], cwd=CHECKOUT).splitlines()
    assert set(staged) <= set(paths)
    if staged:
        run(['git', 'commit', '-m', 'Add the building-block Korean course and preserve the original lessons'], cwd=CHECKOUT)
    run(['git', '-c', 'credential.helper=', '-c', f'credential.helper=!{GH} auth git-credential', 'push', 'origin', 'main'], cwd=CHECKOUT)
    atomic_json(WORK / 'publication.json', dict(status=status, receipts=receipts,
        catalogueCommit=run(['git', 'rev-parse', 'HEAD'], cwd=CHECKOUT),
        anonymousSamples=[packs[i]['id'] for i in [0,14,29]]))
    print('All 30 audio packs and the versioned catalogue are published.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--publish', action='store_true', help='Upload and publish the completely verified course.')
    args = parser.parse_args()
    if not args.publish:
        parser.error('Use --publish only after the full local review is complete.')
    publish()
