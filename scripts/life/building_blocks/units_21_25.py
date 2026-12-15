"""Original lessons21–25: sustaining everyday conversations with peers."""
from authoring import V, W, R, Q, B, T, L, D, U

UNITS = []


def rows(pattern, values):
    return [R(i, ko, en, task, verb, pattern) for i, ko, en, task, verb in values]


UNITS.append(U(
21, 'Is it okay if I…?',
'Check whether a plan works for another person, respond to their answer, and distinguish permission from ability.',
'permission', '아/어 form + 도 돼요?', ['present','request','ability','condition'],
[V('sit','앉다','sit','앉'), V('open','열다','open','열'),
 V('send','보내다','send','보내'), V('call','전화하다','call','전화하'),
 V('borrow','빌리다','borrow','빌리'), V('record','녹음하다','record audio','녹음하')],
[W('window','창문','window'), W('photo','사진','photo'), W('friend','친구','friend'),
 W('later','나중에','later'), W('briefly','잠깐','briefly / for a moment'),
 W('charger','충전기','charger'), W('explanation','설명','explanation'),
 W('seat','자리','seat'), W('beside','옆','beside'), W('of-course','그럼요.','Of course.')],
rows('permission',[
('sit','여기 앉아도 돼요?','May I sit here?','A friend has a spare seat. Check whether you may sit here.','sit'),
('open','창문을 열어도 돼요?','May I open the window?','You share a room with a colleague. Ask before opening the window.','open'),
('send','이 사진을 보내도 돼요?','May I send this photo?','Your friend is in the picture. Ask whether you may send it.','send'),
('call','지금 전화해도 돼요?','Is it okay if I call now?','Check whether a call is okay now.','call'),
('sit-next','옆에 앉아도 돼요?','May I sit next to you?','Your friend is at the table. Ask to sit beside them.','sit'),
('open-little','창문을 조금 열어도 돼요?','May I open the window a little?','The room feels warm. Ask to open the window just a little.','open'),
('send-later','나중에 보내도 돼요?','Is it okay if I send it later?','You cannot send the photo yet. Check whether later is okay.','send'),
('call-tomorrow','내일 전화해도 돼요?','Is it okay if I call tomorrow?','You want another time for the call. Ask about tomorrow.','call'),
('call-evening','저녁에 전화해도 돼요?','Is it okay if I call in the evening?','Offer an evening call and check that it works.','call'),
('send-friend','친구한테 보내도 돼요?','May I send it to a friend?','Say who would receive the picture: a friend. Ask permission.','send'),
('yes-sit','네, 여기 앉아도 돼요.','Yes, you may sit here.','Someone asks about the spare seat. Say yes, they may sit here.','sit'),
('yes-open','네, 조금 열어도 돼요.','Yes, you may open it a little.','Agree to opening the window a little.','open'),
('yes-send','네, 보내도 돼요.','Yes, you may send it.','Agree that your friend may send the photo.','send'),
('yes-call','네, 지금 전화해도 돼요.','Yes, it is okay to call now.','Tell your friend a call now is okay.','call'),
('not-now','지금은 안 돼요.','Now does not work.','The requested time does not work. Say so briefly.',''),
('tomorrow-okay','내일은 괜찮아요.','Tomorrow is okay.','Give an alternative: tomorrow is okay.',''),
('of-course','네, 그럼요.','Yes, of course.','Warmly agree to the request.',''),
('thanks','고마워요.','Thank you.','Thank the other person for checking or agreeing.',''),
('borrow','충전기를 빌려도 돼요?','May I borrow the charger?','Check whether you may borrow the charger.','borrow'),
('record','설명을 녹음해도 돼요?','May I record the explanation?','Ask before recording your colleague’s explanation.','record'),
('borrow-briefly','잠깐 빌려도 돼요?','May I borrow it for a moment?','Make clear that you need the item only briefly.','borrow'),
('record-this','이 설명을 녹음해도 돼요?','May I record this explanation?','Specify this explanation when asking permission.','record'),
('borrow-tomorrow','내일 빌려도 돼요?','May I borrow it tomorrow?','Ask about borrowing the item tomorrow.','borrow'),
('call-later','나중에 전화해도 돼요?','Is it okay if I call later?','Now is inconvenient. Ask whether you may call later.','call'),
('no-send','이 사진은 보내면 안 돼요.','You must not send this photo.','This particular photo should remain private. State the restriction.','send'),
('no-record','녹음하면 안 돼요.','Recording is not allowed.','Explain that recording is not allowed here.','record'),
]),
[
B('permission','Ask what works for the other person',
'''You already know how to say that you can do something. Today the question is different: is it okay with the other person? You might be able to open a window, but you still ask the colleague sharing the room. Use the familiar joining form before 도 돼요. With sitting, 앉다 gives 앉아, and then 앉아도 돼요? asks whether sitting is okay. Put 여기, here, before it.
Compare opening: 열다 becomes 열어 before this ending. There is no new polite-form table to learn. You reuse the same joining form that you used in requests. Keep 도 돼요 together as the permission part. Your voice makes the whole expression a question.
When you build the next answer, make two choices. What is the action, and what is the familiar joining form of that action? The permission piece then stays fixed. You are checking a plan with someone, not announcing that you have the physical ability to do it.''',
['sit','open'], ['sit-next','open-little','yes-sit','yes-open'],
'''The action changes; the permission ending keeps its job. An answer can use the same form with falling intonation, or a natural short yes, of course.'''),
B('check-a-plan','Keep the action and change the time or person',
'''보내다 means send. Its joining form is 보내, so add the permission piece to get 보내도 돼요? 전화하다 is call. You already know the doing change: 하 becomes 해 before this kind of ending. That gives 전화해도 돼요? Notice that the action changes in the same way as in an everyday present statement; you do not attach the whole dictionary word.
Time information can go at the beginning. 지금 means now, 내일 tomorrow, 저녁에 in the evening, and 나중에 later. You can negotiate a time without replacing the permission pattern. 친구한테 means to a friend. Here 한테 identifies the person receiving the picture. You can keep sending as the action and change the recipient.
Listen to whether the person accepts your plan. If they say now does not work, do not simply repeat the request more loudly. Suggest another time with the same pattern. That is how a small grammar piece helps you keep an actual conversation moving.''',
['send','call'], ['send-later','call-tomorrow','call-evening','send-friend'],
'''Keep three pieces clear: the time or recipient, the action’s joining form, and permission. Listen for whether the answer accepts your plan or offers another time.'''),
B('answer-permission','Accept, decline and offer an alternative',
'''네, 그럼요 means yes, of course. 지금은 안 돼요 means now does not work. The topic ending on now helps contrast it with another time. You can follow it with 내일은 괜찮아요, tomorrow is okay. Those two short thoughts are often enough to negotiate the call.
For a restriction, reuse the condition pattern you already know. 보내면 안 돼요 says sending it is not allowed: literally, if you send it, it will not do. Keep this separate from 안 보내도 돼요, which would allow not sending it, meaning you do not have to send it. We will build the restriction from the positive action plus the condition ending.
The aim is to respond to the person’s decision. Say thanks when they agree. If they refuse one time, ask about another. If they say this photo must not be sent, respect that answer and move on. Think about whether you need permission, an ability statement or an ordinary request before choosing your ending.''',
['not-now','tomorrow-okay','no-send'], ['yes-send','yes-call','call-later','of-course'],
'''Let the answer guide your next turn. A different time is not necessarily a refusal of the whole plan.'''),
],
[T('transfer-borrow','borrow','borrow','The new action is borrowing. This verb joins as 빌려 before the permission ending. Keep that joining change and supply the permission piece yourself.','You need your friend’s charger. Build a question asking whether you may borrow the charger.'),
 T('transfer-record','record','record','The new action ends with the familiar doing verb. Use its ordinary joining change, then attach the permission piece.','Your colleague is explaining something useful. Ask whether you may record the explanation.')],
[L('sit','yes-sit','Someone asks about sitting here. Tell them that this is okay.'),
 L('open-little','yes-open','Your colleague wants to open the window a little. Agree.'),
 L('call','not-now','A call now would interrupt you. Listen and say now does not work.'),
 L('not-now','call-tomorrow','Your friend says now does not work. Ask about calling tomorrow.'),
 L('send-friend','yes-send','You are comfortable with the photo being shared. Agree.'),
 L('borrow','of-course','Your friend asks to borrow your charger. Warmly agree.'),
 L('record','no-record','The room does not allow recording. Explain the restriction.'),
 L('tomorrow-okay','thanks','Your friend offers tomorrow. Thank them.')],
[D('A call at a better time','You and a colleague arrange a short call. Take the second person’s part.',
 ['call','not-now','call-tomorrow','tomorrow-okay','call-evening','of-course','thanks','thanks']),
 D('Sharing a space','A friend checks before using things in your shared space. Take the second person’s part.',
 ['sit','yes-sit','open-little','yes-open','borrow','of-course','send-friend','yes-send'])],
['call','send-friend','sit-next','open-little','call-tomorrow','send-later','not-now','tomorrow-okay','borrow','record','borrow-briefly','call-later','no-send','yes-open','borrow-tomorrow','record-this'],
['borrow-briefly','record-this','call-later','no-send','sit-next','send-friend','not-now','tomorrow-okay'],
'Ask a friend whether one real plan works for them. Listen to their answer, then agree on a time or give a relevant follow-up.',
['Permission and ability are distinct. Negative permission uses the condition pattern; placing 안 before the permission pattern can mean not having to do something.']
))

