# Life in Korea practice content

In Teum 1.6, the original audio lessons and their practice are available under **Bonus material**. The visual companion remains available alongside the new [building-block main course](building_blocks_course.md).

The first practice extension contains **120 authored exercises across all 30 Life in Korea lessons**: two reply-comprehension tasks and two sentence-change tasks per lesson. It is generic course content and contains no workplace imports.

The generated file is `assets/data/life_practice.json`. Edit the authored source in `scripts/life/build_practice.py`, then run:

```sh
python3 scripts/life/build_practice.py
```

The script reads the existing course catalogue, verifies the extension, and writes deterministic JSON. It does not synthesize, download, or publish audio.

## Learning actions

**Understand the reply.** An English situation establishes who is speaking and why. The learner hears one existing Korean sentence and chooses among three English interpretations. Distractors target a meaningful distinction: an ingredient, location, direction, amount, time, negation, intention, or degree of certainty. The complete Korean text and translation should remain hidden until the learner asks for help or reveals the answer. A question from a cashier or receptionist is also an interlocutor turn; these tasks include both questions and answers.

**Change one thing.** The learner starts with a familiar sentence and produces a sentence for a changed detail. Most tasks change a noun, number, location, time, tense, reason, or activity. A few change one communicative decision or speaker role, such as asking for takeaway instead of drinking here, requesting a change to an existing order, or turning a request into the helper's promise. Those prompts explicitly describe the changed situation. They are not presented as one-word edits when Korean requires other grammatical changes.

Each exercise has two optional hints: a semantic/listening cue and a useful Korean piece. The complete model remains a separate reveal. The model is one valid answer; a learner's equivalent polite wording should not be rejected by exact string matching. Speaking practice is self-checked, not a pronunciation assessment.

Some change tasks deliberately recall earlier material already included in the current lesson. They retain the current pack's reference ID, so the learner needs only that lesson's audio pack.

## Content contract

Top-level fields are `schema: 1`, `title`, and `lessons`. Each lesson has `lessonId` and `exercises`.

Every exercise contains:

- `id`: a stable scoped identifier, such as `life-04-change-2`.
- `kind`: `reply` or `change`.
- `title`, `prompt`, and `explanation`: authored English instructions and feedback.
- `sourceRefId`: the existing Korean sentence used as the listening stimulus or starting sentence.
- `answerRefId`: the existing model sentence to reveal and play.
- `hints`: two ordered objects containing `label` and `text`.

A `change` exercise also has `baseRefId`, equal to `sourceRefId`. It has no multiple-choice answers. A `reply` exercise has exactly three `choices`, each with `id`, `text`, `correct`, and `feedback`; exactly one is correct. Its `sourceRefId` and `answerRefId` are the same heard sentence, because the question checks that sentence's meaning. Choice order is deterministic and varies across exercises.

Resolve references within `packs[].course.references` for the named lesson. The reference supplies `ko`, `en`, and the audio path; the extension does not duplicate Korean model sentences or invent clip paths. All referenced audio paths are present in that pack's declared file list.

Course audio must be installed before a listening task can genuinely test listening. A text fallback may support reading practice, but the interface should name that mode honestly and should not record it as an unaided listening success. Removing lesson audio should not delete exercise history. Store learner attempts separately from the immutable content and the guided lesson's playback completion.

## Verification

The generator checks:

- all 30 lessons occur, each with exactly two exercises of each kind;
- globally unique scoped exercise IDs;
- every referenced item exists in that lesson, is a sentence, and has a declared audio file;
- two nonempty hints, neither containing the complete model answer;
- three distinct reply choices with one correct answer matching the source translation;
- change tasks have distinct base and answer sentences;
- all titles, prompts, and explanations are nonempty.

The authored content received a manual pass for matching situations, meaningful distractors, polite Korean context, numerical distinctions, and hints that use useful chunks. This extension reuses the existing course's Korean recordings and translations. It adds no new synthesized pronunciation or claim of automatic speaking assessment.

## Useful existing visual-vocabulary recordings

The current café pack already has word recordings for coffee, tea, water, one/two cups, takeaway, sugar, and hot. The shop pack has card, cash, bag, and receipt. The restaurant pack has menu, bibimbap, more, and bill/payment. The food-preferences pack has meat, peanut, milk, and egg.

Spoon, chopsticks, bowl, and napkin are not in those word-reference sets. New visual scenes containing those items need separately reviewed recordings or a clearly named text-only state; they must not point at an unrelated clip.
