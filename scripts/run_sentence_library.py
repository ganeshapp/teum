"""Run/resume the finite audio batch; --detach keeps it running after the chat.

Requires the frozen plan, local voice model, FFmpeg, and authenticated gh CLI.
All intermediate audio and status files stay in artifacts/sentence-library.
"""
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts/sentence-library'
DART = '/Users/gapp/development/flutter/bin/cache/dart-sdk/bin/dart'
LIBRARY = '/Users/gapp/.pub-cache/hosted/pub.dev/sherpa_onnx_macos-2.0.1/macos'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if '--detach' in sys.argv:
        with (OUT / 'batch.log').open('a') as log:
            process = subprocess.Popen([sys.executable, str(Path(__file__).resolve())],
                                       cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log,
                                       stderr=subprocess.STDOUT, start_new_session=True)
        print(f'Background batch started: PID {process.pid}. Status: {OUT / "batch-status.json"}')
        return
    lock = (OUT / 'batch.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    (OUT / 'batch.pid').write_text(str(os.getpid()))
    jobs = [dict(name=f'worker-{i}', command=[DART, 'run',
                'scripts/generate_sentence_clips.dart', str(i), '4', LIBRARY])
            for i in range(4)]
    jobs.append(dict(name='packaging', command=[sys.executable,
                'scripts/package_sentence_library.py', '--watch', '--publish']))
    for job in jobs:
        job.update(attempt=0, process=None, done=False, retryAt=0, exitCode=None)
    awake = subprocess.Popen(['/usr/bin/caffeinate', '-i', '-w', str(os.getpid())])
    def stop(signum, frame):
        raise SystemExit(128 + signum)
    signal.signal(signal.SIGTERM, stop)
    try:
        while not all(j['done'] for j in jobs):
            for job in jobs:
                if job['done']:
                    continue
                process = job['process']
                if process is not None:
                    code = process.poll()
                    if code is None:
                        continue
                    job['exitCode'] = code
                    job['process'] = None
                    if code == 0 or job['attempt'] >= 4:
                        job['done'] = True
                        print(f'{job["name"]} finished: exit {code}', flush=True)
                        continue
                    job['retryAt'] = time.time() + 30
                    print(f'{job["name"]} exited {code}; retrying in 30 seconds', flush=True)
                if time.time() >= job['retryAt']:
                    job['attempt'] += 1
                    with (OUT / f'{job["name"]}.log').open('a') as log:
                        job['process'] = subprocess.Popen(job['command'], cwd=ROOT,
                            stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
                    print(f'Started {job["name"]}: PID {job["process"].pid}', flush=True)
            # A permanent worker failure cannot produce a complete catalogue.
            # Finish publishing any ready packs once, then report the failure.
            workers = jobs[:4]
            if all(j['done'] for j in workers) and any(j['exitCode'] for j in workers):
                publisher = jobs[-1]
                if publisher['process'] is not None:
                    publisher['process'].terminate()
                    publisher['process'].wait()
                    publisher['process'] = None
                subprocess.run([sys.executable, 'scripts/package_sentence_library.py',
                                '--publish'], cwd=ROOT, check=False)
                publisher.update(done=True, exitCode=1)
            state = dict(pid=os.getpid(), updatedAt=time.time(),
                         complete=all(j['done'] and j['exitCode'] == 0 for j in jobs),
                         jobs=[dict(name=j['name'], attempt=j['attempt'], done=j['done'],
                                    exitCode=j['exitCode'],
                                    pid=j['process'].pid if j['process'] else None) for j in jobs])
            pending = OUT / 'batch-status.pending'
            pending.write_text(json.dumps(state, indent=2) + '\n')
            pending.replace(OUT / 'batch-status.json')
            if not all(j['done'] for j in jobs):
                time.sleep(5)
        if any(j['exitCode'] for j in jobs):
            raise SystemExit(1)
    finally:
        for job in jobs:
            process = job['process']
            if process is not None and process.poll() is None:
                process.terminate()
        awake.terminate()
        lock.close()


if __name__ == '__main__':
    main()
