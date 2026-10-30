Build me a personal Flutter app for learning to read and understand workplace Korean. Start with Android. Later I'll want iOS and desktop (Linux and macOS) from the same code, so keep that possible.

## About me

I'm Head of FP&A at Musinsa in Seoul. I'm a native English speaker and I can't read Hangul yet, but almost everything at work is in Korean: Slack, email, decks, spreadsheets and meetings. My goal is to read and understand spoken Korean at work, plus a little speaking. I'll use the app in two-minute bursts on my phone, and for longer listening while commuting or walking with the screen off.

## The content

The content is in `data/musinsa_korean_dataset.json`. I mined it from my own Slack, email and Drive, and it's ranked by how often each item appears. Its `fields` section explains the schema. A few things matter more than the schema shows:

- Terms have a `study_mode`. `meaning` words are the ones I need to learn. `decode` words are loanwords and the names of places, brands and stores, whose meaning I already know. Use the `decode` words to teach me Hangul rather than making meaning cards for them.
- Every example sentence is a real sentence from my work, paired with an English translation.
- I'll regenerate this file every few months. My progress has to survive importing a new version. The ids change between versions, but the Korean text doesn't.

## Constraints

The sentences are internal company material. The app must work fully offline, with no analytics and no cloud backup of its data.

## What I want

- Spaced repetition using FSRS.
- A way to learn Hangul from zero.
- Reading and listening practised as separate skills.
- Quizzes.
- A hands-free listening mode that keeps playing with the screen off.
- A way to paste or share Korean text from work and see which words I already know.
- A number showing what share of my work vocabulary I've learned.

Beyond that, use your own judgment about what makes the app effective and pleasant to use.

## How to start

Check my Flutter and Android setup and look through the dataset. Then tell me your plan before you build. Install the app on my phone over USB.
