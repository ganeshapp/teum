"""Build reference cards and player metadata directly from the recording script."""

import json
import re
from voices import HERE, story, punct, say
from script import study, lines
from master import ms, RATE, GOAL

PILOT_HASH = "fa7aa228970cd874d1c3c166144c6eeac21dc0aff62aa99d2421e2eb1529a836"


def lesson(n, title, outcome, patterns, review):
    return dict(
        id=f"v3-{n:02}",
        number=n,
        track="v3",
        title=title,
        outcome=outcome,
        patterns=patterns,
        available=True,
        durationMs=1800000,
        targetMinutes=30,
        reviewLessons=sorted(set(review)),
    )


def card(sid, kind, ko, en, task="", note="", prior=None):
    obj = dict(
        id=sid, kind=kind, ko=ko, en=en, task=task, note=note, parts=[], audio=f"reference/{sid}.m4a"
    )
    if prior:
        obj["reviewLesson"] = prior
    return obj


def timed(outline, refs, grammar, events):
    index = {r["id"]: r for r in refs}
    assert len(refs) == len(index)
    chapters = []
    timeline = []
    for e in events:
        key, title = e["section"]
        start, end = ms(e["start"]), ms(e["end"])
        stop = ms(e["end"] + e["pause"])
        if not chapters or key != chapters[-1]["id"]:
            chapters.append(dict(id=key, title=title, startMs=start))
        isko = e["lang"] == "ko"
        ref = index.get(e["refId"])
        if isko:
            assert ref, e
            ref.setdefault("atMs", start)
        isrecall = e["tag"] == "?"
        role = (
            ("respond" if isrecall else "repeat" if e["tag"] == "!" else "model")
            if isko
            else ("prompt" if isrecall else "guide")
        )
        # Never expose the Korean answer in an English cue or its gap.
        timeline.append(
            dict(
                startMs=start,
                speechEndMs=end,
                endMs=stop,
                label=title,
                chapterId=key,
                korean=e["text"] if isko else "",
                english=ref["en"] if isko else "",
                text=e["text"],
                language=e["lang"],
                lessonKey=outline["id"],
                repeat=isko and bool(e["tag"]),
                recall=bool(e["tag"]),
                role=role,
                refId=ref["id"] if isko else "",
            )
        )
    assert timeline[-1]["endMs"] == 1800000
    assert all("atMs" in r for r in refs), [r["id"] for r in refs if "atMs" not in r]
    assert len(chapters) == len({c["id"] for c in chapters})
    assert set(["listen", "recall", "closing"]) <= {c["id"] for c in chapters}
    assert all(e["startMs"] < e["speechEndMs"] < e["endMs"] for e in timeline)
    assert all(x["endMs"] == y["startMs"] for x, y in zip(timeline, timeline[1:]))
    return dict(outline, references=refs, grammar=grammar, timeline=timeline, chapters=chapters)


def info(n, events):
    meta, acts = story(n)
    bridge, builds, reviews = study(n)
    outline = lesson(
        n,
        *meta[:2],
        "  ·  ".join(a["pattern"] for a in acts),
        [r["reviewLesson"] for r in reviews + [bridge]],
    )
    refs = []
    audio = {}
    grammar = []
    for j, a in enumerate(acts, 1):
        grammar.append(
            dict(
                id=f"g{j}",
                title=a["title"],
                pattern=a["pattern"],
                explanation=a["note"] + "\n\n" + a["tip"],
                examples=[r["id"] for r in a["rows"]],
            )
        )
    for r in [r for a in acts for r in a["rows"]] + [bridge] + reviews:
        sid = r["id"]
        sentence = card(
            sid, "sentence", r["ko"], r["en"], r["prompt"], r["coach"], r.get("reviewLesson")
        )
        refs.append(sentence)
        audio[sid] = say(r["voice"].upper() if r not in reviews else r["voice"], r["ko"])
        if r in reviews:
            continue
        wordid = "bridge-word" if r == bridge else "w" + sid[1:]
        refs.append(
            card(wordid, "word", r["word"], r["gloss"], note=r["coach"], prior=r.get("reviewLesson"))
        )
        audio[wordid] = say("slow", punct(r["word"]))
        for k, (ko, en) in enumerate(builds.get(sid, [])):
            sub = f"{sid}-part-{k+1}"
            refs.append(card(sub, "word", ko, en, note="Build up to " + r["ko"]))
            audio[sub] = say(r["voice"].upper(), ko)
            for e in events:
                if e["refId"] == sid and e["text"] == ko:
                    e["refId"] = sub
    for e in events:
        if e["lang"] == "ko":
            assert audio[e["refId"]]["text"] == e["text"], (n, e)
    course = timed(outline, refs, grammar, events)
    return outline, course, audio


