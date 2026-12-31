# Everyday Korean · production notes

See the [30 lessons](../../../docs/everyday_course.md). Production runs offline on the Mac. The Android player uses the resulting AAC files and the measured timeline. It does not synthesize lessons.

## Source

- `pilot/cafe.txt` and `pilot/timeline.json` are the script and measured edit for the approved first recording. The packager checks the master against its original SHA-256. It extracts the 107 playable examples from that master. If the local master is absent, extract `lesson.m4a` from the published `v3-01-r1.zip` into `artifacts/life-v3-pilot/Coffee for two.m4a`.
- Each `stories/NN.txt` has a listening challenge, three scenes with six turns each and an invitation to use your own details. The scene headers carry the teaching note, a comprehension check and a conversational tip. Each row gives the actual Korean, meaning, speaking task, focus phrase, gloss and coaching.
- `builds*.txt` contains hand-selected nested endings for two longer lines per lesson. `ear*.txt` contains paired listening questions for earlier units. `review.txt` selects recurring lines. `bridges*.txt` gives a new task that draws on an earlier lesson. `practice.py` supplies four in-app activities per lesson.
- `script.py` places the speaking turns and chapter boundaries. `master.py` fits whole optional exchanges to the actual performances and adjusts answer gaps to meet the 30-minute target. It preserves playback speed, the lead-in, and the dialogue pauses. The 44.1 kHz sample clock also defines the transcript and shorter listening modes.

## Local build

Use macOS Python 3.9–3.12 with `audioop`, FFmpeg, a configured Flutter checkout with packages resolved, and Teum's Supertonic 3 int8 pack extracted into `artifacts/scene-build/voice`. The Dart worker uses Teum's existing speech engine with one model thread per worker. Paths refer to the local development machine. Use the project root as your working directory.

```sh
/usr/bin/python3 scripts/life/v3/test_course.py
/usr/bin/python3 scripts/life/v3/voices.py
/usr/bin/python3 scripts/life/v3/pack.py remaining
/usr/bin/python3 scripts/life/v3/release_checks.py
/usr/bin/python3 scripts/life/v3/pack.py merge
flutter analyze --no-pub lib test
flutter test --no-pub
```

Use the lesson number after `voices.py` and `pack.py` to rebuild a single unit. The first recording has no synthesis step. Work files live in `artifacts/v3`. A change to a review anchor can change later recordings. Repack the affected lessons, including ones that reuse the changed material. The merge keeps the old 60 entries byte-for-byte equivalent as JSON values. It only writes a combined snapshot once all 30 new archives match their manifests and scripts.

## Publishing

The V3 release uses tag `life-in-korea-v3` in `ganeshapp/teum-assets`. On initial publication, `publish.py upload` stages just the 30 verified ZIPs as a draft. After reviewing it, `publish.py publish` makes the release visible and checks anonymous downloads. `publish.py verify` is read-only. Keep old revisions available and assign any changed archive a new revision and filename.

Publish the identical combined `assets/data/life_course_v3.json` as `life-course-v3.json` in the assets checkout after the ZIPs are available. The plan and status files accompany it. Practice is bundled in the app. Earlier app versions keep using their own catalogues. Verify both APKs with `release_checks.py apk` after copying them to the release filenames in `artifacts`.
