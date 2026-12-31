"""Four offline exercises per Life in Korea V3 lesson, using its own recordings."""

from random import Random
import re


# Each reply has two plausible mishearings from the same situation. The focus
# is a piece of the actual utterance, not always the vocabulary card for it.
# (sentence, question, Korean focus, meaning in context, two alternatives)
_REPLIES = {
    1: (
        (
            "저도요.",
            "You choose coffee. What would your friend like?",
            "도",
            "too",
            "I'd prefer tea.",
            "Just water for me, please.",
        ),
        (
            "매장에서 드시나요?",
            "The server has one more question. What do they ask?",
            "매장에서",
            "in the café",
            "Would you like to take that away?",
            "Will you be paying together?",
        ),
    ),
    2: (
        (
            5,
            "You speak a little Korean. What does your neighbour offer?",
            "영어로",
            "in English",
            "Shall we speak in Korean?",
            "Shall we go together?",
        ),
        (
            14,
            "You point to a sign on the office door. What does it say?",
            "오늘은",
            "today",
            "They're closed tomorrow.",
            "They're open today.",
        ),
    ),
    3: (
        (
            2,
            "You ask a passer-by for the bank. Where do they point?",
            "약국 옆에",
            "next to the pharmacy",
            "It's across from the pharmacy.",
            "It's next to the post office.",
        ),
        (
            12,
            "You've reached the lights. What should you do now?",
            "오른쪽으로",
            "to the right",
            "Turn left.",
            "Keep going straight.",
        ),
    ),
    4: (
        (
            6,
            "You wonder why the cashier hands you two toothbrushes. What is the offer?",
            "하나 더",
            "one more",
            "Yes, you get another one at half price.",
            "Yes, buy two and we'll give you a third.",
        ),
        (
            8,
            "You want a small carton of milk. What is left?",
            "작은 건",
            "the small ones",
            "The large ones have all sold out.",
            "We only have small ones left.",
        ),
    ),
    5: (
        (
            2,
            "You're on a station platform. What should you do?",
            "반대편에서",
            "on the opposite side",
            "No, get on at the next station.",
            "No, wait here for the next train.",
        ),
        (
            10,
            "You ask if you change at the next stop. What does the passenger say?",
            "두 정거장",
            "two stops",
            "No, go three more stops.",
            "No, go back two stops.",
        ),
    ),
    6: (
        (
            5,
            "You point to an empty table. Why can't you sit there?",
            "예약이",
            "a reservation",
            "That one's too small.",
            "That one hasn't been cleaned yet.",
        ),
        (
            10,
            "You ask if the dish contains meat. What does the server offer?",
            "빼",
            "leave out",
            "Yes, shall I bring you extra?",
            "Yes, shall I put it on the side?",
        ),
    ),
    7: (
        (
            4,
            "You meet someone at work. What do you learn about their team?",
            "재무 팀",
            "finance team",
            "No, I work in sales.",
            "No, I used to work in finance.",
        ),
        (
            18,
            "You ask a colleague for an update. What do they promise?",
            "열 시까지",
            "by ten",
            "I'll send it after ten.",
            "I'll send it by twelve.",
        ),
    ),
    8: (
        (
            12,
            "You ask about the building fee. How does it affect the rent?",
            "따로",
            "separately",
            "No, the management fee is five thousand won extra.",
            "The rent includes the fifty thousand won fee.",
        ),
        (
            16,
            "You ask about traffic noise. When is it a problem?",
            "열 때만",
            "only when you open it",
            "It's noisy even with the window shut.",
            "It's only noisy at night.",
        ),
    ),
    9: (
        (
            12,
            "The tailor confirms the alteration. What will change?",
            "길이만",
            "just the length",
            "All right, I'll just take in the width.",
            "All right, I'll change both the length and width.",
        ),
        (
            16,
            "You need your jacket for a trip. When can you pick it up?",
            "금요일 오후",
            "Friday afternoon",
            "Friday morning will work.",
            "Saturday afternoon will work.",
        ),
    ),
    10: (
        (
            4,
            "You suggest a bike ride. How does your friend respond?",
            "못 타요",
            "can't ride",
            "I don't have a bike.",
            "I'd love to ride a bike.",
        ),
        (
            14,
            "The station is crowded. Where is your friend standing?",
            "계단 옆에",
            "next to the steps",
            "I'm at the top of the steps.",
            "I'm by the ticket office.",
        ),
    ),
    11: (
        (
            8,
            "You ask to join the photo club. How often do they meet?",
            "토요일마다",
            "every Saturday",
            "Of course. We meet every Sunday.",
            "Of course. We meet on the first Saturday of the month.",
        ),
        (
            16,
            "You can't see the reflection. What adjustment does your friend suggest?",
            "왼쪽으로",
            "to the left",
            "Try moving just a little to the right.",
            "Try moving a little closer.",
        ),
    ),
    12: (
        (
            6,
            "You raise your arms and the sleeves ride up. What does the assistant offer?",
            "큰 걸로",
            "a larger one",
            "Shall I bring you one size down?",
            "Shall I bring you the same size in another colour?",
        ),
        (
            16,
            "You ask about another jacket. What does the assistant say?",
            "내일",
            "tomorrow",
            "The black one came in yesterday.",
            "The blue one comes in tomorrow.",
        ),
    ),
    13: (
        (
            2,
            "You're choosing a time for a picnic. What is the forecast?",
            "오후에",
            "in the afternoon",
            "They say it'll rain in the morning.",
            "They say it'll clear up in the afternoon.",
        ),
        (
            12,
            "You left your jacket behind. How can your friend help?",
            "두 벌",
            "two items of clothing",
            "I only brought one. Let's share.",
            "I left mine at home too.",
        ),
    ),
    14: (
        (
            4,
            "You ask for an appointment at two. What time can you get?",
            "세 시 반",
            "half past three",
            "Two is fully booked. How about half past two?",
            "Three thirty is full. How about two?",
        ),
        (
            11,
            "The stylist pauses behind you. What do they want to know?",
            "뒤는",
            "as for the back",
            "How much should I take off the sides?",
            "Shall I leave the back as it is?",
        ),
    ),
    15: (
        (
            6,
            "You admire the light in a photo. What did the photographer do?",
            "한참",
            "a long time",
            "I caught that light straight away.",
            "I missed that light by a few minutes.",
        ),
        (
            10,
            "You ask about the fit of the jacket. What changed?",
            "한 사이즈 큰",
            "one size bigger",
            "Yes, I went down one size.",
            "Yes, I changed the colour but kept the size.",
        ),
    ),
    16: (
        (
            4,
            "The courier reads back the address. Which number needs correcting?",
            "삼백일 호",
            "flat three oh one",
            "Building one oh one is right, but it's flat two oh one.",
            "Flat three oh one is right, but it's building two oh one.",
        ),
        (
            11,
            "You're out when the parcel comes. How will the courier confirm delivery?",
            "문자",
            "a text message",
            "All right, I'll leave it there and call you.",
            "All right, I'll text before I come back.",
        ),
    ),
    17: (
        (
            11,
            "You've arranged a visit for the afternoon. When will the technician arrive?",
            "다섯 시쯤",
            "around five",
            "Then I'll come around four.",
            "Then I'll come before five.",
        ),
        (
            16,
            "You ask how long you'll need to stay home. What does the technician estimate?",
            "이십 분",
            "twenty minutes",
            "The inspection takes about ten minutes.",
            "The repair will cost twenty thousand won.",
        ),
    ),
    18: (
        (
            6,
            "You're helping a friend at the clinic. When and how did the injury happen?",
            "어제부터",
            "since yesterday",
            "Since this morning. I fell on the stairs.",
            "Since yesterday. I slipped in the bathroom.",
        ),
        (
            12,
            "The doctor asks about the ankle. Where else does your friend feel pain?",
            "허리도",
            "the lower back too",
            "My back's fine, but my ankle hurts too.",
            "My ankle's fine, but my shoulder hurts a bit too.",
        ),
    ),
    19: (
        (
            4,
            "You've described a headache. What does the pharmacist ask about?",
            "지금 드시는",
            "that you're taking now",
            "Have you taken this medicine before?",
            "Do you have any medication allergies?",
        ),
        (
            16,
            "You ask for the instructions again. What help does the pharmacist offer?",
            "봉투에",
            "on the packet",
            "Shall I explain it again more slowly?",
            "Shall I send you the directions by text?",
        ),
    ),
    20: (
        (
            4,
            "You ask for a morning train. What's the problem?",
            "매진",
            "sold out",
            "The nine o'clock train is delayed.",
            "The ten o'clock train is sold out.",
        ),
        (
            10,
            "You ask about the back of the train. Which seat is free?",
            "창가 자리",
            "window seat",
            "There's one aisle seat near the back.",
            "There's one window seat near the front.",
        ),
    ),
    21: (
        (
            4,
            "You step outside for a clearer signal. What does your friend say?",
            "자꾸",
            "repeatedly",
            "Yes, I can hear you now.",
            "No, I haven't received your text.",
        ),
        (
            9,
            "You thought the meeting was at six. What time should you arrive?",
            "일곱 시",
            "seven o'clock",
            "It's six, not seven.",
            "It's seven thirty, not six.",
        ),
    ),
    22: (
        (
            6,
            "You ask whether the clerk needs your address. What should you add?",
            "전화번호만",
            "only the phone number",
            "No, just add your name.",
            "Yes, add your address and phone number.",
        ),
        (
            16,
            "The clerk hands the form back. Where should you sign?",
            "날짜 옆에",
            "next to the date",
            "Yes, please sign below the date.",
            "Yes, please sign next to your address.",
        ),
    ),
    23: (
        (
            4,
            "You ask where the recycling area is. Where should you go?",
            "건물 뒤에",
            "behind the building",
            "No, it's beside the building.",
            "No, it's inside the building.",
        ),
        (
            12,
            "You mention a noise late at night. What happened upstairs?",
            "의자를",
            "a chair",
            "Oh, I dropped a box. I'm sorry.",
            "Oh, I moved a table. I'm sorry.",
        ),
    ),
    24: (
        (
            6,
            "Your friend took a wrong turn on a hike. What happened next?",
            "출발한 곳",
            "the starting point",
            "An hour later we reached the top.",
            "Half an hour later we were back where we'd started.",
        ),
        (
            16,
            "You ask about the person who led the walk. What do you discover?",
            "지난번에도",
            "last time too",
            "No. They knew the way last time.",
            "Yes. Apparently it was their first visit.",
        ),
    ),
    25: (
        (
            6,
            "You've given the bus number. What other details does the clerk need?",
            "내리셨어요",
            "you got off",
            "About what time did you get on, and where?",
            "What did you leave behind, and where were you sitting?",
        ),
        (
            14,
            "The clerk points to the umbrellas. Which one do they ask about?",
            "왼쪽에",
            "on the left",
            "Is yours the one on the right?",
            "Is yours the one in the middle?",
        ),
    ),
    26: (
        (
            6,
            "You thought you recognised a younger sibling. Which person is it?",
            "안경 쓴",
            "wearing glasses",
            "The person in the white shirt is my younger sibling.",
            "The person wearing glasses is my friend.",
        ),
        (
            14,
            "Your friend still keeps in touch with a former colleague. How?",
            "일요일마다",
            "every Sunday",
            "Absolutely. We talk on the phone every Friday.",
            "Absolutely. We meet for dinner every Sunday.",
        ),
    ),
    27: (
        (
            5,
            "You arrive with fruit. What does your host suggest?",
            "식탁 위에",
            "on the dining table",
            "Please put it in the kitchen. I'll take your coat.",
            "Please put your coat on the table. I'll take the fruit.",
        ),
        (
            14,
            "You offer to do the washing up. What does the host say?",
            "앉아 계세요",
            "stay seated",
            "Yes, please wash the dishes.",
            "Oh, no. Please just wash the fruit.",
        ),
    ),
    28: (
        (
            4,
            "The film starts in a few minutes. Why is your friend late?",
            "만나는 줄",
            "thought we were meeting",
            "I thought the film started at six forty.",
            "I thought we were meeting at six forty.",
        ),
        (
            10,
            "You ask for two seats together. What is available?",
            "맨 앞줄",
            "the very front row",
            "Only the back row is available. Is that all right?",
            "Only a single seat is available. Is that all right?",
        ),
    ),
    29: (
        (
            6,
            "When did the neighbourhood start feeling like home?",
            "알아보셨을 때",
            "when someone recognised me",
            "When I recognised the shop owner.",
            "When the bus driver recognised me.",
        ),
        (
            18,
            "You ask what still feels difficult. What does your friend struggle with?",
            "전화로",
            "on the phone",
            "Yes, I still struggle to read text messages.",
            "Yes, I still struggle to follow announcements on the bus.",
        ),
    ),
    30: (
        (
            6,
            "You're organising the surprise. Who's bringing the guest, and when?",
            "일곱 시에",
            "at seven",
            "Then I'll bring Jisoo along at six.",
            "Then I'll bring the cake along at seven.",
        ),
        (
            18,
            "You suggest a visit to Busan. What does your friend promise?",
            "도착하면",
            "when I arrive",
            "Please do come. I'll call before I leave.",
            "Please do come. I'll meet you at the station.",
        ),
    ),
}