UNITS.append(U(
22, 'Give a reason and suggest something',
'Use a situation as the reason for a suggestion, adapt a shared plan, and distinguish a known reason from an imagined condition.',
'suggest-reason', 'stem + (으)니까, suggestion', ['suggest','reason','condition','past'],
[V('come','오다','come / fall, for rain','오'), V('have','있다','have / be there','있'),
 V('busy','바쁘다','be busy','바쁘'), V('finish','끝나다','finish / end','끝나'),
 V('remain','남다','remain / be left','남'), V('blocked','막히다','be blocked / congested','막히')],
[W('rain','비','rain'), W('inside','안','inside'), W('outside','밖','outside'),
 W('time','시간','time'), W('meeting','회의','meeting'), W('road','길','road'),
 W('subway','지하철','subway'), W('near','근처','nearby area'),
 W('first','먼저','first'), W('little-more','조금 더','a little more'),
 W('talk','이야기하다','talk / chat'), W('meet','만나다','meet')],
rows('suggest-reason',[
('rain','비가 오니까 안에서 만날까요?','Since it is raining, shall we meet inside?','It is raining. Give that reason and suggest meeting inside.','come'),
('time','시간이 있으니까 같이 커피 마실까요?','Since we have time, shall we have coffee together?','You both have time. Suggest coffee and include the reason.','have'),
('busy','오늘 바쁘니까 내일 만날까요?','Since we are busy today, shall we meet tomorrow?','Today is busy for both of you. Suggest tomorrow with a reason.','busy'),
('finished','회의가 끝났으니까 같이 점심 먹을까요?','Since the meeting has finished, shall we have lunch together?','The meeting is over. Use that reason to suggest lunch together.','finish'),
('rain-near','비가 오니까 근처에서 먹을까요?','Since it is raining, shall we eat nearby?','The rain makes a long walk unattractive. Suggest eating nearby.','come'),
('rain-wait','비가 오니까 조금 기다릴까요?','Since it is raining, shall we wait a little?','Rain has started. Suggest waiting a little because of it.','come'),
('time-talk','시간이 있으니까 조금 더 이야기할까요?','Since we have time, shall we chat a little more?','You have time to continue. Suggest a little more conversation.','have'),
('time-walk','시간이 있으니까 같이 걸을까요?','Since we have time, shall we walk together?','You both have time. Suggest walking together.','have'),
('busy-later','지금 바쁘니까 나중에 전화할까요?','Since you are busy now, shall I call later?','The other person is busy now. Offer to call later and give that reason.','busy'),
('busy-next','이번 주는 바쁘니까 다음 주에 만날까요?','Since this week is busy, shall we meet next week?','This week is busy. Suggest next week with a reason.','busy'),
('finished-coffee','회의가 끝났으니까 커피 마실까요?','Since the meeting has finished, shall we have coffee?','The meeting has ended. Suggest coffee because you are now free.','finish'),
('finished-first','회의가 끝났으니까 먼저 갈까요?','Since the meeting has finished, shall we leave first?','The meeting is over. Ask whether the two of you should leave first.','finish'),
('good','좋아요.','That sounds good.','Accept the suggestion.',''),
('inside-good','네, 안에서 만나요.','Yes, let us meet inside.','Agree to meeting inside.',''),
('tomorrow-good','내일 좋아요.','Tomorrow works for me.','Agree to tomorrow as the meeting day.',''),
('later-good','네, 나중에 전화해 주세요.','Yes, please call later.','Accept the offer of a later call.',''),
('near-question','어디에서 먹을까요?','Where shall we eat?','You agree to eat together. Ask where.',''),
('near-answer','근처에서 먹어요.','Let us eat nearby.','Suggest eating nearby in an ordinary conversational way.',''),
('left','시간이 남으니까 조금 더 이야기할까요?','Since we have time left, shall we chat a little more?','There is time left. Use that as the reason to suggest more conversation.','remain'),
('traffic','길이 막히니까 지하철을 탈까요?','Since the roads are congested, shall we take the subway?','Traffic is heavy. Give that reason and suggest the subway.','blocked'),
('left-coffee','시간이 남으니까 커피 마실까요?','Since we have time left, shall we have coffee?','There is time left. Suggest coffee with that reason.','remain'),
('traffic-wait','길이 막히니까 조금 기다릴까요?','Since the roads are congested, shall we wait a little?','Traffic is heavy. Suggest waiting a little.','blocked'),
('when-question','언제 만날까요?','When shall we meet?','You agree to meet. Ask when.',''),
('tomorrow-lunch','내일 점심에 만나요.','Let us meet tomorrow at lunchtime.','Propose tomorrow at lunchtime.',''),
('reason-question','왜 안에서 만나요?','Why are we meeting inside?','Ask the reason for meeting inside.',''),
('because-rain','비가 와서 안에서 만나요.','We are meeting inside because it is raining.','Explain the existing plan using the reason pattern you already know.','come'),
]),
[
B('reason-for-a-suggestion','Connect the situation to your next move',
'''Use a reason to make a suggestion useful: since it is raining, shall we meet inside? The suggestion ending is familiar. Today you place the reason before it. The first part explains why the proposed action makes sense.
Start from the stem. 오다 gives 오. A vowel-ending stem takes 니까, giving 오니까. Put 비가 before it for rain, then add the suggestion 안에서 만날까요? No separate Korean word for English since is needed.
For a regular consonant-ending stem, use 으니까. 있다 gives 있으니까. 시간이 있으니까 means since we have time. Follow it with a coffee or walking suggestion. Keep the reason while changing the proposal; listen to the whole second part before choosing your reply.''',
['rain','time'], ['rain-near','rain-wait','time-talk','time-walk'],
'''Keep the reason and change the proposal. Listen for what your partner suggests doing about the situation.'''),
B('plans-change','Use the reason to offer a workable alternative',
'''바쁘다 means be busy. Its vowel-ending stem takes 니까: 바쁘니까. 오늘 바쁘니까 내일 만날까요? offers tomorrow because today is busy. The subject can stay unstated when both people know who is busy. The alternative helps the plan continue.
For a completed event, start from 끝났어요, it finished. Remove 어요, keep the past-marked stem 끝났, and add 으니까: 끝났으니까. That past stem ends in a consonant. 회의가 끝났으니까 gives the finished meeting as a reason for doing something now.
Respond to the proposal your partner actually makes. Accept a later call or suggest a better time. If they offer tomorrow, ask for a clock time. A useful follow-up supplies missing information; it need not introduce a new topic.''',
['busy','finished'], ['busy-later','busy-next','finished-coffee','finished-first'],
'''Keep the past marker before the reason ending. Build the useful suggestion, then place its reason before it.'''),
B('choose-the-connection','Choose a reason, a condition or an explanation',
'''The earlier 아서 or 어서 pattern explains an action or result. 비가 와서 안에서 만나요 explains why you meet inside. For today's suggestions, use 니까 or 으니까 before the shall-we question. These patterns are not interchangeable in every situation.
A condition has another job. If it rains leaves the weather open and makes a plan depend on it. Since it is raining uses the rain as the basis for a suggestion. Choose the relationship first, then build the ending that communicates it.
Ask 왜 안에서 만나요? when you need the reason for meeting inside. After hearing it, agree, ask the time, or suggest a nearby place. Let the reason influence your next turn instead of repeating the original question.''',
['reason-question','because-rain','near-question'], ['inside-good','tomorrow-good','later-good','tomorrow-lunch'],
'''Give a reason when it helps. Then ask one practical follow-up and leave room for your friend’s reply.'''),
],
[T('transfer-remain','remain','left','The new verb means that something remains or is left. Its stem ends in a consonant. Use the consonant version of the reason ending, then the familiar suggestion to chat a little more.','There is time left. Build: Since we have time left, shall we chat a little more?'),
 T('transfer-blocked','blocked','traffic','The new verb describes something being blocked. With roads, it describes traffic congestion. Its stem ends in a vowel, so use the vowel version of the reason ending.','Traffic is heavy. Build a reason followed by the suggestion to take the subway.')],
[L('rain','inside-good','Your friend suggests meeting inside because of rain. Agree to that place.'),
 L('busy','tomorrow-good','Your friend suggests tomorrow because today is busy. Say tomorrow works.'),
 L('busy-later','later-good','The person offers to call later. Accept the later call.'),
 L('finished','near-question','Your colleague suggests lunch after the meeting. Ask where to eat.'),
 L('near-question','near-answer','The other person asks where to eat. Suggest somewhere nearby.'),
 L('left','good','Your friend offers more conversation while there is time left. Accept.'),
 L('traffic','good','Your friend suggests the subway because of traffic. Agree.'),
 L('when-question','tomorrow-lunch','The other person asks when. Propose tomorrow at lunchtime.')],
[D('Keep a plan moving','A colleague is busy today. Take the second person’s part and settle on another time.',
 ['busy','tomorrow-good','when-question','tomorrow-lunch','rain','inside-good','time','good']),
 D('After the meeting','You and a colleague have finished a meeting. Take the second person’s part.',
 ['finished','near-question','near-answer','good','time-talk','good','traffic','good'])],
['rain','busy','time-talk','finished','busy-later','rain-near','when-question','tomorrow-lunch','left','traffic','left-coffee','traffic-wait','reason-question','because-rain','time-walk','busy-next'],
['left','traffic','busy-later','rain-near','finished-coffee','when-question','because-rain','left-coffee'],
'When making a plan with a friend, give one useful reason and offer a next step. Then listen to their choice and ask for one missing detail.',
['Use -(으)니까 for the suggestions practised here; do not teach -아/어서 and -(으)니까 as universally interchangeable. Some stem-final ㄹ and irregular stems need a joining change; the new transfer stems in this lesson are regular.']
))

