"""Direct the performances. Each chapter can stand on its own in the player."""

import re
from voices import HERE, say, story, punct, note_parts

# The same anchor returns after 1, 7 and 25 lessons. A second one travels
# independently after 3 and 14. The bridge asks for a genuinely new sentence.
LAGS = [(1, 0), (3, 1), (7, 0), (14, 1), (25, 0)]
PILOT = [
    ("사람들 만나고 싶어요.", "I want to meet people.", "Tell someone you'd like to meet people."),
    ("이거 주세요.", "This one, please.", "Point to something. Ask for this one."),
    ("저도요.", "Me too.", "Your friend wants the same thing. Say, me too."),
    ("한국어 배우고 싶어요.", "I want to learn Korean.", "Tell a friend you want to learn Korean."),
    ("잠깐만요.", "Just a moment.", "Someone is about to leave. Ask them to wait a moment."),
    (
        "회사원이에요.",
        "I'm an office worker.",
        "Give a short answer about your job. You're an office worker.",
    ),
    ("민수 씨는요?", "And you, Minsu?", "Turn the same question back to Minsu."),
    ("학생이 아니에요.", "I'm not a student.", "Someone thinks you're a student. Correct them."),
]


def lines(name):
    for line in (HERE / name).read_text().splitlines():
        if line.strip():
            yield [p.strip() for p in line.split("|")]


def study(n):
    suffix = "02" if n < 16 else "16"
    bridges = {int(k): v for k, *v in lines("bridges" + suffix + ".txt")}
    prev, prompt, ko, en, word, gloss, coach = bridges[n]
    assert 0 < int(prev) < n and word in ko
    bridge = dict(
        id="bridge",
        ko=ko,
        en=en,
        prompt=prompt,
        word=word,
        gloss=gloss,
        coach=coach,
        voice="j",
        reviewLesson=int(prev),
    )
    builds = {}
    for k, sid, *pairs in lines("builds" + suffix + ".txt"):
        if int(k) == n:
            builds[sid] = list(zip(pairs[::2], pairs[1::2]))
    assert len(builds) == 2, n
    anchors = {int(k): list(map(int, ids)) for k, *ids in lines("review.txt")}
    reviews = []

    def prior(src, slot):
        if src == 1:
            ko, en, prompt = PILOT[slot]
            row = dict(ko=ko, en=en, prompt=prompt, voice="j", coach="")
        else:
            _, acts = story(src)
            row = [r for act in acts for r in act["rows"]][anchors[src][slot] - 1]
        return dict(row, id=f"back-{src:02}-{slot+1}", reviewLesson=src)

    for distance, slot in LAGS:
        if n > distance:
            reviews.append(prior(n - distance, slot))
    # A few more pilot phrases for the first week, until there is a longer history.
    for slot in {2: [3, 2], 3: [4, 6], 4: [5], 5: [7], 6: [2], 7: [3]}.get(n, []):
        reviews.append(prior(1, slot))
    return bridge, builds, reviews


INTRO = [
    "Listen to the short piece first. Say it in the space, then try the whole line.",
    "Take the short piece. When the voice stops, it's yours.",
    "Try the parts aloud. Then join them.",
    "A little at a time, out loud.",
    "Say it in the gap.",
]
CHAIN = [
    "Start at the end.",
    "Take it from the last few words.",
    "Build it backwards.",
    "The ending first.",
    "From the end.",
]
REVIEW = [
    "A quick trip back.",
    "A voice from earlier.",
    "Remember this one?",
    "A moment from another day.",
    "Go back a little.",
]
CALL = [
    "I'll give you the meaning. You give me the Korean.",
    "Your turn, in Korean.",
    "Say these in Korean.",
    "Can you bring these back?",
    "Try these without the model.",
]
RESPOND = [
    "You take the second part. Hear the first line, answer in the space, then compare.",
    "Take the replies. There'll be a voice after the pause to compare with yours.",
    "Play the second person in each scene. Answer before they do.",
]
SWAP = [
    "Swap sides. This time, start each pair. I'll give you the meaning.",
    "Other side now. You start, from the English.",
    "Change places. You go first, in Korean.",
]
HOME = [
    "One last listen. Back to the beginning.",
    "Back to that first conversation.",
    "Hear where you started.",
    "Now listen to the opening again.",
]
FREE = [
    "One last change. Make it yours.",
    "Take it somewhere new.",
    "One for you to try on your own.",
    "Try this in your own words.",
]
MINI = ["Try the whole thing.", "Put it together.", "All of it now.", "From the top.", "Join it up."]
PAIRS = ["Hear the two sides together.", "Listen to the exchange.", "Listen to them together."]
BRIDGE = [
    "Now change the situation.",
    "A different twist.",
    "What if this happened?",
    "Let's change one detail.",
]
RECAP = [
    "A few quick decisions. Say what fits, then listen.",
    "No help this time. Give it a try in Korean.",
    "I'll give you the situation or the meaning. Find the Korean.",
    "A few lines from memory. Say them out loud.",
]
SPOT = [
    "Can you catch just one piece? Hear the Korean and think of the meaning.",
    "A few sounds to recognise. What's the meaning?",
]
ROLE = ["Back to the first scene.", "Next scene.", "Last scene."]


