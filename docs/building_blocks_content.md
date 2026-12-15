# Building-block course: content and review notes

The original scripts in `scripts/life/building_blocks/units_*.py` teach everyday
polite Korean through conversations with friends and colleagues. The progression
and product behavior are described in [the course contract](building_blocks_course.md).
The original `life-*` course is separate Bonus material; this compiler never
imports or rewrites its source, catalogue, or audio.

## Authored coverage

The current 30-unit source contains 90 teaching blocks, 270 process questions,
60 explicitly withheld verb-pattern combinations, 240 listening-and-reply tasks,
60 reciprocal dialogues, 480 within-lesson mixed-retrieval prompts, and 240 final
recall prompts. Earlier lessons also return at intervals of 1, 3, 7, and 14
lessons when available. Each teaching block becomes its own readable grammar
card in the app.

A process question asks the learner to identify a stem, choose a joining form,
distinguish two meanings, or decide which conversational response follows from
what they heard. Guided construction follows the explanation. In each transfer,
the new verb's meaning, dictionary form, stem, and any necessary lexical joining
cue are supplied before the learner attempts the new combination. The finished
form is withheld until after the response pause. The same cue remains available
in the standalone app exercise.

Noun-focused lessons 4 and 15 and location-focused lesson 5 deliberately reuse
an earlier action pattern for their two new-verb transfers. Their metadata names
that earlier pattern. The course does not force a verb into a noun construction
to satisfy a count.

## Authoring and compilation

- `authoring.py` supplies pure constructors for words, verbs, sentence references,
  teaching blocks, process questions, transfers, listening tasks, and dialogues.
- The five `units_*.py` modules hold authored explanations, examples, questions,
  and conversational contexts. They have no publishing or audio side effects.
- `build.py` compiles the source into `assets/data/life_building_blocks_plan.json`.
  Each event has a stable lesson-scoped ID, a language, a voice, a chapter, a
  role, and explicit pause bounds. Korean fragments inside coaching become
  Korean speech events; isolated Hangul consonant or vowel symbols are rejected.
- `practice.py` derives two listening checks and two new-verb construction tasks
  per unit. A transfer's base must use its pattern and, when explicitly selected,
  have a model event before that transfer. A supplied verb note is task
  information; hearing its dictionary form does not reveal the model answer.
- `audit.py` independently checks the actual spoken event sequence, including
  opening exchanges and earlier lessons, for premature target-form exposure.
  It also validates earlier-only prerequisites and the complete app exercise set.

The final chapters are `listen`, `roleplay`, `switch`, `recall`, and `closing`.
This makes conversation rehearsal and short later review complete sections of
the same recording, with coherent boundaries. English explanations are split
around Korean models and learner questions rather than presented as one long
lecture.

To rebuild and check the authored assets:

```sh
python3 scripts/life/building_blocks/build.py
python3 scripts/life/building_blocks/build.py --check
python3 scripts/life/building_blocks/practice.py
python3 scripts/life/building_blocks/practice.py --check
python3 scripts/life/building_blocks/audit.py
python3 -m unittest discover -s scripts/life/building_blocks -p 'test_*.py'
```

These are content and integrity checks. Actual 30-minute duration, voice rendering,
AAC decoding, archive checksums, and playback-window verification are separate
audio acceptance steps described in the [pipeline README](../scripts/life/building_blocks/README.md).
The catalogue requires the current compiled lesson fingerprint and a full decode
report bound to both the archive digest and the exact pack-metadata digest.

## Grammar scope checked against primary references

The examples, exercises, and explanations are original. The following primary
references were used to check specific boundaries rather than copying a course:

- [National Institute of Korean Language: causal 아서/어서](https://www.korean.go.kr/front/mcfaq/mcfaqView.do?mcfaq_seq=9195&mn_id=62&pageIndex=12).
  Lesson 14 limits the causal use to explanations of statements. It does not
  generalize the restriction on causal commands and proposals to the distinct
  sequence or method uses of the same ending. Lesson 22 supplies a reason pattern
  suitable for a suggestion.
- [Korean Basic Dictionary: -네요](https://krdict.korean.go.kr/eng/dicSearch/SearchView?ParaWordNo=85934).
  Lesson 24 uses noticing or realizing something in the current situation. It
  does not present this ending as a freely interchangeable decoration for every
  ordinary statement.
- [Korean Basic Dictionary: -을까요](https://krdict.korean.go.kr/eng/dicSearch/SearchView?ParaWordNo=82348).
  Lesson 8 teaches shared proposals and asking the listener's view, leaving
  speculative uses outside that lesson's rule.
- [National Institute of Korean Language: -ㄹ게 and -ㄹ 거예요](https://www.korean.go.kr/front/mcfaq/mcfaqView.do?mcfaq_seq=6160&mn_id=217).
  Lesson 26 treats a responsive commitment as different from merely reporting
  a future plan; it does not derive one as an abbreviated spelling of the other.
- [National Institute of Korean Language: -는데](https://www.korean.go.kr/front/onlineQna/onlineQnaView.do?mn_id=216&pageIndex=1&qna_seq=308712).
  Lesson 29 supplies a situation for the next thought or conversational response,
  rather than translating every instance as the English word “but.”

Joining rules are deliberately bounded. Known lexical changes are supplied when
needed, including 쓰다 → 써, 돕다 → 도우, and 듣다 → 들 before the relevant
vowel-starting family. The future form 들을 is explained from its original
consonant-ending stem and the lexical change, so it is not confused with the
shortcut for a regular stem already ending in the l sound. Lesson 10 explicitly
voices 았어요 and 었어요 before asking for an uncontracted new past form.

Everyday polite endings remain the default. Functional requests are taught in
context; the course does not ask beginners to memorize parallel social-register
tables. Content has received a separate review of its grammar, transfer order,
translations, and conversation coherence. Automated checks supplement that review;
they are not a claim of professional native-speaker certification or evidence of
learning outcomes.