# Each row pairs a familiar line with a related line the learner can produce,
# then selects the starting line for a second challenge from an earlier lesson.
# (base, target, part to hide, first hint, bridge base)
_CHANGES = {
    2: (7, 9, "조금 천천히", "Keep the polite request to speak. Change how you want them to speak.", 4),
    3: (3, 15, "다리를", "Replace the road with the bridge. A simple rising question works here.", 10),
    4: (7, 9, "큰 건", "The clerk already knows you mean milk. Ask about a large one.", 11),
    5: (14, 15, "삼 번 출구", "Change the exit number. Add your position in front of it.", 13),
    6: (
        13,
        16,
        "다음엔",
        "Move the promise into the future. Start with next time and offer to treat them.",
        8,
    ),
    7: (8, 10, "한 시도", "Change the hour, then ask if that would work too.", 7),
    8: (
        7,
        9,
        "월세",
        "The agent already knows you're asking about the price. Just name the rent and ask back.",
        2,
    ),
    9: (9, 11, "폭은", "Make the width the topic. End with a polite request to leave it alone.", 15),
    10: (3, 5, "한강에서", "Keep the invitation ending. Put the place before the new activity.", 12),
    11: (15, 17, "여기서", "First say you see it now. Then suggest trying a shot from this spot.", 12),
    12: (5, 7, "어깨가", "Switch from sleeves to shoulders. Soften the criticism with a little.", 11),
    13: (
        5,
        14,
        "박물관에",
        "Point out the museum. Attach the destination ending before suggesting you go.",
        13,
    ),
    14: (8, 12, "끝만", "Put only right after the part you want trimmed.", 5),
    15: (1, 7, "어울려요", "Keep the little word for well. This time the jacket suits the person.", 13),
    16: (
        12,
        13,
        "찾으러",
        "Keep the purpose of the trip. Put the parcel first and change I'll go to I came.",
        10,
    ),
    17: (12, 17, "비용을", "Start with before the repair. Then ask to be told the cost.", 8),
    18: (2, 4, "오른쪽 무릎이", "Start with no. Replace here with the side and the body part.", 8),
    19: (7, 8, "이 약에", "Start with yes. Specify this medicine and answer in your own voice.", 17),
    20: (11, 17, "통로도", "First say an aisle is fine too. Then ask to change to that one.", 3),
    21: (
        5,
        6,
        "시간하고 장소를",
        "Join the time and place. Put both before the request to send them.",
        11,
    ),
    22: (1, 3, "어디에", "Keep the writing action. Instead of asking what, ask where.", 10),
    23: (12, 14, "들어서", "Start with from now on. Say you'll lift the chair before moving it.", 9),
    24: (14, 18, "제가", "Put a little weight on who will lead this time. Make it a promise.", 2),
    25: (
        9,
        11,
        "노란 리본이",
        "Tell them where to look, then describe the colour and what's tied there.",
        13,
    ),
    26: (
        14,
        16,
        "금요일마다",
        "Keep the ending for every. Change the day and put dinner in the past.",
        11,
    ),
    27: (7, 9, "밥도", "Keep the offer. Change the food and attach the sound for too.", 12),
    28: (4, 5, "영화 시작 시간", "Make seven the topic. Explain what starts at that time.", 16),
    29: (3, 17, "아직도", "Replace at first with still. Ask whether anything is difficult now.", 6),
    30: (
        1,
        3,
        "송별회를",
        "Start with Jisoo leaving for Busan. Use before, then suggest the party.",
        17,
    ),
}