def syllables(t):
    return len(re.findall("[가-힣]", t))


def compose(n, extra=0):
    meta, acts = story(n)
    bridge, builds, reviews = study(n)
    events = []

    def chapter(cid, title):
        nonlocal section
        section = (cid, title)

    section = None

    def put(actor, text, gap=0.87, r=None, tag="", focus=""):
        e = say(actor, text)
        e.update(section=section, gap=gap, tag=tag, refId=r["id"] if r else "", focus=focus)
        events.append(e)

    def pick(pool, k=0):
        return pool[(n + k) % len(pool)]

    def wait(t, mode="recall"):
        l = syllables(t)
        if mode == "echo":
            return min(8.8, 2.35 + 0.31 * l)
        return min(12.25, 4.15 + 0.35 * l + (0.7 if mode == "build" else 0))

    def ko(r, slow=False, echo=False, gap=1.0):
        put(
            r["voice"].upper() if slow else r["voice"],
            r["ko"],
            wait(r["ko"], "echo") if echo else gap,
            r,
            "!" if echo else "",
            r.get("word", "") if slow else "",
        )

    def word(r, repeat=True):
        t = punct(r["word"])
        put(
            "slow",
            t,
            wait(t, "echo") if repeat else 0.84,
            {"id": r["id"].replace("s", "w", 1) if r["id"] != "bridge" else "bridge-word"},
            "!" if repeat else "",
        )

    def gloss(r):
        put("mark", punct(r["gloss"]), 0.92)

    def mean(r):
        put("host", r["en"], 0.92, r)

    def recall(r, task=False, echo=False):
        put(
            "ask" if task else "host",
            r["prompt"] if task else r["en"],
            wait(r["ko"], "build" if task else "recall"),
            r,
            "?",
        )
        ko(r, echo=echo, gap=1.45)

    def conversation(rows):
        for i, r in enumerate(rows):
            ko(r, gap=(0.46 if i % 2 == 0 else 0.66) if i < len(rows) - 1 else 1.84)

    def note(r, i):
        put("soft" if i % 2 == 0 else "aside", r["coach"], 1.15, r)

    def back(r, idx):
        put("cue", pick(CHAIN, idx))
        for ko_bit, en_bit in builds[r["id"]]:
            put("mark", punct(en_bit), 0.77)
            put(r["voice"].upper(), ko_bit, wait(ko_bit, "echo"), r, "!")
        put("cue", pick(MINI, idx))
        ko(r, True, True)

    allrows = [r for a in acts for r in a["rows"]]
    chapter("opening", acts[0]["title"])
    put("host", meta[2], 1.22)
    conversation(acts[0]["rows"])
    events[-1]["gap"] = 4.35
    put("soft", meta[3], 1.6)
    for j, a in enumerate(acts):
        rows = a["rows"]
        chapter("scene" + str(j), a["title"] if j else "Inside the exchange")
        put("host", a["scene"], 1.32)
        if j:
            conversation(rows)
        if j == 0:
            put("soft", INTRO[min(n - 2, 4)] if n <= 6 else pick(INTRO[2:]), 1.18)
        for i, r in enumerate(rows):
            if i == 2:
                for k, line in enumerate(note_parts(a["note"])):
                    put("soft" if k == 0 else "host", line, 0.84 if k == 0 else 1.06)
            style = (i + j + n - 2) % 4
            if r["id"] in builds:
                ko(r, True)
                mean(r)
                word(r, False)
                gloss(r)
                note(r, i)
                back(r, j)
                ko(r, gap=1.44)
            elif style == 0:
                ko(r, True)
                mean(r)
                word(r, False)
                gloss(r)
                word(r)
                note(r, i)
                ko(r, True, True)
                ko(r, gap=1.4)
            elif style == 1:
                gloss(r)
                word(r)
                note(r, i)
                ko(r, True)
                mean(r)
                ko(r, echo=True)
            elif style == 2:
                ko(r)
                mean(r)
                note(r, i)
                gloss(r)
                word(r)
                ko(r, True, True)
                ko(r, gap=1.2)
            else:
                mean(r)
                ko(r, True, True)
                note(r, i)
                word(r, False)
                gloss(r)
                ko(r, echo=True)
            if i == 3 and extra >= 3 + j:
                put("cue", pick(PAIRS, j))
                conversation(rows[2:4])
        if n <= 14 and extra >= j + 1:
            ear = [p for k, *p in lines("ear02.txt" if n <= 7 else "ear08.txt") if int(k) == n]
            first, second, question, answer, play = ear[j]
            pair = [allrows[int(s[1:]) - 1] for s in [first, second]]
            assert all(r in rows for r in pair)
            put("ask", question, 1.1)
            ko(pair[0], gap=1.15)
            ko(pair[1], gap=4.6)
            put("soft", answer, 1.3)
            ko(pair[int(play) - 1], True, gap=1.8)
        chapter("turn" + str(j), ["Your turn", "From memory", "The other side"][j])
        put("aside", a["tip"], 1.13)
        put("cue", pick(CALL, j), 1.14)
        # Retrieve from the scene in pairs. The first cue is situational,
        # not a translation of the line just heard.
        for pair in [[0, 2, 4], [2, 0, 4], [0, 4, 2]][(j + n) % 3]:
            for r in rows[pair : pair + 2]:
                recall(r, True)
        put("ask", a["check"], 1.0)
        conversation(rows)
        events[-1]["gap"] = 4.5
        put("soft", a["solution"], 1.55)
        if j == 0:
            chapter("return", "Another day")
            put("cue", pick(REVIEW), 1.12)
            for r in reviews[:2]:
                recall(r, True)
        elif j == 1:
            chapter("bridge", "A change of plan")
            put("cue", pick(BRIDGE), 0.94)
            recall(bridge, True)
            put("soft", bridge["coach"], 1.08, bridge)
            word(bridge, False)
            gloss(bridge)
            word(bridge)
            ko(bridge, True, True)
            mean(bridge)
            ko(bridge, gap=1.6)
        else:
            chapter("distance", "A familiar voice")
            put("cue", pick(REVIEW, 3))
            for r in reviews[2:]:
                recall(r, True)
        if extra >= 10 + j:
            put("cue", pick(SPOT, j), 1.22)
            for i in (2, 0, 4, 1, 5, 3):
                word(rows[i], False)
                events[-1]["gap"] = 3.4
                gloss(rows[i])
                ko(rows[i], gap=1.1)
        if extra >= 6 + j:
            put("cue", pick(CALL, j + 2))
            for r in rows[1::2]:
                recall(r)
    chapter("listen", "Take the replies")
    put("soft", pick(RESPOND), 1.32)
    for j, a in enumerate(acts):
        put("host", a["scene"], 1.1)
        for i, r in enumerate(a["rows"]):
            if i % 2 == 0:
                put(r["voice"], r["ko"], wait(a["rows"][i + 1]["ko"]), r, "?")
            else:
                ko(r, gap=1.48)
    if extra >= 1:
        chapter("switch", "Start the conversation")
        put("soft", pick(SWAP), 1.21)
        for j, a in enumerate(acts):
            put("cue", ROLE[j])
            for i, r in enumerate(a["rows"]):
                if i % 2 == 0:
                    recall(r)
                    events[-1]["gap"] = 0.55
                else:
                    ko(r, gap=1.36)
    chapter("recall", "Without a script")
    put("soft", pick(RECAP), 1.32)
    for i in [0, 7, 14, 3, 10, 17]:
        recall(allrows[i])
    for r in reviews[::2]:
        recall(r)
    recall(bridge)
    if extra >= 2:
        for i in [12, 2, 9, 15, 5, 6]:
            recall(allrows[i])
    put("cue", pick(FREE))
    put("soft", meta[4], 12.5, None, "?")
    chapter("closing", "Back to the beginning")
    put("cue", pick(HOME), 1.3)
    for a in acts[: 3 if extra >= 9 else 1]:
        conversation(a["rows"])
    events[-1]["gap"] = 2.25
    return events
