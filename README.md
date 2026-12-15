# 틈 · Teum

[**Download the latest Android release**](https://github.com/ganeshapp/teum/releases/latest) · [Changelog](CHANGELOG.md)

A personal, offline Flutter app for learning workplace Korean in small moments and everyday Korean through guided audio lessons. Android is the supported release target. The UI, dataset, learning model, FSRS scheduling, and storage are shared Dart code; iOS, macOS, and Linux project scaffolds are included for later work.

## Install on Android

On your phone, sign in to GitHub and open the [latest release](https://github.com/ganeshapp/teum/releases/latest). Download **teum-1.5.0.apk** for a modern ARM64 phone (Android 8+). A separate **teum-1.5.0-arm32.apk** is included for older 32-bit ARM phones. Local copies are in `artifacts/`.

1. Copy the APK to your phone and open it. Allow installation from that file source if Android asks.
2. Open **틈 · Teum**. Reading, quizzes, your workplace dataset, and one guided audio lesson are already bundled.
3. Try **Today → Read first**. Tap any word for help, reveal the meaning when you want it, and swipe between sentences in the Reader library.
4. Open **Listen → Your audio shelf** and download **First little conversations**: 25 guided lessons in Voice A, a 6.5 MB download. No GitHub login is needed for audio downloads. No Android voice installation is needed.
5. Use **Back 5s**, **Forward 5s**, or **Repeat this part** if you miss a moment. Notification and headset previous/next controls jump five seconds. Test with your Bluetooth headphones and the screen off.

**You → Your audio shelf** shows download progress, offline availability, and storage use. As the library grows, search the Korean/English sentence text, filter to **On this phone**, and **Explore** a pack to read its sentences or start a short listening session. Tap the refresh icon to pick up newly published packs without another APK update. Remove packs whenever you need space; saved words, sentences, and learning progress stay. A separate clear-cache action removes temporary playback tracks. Keep Teum open while downloading or preparing audio; playback can continue with the screen off.

The optional **Speak any Korean** pack is a 124 MB download (145 MB installed). It enables word pronunciation, pasted text, custom lessons, Voice B, and alternate synthesis pace. Prepared lesson packs do not need it. If version 1.1 already extracted the model, the update reuses it and lists it on the audio shelf. Remove it there if you only need prepared lessons.

**You → Your voices & pace** offers Voice A/B, gentle/natural Korean, extra thinking time, and optional **Spoken coaching**. Coaching is off by default: lessons keep the Korean, meanings, parts, recall, and response pauses without repeating spoken instructions. Voice A at Gentle pace is recorded in lesson packs; other voice/pace settings require the optional model. Slower playback of recorded sentences is available without that model.

For USB installation later:

```sh
adb install -r artifacts/teum-1.5.0.apk
```

Install updates over the existing app to preserve progress. Uninstalling removes local data. This personal APK uses this computer’s Android development signing key; future updates must use the same key. There is no cloud restore.

## Life in Korea

### New in 1.5

[Version 1.5.0](https://github.com/ganeshapp/teum/releases/tag/v1.5.0) includes `teum-1.5.0.apk` for ARM64 (125.3 MB), `teum-1.5.0-arm32.apk` for ARM32 (114.5 MB), and SHA-256 checksums. Install over the existing app to retain progress. The visual course's illustrations and recordings are included in these APKs.

Every lesson now offers **Guided learning** (30 minutes), **Conversation rehearsal** (about 3–5 minutes), and **Short review** (about 2–5 minutes). The shorter sessions play complete conversation/recall chapters from the same downloaded lesson. Each session keeps its own position and completion; finishing a review does not mark the guided lesson complete.

Open a lesson’s **Practise** tab for **Understand the reply** and **Change one thing**. All 30 lessons have two of each exercise. Try without support, request a small hint, reveal the sentence pattern, then compare with the model. Spoken answers use your own assessment; there is no microphone or speech scoring. If lesson audio is unavailable, the reply exercise explicitly offers text practice and records it as supported recall.

Open **Life in Korea → Visual lessons** for a 30-unit companion course with 256 vocabulary items and 842 bundled Korean clips. Six groups cover first connections, food and shopping, finding your way, home, free time, and everyday services. Each unit combines a warm-up, visual vocabulary with useful phrases, a short conversation and recall prompts. Maps, clocks, quantities and family diagrams support concepts that benefit from a different visual format.

Choose **Explore**, **Cover Korean**, **Cover English**, or **Picture only** for vocabulary. Reveal one item at a time, listen to its word or useful sentence, then practise what to say in a conversation. All illustrations, diagrams, vocabulary and recordings ship with the app. Recall notes stay separate for each direction and activity; **Revisit** brings back items you wanted to practise again. The Spanish app remains separate and parked. See [implementation and extension notes](docs/life_learning.md).

### The downloadable course

Open **Today → Life in Korea** or **Listen → Life in Korea**, then tap **refresh**. All **30 lessons are available: 15 hours of guided everyday Korean**. Teum 1.4 already supports the complete course; there is no APK update for this content expansion.

The course begins with greetings, language level, and introductions. It develops through cafés, shops, directions, public transport, food, making plans, hobbies, weather, and routines, then moves into reservations, deliveries, household problems, appointments, lost belongings, and connected conversations. Later lessons recall earlier language and combine familiar patterns in new situations. See the [full course plan](https://github.com/ganeshapp/teum-assets/blob/main/life-course-plan.json).

Download each lesson independently (about 5–8 MB) from the public assets repository. Voice A leads the lesson, with a second Korean voice in the opening and closing conversations. Each continuous 30-minute recording includes pronunciation practice, brief pattern explanations, recall, situations, both sides of a conversation, and room to answer. Response/repetition pauses last at least 4.5 seconds. A chapter offers a natural stopping point for a shorter sitting. Pause whenever you want more time.

**Sentences**, **Words**, and **Patterns** remain immediately accessible above the player. Search Korean or English, select text to copy it, and play an individual sentence or word without scrubbing the lesson. Each pattern includes a short explanation and playable examples. Reference playback pauses the lesson and preserves its bookmark. Text references remain available offline even after deleting the audio. Refresh also saves the full course references locally, so you can look things up without downloading every recording.

Android saves listening position every five seconds in the native playback service, including when the screen is off, and on pause/stop. **Continue** resumes with two seconds of context, including after the app process exits or the phone restarts. Completed recordings are tracked separately from word mastery. The lesson menu can restart playback or delete audio while keeping progress. Downloading the same revision again restores access to the bookmark. A different audio revision starts safely from the beginning rather than applying an old timestamp to changed content.

The app makes no network requests merely to read the course. Refresh checks the [course catalogue](https://raw.githubusercontent.com/ganeshapp/teum-assets/main/life-course.json) for additional lessons. Course audio plays directly as compressed AAC, so a half-hour lesson does not create a large decoded WAV on the phone.

### Producing course audio

`scripts/life/course_content.py` preserves the original pilots; `scripts/life/units.py` authors lessons 3–30. `python3 scripts/life/expand.py` compiles the complete source plan into `assets/data/life_course_plan.json`. Korean examples within English explanations are rendered in their own language. The existing pilot recordings and metadata are unchanged.

For unpublished lessons, restore the optional voice model in `assets/voice/`, run `flutter pub get`, and use `python3 scripts/life/run_batch.py FIRST LAST`. This finite runner synthesizes four resumable shards, assembles continuous AAC and individual reference clips, verifies each GitHub upload, and only then publishes the catalogue. It uses this Mac's Dart, Sherpa, FFmpeg, and authenticated `gh` installation and the checkout at `artifacts/teum-assets`. Run one batch at a time. Its logs and upload receipts are in `artifacts/life-build/`.

`python3 scripts/life/verify.py --media --remote` checks all lesson timelines and references, unchanged pilot metadata, local AAC decoding, remote checksums, and anonymous sample downloads. Omit `--media` after local generation files have been removed. The source, published ZIPs, metadata, and receipts are retained; local speech/model caches can be discarded after verification. Published revisions are immutable. Changed recordings require a new revision and filename; do not rerender or overwrite existing `v1` assets.

## What is included

- **Today:** one clear next step, short sessions, a gentle goal, and progress without streak penalties.
- **Hangul:** 12 lessons covering blocks, consonants, vowels, final consonants, tense sounds, and common pronunciation changes. Familiar loanwords and names form a separate decoding deck.
- **FSRS:** the `fsrs` Dart package (2.0.1 / FSRS-6 defaults, 90% desired retention). Reading, listening, and decoding have independent cards. Due cards come first, followed by new words in the dataset’s learning order. Sessions contain up to five cards.
- **Library:** search all 3,840 terms, 359 phrases, and 64 grammar patterns; filter vocabulary by category; save items; inspect real examples; practise phrases and patterns; take five-question quizzes.
- **Listen:** 25 authored starter lessons: whole sentence, English meaning, key vocabulary, meaningful phrase practice, backward build-up, whole sentence, then English-to-Korean recall. A three-sentence session adds delayed recall. Repeat gaps scale with sentence length, including longer thoughts (at least 4 seconds, or 1.6× with extra thinking time). Spoken coaching is optional and off by default. The player has large ±5-second controls, repeat-current-part, a chapter list, transcript hiding, and a response countdown. A continuous WAV includes both speech and silence to avoid restarting the Bluetooth stream between prompts.
- **Reader:** all 5,313 original sentences, a curated Start here collection, short-sentence filtering, search, and bookmarks. Swipe through sentences, tap/hover words for help, reveal the translation, listen to a sentence/phrase/word, and launch the matching guided lesson. One separately labelled practice sentence illustrates the requested deadline example. New sentence packs add guided lesson metadata to the reader when the catalogue is refreshed. Expanded lessons keep the supplied whole-sentence translation and dictionary glosses; their repetition chunks do not invent fragment translations.
- **Reading cards:** tap the card to reveal; swipe left for Again or right for Good. Rating buttons remain available, and Undo restores the prior FSRS card and review count, including the last card in a session.
- **Paste/share:** the Reader’s clipboard button opens the existing paste/share tool. Word help uses curated glosses, dictionary matches, and a limited set of Korean particles. It explicitly distinguishes partial matches and missing explanations; it is not a full morphological parser or automatic translator.
- **Progress:** frequency-weighted reading coverage across all terms; separate listening coverage over meaning terms. Retained means at least three successful recalls, review state, stability of at least seven days, and current predicted recall of at least 80%. Passive listening and multiple-choice quizzes do not inflate FSRS mastery.
- **Imports:** choose a regenerated JSON dataset from **You**. Validation completes before replacement. Card identities use normalized Korean text, item type, and skill—not generated IDs. Retired cards are preserved for later reintroduction.

The workplace sentence library is complete: 213 packs covering 5,313 source sentences plus the labelled practice example. Use **Your audio shelf → refresh** to load the full catalogue. Word-only and phrase-only packs are outside this expansion.

## Privacy and offline behavior

The release APK uses internet access only for explicit pack downloads and catalogue refreshes. There are **no analytics or accounts**, and Android cloud/device-transfer backup is disabled. Learning progress and imported data are written atomically to app-private files. Pasted text stays on the device and is never sent for speech generation. Media notification metadata is generic.

Audio packs are intentionally public in [teum-assets](https://github.com/ganeshapp/teum-assets). A JSON catalogue describes immutable ZIP release assets, exact file sizes, and SHA-256 checksums. Downloads are streamed to disk, verified, extracted off the UI thread with an exact file allowlist, and installed by renaming a completed staging folder. A cancelled or failed download leaves existing packs usable. The app bundles a catalogue snapshot; startup and study make no network requests. A catalogue refresh can add future packs and their readable lesson content without an APK update.

Prepared clips are AAC-LC at 64 kbps / 44.1 kHz mono, decoded on the device for a continuous WAV containing speech and response pauses. The 550 ms clip lead-ins and 900 ms playback lead-in are preserved. The optional **Supertonic 3 int8** model runs through **sherpa-onnx 2.0.1** in a Dart worker isolate, without Android system TTS. Only one assembled lesson is kept; decoded/generated clip cache is trimmed to 12 MB after preparation. The active continuous track is additional temporary storage, visible and clearable on the shelf. Removing a pack also clears playback caches. Progress and bookmarks are independent of audio files.

The APK remains in the private app repository; the public audio repo needs no sign-in. Uninstalling removes local progress. Install updates in place.

## Development

Verified with Flutter 3.29.3 / Dart 3.7.2, Java 17, Android SDK 35/36, NDK 27.0.12077973.

```sh
flutter pub get
flutter analyze
flutter test
flutter build apk --release --split-per-abi
```

The source dataset was supplied at the project root and is copied into `assets/data/musinsa_korean_dataset.json`. The original files are preserved. No network service or API key is needed.

### Code map

- `lib/core/models.dart`: dataset validation, stable identity, exact dictionary matching.
- `lib/core/app_model.dart`: FSRS state, queues, weighted coverage, import reconciliation.
- `lib/core/storage_native.dart`: serialized atomic private-file writes.
- `lib/core/hangul.dart`: the introductory Hangul course.
- `lib/core/audio.dart`, `speech_worker_native.dart`, `neural_voice.dart`: optional local synthesis, AAC decoding, bounded caching, continuous-track assembly, and native playback boundary.
- `lib/core/pack_manifest.dart`, `packs_native.dart`, and `screens/downloads.dart`: catalogue validation, verified downloads, installation, removal, and storage UI.
- `lib/core/sentences.dart` and `assets/data/guided_lessons.json`: sentence helpers, authored lesson content, and speaking timeline.
- `lib/screens/`: Today, Learn, lessons, reviews, quizzes, Listen, Reader, and progress/settings.
- `lib/ui/design.dart`: typography, color, reusable controls, and locally drawn Hangul companion.
- `android/app/src/main/kotlin/app/teum/teum/`: Android file playback, receive-share integration, and foreground media service.
- `test/`: learning/import/storage tests and responsive UI/session tests.

### Later platforms

The Flutter screens and pure-Dart FSRS logic remain portable. File import and local storage use cross-platform plugins. Implement the audio/share adapter on iOS/macOS/Linux, add the appropriate platform backup exclusions and background-audio configuration, replace generated platform icons, and validate on each target before releasing. Those platform builds are not advertised as finished. The web target is an optional local development preview, not a hosted product.

### Fonts

Manrope and Noto Sans KR are bundled under the SIL Open Font License; licenses are in `assets/fonts/`. Fonts are static weight instances. The Korean font subset retains all modern Hangul syllables and jamo, so new dataset vocabulary remains readable. The original font masters are retained locally; the repository and APK include the declared static assets and their licenses.

### Rebuilding lesson audio

A fresh checkout builds the APK without model or full WAV sources. One compressed starter lesson is in `assets/starter/`, and visual-course recordings are in `assets/scenes/audio/`; the other listening lessons are downloaded from releases. Large local synthesis inputs are ignored by Git.

To regenerate audio, extract the optional voice ZIP into `assets/voice/`, then run `dart run scripts/precache_audio.dart /path/to/sherpa_onnx_macos/package/macos`. The argument is the platform package root used by `sherpa.initBindings`, not the dylib itself. `scripts/build_lessons.py` rebuilds and validates the authored lesson JSON. Then:

```sh
mkdir -p artifacts/asset-packs
dart run scripts/export_pack_plan.dart > artifacts/asset-packs/plan.json
python3 scripts/build_asset_packs.py
```

The Python script requires FFmpeg. It groups lessons into packs of up to 25, encodes AAC, writes deterministic ZIPs, and updates the app and public catalogue snapshots. Publish ZIPs before updating the remote catalogue. See the public repository's [pack format](https://github.com/ganeshapp/teum-assets/blob/main/FORMAT.md). Never replace a published revision with different bytes.

For the full sentence-only expansion, create and validate the frozen plan, then run the resumable background batch:

```sh
dart run scripts/plan_sentence_library.dart
dart run scripts/verify_sentence_plan.dart
python3 scripts/run_sentence_library.py --detach
```

The runner uses four local speech workers and publishes verified packs incrementally to the existing `sentence-library-v1` release. It keeps the Mac awake during this finite job. Logs and `batch-status.json` are in `artifacts/sentence-library/`; the public repository's `library-status.json` tracks published lessons. It requires the local `artifacts/teum-assets` checkout and an authenticated `gh` CLI. The current runner paths target this Mac's Dart/FFmpeg/Sherpa installation.

Resume from the same frozen plan and encoded cache. Do not regenerate or reorder the plan while workers run. A fresh synthesis with changed recordings requires new asset revisions; never overwrite the published ZIPs. New catalogue entries are committed only after GitHub confirms the uploaded checksum. The first pack and optional model keep their original URLs and bytes.

Model source: [Supertonic 3](https://huggingface.co/Supertone/supertonic-3). Converted model: [sherpa-onnx Korean Supertonic 3](https://k2-fsa.github.io/sherpa/onnx/tts/all/Korean/supertonic-3-ko.html). Model terms are included in `assets/voice/MODEL_LICENSE`; upstream code notice is in `assets/voice/LICENSE`.

The media notification uses Android’s media-session permission exemption, so starting a lesson does not prompt for general notification access. [Android documentation](https://developer.android.com/develop/ui/compose/notifications/notification-permission).

The delivered ARM64 split uses Android version code 2006 (ARM32: 1006). Future releases should keep `--split-per-abi` and increase the base version code in `pubspec.yaml` to preserve the update path.

Made by [gapp](https://www.gapp.in).