def _ref(refs, key):
    """The original café pilot uses descriptive IDs and several punctuation styles."""
    if isinstance(key, int):
        return refs[f"s{key:02}"]
    if key in refs:
        return refs[key]
    target = re.sub(r"[^가-힣]", "", key)
    for ref in refs.values():
        if ref["kind"] == "sentence" and re.sub(r"[^가-힣]", "", ref["ko"]) == target:
            return ref
    raise ValueError(f"Missing sentence recording: {key}")


def _exercise(lesson, kind, number, title, prompt, source, answer, focus, clue, explanation):
    # A second hint keeps the full shape of the utterance but leaves a real
    # production gap. Never put the model answer in a hint or play it as a base.
    focus = focus.rstrip(".!?…")
    ko = answer["ko"]
    if not focus or focus not in ko or source["kind"] != "sentence" or answer["kind"] != "sentence":
        raise ValueError((lesson, focus, ko))
    frame = ko.replace(focus, "…", 1)
    if ko in clue or ko in frame:
        raise ValueError(f"Hint gives away {lesson} {ko}")
    return {
        "id": f"{lesson}-{kind}-{number}",
        "kind": kind,
        "title": title,
        "prompt": prompt,
        "sourceRefId": source["id"],
        "answerRefId": answer["id"],
        "hints": [
            {"label": "One clue", "text": clue},
            {"label": "Sentence pattern", "text": frame},
        ],
        "explanation": explanation,
    }