UNITS.append(U(
23, 'Say what you think is happening',
'Offer a tentative observation, explain what you noticed, and check your impression with a friend.',
'tentative', 'action stem + 는 것 같아요', ['modifier','reason','ongoing'],
[V('come','오다','come','오'), V('wait','기다리다','wait','기다리'),
 V('cook','요리하다','cook','요리하'), V('eat','먹다','eat','먹'),
 V('prepare','준비하다','prepare','준비하'), V('find','찾다','look for / find','찾')],
[W('rain','비','rain'), W('outside','밖','outside'), W('kitchen','부엌','kitchen'),
 W('sound','소리','sound'), W('smell','냄새','smell'), W('food','음식','food'),
 W('bag','가방','bag'), W('meeting','모임','get-together'),
 W('really','정말','really'), W('check','확인하다','check')],
rows('tentative',[
('rain','비가 오는 것 같아요.','I think it is raining.','You hear drops outside but have not looked. Offer your impression.','come'),
('wait','친구가 기다리는 것 같아요.','I think my friend is waiting.','You can see your friend near the entrance. Say what you think they are doing.','wait'),
('cook','민수 씨가 요리하는 것 같아요.','I think Minsu is cooking.','There is a food smell from the kitchen. Say you think Minsu is cooking.','cook'),
('eat','지금 점심을 먹는 것 같아요.','I think they are eating lunch now.','A colleague has not answered around lunchtime. Offer that explanation.','eat'),
('rain-question','비가 오는 것 같아요?','Do you think it is raining?','Check your friend’s impression of the weather.','come'),
('wait-outside','밖에서 기다리는 것 같아요.','I think they are waiting outside.','Your friend is not inside. Suggest they may be waiting outside.','wait'),
('cook-home','집에서 요리하는 것 같아요.','I think they cook at home.','From what your friend has told you, offer an impression about their routine.','cook'),
('eat-together','같이 먹는 것 같아요.','I think they are eating together.','You see two colleagues with lunch. Offer your impression.','eat'),
('rain-fact','비가 와요.','It is raining.','You look outside and can see the rain. State what is happening.','come'),
('wait-fact','친구가 밖에서 기다려요.','My friend is waiting outside.','Your friend tells you where they are. Report it directly.','wait'),
('cook-fact','민수 씨가 요리하고 있어요.','Minsu is cooking.','You walk into the kitchen and see Minsu cooking.','cook'),
('eat-fact','지금 점심을 먹고 있어요.','They are eating lunch now.','Your colleague confirms lunch is underway. Report it.','eat'),
('why','왜 그렇게 생각해요?','Why do you think so?','Invite the other person to explain their impression.',''),
('sound','밖에서 소리가 나요.','There is a sound outside.','Give the clue you heard: a sound outside.',''),
('smell','음식 냄새가 나요.','There is a smell of food.','Explain the clue from the kitchen: you can smell food.',''),
('really','정말요?','Really?','Show interest in the other person’s observation.',''),
('check','같이 확인할까요?','Shall we check together?','Suggest checking the impression together.',''),
('good','좋아요.','Sounds good.','Accept the suggestion to check.',''),
('prepare','모임을 준비하는 것 같아요.','I think they are preparing a get-together.','You see drinks and chairs being arranged. Suggest what people are preparing.','prepare'),
('find','가방을 찾는 것 같아요.','I think they are looking for a bag.','Your friend is checking around the room. Offer a tentative explanation involving a bag.','find'),
('prepare-together','같이 준비하는 것 같아요.','I think they are preparing it together.','Several people are bringing things. Offer your impression.','prepare'),
('find-phone','휴대폰을 찾는 것 같아요.','I think they are looking for a phone.','Your friend checks their pockets. Suggest what they might be looking for.','find'),
('rain-reason','소리가 나서 비가 오는 것 같아요.','There is a sound, so I think it is raining.','Link your clue to your impression about the rain.','come'),
('cook-reason','음식 냄새가 나서 요리하는 것 같아요.','There is a food smell, so I think they are cooking.','Link the food smell to your impression.','cook'),
('not-sure','잘 모르겠어요.','I am not sure.','Say plainly that you are not sure.',''),
('ask','친구한테 물어볼까요?','Shall we ask our friend?','Suggest asking your friend to check the impression.',''),
]),
[
B('observation','Leave room for uncertainty',
'''Sometimes you know an answer; sometimes you have an impression. You hear drops outside and think it is raining. Instead of presenting that as certain, use 오는 것 같아요. Start with the action stem 오, add 는, and then 것 같아요. The first part describes what you think is happening. The last part makes it your impression.
You met the describing ending 는 in the previous course work. Here it describes 것, a thing or situation. Keep 것 같아요 as one useful piece for now. The literal structure is less important than the conversational job: you are leaving room for the other person to confirm or correct you. 기다리다 gives 기다리는 before this piece.
This lesson builds with action verbs. Do not assume every Korean describing word takes 는 here. Other forms exist, and we will keep today's task narrow enough to use confidently. You can build an observation, make it tentative, and then check it. A useful sentence does not need to cover every grammatical possibility.''',
['rain','wait'], ['rain-question','wait-outside','rain-fact','wait-fact'],
'''A direct report and an impression present different certainty. Guessing from a sound is different from seeing the rain.''',
questions=[Q('Which part turns the action into a description here?', 'The action stem takes 는.'),Q('What does 것 같아요 add to the message?', 'It presents the situation as an impression rather than a definite report.'),Q('Are we applying 는 to all describing words today?', 'No. We are practising it with action verbs.')]),
B('evidence','Give the other person a clue',
'''Use the same structure with cooking. 요리하다 loses the dictionary ending and becomes 요리하. Add 는, then the impression piece. Do not change 하 into 해 here, because this ending starts with 는. That distinction is one reason to recognise the stem before building an answer.
Your impression can concern what is happening now or a usual activity. Context makes the difference. With 지금, now, eating lunch is a current guess. With 집에서, at home, cooking might describe a routine you have inferred from what someone told you. Say enough context that your listener knows which you mean.
A conversation becomes more interesting when you explain the clue. 음식 냄새가 나요 says there is a smell of food. 밖에서 소리가 나요 says there is a sound outside. These are useful evidence phrases. If a friend asks 왜 그렇게 생각해요, why do you think so, answer with the clue instead of repeating your conclusion. You are now exchanging a small piece of reasoning, not just naming an action.''',
['cook','eat'], ['cook-home','eat-together','cook-fact','eat-fact'],
'''After checking, you can report directly. When a friend offers an impression, ask for the clue or suggest checking together.''',
questions=[Q('Does the doing stem change to 해 before 는?', 'No. Keep 하, then add 는.'),Q('What extra information helps distinguish a current guess from a routine?', 'A time or situation cue, such as now or at home.'),Q('What can you add after a friend asks why you think so?', 'Give the clue you noticed, such as a sound or a smell.')]),
B('follow-up','React, explain, and check',
'''A short reaction buys you a useful next turn. 정말요 asks really, showing interest without pretending you already know. 왜 그렇게 생각해요 invites a reason. If you share the uncertainty, 잘 모르겠어요 says you are not sure. You do not need a long sentence to keep the exchange honest and alive.
To link the evidence to your impression, reuse the reason form. 소리가 나서 gives because there is a sound, then your tentative rain observation follows. With the food smell, use 음식 냄새가 나서. You are combining old pieces with today's ending. There is no new rule for every smell, sound or activity you might talk about.
Finally, offer a way forward. 같이 확인할까요 means shall we check together. 친구한테 물어볼까요 means shall we ask our friend. These are optional next steps, not compulsory scripts. Choose the one that fits. In the role-play, you will hear an impression, ask for the clue, react, and agree on checking it. That small sequence is the beginning of a real back-and-forth conversation.''',
['why','sound','smell'], ['rain-reason','cook-reason','check','ask'],
'''You can show interest without agreeing. If a long reason is difficult, give the short evidence sentence and ask a follow-up.''',
questions=[Q('Which familiar pattern links the clue to the impression?', 'The reason form 아서 or 어서.'),Q('If you are unsure, must you agree with the other person?', 'No. Say you are not sure, then ask or check.'),Q('What makes a useful next turn after hearing an impression?', 'Ask for the clue, react to it, or suggest checking.')]),
],
[T('transfer-prepare','prepare','prepare','This is another action built with the doing verb. Keep the stem and attach the describing ending before the impression piece.','People are setting out chairs and drinks. Say you think they are preparing a get-together.',form='준비하는 것 같아요'),
 T('transfer-find','find','find','This regular action stem ends with a consonant. The describing ending in today’s pattern still begins with the same consonant; no extra joining vowel is needed.','Your friend is searching around the room. Say you think they are looking for a bag.',form='찾는 것 같아요')],
[L('rain','why','Ask what makes your friend think it is raining.'),L('why','sound','You heard a noise outside. Give that clue.'),
 L('cook','why','Your colleague thinks Minsu is cooking. Ask why.'),L('why','smell','You noticed the smell of food. Explain.'),
 L('check','good','Agree to check together.'),L('prepare','really','Show interest in the possible get-together.'),
 L('find','ask','Suggest asking the friend what they need.'),L('not-sure','check','You are both uncertain. Suggest checking together.')],
[D('The sound outside','Your friend offers an impression about the weather. Take the second person’s part.',
 ['rain','why','sound','really','check','good','rain-fact','good']),
 D('Something in the kitchen','You discuss what Minsu might be doing. Take the second person’s part.',
 ['cook','why','smell','really','check','good','cook-fact','good'])],
['rain','wait-outside','cook','eat','why','smell','rain-fact','cook-reason','prepare','find','prepare-together','find-phone','not-sure','check','ask','rain-reason'],
['prepare','find-phone','cook-reason','wait-outside','why','not-sure','ask','rain-fact'],
'Offer an impression with room for correction, share the clue behind it, and ask a question that moves the conversation forward.',
['This lesson uses action verbs with -는 것 같아요. Descriptive verbs and past or future impressions have other forms; do not generalise -는 to all of them.']
))

