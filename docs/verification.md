# Verification — Teum 1.6.0 · checked 2026-12-15

## Course and application checks

- All **97 Flutter tests** and **34 Python pipeline tests** pass. `flutter analyze --no-pub` reports no issues, and `git diff --check` is clean.
- The complete catalogue contains 30 new Main lessons and the 30 original Bonus lessons. Original catalogue entries, source assets, pack identities, revisions, URLs, and checksums remain unchanged.
- Learning checks cover 60 withheld verb-pattern combinations, 270 reasoning questions, 240 listening/reply turns, 120 new app exercises, and prerequisites drawn only from earlier lessons. The final source and practice files reproduce deterministically.
- All **1,677 AAC files** fully decode: 30 continuous lessons and 1,647 individual references. Each full lesson is exactly 79,380,000 PCM frames at 44.1 kHz, or 30 minutes. No event is omitted and speech is not accelerated to fit.
- The complete recordings contain 10,332 events and 2,280 practice turns. Measured response pauses are at least 4.519 seconds; new-verb transfer gaps are at least 7.5 seconds. Rehearsal sections run 5:06.552–5:55.870 and short reviews run 1:48.306–2:14.432.
- The final aggregate rechecks the current compiled lesson, complete pack metadata, archive checksum, and file size against each full-decode report. Thirty downloads total 289,631,711 bytes; installed files total 304,424,036 bytes.
- Fourteen actual Flutter previews were captured at phone width and visually inspected. Both collections show 30 lessons. Words and stems, readable pattern explanations, new-verb audio, optional hints, covered answers, and 200% text controls remain usable.

Evidence: `artifacts/building-blocks/course-summary-1-30.json`, `flutter-tests-final.txt`, `python-tests.txt`, `flutter-analysis-final.txt`, per-lesson `verification-*.json`, and `ui/manifest.json`.

## Android and release artifacts

The first new recording passed the nine native lifecycle checks on the isolated ARM64 emulator: exact archive installation, rehearsal/review windows, queued and five-second seeks, repeat and chapter navigation, separate completion, offline reference playback, periodic checkpoints, process-death recovery, and deletion/reinstallation preserving bookmarks. Evidence is under `artifacts/building-blocks/native/`.

Both production APKs use `lib/main.dart`, have no debuggable flag, and verify with the same signing certificate as 1.5.0. Every one of the 896 files declared in pubspec is present and byte-identical to its source, including all 19 scene images and 842 visual-course audio files. Neither APK bundles an ONNX model, WAV cache, or native test harness. The complete 60-lesson catalogue and 120 new practice activities are included.

The exact ARM64 production APK then installed in place on the disposable emulator. Its normal `MainActivity` cold-launched in 2.739 seconds; the same process survived navigation with no application crash or unhandled errors in the inspected startup logs. Main and Bonus each visibly showed 30 lessons, and an existing lesson's 1:00 resume position remained visible. The emulator was stopped afterward. Evidence: `artifacts/building-blocks/native/release-smoke-result.json` and the accompanying logs, XML, and screenshots. Physical phone/headphone acoustics, Bluetooth interruptions, and vendor battery behavior remain checks on the intended device.

| Artifact | Bytes | Version code |
| --- | ---: | ---: |
| `artifacts/teum-1.6.0.apk` (ARM64) | 126,537,831 | 2007 |
| `artifacts/teum-1.6.0-arm32.apk` | 115,726,203 | 1007 |

Exact hashes are in `artifacts/SHA256SUMS-1.6.0.txt`; packaging reports are `artifacts/building-blocks/apk-arm64.json` and `apk-arm32.json`.

## Published course

All 30 immutable archives are published in the assets repository's `life-building-blocks-v1` release. GitHub's recorded size and SHA-256 match every local pack. Complete credential-free downloads of lessons 1, 15, and 30 also match, using normal macOS HTTPS certificate validation. The public `life-course-v2.json` is byte-identical to the bundled catalogue; the original public `life-course.json` remains unchanged. Publication receipts and the catalogue commit are recorded in `artifacts/building-blocks/publication.json`.

