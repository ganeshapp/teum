# Verification — Teum 1.1.0

## Automated checks

`flutter analyze --no-pub` completes without issues. All 27 Flutter tests pass.

Coverage includes the original dataset and FSRS/import/storage checks, v1 progress loading without the new sentence fields, authored chunks rejoining their original sentences, English glosses matching the current word, Korean repeat timing and blind recall, complete default-audio coverage, continuous WAV silence and seek markers, and concurrent cached clip requests completing without self-waiting.

UI tests exercise all five tabs at narrow width, larger text, Hangul completion, a complete five-card session, swipe grading and persistent Undo, sentence word help/translation/bookmarks/swiping, distinct Back 5s / Forward 5s / Repeat part commands, and incoming shares navigating over an already-open lesson.

## Release artifact

- `artifacts/teum-1.1.0.apk`: 270,974,500 bytes, ARM64, Android 8+.
- App version 1.1.0; ARM64 split version code 2002. Continue using `--split-per-abi` for future upgrades (the Flutter base version code is 2).
- Signature verifies and has the same certificate digest as the existing v1.0 APK. The app installed in place over v1.0, then received the final artifact as another update.
- All 343 pre-rendered clips and the Supertonic 3 int8 model are inside the APK.
- No INTERNET permission; no general notification permission. Android media-session notifications supply playback controls without interrupting the lesson with a permission dialog.
- The compiled manifest has `allowBackup=false`, cloud-backup exclusions, and device-transfer exclusions.

## Android runtime checks

Tested on the isolated Pixel 6 / Android 16 (API 36), ARM64 emulator:

- Bundled guided lesson prepares, opens the native media service, and plays with no Android TTS engine dependency.
- A new slow Korean sentence (pace 0.75, absent from the bundled clips) was synthesized on Android, completed playback, and replayed from cache. Android reported an active mono 44.1 kHz PCM preview player, alongside the paused lesson player. Evidence: `artifacts/teum-neural-playback-check.txt`.
- Headset/media-session Next and Previous moved a paused position from 20,636 ms to 25,636 ms and back to 20,636 ms: exactly +5,000 / −5,000 ms. Evidence: `artifacts/teum-media-check.json`.
- The player and sentence reader were inspected through Android UI state and a screenshot. Word-preview loading returns to its ready state on completion.
- The final artifact starts a lesson without a permission prompt and displays the current phrase and translation.
- Android ACTION_SEND with “비용 확인” opens the reader directly over a pushed sentence screen, preserving both dictionary matches.
- With the emulator fully asleep, playback advanced from 13,225 ms to 63,290 ms. While still locked, media controls again moved exactly +5,000 / −5,000 ms. Evidence: `artifacts/teum-final-screen-off-check.json`.

## Physical-device check

Phone installation remains deferred, as requested. Bluetooth acoustics cannot be validated with a silent emulator: check the onset of sentences, pauses, resume, five-second jumps, and screen-off playback using the intended headphones. Phone-call interruptions and vendor battery restrictions also require the actual phone. Continuous audio and silent lead-ins address the old per-utterance playback path; they are not a claim that every Bluetooth device has been acoustically verified.

## Content limits

25 starter lessons have authored phrase meanings and explanations. Other short sentences have basic repeat ladders; the full sentence library remains available for reading. Dictionary/particle word help is intentionally limited and identifies missing or partial explanations. Voice A / Gentle is pre-rendered; other settings generate locally on first use. Neither passive listening nor saving a completed practice creates FSRS mastery.
