#!/usr/bin/env python3
"""Check a production APK's identity, update signature, and complete bundled assets."""
import argparse
import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def declared_runtime_assets(root=ROOT):
    """Read this project's plain Flutter asset/font declarations, failing closed.

    Flutter directory entries include immediate files, not arbitrary descendants;
    this pubspec explicitly declares scenes/audio as a second directory.
    """
    declarations = []
    in_flutter = False
    section = ''
    for line in (root / 'pubspec.yaml').read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            continue
        if not line.startswith(' '):
            in_flutter = stripped == 'flutter:'
            section = ''
            continue
        if not in_flutter:
            continue
        indent = len(line) - len(line.lstrip())
        if indent == 2:
            section = stripped.split(':', 1)[0]
            continue
        value = None
        if section == 'assets':
            assert indent == 4 and stripped.startswith('- '), 'Unsupported pubspec asset declaration.'
            value = stripped[2:].strip()
        elif section == 'fonts' and stripped.startswith('- asset:'):
            value = stripped.partition(':')[2].strip()
        if value is None:
            continue
        assert re.fullmatch(r'assets/[A-Za-z0-9_./-]+', value), f'Unsupported pubspec asset path: {value}'
        assert '..' not in Path(value).parts
        declarations.append(value)
    assert declarations, 'No declared Flutter runtime assets.'
    required = set()
    for value in declarations:
        path = root / value
        if value.endswith('/'):
            assert path.is_dir(), f'Missing declared asset directory: {value}'
            required.update(str(p.relative_to(root)) for p in path.iterdir() if p.is_file())
        else:
            assert path.is_file(), f'Missing declared runtime asset: {value}'
            required.add(value)
    return required


def check_runtime_assets(archive, root=ROOT):
    required = declared_runtime_assets(root)
    names = set(archive.namelist())
    for relative in sorted(required):
        name = 'assets/flutter_assets/' + relative
        assert name in names, f'Missing runtime asset: {relative}'
        assert archive.read(name) == (root / relative).read_bytes(), relative
    return required


def certificate(tool, apk):
    output = subprocess.check_output([str(tool), 'verify', '--verbose', '--print-certs', str(apk)], text=True)
    match = re.search(r'Signer #1 certificate SHA-256 digest: ([a-fA-F0-9]+)', output)
    assert match, 'No verified signing certificate.'
    return match.group(1).lower()


def check(apk, previous, build_tools, version_code, abi):
    signer = build_tools / 'apksigner'
    cert = certificate(signer, apk)
    assert cert == certificate(signer, previous), 'The update must keep the installed app signature.'
    badging = subprocess.check_output([str(build_tools / 'aapt'), 'dump', 'badging', str(apk)], text=True)
    version = re.search(r'^version: ([^+\s]+)\+', (ROOT / 'pubspec.yaml').read_text(), re.M).group(1)
    assert "name='app.teum.teum'" in badging
    assert f"versionName='{version}'" in badging and f"versionCode='{version_code}'" in badging
    assert 'application-debuggable' not in badging
    with zipfile.ZipFile(apk) as archive:
        names = archive.namelist()
        assert len(names) == len(set(names))
        assert not any(n.endswith(('.onnx', '.wav')) for n in names), 'Prepared course release must not bundle speech models or WAV caches.'
        native_abis = {n.split('/')[1] for n in names if n.startswith('lib/') and n.endswith('.so')}
        assert native_abis == {abi}, native_abis
        checked = check_runtime_assets(archive)
        for required in ['assets/data/life_course_v2.json', 'assets/data/life_building_blocks_practice.json',
                         'assets/data/life_course.json', 'assets/data/life_practice.json',
                         'assets/data/visual_scenes.json', 'assets/data/musinsa_korean_dataset.json']:
            assert required in checked, f'Missing runtime asset: {required}'
        scene_files = [str(p.relative_to(ROOT)) for p in (ROOT / 'assets/scenes').rglob('*') if p.is_file()]
        assert set(scene_files) <= set(checked), 'Every visual companion asset must remain bundled.'
        catalogue = json.loads(archive.read('assets/flutter_assets/assets/data/life_course_v2.json'))
        assert len(catalogue['packs']) == 60
        assert len([p for p in catalogue['packs'] if p['id'].startswith('bb-')]) == 30
        practice = json.loads(archive.read('assets/flutter_assets/assets/data/life_building_blocks_practice.json'))
        assert len(practice['lessons']) == 30
        assert sum(len(l['exercises']) for l in practice['lessons']) == 120
        assert b'Teum lesson modes' not in archive.read(f'lib/{abi}/libapp.so'), 'Do not ship the device-test harness.'
    return dict(apk=str(apk), bytes=apk.stat().st_size, sha256=sha(apk.read_bytes()),
                version=version, versionCode=version_code, abi=abi,
                signingCertificateSha256=cert, updateSignatureMatches=True,
                debuggable=False, identicalRuntimeAssets=len(checked),
                visualAssets=len(scene_files), mainLessons=30, bonusLessons=30,
                newPracticeActivities=120, speechModelsBundled=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apk', type=Path, required=True)
    parser.add_argument('--previous-apk', type=Path, required=True)
    parser.add_argument('--build-tools', type=Path, required=True)
    parser.add_argument('--version-code', type=int, required=True)
    parser.add_argument('--abi', choices=['arm64-v8a','armeabi-v7a'], required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = check(args.apk, args.previous_apk, args.build_tools, args.version_code, args.abi)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))
