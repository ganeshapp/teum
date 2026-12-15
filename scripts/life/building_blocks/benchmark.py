"""Compare bounded worker counts on the same reviewed clips, outside the cache.

Run only when the main renderer is idle. All speech settings are unchanged.
The default comparison is four versus six one-thread, low-priority workers.
"""
import argparse
import json
import os
import re
import signal
import subprocess
import time
from pathlib import Path

from common import BUILD, ROOT, atomic_json


def sample_models(count: int) -> list[dict]:
    models = []
    for path in sorted(BUILD.glob('render-1-1-shard-*-of-4.json')):
        models.extend(model for model in json.loads(path.read_text())['models']
                      if model['source'] == 'rendered')
    # Stratify by language and duration, rather than choosing only short tokens.
    chosen = []
    for language in ('en', 'ko'):
        group = sorted((m for m in models if m['language'] == language),
                       key=lambda m: (m['speechMs'], m['clipKey']))
        size = count // 2
        if len(group) < size:
            raise ValueError('Not enough rendered pilot models for the benchmark')
        chosen.extend(group[round(i * (len(group) - 1) / (size - 1))]
                      for i in range(size))
    return chosen


def memory_snapshot() -> dict:
    output = subprocess.check_output(['vm_stat'], text=True)
    values = dict((key, int(value)) for key, value in re.findall(r'^([^:]+):\s+(\d+)', output, re.M))
    page = int(re.search(r'page size of (\d+) bytes', output)[1])
    return dict(pageBytes=page, swapouts=values.get('Swapouts', 0),
                compressorBytes=values.get('Pages occupied by compressor', 0) * page)


def compare(models: list[dict], count: int, args) -> dict:
    directory = BUILD / 'benchmark' / f'{count}-workers'
    directory.mkdir(parents=True, exist_ok=True)
    workloads = [[] for _ in range(count)]
    costs = [0] * count
    for model in sorted(models, key=lambda m: m['wallMs'], reverse=True):
        target = min(range(count), key=costs.__getitem__)
        workloads[target].append(model)
        costs[target] += model['wallMs']
    start_memory = memory_snapshot()
    launched = []
    timer = time.monotonic()
    peak_rss = 0
    try:
        for i, workload in enumerate(workloads):
            folder = directory / str(i)
            folder.mkdir(exist_ok=True)
            for old in ('pid', 'result.json'):
                (folder / old).unlink(missing_ok=True)
            atomic_json(folder / 'jobs.json', workload)
            log = (folder / 'worker.log').open('w')
            command = ['nice', '-n', '10', args.dart, 'run',
                       'scripts/life/building_blocks/benchmark_worker.dart',
                       str(folder / 'jobs.json'), args.model, args.library, str(folder)]
            process = subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                       start_new_session=True)
            launched.append((process, folder, log))
        while any(process.poll() is None for process, _, _ in launched):
            pids = [str(int((folder / 'pid').read_text())) for _, folder, _ in launched
                    if (folder / 'pid').exists()]
            if pids:
                read = subprocess.run(['ps', '-o', 'rss=', '-p', ','.join(pids)],
                                      capture_output=True, text=True)
                rss = sum(int(value) for value in read.stdout.split()) * 1024
                peak_rss = max(peak_rss, rss)
                if rss > args.max_rss_mib * 1024 * 1024:
                    raise RuntimeError(f'Worker memory exceeded the {args.max_rss_mib} MiB guard')
            if time.monotonic() - timer > 300:
                raise RuntimeError('Benchmark exceeded the five-minute guard')
            time.sleep(1)
        for process, folder, _ in launched:
            if process.returncode:
                raise RuntimeError(f'Benchmark worker failed; inspect {folder / "worker.log"}')
        outputs = [json.loads((folder / 'result.json').read_text()) for _, folder, _ in launched]
        end_memory = memory_snapshot()
        report = dict(workers=count, modelThreads=1, models=len(models),
                      wallMs=round((time.monotonic() - timer) * 1000),
                      peakWorkerRssBytes=peak_rss,
                      swapoutBytesDuringRun=(end_memory['swapouts'] - start_memory['swapouts']) * end_memory['pageBytes'],
                      before=start_memory, after=end_memory, results=outputs)
        assert sorted(m['clipKey'] for output in outputs for m in output['models']) == sorted(m['clipKey'] for m in models)
        atomic_json(directory / 'summary.json', report)
        return report
    finally:
        for process, folder, log in launched:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
            log.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dart', default='/Users/gapp/development/flutter/bin/dart')
    parser.add_argument('--model', default=str(ROOT / 'artifacts/scene-build/voice'))
    parser.add_argument('--library', required=True)
    parser.add_argument('--sample', type=int, default=48)
    parser.add_argument('--max-rss-mib', type=int, default=3072)
    args = parser.parse_args()
    if args.sample < 8 or args.sample % 2:
        parser.error('Sample must be even and at least eight')
    models = sample_models(args.sample)
    results = []
    for count in (4, 6):
        result = compare(models, count, args)
        results.append(result)
        print(json.dumps({key: value for key, value in result.items() if key != 'results'}), flush=True)
    atomic_json(BUILD / 'benchmark/comparison.json', {
        'models': [{key: m[key] for key in ('clipKey', 'language', 'speaker', 'speed', 'speechMs')}
                   for m in models],
        'comparisons': results,
        'sixWorkerSpeedup': results[0]['wallMs'] / results[1]['wallMs'],
    })


if __name__ == '__main__':
    main()