---

# Verification — Teum 1.5.0 · checked 2026-12-14

## Automated and content checks

- All **87 Flutter tests** pass. `flutter analyze --no-pub` reports no issues, and `git diff --check` is clean.
- Tests cover all 30 listening-mode plans and independent bookmarks, 120 practice exercises, hint/transcript accounting, hidden-answer semantics, 200% text, failed saves, and leaving/reopening visual lessons while a save is pending.
- Visual-course validation confirms 30 units, six groups, 256 vocabulary items, 330 warm-up/conversation/recall models, 19 images, and 842 referenced audio files. The curriculum generator reproduces the checked-in JSON exactly.
- Every bundled AAC file fully decodes and matches its current Korean text-hash cache: 687 unique spoken models, 13,999,170 bytes, duration range 2.216–4.990 seconds.
- Representative family, clock, quantity, spatial and town-map diagrams were rendered and visually reviewed. Regression tests preserve map/diagram proportions in the actual 622×170 overview and tall constraints. All 19 image assets were visually inspected.
- Browser preview checks covered the expanded library, topic filters, vocabulary search, family explanations, clothing picture crops, staged conversation reveals, recall prompts and the corrected town map.

Evidence: `artifacts/scene-build/flutter-tests.txt`, `flutter-analysis.txt`, `audio-manifest.json`, `audio-summary.json`, and `diagram-review.png`.

## Android runtime

The isolated ARM64 Android emulator passed the native lesson harness:

- The existing course archive installs through the native exact allowlist.
- Rehearsal and review use the correct source windows and zero-based player clocks, including queued seeks, ±5 seconds, repeat, chapter starts, and playback stopping at the window end.
- Completion and periodic checkpoints update only the active mode.
- Bundled pronunciation plays offline and preserves the listening bookmark.
- All three mode bookmarks survive process death; deleting and reinstalling audio preserves independent history and resume behavior.

The final release APK then installed in place successfully. Its normal `MainActivity` cold-launched in 1.358 seconds, the release process remained running, and the inspected startup log contained no application crash. Package metadata confirms version 1.5.0 / 2006 and no debuggable flag. Evidence: `artifacts/scene-build/life-mode-device-result.json` and `release-launch.txt`.

## Release artifacts

| Artifact | Bytes | Version code |
| --- | ---: | ---: |
| `artifacts/teum-1.5.0.apk` (ARM64) | 125,335,246 | 2006 |
| `artifacts/teum-1.5.0-arm32.apk` | 114,490,850 | 1006 |

Both signatures verify and match the certificate used by 1.4.0. Each APK contains all 30 visual units, 19 PNG images and 842 audio files, byte-for-byte equal to the source assets. Neither contains an ONNX model or WAV library. The standard `lib/main.dart` entry point is used. Exact hashes and the packaging audit are in `artifacts/teum-1.5.0-sha256.txt` and `artifacts/scene-build/release-assets.json`.

The APKs and checksums are published in the private app repository's [1.5.0 release](https://github.com/ganeshapp/teum/releases/tag/v1.5.0). Existing downloadable lesson archives are unchanged. Physical phone/headphone acoustics, Bluetooth interruptions and vendor battery behavior remain checks on the intended device. The browser is a reading/layout preview; Android is the supported audio target.

---

# Verification — Teum 1.2.0

## Automated checks

`flutter analyze --no-pub` completes without issues. All 33 Flutter tests pass.

Coverage includes original dataset/FSRS/import/storage behavior, legacy progress, sentence teaching steps, word help, continuous PCM assembly and seek markers, concurrent clip decoding, and complete recording coverage for all 25 lessons including multi-lesson recall. Pack tests cover verified installation, offline restart, failed catalogue refresh, removal preserving progress, checksum failure preserving an older revision, cancellation during extraction, retries, truncated downloads, incomplete extraction, and invalid paths/origins/schema.