UNITS.append(U(
24, 'React to what you notice',
'Respond warmly to a new observation and follow the reaction with a question or a reason.',
'notice', 'stem + 네요', ['present','past','reason','tentative'],
[V('tasty','맛있다','be tasty','맛있'), V('interesting','재미있다','be interesting / fun','재미있'),
 V('many','많다','be many / much','많'), V('come','오다','come','오'),
 V('smile','웃다','smile / laugh','웃'), V('fall','내리다','fall, as rain or snow','내리')],
[W('food','음식','food'), W('people','사람','person / people'), W('snow','눈','snow'),
 W('photo','사진','photo'), W('story','이야기','story / conversation'),
 W('today','오늘','today'), W('really','정말','really'), W('often','자주','often'),
 W('first','처음','first time'), W('movie','영화','film'), W('again','또','again')],
rows('notice',[
('tasty','맛있네요.','Oh, this is tasty.','You take a first bite of your friend’s food. React to what you notice.','tasty'),
('interesting','재미있네요.','Oh, this is interesting.','Your friend shows you an engaging story. React to your discovery.','interesting'),
('many','사람이 많네요.','Oh, there are a lot of people.','You arrive somewhere crowded and notice the people.','many'),
('rain','비가 오네요.','Oh, it is raining.','You look outside and notice rain.','come'),
('food-tasty','이 음식 맛있네요.','Oh, this food is tasty.','Specify this food as you react to the first taste.','tasty'),
('story-interesting','이야기가 재미있네요.','Oh, the story is interesting.','React to the story your colleague is telling you.','interesting'),
('today-many','오늘 사람이 많네요.','Oh, there are a lot of people today.','You notice how crowded the place is today.','many'),
('rain-again','비가 또 오네요.','Oh, it is raining again.','You notice another spell of rain. React to rain happening again.','come'),
('tasty-question','맛있어요?','Is it tasty?','Ask your friend how the food tastes.','tasty'),
('interesting-question','재미있어요?','Is it interesting?','Ask your friend whether the story is interesting.','interesting'),
('many-question','사람이 많아요?','Are there a lot of people?','You cannot see the place. Ask about how crowded it is.','many'),
('rain-question','비가 와요?','Is it raining?','Before looking outside, ask about the weather.','come'),
('often-question','여기 자주 와요?','Do you come here often?','After reacting to the food, ask whether your friend comes here often.','come'),
('first','아니요, 저도 처음이에요.','No, it is my first time too.','Say you are also visiting for the first time.',''),
('weekend-question','주말에도 사람이 많아요?','Are there a lot of people at weekends too?','Follow up on the crowd by asking about weekends.','many'),
('weekend-answer','네, 주말에도 많아요.','Yes, there are a lot at weekends too.','Confirm that weekends are busy too.','many'),
('where-question','어디에서 찍었어요?','Where did you take it?','You are looking at a photo. Ask where it was taken.',''),
('park-answer','공원에서 찍었어요.','I took it in the park.','Say where you took the picture: in the park.',''),
('smile','사진에서 웃네요.','Oh, you are smiling in the photo.','You notice your friend smiling in a photo. React to that detail.','smile'),
('snow','눈이 내리네요.','Oh, it is snowing.','You look out and notice snow falling.','fall'),
('smile-together','다 같이 웃네요.','Oh, everyone is smiling together.','React to a group photo where everyone is smiling.','smile'),
('snow-now','지금 눈이 내리네요.','Oh, it is snowing now.','You look up from your conversation and notice snow now.','fall'),
('was-fun','재미있었어요.','It was fun.','Explain why everyone looked happy: the experience was fun.','interesting'),
('reason','재미있어서 웃었어요.','I laughed because it was funny.','Explain your laughter with the familiar reason pattern.','smile'),
('again','다음에 또 올까요?','Shall we come again next time?','After enjoying the place, suggest coming again.','come'),
('good','좋아요.','Sounds good.','Accept the suggestion.',''),
]),
[
B('new-noticing','Make your reaction audible',
'''You take a bite and discover that the food tastes good. 맛있어요 reports that it is tasty. 맛있네요 lets the other person hear your reaction to noticing it. Keep the stem 맛있 and add 네요. The new ending does not introduce a new level of ceremony; it gives the sentence a different conversational job.
Try the same with 재미있다, be interesting or fun. Remove the dictionary ending, keep 재미있, and attach 네요. You can react to a story, a film, a game or an explanation. The meaning depends on what you are discussing. A reaction to a funny story might be about amusement; a reaction to an unusual idea might be about interest.
Think of the moment when you use the sentence. You just noticed, tasted, saw or understood something. That setting helps you choose this ending naturally. We are not adding it to every statement to make your Korean sound more polite. You already have a useful polite default. Today you are giving your friend a clearer signal that their story or shared experience has reached you.''',
['tasty','interesting'], ['food-tasty','story-interesting','tasty-question','interesting-question'],
'''A reaction is a turn in a conversation. Your friend can hear that you are paying attention. After that reaction, add one question if you want to know more. You do not need to replace the ordinary question form with today's ending. Let each piece do the job you already know.''',
questions=[Q('What stays when you remove 다 from 맛있다?', 'The stem 맛있 stays.'),Q('What does 네요 signal in today’s examples?', 'A reaction to something you have just noticed or realised.'),Q('Must every polite sentence use this new ending?', 'No. Use it when that noticing or reaction fits.')]),
B('shared-scene','Notice the scene you are sharing',
'''When you arrive somewhere crowded, 사람이 많네요 is a natural observation. 많다 is a describing verb, and its regular stem takes the same ending in this lesson. 오늘 adds today. You have already learned how a time word gives a short sentence a useful setting.
With an action, the construction also works. 오다 gives 오네요. 비가 오네요 reacts to rain you have just noticed. Compare 비가 오는 것 같아요 from the previous lesson: that offered an uncertain impression. Today's observation is about the moment of noticing, not a way of marking uncertainty. You may choose either sentence in the right situation, but they are not doing the same job.
If you have not looked outside, ask the ordinary question 비가 와요? If you look and discover rain, react with today's ending. In the practice, notice whether the prompt asks you to find out something or to react to a discovery. This is a meaning choice, not a test of which form is more elaborate. The useful form is the one that communicates your intention.''',
['many','rain'], ['today-many','rain-again','many-question','rain-question'],
'''The stems in today's first examples join regularly. Some other stems need changes before this ending, especially stems ending in the Korean L sound. We do not need a full exception list to use these examples. Keep practising the stems we have supplied, and treat a new joining change as a small addition when it becomes useful.''',
questions=[Q('Is today’s ending limited to action verbs?', 'No. These regular action and describing stems both take 네요.'),Q('Does an uncertain impression have the same job as a reaction to noticing?', 'No. One marks your impression; the other reacts to a discovery.'),Q('If you have not seen the weather, what kind of sentence helps first?', 'Ask an ordinary question about it.')]),
B('reaction-plus','Let your reaction lead to a question',
'''After saying the food is tasty, ask 여기 자주 와요, do you come here often? The reaction gives your question a reason. If your friend says it is their first time too, you have learned something and can suggest coming again. A conversation can grow from that small exchange.
After noticing a crowd, ask whether weekends are crowded too. 주말에도 means on weekends too. You already know the place and the topic, so the answer can be short: 네, 주말에도 많아요. Do not force yourself to repeat every noun in every reply. Keeping a shared topic lets both people speak more naturally.
A photograph gives you another opening. Ask 어디에서 찍었어요, where did you take it? The answer can lead into a short story about the day. If the friend says it was fun, you can ask one more detail or simply show that you enjoyed hearing it. Today's final practice combines reactions, familiar past statements, reasons and follow-up questions. The aim is a connected exchange with a person, not a string of impressive endings.''',
['often-question','weekend-question','where-question'], ['first','weekend-answer','park-answer','again'],
'''Try keeping two moves ready: react to one thing you actually notice, then ask one thing you genuinely want to know. You can use a short ordinary question. This is how the earlier building blocks become useful in a longer conversation with a friend or colleague.''',
questions=[Q('What can follow a reaction to tasty food?', 'A question about the place, such as whether your friend comes often.'),Q('Must you repeat every noun when the topic is shared?', 'No. A clear short reply can be natural.'),Q('What two conversational moves are we combining?', 'React to something you notice, then ask a useful follow-up question.')]),
],
[T('transfer-smile','smile','smile','Keep this regular stem as it is before today’s noticing ending. The photo provides the setting; the new action tells us what you notice.','You see your friend smiling in a photograph. React: you are smiling in the photo.',form='웃네요'),
 T('transfer-snow','fall','snow','This regular action stem ends in a vowel. Attach the same noticing ending without adding a joining vowel.','You look out of the window and see snow falling. React to the discovery.',form='내리네요')],
[L('tasty-question','tasty','You taste the food for the first time and enjoy it. React.'),L('often-question','first','This is your first visit too. Answer.'),
 L('weekend-question','weekend-answer','You know weekends are crowded too. Confirm.'),L('where-question','park-answer','You took the photo in the park. Say where.'),
 L('smile','was-fun','Explain that the occasion was fun.'),L('rain-question','rain','You look outside and newly notice rain. React.'),
 L('again','good','Agree to another visit.'),L('story-interesting','was-fun','Your friend enjoyed hearing your story. Say the experience was fun.')],
[D('Finding a place together','You and a colleague try a new place for lunch. Take the second person’s part.',
 ['tasty-question','tasty','often-question','first','today-many','weekend-question','weekend-answer','again']),
 D('A photo from the park','You are looking at a friend’s photo. Take the second person’s part.',
 ['smile','was-fun','where-question','park-answer','today-many','weekend-question','weekend-answer','good'])],
['tasty','story-interesting','today-many','rain','often-question','first','where-question','park-answer','smile','snow','smile-together','snow-now','was-fun','reason','again','good'],
['smile','snow-now','food-tasty','rain-question','often-question','where-question','reason','again'],
'React to a detail you notice, then ask a follow-up question. A short warm response can do more for a conversation than a long memorised statement.',
['-네요 expresses noticing or realisation in these examples, not a superior politeness level. Stem-final ㄹ can drop before ㄴ; this lesson transfers only regular stems.']
))