def _reply(lesson, index, ref, title, question, focus, meaning, first, second):
    evidence = f"Here, {focus} means “{meaning}”."
    result = _exercise(
        lesson,
        "reply",
        index,
        title,
        question,
        ref,
        ref,
        focus,
        f"Listen for {focus}.",
        ref.get("note") or evidence,
    )
    options = [(ref["en"], True), (first, False), (second, False)]
    if len({text.strip() for text, _ in options}) != 3:
        raise ValueError(f"Duplicate option in {result['id']}")
    # Keep positions stable across catalogue rebuilds, varying the answer slot.
    Random(result["id"]).shuffle(options)
    result["choices"] = [
        {
            "id": f"option-{i}",
            "text": text,
            "correct": correct,
            "feedback": ("Yes. " if correct else "") + evidence,
        }
        for i, (text, correct) in enumerate(options, 1)
    ]
    return result


def _change(lesson, index, base, target, title, task, focus, clue, explanation):
    if base["id"] == target["id"] or base["ko"] == target["ko"]:
        raise ValueError(f"Unchanged sentence for {lesson}")
    result = _exercise(lesson, "change", index, title, task, base, target, focus, clue, explanation)
    result["baseRefId"] = base["id"]
    return result


def practice(course):
    """Make a self-contained unit. Even returning language plays from this pack."""
    lesson = course["id"]
    n = course["number"]
    refs = {r["id"]: r for r in course["references"]}
    if n == 1:
        titles = ["The same again?", "One last question"]
    else:
        if __package__:
            from .voices import story
        else:
            from voices import story
        _, acts = story(n)
        titles = [acts[(row[0] - 1) // 6]["title"] for row in _REPLIES[n]]
    exercises = [
        _reply(lesson, i, _ref(refs, key), titles[i - 1], *details)
        for i, (key, *details) in enumerate(_REPLIES[n], 1)
    ]
    if n == 1:
        exercises.append(
            _change(
                lesson,
                1,
                _ref(refs, "커피 한 잔 주세요."),
                _ref(refs, "커피 두 잔 주세요."),
                "Make it two",
                "A friend joins you. Order two cups of coffee.",
                "두",
                "Keep the drink and the counting word. Only the number changes.",
                "한 잔 is one cup. 두 잔 is two cups. Both fit before 주세요.",
            )
        )
        exercises.append(
            _change(
                lesson,
                2,
                _ref(refs, "한국어 배우고 싶어요."),
                _ref(refs, "사람들 만나고 싶어요."),
                "A different wish",
                "This time, say you'd like to meet people.",
                "만나",
                "Start with people. Keep the ending that expresses a wish.",
                "만나다 means to meet. Replace 다 with 고 싶어요 to say you want to meet someone.",
            )
        )
    else:
        base, target, focus, clue, start = _CHANGES[n]
        act = acts[(target - 1) // 6]
        row = act["rows"][(target - 1) % 6]
        exercises.append(
            _change(
                lesson,
                1,
                _ref(refs, base),
                _ref(refs, target),
                act["title"],
                row["prompt"],
                focus,
                clue,
                row["coach"],
            )
        )
        bridge, word = refs["bridge"], refs["bridge-word"]
        exercises.append(
            _change(
                lesson,
                2,
                _ref(refs, start),
                bridge,
                f"Back from lesson {bridge['reviewLesson']}",
                bridge["task"],
                word["ko"],
                bridge["note"],
                f"{word['ko']} · {word['en']}",
            )
        )
    return {"lessonId": lesson, "exercises": exercises}
