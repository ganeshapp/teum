# Korean visual companion: authored course

The course contains 30 complete themed units in six groups. It expands the original café, restaurant and convenience-store scenes into a broad everyday vocabulary course. Every unit has the same learning sequence: two warm-up recalls, picture-led vocabulary with a useful phrase for every word, three short speaking prompts, and a six-turn conversation. The cover/reveal and self-check modes let learners recall individual answers without replaying a whole lesson.

The content is original. It uses the general learning pattern discussed with the user; no page, illustration, wording or course sequence from a published textbook was copied.

## Coverage

| Group | Five complete units |
| --- | --- |
| First connections | Family relationships; Numbers and quantities; Telling the time; Days and plans; Everyday electronics |
| Food and shopping | At the café counter; At the restaurant table; Fruit and vegetables; Around the supermarket; In the kitchen |
| Finding your way | Places around town; Giving directions; Where things are; Getting around; Ready to travel |
| At home | Rooms at home; Things at home; Everyday chores; Clothes and accessories; Colours and descriptions |
| Free time | Hobbies and interests; Sports and exercise; Weather and seasons; Outdoors; The body |
| Everyday services | At the pharmacy; At the convenience store; Money and prices; Post and deliveries; Staying away from home |

There are 256 vocabulary items, each with a practical Korean phrase and English meaning. Most units contain eight items. Family, positions and transport contain twelve; numbers and colours contain ten. The 60 warm-ups, 90 say-it prompts and 180 conversation turns add 330 recorded speaking models. Word and phrase recordings add 512 clips, for 842 clips in total. Forty-eight retain the initial three scenes’ asset paths; 794 are added.

Nineteen units use illustrations: the three original scenes plus sixteen new image atlases. Ten use explicit diagrams for relationships, quantities, clocks, days, directions, positions, colours/sizes, weather, body parts or money. One uses an exact town map.

## Teaching and language choices

- Family includes father, mother, both grandparents, all four older-sibling terms with the speaker’s gender made explicit, both younger-sibling terms, son and daughter. The relationship diagrams mark “you”; the words are not inferred from appearance. Notes also distinguish 아빠/엄마 from 아버지/어머니.
- Native numbers are taught as words and in their changed counter forms: 하나 → 한 개, 둘 → 두 개, 셋 → 세 개, 넷 → 네 개. Time distinguishes native hour numbers from Sino-Korean minutes. Prices use Sino-Korean amounts, including 만 and 오만.
- Transport distinguishes vehicles from departure points: bus, subway, taxi, train, subway station, airport, bus terminal, bus stop, train station, platform, ticket and transport card.
- Family, verbs and descriptive words use appropriate forms in context. Dictionary forms appear where useful for vocabulary; each practical phrase gives a natural polite form. Prompts allow equivalent spoken answers rather than requiring an exact string.
- Pharmacy and body content teaches naming, availability questions, handing over a prescription and describing a simple symptom. It supplies no diagnosis, dose or treatment recommendation.
- Warm-ups reuse earlier language where useful, but units remain directly accessible. Every prompt has its own revealable model. The first unit warms up greetings and a self-introduction.
- Each conversation alternates partner and learner for three turns each. The learner’s prompt describes the intended message; the complete Korean model is concealed until reveal.

## Visual correspondence

New image atlases use an explicit item order. All have four columns; transport has three rows and twelve pictures, while the other new atlases have two rows and eight pictures. Items contain `tileIndex` and exact centre coordinates. The generator validates the ordered IDs so an image change cannot silently rearrange vocabulary.

Tile units have no invented photo coordinates. Their `visual` objects contain supported codes and explicit numbers where required: count, hour/minute, day/day-list, monetary value, or family role and speaker. The model/renderer and generator share the agreed code vocabulary. Unknown or inconsistent diagrams are rejected.

The town map is three columns by three rows, north up, with all building fronts facing south:

| West | Centre | East |
| --- | --- | --- |
| Hospital | Department store | Shopping mall |
| Restaurant | Bank | Convenience store |
| Supermarket | Park | Empty |

Every map-based item phrase, speaking prompt and reply has been checked against this layout. The positions unit’s four compass examples reuse the same true relations.

## Rebuild and checks

The authoring source is `scripts/life/build_visual_course.py`. The unchanged original three scene objects are stored in `scripts/life/visual_course_base.json`; this source preserves their item IDs, coordinates, Korean text and audio paths independently of the generated course file.

```sh
python3 scripts/life/build_visual_course.py
python3 scripts/life/build_visual_course.py --check
```

The first command deterministically rebuilds `assets/data/visual_scenes.json`. The second validates the course and requires a byte-identical generated file without writing it. The generator checks the exact 30-unit order, six groups, 256 items, required models, alternating conversation roles, unique IDs and audio paths, supported visual codes and numeric values, released-item preservation, atlas order and coordinates, and all map relations. Eleven negative checks also confirmed rejection of mismatched family roles, wrong numbers/clocks, unknown visual codes, false map positions or sentences, reordered transport pictures, missing conversation turns, wrong roles, unsafe audio paths and changed released IDs.

New recording paths follow `assets/scenes/audio/UNIT-KIND-ITEM.m4a`; the original 48 paths retain their previous spelling. Every word, phrase and speaking model has its own declared recording. The audio build consumes Korean fields only, so corrections to English prompts, descriptions and notes do not require new recordings.