UNITS.append(U(
25, 'Help, reassure, and set a limit',
'Give a useful direction or a gentle boundary, and respond when a friend tells you what they need.',
'boundaries', 'stem + 지 마세요; familiar (으)세요 directions', ['request','negative','permission','reason'],
[V('sit','앉다','sit','앉'), V('read','읽다','read','읽'),
 V('worry','걱정하다','worry','걱정하'), V('overdo','무리하다','overdo it / push too hard','무리하'),
 V('hurry','서두르다','hurry','서두르'), V('give-up','포기하다','give up','포기하')],
[W('here','여기','here'), W('there','저기','over there'), W('slowly','천천히','slowly'), W('too','너무','too / very'),
 W('today','오늘','today'), W('first','먼저','first'), W('together','같이','together'),
 W('time','시간','time'), W('again','다시','again'), W('explanation','설명','explanation'),
 W('okay','괜찮아요.','It is okay.'), W('yet','아직','yet / still')],
rows('boundaries',[
('sit','여기 앉으세요.','Please sit here.','Show your friend an available seat. Invite them to sit here.','sit'),
('read','천천히 읽으세요.','Please read it slowly.','You are helping a friend practise. Encourage them to read slowly.','read'),
('worry','걱정하지 마세요.','Do not worry.','Your friend is worried about a small mistake. Reassure them.','worry'),
('overdo','무리하지 마세요.','Do not push yourself too hard.','Your friend is exhausted. Gently discourage overdoing it.','overdo'),
('sit-first','먼저 앉으세요.','Please sit down first.','Your friend has just arrived. Invite them to sit first.','sit'),
('sit-there','저기 앉으세요.','Please sit over there.','The first chair is wet. Point out a different, dry seat over there.','sit'),
('read-again','다시 읽으세요.','Please read it again.','While helping with reading practice, ask for another try.','read'),
('worry-too','너무 걱정하지 마세요.','Do not worry too much.','Soften the reassurance by focusing on worrying too much.','worry'),
('overdo-today','오늘은 무리하지 마세요.','Do not overdo it today.','Your friend had a tiring day. Focus your advice on today.','overdo'),
('read-request','천천히 읽어 주세요.','Please read it slowly for me.','You cannot follow the text. Ask your friend to read slowly to help you.','read'),
('read-negative','지금 읽지 마세요.','Please do not read it now.','The message is unfinished. Ask your friend not to read it yet.','read'),
('sit-negative','여기 앉지 마세요.','Please do not sit here.','The chair is wet. Warn your friend not to sit here.','sit'),
('worry-statement','걱정 안 해요.','I am not worried.','Say how you feel: you are not worried.','worry'),
('okay','괜찮아요.','It is okay.','Reassure your friend briefly.',''),
('thanks','고마워요.','Thank you.','Thank your friend for the reassurance.',''),
('why','왜요?','Why?','Ask for the reason behind the request.',''),
('wet','의자가 젖었어요.','The chair is wet.','Explain the warning: the chair got wet.',''),
('understood','알겠어요.','Okay, I understand.','Acknowledge the instruction or warning.',''),
('time','시간이 있어요.','There is time.','Reassure your friend that there is still time.',''),
('hurry','서두르지 마세요.','Do not hurry.','Your friend is rushing. Tell them there is no need to hurry.','hurry'),
('give-up','포기하지 마세요.','Do not give up.','Your friend wants encouragement with something difficult. Encourage them to continue.','give-up'),
('hurry-too','너무 서두르지 마세요.','Do not rush too much.','Encourage your friend to take a little more time.','hurry'),
('give-up-yet','아직 포기하지 마세요.','Do not give up yet.','Encourage one more attempt: tell your friend not to give up yet.','give-up'),
('together','같이 해 볼까요?','Shall we try it together?','Offer practical help after reassuring your friend.',''),
('good','좋아요.','Sounds good.','Accept the offer to try together.',''),
('again-request','다시 설명해 주세요.','Please explain it again.','Ask for the explanation once more.',''),
('hard','조금 어려워요.','It is a little difficult.','Explain why you need help.',''),
]),
[
B('useful-directions','A small set of everyday directions',
'''You have heard 앉으세요 when someone offers a seat. For this everyday direction, start with 앉 and add 으세요. 읽다 works the same way: 읽으세요. Both of these stems end in a consonant. We will practise these useful forms without opening a new system of speech levels. They still fit our everyday polite conversation.
A direction depends on the situation. When you are showing a friend where to sit, here is a useful detail. When you are helping someone practise reading, slowly is a useful detail. Keep those words before the action. The sentence is short because the two of you already share the activity and its purpose.
For a favour that helps you, the request pattern from earlier remains useful. 천천히 읽어 주세요 asks someone to read slowly for you. You do not have to replace every request with today's direction form. Think about what the conversation needs: are you showing the next step in a shared activity, or asking someone to do something to help you? The examples supply that context so your practice has a reason.''',
['sit','read'], ['sit-first','read-again','read-request','again-request'],
'''Keep these familiar positive directions. The main transferable pattern now asks someone not to act, directly from the stem.''',
questions=[Q('What are the stems in 앉다 and 읽다?', 'They are 앉 and 읽.'),Q('What follows those consonant-ending stems in these positive directions?', '으세요 follows them.'),Q('Which earlier form is useful when asking for a favour?', 'The joining form plus 주세요.')]),
B('negative-request','Keep the stem and add the boundary',
'''To ask someone not to do an action, keep its stem and add 지 마세요. 걱정하다 gives 걱정하지 마세요, do not worry. The doing stem stays 하 before 지. There is no change to 해 here. This is the same habit you have been practising throughout the course: inspect the next piece before choosing the joining form.
Use the pattern with 무리하다, overdo it or push yourself too hard. 무리하지 마세요 is a caring response when a friend is exhausted. Add 오늘은 to focus on today, or 너무 before worrying to say do not worry too much. The boundary piece stays unchanged as you change the action or the context.
Compare a negative statement and a negative request. 걱정 안 해요 says I am not worried. 걱정하지 마세요 asks the other person not to worry. The first describes a situation; the second tries to influence an action. They are not alternative ways to say exactly the same thing. When you hear the prompt, decide whose action or feeling is being discussed before choosing the pattern.''',
['worry','overdo'], ['worry-too','overdo-today','read-negative','worry-statement'],
'''A negative request is direct. Use it for a real warning or helpful response; add a concrete reason or offer help when appropriate.''',
questions=[Q('Does 하 change to 해 before 지?', 'No. Keep 하 before 지.'),Q('What part means do not do the action?', '지 마세요 carries the negative request.'),Q('How does a negative request differ from a negative statement?', 'It asks someone to avoid an action rather than reporting that the action does not happen.')]),
B('reason-and-help','Follow a limit with a reason or help',
'''If a chair is wet, 여기 앉지 마세요 is a useful warning. Your friend may ask 왜요, why? Answer 의자가 젖었어요, the chair is wet. Treat that evidence sentence as a useful expression here. The important conversation move is to explain the warning, rather than simply repeat it.
Reassurance can also lead to practical help. 괜찮아요 says it is okay. 시간이 있어요 says there is time. 같이 해 볼까요 asks shall we try it together. You have already built that suggestion and trying combination. Put one of these after a reassuring sentence when it matches the situation.
Your friend may still say 조금 어려워요, it is a little difficult, and ask 다시 설명해 주세요, please explain it again. Listen to that request. Repeating do not worry would miss what they need. In the dialogue, acknowledge the difficulty and agree to help. The goal is to hear the person's next turn and adapt, using familiar building blocks rather than delivering a prepared speech.''',
['sit-negative','wet','together'], ['why','understood','time','hard'],
'''A warning, reason and acknowledgement can make a complete exchange. Keep the stem and reuse the negative-request ending with the new action.''',
questions=[Q('What is a useful response when someone asks why after a warning?', 'Give the concrete reason for it.'),Q('What can you offer after reassurance?', 'Practical help, such as trying together.'),Q('If your friend asks for another explanation, what should guide your next turn?', 'Their request, rather than repeating reassurance without answering it.')]),
],
[T('transfer-hurry','hurry','hurry','Keep the supplied stem. This ending begins with a consonant, so you do not need the vowel-joining change used by some other forms of this verb.','Your friend is rushing even though there is time. Ask them not to hurry.',form='서두르지 마세요'),
 T('transfer-give-up','give-up','give-up','This action ends in the familiar doing verb. Keep the stem before the negative-request ending.','Your friend wants encouragement with a difficult task. Say: do not give up.',form='포기하지 마세요')],
[L('sit-negative','why','You do not know why the seat is unavailable. Ask.'),L('wet','understood','Acknowledge the warning about the wet chair.'),
 L('worry','thanks','Thank your friend for reassuring you.'),L('hard','together','Your friend finds the task hard. Offer to try together.'),
 L('together','good','Accept the offer to try together.'),L('read-request','understood','Agree to read slowly.'),
 L('hurry','thanks','Thank your friend for letting you take your time.'),L('give-up','again-request','You want to try again but need the explanation once more. Ask for it.')],
[D('A useful warning','You are about to sit on a wet chair. Your friend warns you and points out a dry seat over there. Take the second person’s part.',
 ['sit-negative','why','wet','understood','sit-there','thanks','worry','okay']),
 D('Helping with something difficult','A friend is helping you with a difficult text. Take the second person’s part.',
 ['read','hard','worry','again-request','together','good','hurry','thanks'])],
['sit','read-request','worry-too','overdo-today','sit-negative','why','wet','understood','hurry','give-up','hurry-too','give-up-yet','hard','again-request','together','time'],
['hurry-too','give-up-yet','worry-statement','read-negative','wet','again-request','together','overdo-today'],
'Use a direction or boundary for a real purpose. Give a reason, listen to the reply, and offer help when that is what your friend needs.',
['This is functional practice of common polite directions and -지 마세요, not a survey of honorific levels. Requests can be direct; use the supplied helping or warning contexts.']
))