def pilot():
    events = json.loads((HERE / "pilot/timeline.json").read_text())
    outline = lesson(
        1,
        "Coffee for two",
        "Introduce yourself, ask what someone wants and order for two.",
        "주세요 · 이에요 / 예요 · 는요? · 고 싶어요",
        [],
    )

    def norm(t):
        return re.sub(r"[.,? !]", "", t)

    def lookup(t):
        return (norm(t), "?" in t)

    refs = []
    keys = {}
    audio = {}
    for i, (ko, en) in enumerate(lines("pilot/references.txt")):
        sid = f"p{i+1:03}"
        kind = "sentence" if ko.endswith((".", "?", "!")) else "word"
        refs.append(card(sid, kind, ko, en))
        keys[lookup(ko)] = sid

    def pickid(t):
        if lookup(t) in keys:
            return keys[lookup(t)]
        return keys[(norm(t), not lookup(t)[1])]

    chapters = list(dict.fromkeys(e["chapter"] for e in events))
    for i, e in enumerate(events):
        pos = chapters.index(e["chapter"])
        key = {0: "opening", 11: "listen", 12: "recall", 13: "closing"}.get(pos, f"pilot-{pos+1}")
        start, end = round(e["start"] * RATE), round(e["end"] * RATE)
        stop = round(events[i + 1]["start"] * RATE) if i + 1 < len(events) else GOAL
        sid = pickid(e["text"]) if e["lang"] == "ko" else ""
        e.update(start=start, end=end, pause=stop - end, section=(key, e["chapter"]), refId=sid)
        if sid and (sid not in audio or abs(e["speed"] - 0.83) < abs(audio[sid]["speed"] - 0.83)):
            audio[sid] = e
    grammar = []

    def note(title, pattern, explanation, *examples):
        grammar.append(
            dict(
                id="g" + str(len(grammar) + 1),
                title=title,
                pattern=pattern,
                explanation=explanation,
                examples=list(map(pickid, examples)),
            )
        )

    note(
        "One small change",
        "한 잔 · 두 잔 + 주세요",
        "Name the drink. Put the number in front of 잔, the counter for cups and glasses. End with 주세요 to ask for it. The drink stays the same when a friend joins you.",
        "커피 한 잔 주세요.",
        "커피 두 잔 주세요.",
        "차 두 잔 주세요.",
    )
    note(
        "Who you are",
        "이에요 · 예요 · 이/가 아니에요",
        "After a final consonant, as in 학생, listen for 이에요. A name ending in a vowel takes 예요. To correct a guess, use 이 after a final consonant or 가 after a vowel, then 아니에요.",
        "저는 민수예요.",
        "학생이에요.",
        "학생이 아니에요.",
    )
    note(
        "Hand the question back",
        "… 씨는요? · 저도요",
        "After your answer, you can say a name followed by 씨는요? The other person already knows the question. When you share their choice, 저도요 is enough.",
        "민수 씨는요?",
        "저도요.",
    )
    note(
        "Ask about a wish",
        "…고 싶어요",
        "Remove 다 from 배우다 and add 고 싶어요. Now you want to learn. Change 배우 to 만나 and you want to meet. Put the people or the language before the action.",
        "뭐 마시고 싶어요?",
        "한국어 배우고 싶어요.",
        "사람들 만나고 싶어요.",
    )
    note(
        "Put two orders together",
        "…하고 … 주세요",
        "Finish the first item and its amount. Add 하고, then the second item and amount. One 주세요 at the end covers both.",
        "커피 한 잔하고 차 한 잔 주세요.",
        "차 한 잔하고 물 한 잔 주세요.",
    )
    note(
        "Make a choice",
        "여기서 …ㄹ게요 · 포장해 주세요",
        "매장에서 means on the premises. If you decide to stay, 여기서 마실게요 tells the other person what you will do. To take it away, ask them to pack it.",
        "매장에서 드시나요?",
        "여기서 마실게요.",
        "포장해 주세요.",
    )
    return outline, timed(outline, refs, grammar, events), audio
