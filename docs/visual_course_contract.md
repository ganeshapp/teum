# Visual companion course — implementation contract

The visual companion has 30 themed learning units. Each includes two warm-up recalls, visual vocabulary with useful phrases, three short say-it prompts, and a six-turn conversation. Recall supports covered Korean/English/picture prompts, independently revealed answers and self-assessment. No runtime AI is needed.

## Ordered units

| ID | Group | Title | Visual | Ordered vocabulary for image generation |
| --- | --- | --- | --- | --- |
| family | First connections | Family relationships | tiles: family | father, mother, grandfather, grandmother, older brother (male speaker), older brother (female speaker), older sister (male speaker), older sister (female speaker), younger brother, younger sister, son, daughter; speaker viewpoint explicit |
| numbers | First connections | Numbers and quantities | tiles: count | one through ten; native Korean numbers and counter forms |
| time | First connections | Telling the time | tiles: clock | 1:00, 2:00, 3:30, 4:15, 5:45, 6:10, 7:20, 8:50 |
| calendar | First connections | Days and plans | tiles: calendar | Monday through Sunday, weekend |
| electronics | First connections | Everyday electronics | image atlas | mobile phone, laptop, mouse, keyboard, monitor, charger, battery, headphones |
| cafe-counter | Food and shopping | At the café counter | existing image | retain current items and IDs |
| restaurant-table | Food and shopping | At the restaurant table | existing image | retain current items and IDs |
| food-produce | Food and shopping | Fruit and vegetables | image atlas | apple, banana, potato, onion, tomato, cucumber, carrot, strawberry |
| supermarket | Food and shopping | Around the supermarket | image atlas | fruit, vegetables, meat, fish, dairy products, snacks, frozen food, drinks; show distinct departments |
| cooking | Food and shopping | In the kitchen | image atlas | plate, bowl, knife, fork, frying pan, cooking pot, chopping board, refrigerator |
| places-town | Finding your way | Places around town | map | hospital, bank, park, shopping mall, restaurant, department store, supermarket, convenience store |
| directions | Finding your way | Giving directions | tiles: direction | left, right, straight ahead, cross, turn around, enter, go out, stop |
| positions | Finding your way | Where things are | tiles: position | above, below, in front, behind, next to, between, inside, outside, north, south, east, west |
| transport | Finding your way | Getting around | image atlas, 4×3 | bus, subway train, taxi, intercity train, subway station, airport, bus terminal, bus stop, train station, platform, ticket, transport card |
| travel-bag | Finding your way | Ready to travel | image atlas | passport, suitcase, backpack, boarding pass, camera, charger, umbrella, water bottle |
| home-rooms | At home | Rooms at home | image atlas | living room, kitchen, bedroom, bathroom, balcony, entrance, study, laundry room |
| home-objects | At home | Things at home | image atlas | table, chair, sofa, bed, wardrobe, lamp, mirror, rug |
| chores | At home | Everyday chores | image atlas | cleaning, doing laundry, washing dishes, cooking, recycling, taking out rubbish, vacuuming, watering plants; show adults doing actions |
| clothes | At home | Clothes and accessories | image atlas | shirt, trousers, dress, coat, shoes, hat, socks, bag |
| colours | At home | Colours and descriptions | tiles: colour/size | red, blue, yellow, green, white, black, big, small, long, short |
| hobbies | Free time | Hobbies and interests | image atlas | reading, cooking, walking, hiking, photography, listening to music, drawing, gardening; adults doing actions |
| sports | Free time | Sports and exercise | image atlas | football, basketball, tennis, badminton, swimming, cycling, running, yoga; adults doing actions |
| weather | Free time | Weather and seasons | tiles: weather | sunny, raining, cloudy, snowing, windy, hot, cold, foggy |
| outdoors | Free time | Outdoors | image atlas | mountain, river, sea, beach, tree, flower, lake, walking trail |
| body | Free time | The body | tiles: body | head, eyes, ears, nose, mouth, teeth, hand, foot |
| pharmacy | Everyday services | At the pharmacy | image atlas | medicine tablets, ointment, adhesive bandage, mask, thermometer, prescription, crutches, first-aid kit |
| corner-shop | Everyday services | At the convenience store | existing image | retain current items and IDs |
| money | Everyday services | Money and prices | tiles: money | ₩10, ₩50, ₩100, ₩500, ₩1,000, ₩5,000, ₩10,000, ₩50,000 |
| post-delivery | Everyday services | Post and deliveries | image atlas | parcel, envelope, postage stamp, mailbox, delivery van, address label, packing tape, doorbell |
| hotel | Everyday services | Staying away from home | image atlas | reception desk, room key card, single bed, double bed, towel, shower, lift, breakfast buffet |

## JSON extension (assets/data/visual_scenes.json, schema 1)

Keep existing scene/item fields and stable IDs. Add scene `group`, `order`, `visualKind` (`image`, `map`, `tiles`), `intro`, `tip`, `warmup`, `sayIt`, `dialogue`. Existing image scenes use the current fields. New image units use `assets/scenes/ID.png`, 3:2 ratio, eight learning pictures in 4 columns × 2 rows in the order above. Transport has twelve pictures in 4 columns × 3 rows. Set `tileColumns` and `tileRows` accordingly. Each item has zero-based `tileIndex` plus x=(col+.5)/columns and y=(row+.5)/rows. UI may crop each tile for legibility as well as offer a complete-page view.

Tile units omit image and attach a `visual` object to each item. The object's `kind` is count/clock/calendar/direction/position/family/colour/size/weather/body/money; `code` is an English stable identifier; numeric values (count/hour/minute/day/value) are explicit. Model and renderer must agree on every code. Unknown codes must fail validation, never silently show unrelated art. Tile units are separate pictures, not hotspots placed on an absent photo.

Map data is fixed: 3 columns × 3 rows, north up; row0 hospital, department-store, shopping-mall; row1 restaurant, bank, convenience-store; row2 supermarket, park, empty. Building fronts face south. Therefore bank is north of park, restaurant is left/west of bank, hospital is behind/north of restaurant. Show compass and viewpoint. Use a keyed map graphic instead of a decorative town photo. IDs/coordinates must match the visible map. Map practice must only ask true relations.

`warmup` and `sayIt` entries: `{id,prompt,ko,en,audioAsset}`. `dialogue` entries: `{id,speaker,role:'partner'|'learner',prompt,ko,en,audioAsset}`, alternating partner/learner, 6 lines. Korean text is polite, natural, beginner appropriate. Prompts describe what to communicate; the complete Korean model is concealed until reveal. Warm-ups reuse earlier vocabulary where sensible. Each unit has a brief specific language/use note; avoid unverifiable cultural generalizations or medical advice.

All clips use `assets/scenes/audio/UNIT-ID-KIND-ITEM-ID.m4a` (lowercase letters, digits, hyphens). Keep existing item audio paths. Every new word/phrase/warmup/say-it/dialogue line gets bundled prerecorded Korean. Existing build-time voice/model may be reused; no runtime synthesis or external services.

## File ownership

- Content: generator scripts/life/build_visual_course.py, course JSON, content notes.
- UI: core/visual_scenes.dart, screens/visual_scenes.dart, new visual illustration renderer, scene tests.
- Audio/native: audio.dart preview correction, native harness verification, render_scenes.dart extension and batch audio generation.
- Root: new image assets/prompt log, navigation adjustments if needed, final packaging/docs/QA.
