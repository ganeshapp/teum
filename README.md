# 틈 · Teum

[**Download the latest Android release**](https://github.com/ganeshapp/teum/releases/latest) · [Changelog](CHANGELOG.md)

A personal, offline Flutter app for learning workplace Korean in small moments. Android is the supported release target. The UI, dataset, learning model, FSRS scheduling, and storage are shared Dart code; iOS, macOS, and Linux project scaffolds are included for later work.

## Install on Android

On your phone, sign in to GitHub and open the [latest release](https://github.com/ganeshapp/teum/releases/latest). Download **teum-1.1.0.apk** for a modern ARM64 phone (Android 8+). A separate **teum-1.1.0-arm32.apk** is included for older 32-bit ARM phones. Local copies are in `artifacts/`.

1. Copy the APK to your phone and open it. Allow installation from that file source if Android asks.
2. Open **틈 · Teum**. All lessons and your workplace dataset are already bundled.
3. Try **Today → Read first**. Tap any word for help, reveal the meaning when you want it, and swipe between sentences in the Reader library.
4. Open **Listen & repeat**. Korean and English voices, plus audio for 25 starter lessons at the default pace/voice, are already bundled. No Android voice installation is needed.
5. Use **Back 5s**, **Forward 5s**, or **Repeat this part** if you miss a moment. Notification and headset previous/next controls jump five seconds. Test with your Bluetooth headphones and the screen off.

**You → Your bundled voices** offers two voices, gentle/natural pacing, and extra time to respond. Voice A at Gentle pace is pre-rendered for the starter lessons. Other settings and new words are generated locally and cached; the first use takes longer. Keep the app open while a lesson is being prepared. Once playback starts, it can continue with the screen off.

For USB installation later:

```sh
adb install -r artifacts/teum-1.1.0.apk
```

Install updates over the existing app to preserve progress. Uninstalling removes local data. This personal APK uses this computer’s Android development signing key; future updates must use the same key. There is no cloud restore.

## What is included

- **Today:** one clear next step, short sessions, a gentle goal, and progress without streak penalties.
- **Hangul:** 12 lessons covering blocks, consonants, vowels, final consonants, tense sounds, and common pronunciation changes. Familiar loanwords and names form a separate decoding deck.
- **FSRS:** the `fsrs` Dart package (2.0.1 / FSRS-6 defaults, 90% desired retention). Reading, listening, and decoding have independent cards. Due cards come first, followed by new words in the dataset’s learning order. Sessions contain up to five cards.
- **Library:** search all 3,840 terms, 359 phrases, and 64 grammar patterns; filter vocabulary by category; save items; inspect real examples; practise phrases and patterns; take five-question quizzes.
- **Listen:** 25 authored starter lessons: whole sentence, English meaning, key vocabulary, meaningful phrase practice, backward build-up, whole sentence, then English-to-Korean recall. A three-sentence session adds delayed recall. Repeat gaps scale with sentence length (4–14 seconds, or 1.6× with extra thinking time). The player has large ±5-second controls, repeat-current-part, a chapter list, transcript hiding, and a response countdown. A continuous WAV includes both speech and silence to avoid restarting the Bluetooth stream between prompts.
- **Reader:** all 5,313 original sentences, a curated Start here collection, short-sentence filtering, search, and bookmarks. Swipe through sentences, tap/hover words for help, reveal the translation, listen to a sentence/phrase/word, and launch the matching guided lesson. One separately labelled practice sentence illustrates the requested deadline example. Other short sentences have a simpler repeat exercise without invented fragment translations. Long sentences stay available for reading.
- **Reading cards:** tap the card to reveal; swipe left for Again or right for Good. Rating buttons remain available, and Undo restores the prior FSRS card and review count, including the last card in a session.
- **Paste/share:** the Reader’s clipboard button opens the existing paste/share tool. Word help uses curated glosses, dictionary matches, and a limited set of Korean particles. It explicitly distinguishes partial matches and missing explanations; it is not a full morphological parser or automatic translator.
- **Progress:** frequency-weighted reading coverage across all terms; separate listening coverage over meaning terms. Retained means at least three successful recalls, review state, stability of at least seven days, and current predicted recall of at least 80%. Passive listening and multiple-choice quizzes do not inflate FSRS mastery.
- **Imports:** choose a regenerated JSON dataset from **You**. Validation completes before replacement. Card identities use normalized Korean text, item type, and skill—not generated IDs. Retired cards are preserved for later reintroduction.

## Privacy and offline behavior

The release APK requests **no INTERNET permission**, has **no analytics or accounts**, and disables Android cloud backup and device-transfer backup. Progress and imported data are written atomically to app-private files. Reader text stays in memory and is not saved to study history. Media notification metadata is generic so workplace sentences are not exposed on the lock screen.

Speech uses the bundled **Supertonic 3 int8** model through **sherpa-onnx 2.0.1**. Korean and English synthesis runs in a Dart worker isolate, with no system TTS dependency and no network calls. Audio is 44.1 kHz mono PCM with a 550 ms clip lead-in and a 900 ms playback lead-in for lessons and individual previews. Ready-made clips, generated cache files, and assembled tracks are local. Completed sessions can be marked practised explicitly; playback alone never updates FSRS mastery. Old assembled tracks are cleaned up when a new one starts.

The APK contains your internal dataset and is intended for your personal devices.

Flutter debug/profile builds retain Flutter’s development connection permissions; the distributed **release** APK does not.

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
- `lib/core/audio.dart`, `speech_worker_native.dart`, `neural_voice.dart`: bundled synthesis, caching, continuous-track assembly, and native playback boundary.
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

The starter audio is already included under `assets/audio/`. To regenerate it locally, run `dart run scripts/precache_audio.dart /path/to/sherpa_onnx_macos/package/macos` on a Mac with the installed sherpa native package. The argument is the platform package root used by `sherpa.initBindings`, not the dylib itself. `scripts/build_lessons.py` rebuilds and validates the curated JSON against the original dataset. The voice model files in `assets/voice/` are required for new speech; retain the model license and notices.

Model source: [Supertonic 3](https://huggingface.co/Supertone/supertonic-3). Converted model: [sherpa-onnx Korean Supertonic 3](https://k2-fsa.github.io/sherpa/onnx/tts/all/Korean/supertonic-3-ko.html). Model terms are included in `assets/voice/MODEL_LICENSE`; upstream code notice is in `assets/voice/LICENSE`.

The media notification uses Android’s media-session permission exemption, so starting a lesson does not prompt for general notification access. [Android documentation](https://developer.android.com/develop/ui/compose/notifications/notification-permission).

The delivered ARM64 split uses Android version code 2002. Future releases should keep `--split-per-abi` and increase the base version code in `pubspec.yaml` to preserve the update path.
