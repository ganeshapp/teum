# Building-block course audio

This pipeline stages the new `bb-01`–`bb-30` course. It never writes the original
Life in Korea catalog, original recordings, app UI, or a remote service. Publishing
is a separate reviewed step. The app continues to download ordinary course ZIPs.

The build machine needs Python 3.11 or later, FFmpeg/ffprobe, the project's Dart
dependencies, and the installed Supertonic voice assets/native library. These
recordings require no synthesis or speech model on the learner's device.

The authored input is `assets/data/life_building_blocks_plan.json`, schema 1,
with `lessons`. Each lesson keeps the established `references`, `grammar`, and
`events` shape. Events explicitly distinguish English guidance from Korean
stems, endings, examples, and dialogue. Hangul in an English speech event is an
error. Voices 0 and 5 provide the two Korean conversation parts.

The final five chapters are `listen`, `roleplay`, `switch`, `recall`, `closing`.
The resulting metadata works with guided, rehearsal, and review playback.
Every full lesson is exactly 79,380,000 PCM samples (30 minutes at 44.1 kHz).
AAC container duration is verified within codec precision.

`pauseMs` is the intended gap after speech. Optional `minPauseMs` and `maxPauseMs`
bound duration adjustments. Without bounds, guidance/model gaps stay fixed;
`prompt`, `respond`, and `repeat` gaps may vary from 4.5 seconds to at least the
authored gap or 9 seconds, capped at 15 seconds. A script that cannot fit is
rejected with measured timing. No teaching is omitted, repeated as filler,
sped up, or replaced with a long closing silence.

The known 0.55-second leading and 0.18-second trailing pads added by the voice
renderer are removed only when assembling the continuous lesson. Standalone
reference clips retain those pads. The script's explicit gaps therefore control
the listener's real thinking time.

Build files stay under `artifacts/building-blocks/`: reusable WAV clips, a
reference AAC cache, staged lesson folders, revisioned ZIPs, per-lesson metadata,
timing reports, and verification evidence. Existing scene caches are read only.
Shard assignments ensure each spoken model belongs to exactly one worker.
Render one reviewed lesson first; use its measured timing and resource report
before rendering a larger authored range. Do not run the older `run_batch.py`,
which publishes automatically.

## Reviewed local workflow

1. Review the authored script and learning audit. Once a pilot supplies measured
   clips, run `python3 scripts/life/building_blocks/predict.py --plan PLAN.json`
   before a larger batch. Aim for minimum timing around 29.2 minutes or below to
   leave estimation headroom. Shorten redundant English when needed; retain the
   teaching, reasoning, dialogues, transfers, and practice. This estimate never
   replaces measured timing.
2. Copy the approved compiled lessons into a new immutable snapshot under the
   build directory. Do not update a snapshot while its workers run. Validate it:
   `python3 scripts/life/building_blocks/common.py --plan FROZEN.json --first 7 --last 10`.
3. Freeze one balanced assignment before starting any workers:
   `dart run scripts/life/building_blocks/render.dart --plan=FROZEN.json --first=7 --last=10 --shards=4 --partition=balanced --dry-run --write-assignment=ASSIGNMENT.json`.
4. Run `render.dart` for shards 0 through 3. All use the same `--plan`, `--first`,
   `--last`, `--shards=4`, `--threads=1`, `--assignment=ASSIGNMENT.json`, and local
   `--library=...`; only `--shard` differs. `--reuse-cache=...` adds read-only WAV
   sources. Finish the batch before starting another production assignment.
5. Measure the actual recordings:
   `python3 scripts/life/building_blocks/package.py --plan FROZEN.json --first 7 --last 10 --measure-only`.
6. Stage locally with the reviewed future asset location:
   `python3 scripts/life/building_blocks/package.py --plan FROZEN.json --first 7 --last 10 --asset-base-url https://github.com/ganeshapp/teum-assets/releases/download/life-building-blocks-v1`.
7. Decode and independently audit the complete staged packages:
   `python3 scripts/life/building_blocks/verify.py --plan FROZEN.json --first 7 --last 10`.

The assignment reader checks the exact plan-file SHA, selected range, worker
count, and complete unique-key coverage before opening a voice. Balancing uses
only immutable text/language estimates; it never depends on a changing cache.
The original deterministic hash partition is also available for a single pilot.

Outputs are `metadata/bb-01.json`, `lessons/bb-01-r1/`, `bb-01-r1.zip`, and
`verification-1-1.json` under the isolated build directory. Compose the combined
60-lesson catalog from reviewed metadata using the separate catalogue compiler.
Audio commands do not edit bundled or public catalogs. Verification
requires the full lesson plus every reference, rejects duplicate ZIP entries,
decodes all AAC, checks timeline and pause bounds, and binds both the archive and
the complete pack metadata to their hashes. The catalogue requires those exact
bindings and the current compiled-source fingerprint.

Once every lesson has passed, run
`python3 scripts/life/building_blocks/aggregate.py --first 1 --last 30`.
This checks current source, metadata, and archive hashes against the per-lesson
full-decode evidence, then writes `course-summary-1-30.json` with total minutes,
audio counts, download sizes, and timing ranges. It does not decode unchanged
audio a second time. A modified source, pack, or archive needs fresh verification.

`--replace-staged` explicitly replaces an unpublished local draft or repairs its
damaged extracted folder. Reuse requires intact files and the current voice
revision. WAV frame-count validation prevents truncated cached speech from
being silently shortened. A publication receipt under
`receipts/bb-01-r1.json` makes that revision immutable even with that flag.

## Local capacity check

When no production render is running, `benchmark.py --library /path/to/macos`
compares four and six one-thread workers on the same 48 reviewed pilot models.
The sample covers English and Korean and short through long clips. It uses
the same voices, rates, and synthesis settings; disposable audio stays outside
the production cache. Workers run at reduced priority. The report records wall
time, their combined peak resident memory, and system swap activity; a 3 GiB
worker-memory guard and five-minute round limit stop an unsuitable run. Benchmark
outputs are under `artifacts/building-blocks/benchmark/`.
