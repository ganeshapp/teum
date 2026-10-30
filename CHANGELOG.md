# Changelog

## 1.1.0 — 2026-10-30

- Bundle Korean and English neural voices for fully offline speech. Voice A is the default; Voice B is available in settings.
- Add 25 guided sentence lessons: hear the whole sentence and meaning, learn useful words, repeat short phrases, build the sentence back up, and recall it from English. Three-sentence sessions include delayed recall.
- Pre-render all starter audio at the default voice and pace. Other settings and new text synthesize locally and are cached.
- Play one continuous track, including response pauses, with silent lead-ins to help Bluetooth playback.
- Add large Back 5s and Forward 5s buttons, repeat-current-part, lesson chapters, optional transcript, and extra response time. Headset/media controls also seek five seconds.
- Add a searchable sentence library, short-sentence filter, bookmarks, swipe navigation, tappable word help, optional translations, and a matching guided lesson from each starter sentence.
- Let reading cards reveal on tap and grade by swipe, with Undo restoring the previous review state.
- Open shared text directly in the reader even when a lesson is already open.
- Preserve existing v1 progress, saved words, and Hangul lessons. Keep passive practice separate from FSRS mastery.

Validation: clean static analysis, 27 passing tests, Android in-place update, local synthesis, screen-off playback, and exact ±5-second media seeking. Physical Bluetooth sound quality still requires the intended phone and headphones.