# Reasoning prompts are paired with each coaching paragraph, before a model is heard.
_REASONING = {
21: [
 [Q('Are we asking about physical ability or whether an action is okay?', 'Whether the action is okay with the other person.'), Q('Which familiar form comes before 도 돼요?', 'The 아 or 어 joining form, such as 열어.'), Q('Which part stays fixed when you change the action?', 'The permission piece 도 돼요 stays fixed.')],
 [Q('What happens to the doing stem before this joining ending?', '하 becomes 해.'), Q('What does 친구한테 tell the listener?', 'It identifies the friend receiving the picture.'), Q('If now does not work, how can you continue?', 'Keep the permission pattern and suggest another time.')],
 [Q('How can you decline one time without ending the plan?', 'Say now does not work, then offer another time.'), Q('Does 안 보내도 돼요 forbid sending?', 'No. It allows not sending. 보내면 안 돼요 forbids sending.'), Q('What determines your next turn after asking permission?', 'The other person’s answer, including any limit or alternative.')],
],
22: [
 [Q('What job does the reason clause do before a suggestion?', 'It explains why the suggested next step makes sense.'), Q('After the vowel-ending stem 오, which reason form follows?', 'Add 니까.'), Q('What reason form follows a regular consonant-ending stem such as 있?', 'Add 으니까.')],
 [Q('Does 바쁘 need an extra 으 before 니까?', 'No. Its stem already ends in a vowel, so add 니까.'), Q('How do we keep the finished meeting in the past?', 'Use 끝났으니까: the past form comes before the reason ending.'), Q('Why offer an alternative after saying you are busy?', 'It gives the other person a way to continue making the plan.')],
 [Q('Are we using 아서 and 니까 as interchangeable in every sentence?', 'No. This lesson uses 니까 to introduce the reason for a suggestion.'), Q('How is a condition different from a reason here?', 'A condition makes the plan depend on something; a reason explains the basis for it.'), Q('What should follow a suggestion in a real exchange?', 'Listen to the response and settle a useful detail such as time or place.')],
]}
for _unit in UNITS:
    if _unit['number'] == 25:
        for _transfer in _unit['transfers']:
            _transfer['base'] = 'worry'
    if _unit['number'] in _REASONING:
        for _block, _questions in zip(_unit['blocks'], _REASONING[_unit['number']]):
            _block['questions'] = _questions
    if _unit['number'] == 21:
        for _transfer, _form in zip(_unit['transfers'], ['빌려도 돼요', '녹음해도 돼요']):
            _transfer['form'] = _form
    if _unit['number'] == 22:
        for _transfer, _form in zip(_unit['transfers'], ['남으니까', '막히니까']):
            _transfer['form'] = _form
        _unit['refs'].extend([
            R('condition-inside', '내일 비가 오면 안에서 만날까요?', 'If it rains tomorrow, shall we meet inside?', 'Make tomorrow’s indoor meeting conditional on rain.', 'come', 'condition'),
            R('tomorrow-coffee', '내일 시간이 있으니까 커피도 마실까요?', 'Since we have time tomorrow, shall we have coffee too?', 'Give tomorrow’s available time as a reason to suggest coffee too.', 'have', 'suggest-reason'),
        ])
        _unit['dialogues'][0]['turns'] = ['busy','tomorrow-good','when-question','tomorrow-lunch','condition-inside','good','tomorrow-coffee','good']
    if _unit['number'] == 24:
        _unit['refs'].extend([
            R('crowd-past-question','그날 사람이 많았어요?','Were there a lot of people that day?','Ask how crowded the park was on the day in the photo.','many','past'),
            R('crowd-past-answer','네, 사람이 많았어요.','Yes, there were a lot of people.','Confirm that the park was crowded that day.','many','past'),
        ])
        _unit['dialogues'][1]['turns'] = ['smile','was-fun','where-question','park-answer','crowd-past-question','crowd-past-answer','again','good']