UI checks include every tab at narrow width, larger text, the download shelf at 1.5× text scale, Continue appearing only once a requested pack is installed, Hangul completion, five-card sessions, swipe/Undo, sentence bookmarks/help, distinct five-second controls, and incoming shares over an open lesson.

## Release artifacts

- ARM64 `artifacts/teum-1.2.0.apk`: 54,659,459 bytes; Android version code 2003.
- ARM32 `artifacts/teum-1.2.0-arm32.apk`: 43,765,911 bytes; Android version code 1003.
- Both signatures verify. The certificate is unchanged from previous releases, and the update installs in place over 1.1.0. A persisted daily goal of 3 survives.
- The APK contains 14 compressed clips for one starter lesson (about 270 KB), all reading data, and the catalogue. It contains no ONNX model or full WAV library.
- INTERNET permission is now present for explicit downloads/refreshes. No general notification permission; cloud/device-transfer backups remain disabled. Progress and pasted text are not uploaded.
- The release is built from `lib/main.dart`. No local test-network CA or alternate test entry point is included.

## Public packs

- `work-001-v1.zip`: 6,477,224 bytes downloaded; 6,720,449 bytes installed; 343 AAC-LC M4A clips at 44.1 kHz mono / 64 kbps.
- `voice-supertonic3-v1.zip`: 124,038,369 bytes downloaded; 145,311,845 bytes installed, including license notices.
- Every ZIP entry, exact file size, checksum, and CRC validates. Public release server digests match the generated catalogue. The app's catalogue snapshot matches the published catalogue.
- Catalogue and lesson ZIP download successfully without authentication. No REST token is embedded.
- All 14 delivered starter AAC files decode with valid nonempty speech, preserved leading silence, and duration differences within one AAC frame of the WAV sources. Physical listening quality remains a phone/headphone check.

## Android runtime

Tested on the isolated Pixel 6 / Android 16 (API 36), ARM64 emulator:

- Upgrading from 1.1 migrates the existing 145.3 MB voice model into the optional-pack store without redownloading, and removes obsolete full-size clip caches.
- Real public lesson ZIP downloads, verifies, extracts with the native ZIP implementation, and appears as ready offline. No account is supplied.
- The Mac's managed test network intercepts the GitHub release CDN with an enterprise certificate. An isolated debug entry point trusted that already-trusted public CA for the download check. TLS verification remained enabled. That entry point stays in ignored local artifacts and is absent from the distributed release.
- The optional model is removable; its directory disappears and the persisted progress JSON is unchanged.
- The normal release APK is then reinstalled over the test build. With the model absent and airplane mode enabled, a three-sentence lesson decodes AAC and plays as one continuous track with response pauses and captions.
- Paused media positions move from 35,252 ms to 40,252 ms and back to 35,252 ms: exactly +5,000 / −5,000 ms. Evidence: `artifacts/teum-1.2-seek-check.json`.
- Playback advances while the emulator is fully asleep and still in airplane mode. Evidence: `artifacts/teum-1.2-screen-off-check.json`.
- Player and shelf screenshots were inspected. Temporary playback storage is visible and removable separately from downloaded packs.

## Limits

Only the existing 25 authored lessons are published in the first pack. Catalogue refresh supports adding more packs later; it does not invent new lesson content. Reading the full sentence library stays available without downloads. Word pronunciation, arbitrary pasted text, custom lessons, Voice B, and alternate synthesis pacing use the optional model. Recorded sentence slow playback does not require it.

Physical Bluetooth acoustics, phone-call interruptions, and vendor battery restrictions still require the intended phone. Phone installation remains deferred as requested. Download/preparation work expects the app to remain open; playback continues with the screen off. Deleting audio preserves local learning data; uninstalling the app removes it.
