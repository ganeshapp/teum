"""Build versioned public ZIP assets and the app's offline catalogue.

Run export_pack_plan.dart first; this script never uploads anything.
"""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts' / 'asset-packs'
REPO = ROOT / 'artifacts' / 'teum-assets'
TAG = 'packs-v1'
BASE = f'https://github.com/ganeshapp/teum-assets/releases/download/{TAG}'


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    REPO.mkdir(parents=True, exist_ok=True)
    plan = json.loads((OUT / 'plan.json').read_text())
    encoded = OUT / 'encoded'
    encoded.mkdir(exist_ok=True)
    keys = sorted({k for p in plan['packs'] for k in p['keys']})

    def encode(key):
        target = encoded / f'{key}.m4a'
        if not target.exists():
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y',
                            '-i', str(ROOT / 'assets/audio' / f'{key}.wav'),
                            '-map_metadata', '-1', '-c:a', 'aac', '-b:a', '64k',
                            '-ar', '44100', '-ac', '1', '-movflags', '+faststart',
                            str(target)], check=True)
        return target

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(encode, keys))

    def archive(pack, files):
        name = f"{pack['id']}-v{pack['revision']}.zip"
        path = OUT / name
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for relative, source in sorted(files.items()):
                info = zipfile.ZipInfo(relative, date_time=(2026, 10, 31, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                z.writestr(info, source.read_bytes())
        pack.update(url=f'{BASE}/{name}', sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    downloadBytes=path.stat().st_size,
                    installedBytes=sum(p.stat().st_size for p in files.values()),
                    files={k: p.stat().st_size for k, p in sorted(files.items())})
        return pack

    packs = []
    for i, p in enumerate(plan['packs']):
        packs.append(archive(dict(id=p['id'], revision=1, kind='lessons',
            title='First little conversations' if i == 0 else f'Work conversations {i + 1}',
            description='Requests, updates, and everyday moments at work.',
            lessons=p['lessons']), {f'audio/{k}.m4a': encoded / f'{k}.m4a' for k in p['keys']}))
    voice_names = ['duration_predictor.int8.onnx', 'text_encoder.int8.onnx',
                   'vector_estimator.int8.onnx', 'vocoder.int8.onnx', 'tts.json',
                   'unicode_indexer.bin', 'voice.bin', 'LICENSE', 'MODEL_LICENSE']
    packs.append(archive(dict(id='voice-supertonic3', revision=1, kind='voice',
        title='Speak any Korean', description='Offline voices for words, pasted text, Voice B, and custom lessons.',
        lessons=[]), {n: ROOT / 'assets/voice' / n for n in voice_names}))
    catalog = dict(schema=1, voiceRevision='supertonic3-v1', packs=packs)
    for path in [ROOT / 'assets/data/packs.json', REPO / 'catalog.json']:
        path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n')
    starter = ROOT / 'assets/starter'
    starter.mkdir(exist_ok=True)
    for key in plan['starter']:
        shutil.copyfile(encoded / f'{key}.m4a', starter / f'{key}.m4a')
    (starter / 'index.json').write_text(json.dumps(plan['starter']))
    print(json.dumps([dict(id=p['id'], downloadMB=round(p['downloadBytes']/1e6, 2),
                           installedMB=round(p['installedBytes']/1e6, 2)) for p in packs], indent=2))
    print(f'Starter: {sum(p.stat().st_size for p in starter.iterdir()) / 1e6:.2f} MB')


if __name__ == '__main__':
    build()
