"""Original social-conversation lessons 1–10. Ordinary polite Korean throughout."""
from authoring import V, W, R, B, T, L, D, U, Q

UNITS = []

UNITS.append(U(
1, 'Start with what you want',
'Build a new sentence from a verb you have just heard, share what you want to do, and ask a friend about their choice.',
'want', 'verb stem + 고 싶어요', [],
[V('go','가다','go','가'), V('eat','먹다','eat','먹'),
 V('do','하다','do','하'), V('drink','마시다','drink','마시'),
 V('rest','쉬다','rest','쉬'), V('read','읽다','read','읽')],
[W('now','지금','now'), W('today','오늘','today'), W('tomorrow','내일','tomorrow'),
 W('together','같이','together'), W('exercise','운동','exercise'),
 W('coffee','커피','coffee'), W('lunch','점심','lunch'), W('book','책','book'),
 W('what','뭐','what'), W('yes','네','yes'), W('no','아니요','no'),
 W('hello','안녕하세요.','Hello.'), W('thanks','고마워요.','Thank you.')],
[
R('go-want','가고 싶어요.','I want to go.','Your friend asks whether you want to join an outing. Say you want to go.','go','want'),
R('eat-want','먹고 싶어요.','I want to eat.','Your friend asks about the food in front of you. Say you want to eat.','eat','want'),
R('do-want','하고 싶어요.','I want to do it.','Your friend suggests an activity you like. Say you want to do it.','do','want'),
R('drink-want','마시고 싶어요.','I want to drink.','There is a drink you would like. Say you want to drink.','drink','want'),
R('go-now','지금 가고 싶어요.','I want to go now.','The group is deciding when to leave. Say you want to go now.','go','want'),
R('eat-now','지금 먹고 싶어요.','I want to eat now.','Lunch is ready. Say you want to eat now.','eat','want'),
R('go-tomorrow','내일 가고 싶어요.','I want to go tomorrow.','The outing can happen today or tomorrow. Say you want to go tomorrow.','go','want'),
R('exercise-today','오늘 운동하고 싶어요.','I want to exercise today.','You are talking about today. Say you want to exercise.','do','want'),
R('coffee-want','커피 마시고 싶어요.','I want to drink coffee.','Your friend asks what you would like. Say you want to drink coffee.','drink','want'),
R('go-together','네, 같이 가고 싶어요.','Yes, I want to go together.','Your friend is going out. Say you want to go together.','go','want'),
R('eat-together','같이 먹고 싶어요.','I want to eat together.','You would rather share the meal. Say you want to eat together.','eat','want'),
R('lunch-want','점심 먹고 싶어요.','I want to have lunch.','It is lunchtime. Say you want to have lunch.','eat','want'),
R('what-want','뭐 하고 싶어요?','What do you want to do?','Give your friend room to choose. Ask what they want to do.','do','want'),
R('coffee-question','커피 마시고 싶어요?','Do you want to drink coffee?','Ask your friend whether they want to drink coffee.','drink','want'),
R('now-question','지금 가고 싶어요?','Do you want to go now?','Check whether your friend wants to go now.','go','want'),
R('today-question','오늘 뭐 하고 싶어요?','What do you want to do today?','Ask your friend what they want to do today.','do','want'),
R('exercise-question','내일 같이 운동하고 싶어요?','Do you want to exercise together tomorrow?','Ask whether your friend wants to exercise together tomorrow.','do','want'),
R('lunch-question','오늘 같이 점심 먹고 싶어요?','Do you want to have lunch together today?','Ask whether your friend wants to have lunch together today.','eat','want'),
R('coffee-tomorrow','내일 커피 마시고 싶어요.','I want to drink coffee tomorrow.','The coffee break is for another day. Say you want to drink coffee tomorrow.','drink','want'),
R('together-now','지금 같이 가고 싶어요.','I want to go together now.','Combine the time and company. Say you want to go together now.','go','want'),
R('rest-want','쉬고 싶어요.','I want to rest.','Say you want to rest.','rest','want',parts=['쉬','고 싶어요','쉬고 싶어요.']),
R('read-want','읽고 싶어요.','I want to read.','Say you want to read.','read','want',parts=['읽','고 싶어요','읽고 싶어요.']),
R('rest-now','지금 쉬고 싶어요.','I want to rest now.','You have finished an activity. Say you want to rest now.','rest','want'),
R('book-want','책 읽고 싶어요.','I want to read a book.','Choose a quiet activity. Say you want to read a book.','read','want'),
R('book-tomorrow','내일 책 읽고 싶어요.','I want to read a book tomorrow.','Tell your friend what you want to do tomorrow: read a book.','read','want'),
R('rest-tomorrow','내일 쉬고 싶어요.','I want to rest tomorrow.','Your friend suggests exercising tomorrow. Say you want to rest tomorrow instead.','rest','want'),
R('rest-today','오늘 쉬고 싶어요.','I want to rest today.','Your friend asks about today. Say you want to rest.','rest','want'),
R('yes','네.','Yes.','Give a simple yes.'), R('no','아니요.','No.','Give a simple no.'),
R('hello','안녕하세요.','Hello.','Greet the person you have just met.'),
R('thanks','고마워요.','Thank you.','Thank your friend.'),
],
[
B('build-a-verb','Keep the action; change what you say about it',
'''Start with one thing you actually want to say. You want to go. The dictionary gives you 가다, to go. The last syllable 다 is the dictionary ending. Take that ending off and keep 가. That is the stem, the part carrying the action. Add 고 싶어요 to say you want to do that action. The result is 가고 싶어요. You have not learned a special word for wanting to go. You have joined a reusable ending to the action.
Now compare 먹다, to eat. Its stem is 먹. The same 고 싶어요 follows it. You will hear 먹고 싶어요. Notice that one stem ends in a vowel sound and the other in a consonant sound. This ending stays the same after both. You do not need to decide between two versions today. Say the whole sentence smoothly, but think of its two jobs: the action and wanting to do it.
In this conversation we are talking about ourselves, so Korean can leave out I. You also do not need to translate an English word for to separately. The pattern already expresses wanting to do the action. Listen to each model, then build a sentence when the situation changes.''',
['go-want','eat-want'], ['go-now','eat-now','go-tomorrow','go-together'],
'''The sentence did not become a new item to memorise when you added now or tomorrow. The action and its ending stayed together. Put the time before that action. You can move from wanting to go to wanting to eat without rebuilding the sentence from the beginning. If you hesitated, identify the stem first, then attach the ending. A thoughtful pause is useful practice.'''),
B('build-a-thought','Give the action a little context',
'''The verb 하다 means do. Remove the dictionary ending and keep 하. With the pattern you already have, you can build 하고 싶어요, I want to do it. 운동 means exercise. Put 운동 before the doing expression and you can say that you want to exercise. The doing verb is useful because many activities are named with a noun followed by 하다. You will meet those activities gradually, rather than memorising a long list now.
A second action is 마시다, drink. Keep 마시 and attach the same wanting ending. 커피 means coffee. Name the drink before the action. In these short conversational sentences, we can leave out an object marker. Later you will learn when those little markers help make a longer thought clear. For now, keep your attention on choosing the action and attaching the ending.
Try the longer thoughts by choosing the meaning first. Are you talking about a drink, a meal, or an activity? Is it today or tomorrow? Together means 같이. The ending does not change because you have added a time or said you want company. You can now make a sentence you have never heard as a whole.''',
['do-want','drink-want','coffee-want'], ['exercise-today','eat-together','lunch-want','coffee-tomorrow'],
'''Do not judge your answer only by whether it matches every word of the model. Check the important pieces: the intended action, the wanting ending, and any time or object the situation required. An omitted I is normal here. The aim is to choose the pieces that communicate your thought, not reproduce the instructor’s voice.'''),
B('invite-a-reply','Let the other person choose too',
'''A conversation needs the other person’s wishes as well as yours. In ordinary polite speech, the same ending can be used in a question. Your voice and the situation make it a question. Listen to the difference between saying you want coffee and asking whether your friend wants coffee. There is no extra English-style do at the beginning.
For an open question, use 뭐, what. Put it before doing: 뭐 하고 싶어요? What do you want to do? You already know the doing stem and the wanting ending. The new question word asks the other person to supply the activity. Add 오늘 to ask about today. After asking, listen for the action in the reply instead of translating every syllable.
A yes or no may be enough to start a reply, but add your own preference to help the conversation continue. If your friend asks about going now, your answer might choose tomorrow instead. We are not trying to agree with every question. Listen, decide what you mean, and build the answer that fits. In later lessons, you will add follow-up questions and reasons. Today a clear choice and one reciprocal question already make a real exchange.''',
['coffee-question','what-want'], ['now-question','today-question','exercise-question','lunch-question'],
'''You can recognise a familiar action inside a longer question. Keep that action in mind, and change only the part that your answer needs: now to tomorrow, eating to drinking, alone to together. The polite ending remains ordinary everyday speech. There is no need to select from a ladder of formal and casual versions before you can talk.'''),
],
[
T('transfer-rest','rest','rest-want',
'Here is a new action. You have not heard its wanting form. Remove the dictionary ending and reuse the same wanting pattern. The stem ends in a vowel sound; today that does not change the ending.',
'Your friend offers another activity, but you want a break. Build: I want to rest.'),
T('transfer-read','read','read-want',
'Here is another new action. Keep its stem, even though you hear a final consonant. This pattern still begins with the same syllable. Try the full sentence before the model.',
'You have picked up an interesting book. Build: I want to read.'),
],
[
L('today-question','exercise-today','Your friend asks about today. You want to exercise. Listen, then answer.'),
L('coffee-question','coffee-want','Your friend asks about coffee. You want some. Answer with a full thought.'),
L('now-question','go-tomorrow','Your friend asks about leaving. You prefer tomorrow. Listen and give your preference.'),
L('what-want','book-want','Your friend asks what you want to do. You want to read a book.'),
L('exercise-question','rest-tomorrow','Your friend mentions exercising tomorrow. You would prefer to rest tomorrow. Listen and give that preference.'),
L('lunch-question','eat-together','Your friend asks about lunch together. Say that you want to eat together.'),
L('today-question','rest-now','You are tired after an activity. Listen to your friend and say you want to rest now.'),
L('what-want','coffee-want','This time your choice is coffee. Listen to the open question and give that choice.'),
],
[
D('A break with a friend','Two friends are choosing what to do today. Take the second person’s part.',
 ['hello','hello','today-question','exercise-today','coffee-question','coffee-want','now-question','go-together']),
D('Choose a quieter afternoon','A friend offers company. You prefer a book and a rest today. Take the second person’s part.',
 ['what-want','book-want','lunch-question','eat-together','now-question','rest-now','exercise-question','rest-tomorrow']),
],
['go-now','coffee-want','exercise-today','go-tomorrow','what-want','lunch-want','eat-together','today-question','rest-now','book-want','coffee-tomorrow','together-now','exercise-question','book-tomorrow','rest-today','lunch-question'],
['book-tomorrow','rest-now','today-question','eat-together','exercise-today','coffee-question','go-tomorrow','book-want'],
'Ask a friend what they want to do. Listen for their action, give one preference of your own, and ask one question back. You can also try today’s ending with another action after finding its dictionary form.',
['고 싶어요 is used here for your own wishes and direct questions about the listener’s wishes; do not assume it reports any third person’s inner wishes in every context.','Short conversational object markers are omitted deliberately in these early models; later lessons teach the markers in context.']
))

UNITS[0]['blocks'][0]['questions'] = [
 Q('You heard the dictionary form for go. Which part do you remove, and which part carries the action?', 'Remove 다. Keep 가. That is the stem.'),
 Q('The eating stem ends with a consonant. Does today’s wanting ending need a different version?', 'No. Keep the same 고 싶어요 after both stems.'),
 Q('If you change now to tomorrow, do you need a different verb ending?', 'No. The time changes; the wanting pattern stays attached to the same action.'),
]
UNITS[0]['blocks'][1]['questions'] = [
 Q('To say you want to exercise, which part names the activity and which part expresses wanting?', '운동 names the activity. 하고 싶어요 expresses wanting to do it.'),
 Q('You heard 마시다, drink. Which stem should you keep before the wanting ending?', 'Keep 마시. Then attach 고 싶어요.'),
 Q('To add coffee or lunch, does the thing come before or after the action in these sentences?', 'Name the thing before the action. Keep the action and its ending together.'),
]
UNITS[0]['blocks'][2]['questions'] = [
 Q('When you ask whether your friend wants coffee, do you add an extra word corresponding to English do?', 'No. The same polite pattern can be a question; your voice and the situation make the question clear.'),
 Q('In the open question, what part asks your friend to supply an activity?', '뭐 means what. 뭐 하고 싶어요 asks what they want to do.'),
 Q('If your friend asks about leaving now but you prefer tomorrow, which piece should your reply change?', 'Change the time to tomorrow. Reuse the going stem and the wanting pattern.'),
]

from authoring import RR, LL

UNITS.append(U(
2,'Talk about what you do','Describe a few ordinary activities, ask what a friend does, and make a polite verb form from a new stem.',
'present','ordinary polite -아요 / -어요; 하다 → 해요',['want'],
[V('go','가다','go','가'),V('eat','먹다','eat','먹'),V('do','하다','do','하'),
 V('drink','마시다','drink','마시'),V('meet','만나다','meet','만나'),
 V('find','찾다','look for / find','찾'),V('wear','입다','put on / wear clothing','입')],
[W('usually','보통','usually'),W('daily','매일','every day'),W('morning','아침에','in the morning'),
 W('evening','저녁에','in the evening'),W('these-days','요즘','these days'),W('friend','친구','friend'),
 W('korean','한국어','the Korean language'),W('study','공부','study'),W('bread','빵','bread'),
 W('shirt','셔츠','shirt'),W('key','열쇠','key'),W('really','정말요?','Really?')],
RR('present','''
go|가요.|I go.|Someone asks whether you go. Give a simple statement: I go.|go
go-daily|매일 가요.|I go every day.|Say you go every day.|go
eat-now|지금 먹어요.|I am eating now.|Say you are eating now.|eat
eat|먹어요.|I eat.|Say you eat it.|eat
do|해요.|I do it.|Your friend asks whether you do the activity. Say you do.|do
drink|마셔요.|I drink.|Say you drink it.|drink
meet|만나요.|I meet them.|Say you meet the person.|meet
bread|빵 먹어요.|I eat bread.|Tell your friend you eat bread.|eat
coffee|커피 마셔요.|I drink coffee.|Tell your friend you drink coffee.|drink
exercise|운동해요.|I exercise.|Say you exercise.|do
study|한국어 공부해요.|I study Korean.|Tell a new friend that you study Korean.|do
friend|친구 만나요.|I meet a friend.|Say you meet a friend.|meet
morning-bread|아침에 빵 먹어요.|I eat bread in the morning.|Say you eat bread in the morning.|eat
evening-exercise|저녁에 운동해요.|I exercise in the evening.|Say you exercise in the evening.|do
daily-study|매일 한국어 공부해요.|I study Korean every day.|Say you study Korean every day.|do
usually-coffee|보통 커피 마셔요.|I usually drink coffee.|Say you usually drink coffee.|drink
these-days-study|요즘 한국어 공부해요.|I am studying Korean these days.|Tell your friend what you are doing these days: studying Korean.|do
what-do|뭐 해요?|What do you do?|Ask what your friend does.|do
these-days-question|요즘 뭐 해요?|What are you doing these days?|Ask your friend what they are doing these days.|do
coffee-question|커피 마셔요?|Do you drink coffee?|Ask your friend whether they drink coffee.|drink
exercise-question|운동해요?|Do you exercise?|Ask whether your friend exercises.|do
daily-question|매일 공부해요?|Do you study every day?|Ask whether your friend studies every day.|do
morning-question|아침에 뭐 먹어요?|What do you eat in the morning?|Ask what your friend eats in the morning.|eat
evening-question|저녁에 뭐 해요?|What do you do in the evening?|Ask what your friend does in the evening.|do
find|찾아요.|I am looking for it.|Say you are looking for it.|find
wear|입어요.|I wear it.|Say you wear it.|wear
find-key|열쇠 찾아요.|I am looking for my key.|Tell your friend you are looking for your key.|find
wear-shirt|셔츠 입어요.|I wear a shirt.|Say you wear a shirt.|wear
wear-daily|매일 셔츠 입어요.|I wear a shirt every day.|Say you wear a shirt every day.|wear
what-find|뭐 찾아요?|What are you looking for?|Ask what your friend is looking for.|find
really|정말요?|Really?|React with interest to something your friend tells you.
yes|네.|Yes.|Say yes.
'''),
[
B('plain-action','From wanting an action to doing it',
'''Yesterday you kept a verb stem and attached a whole wanting pattern. Today you will use the same stem to make an ordinary polite statement. Listen to 가다 and 가요. The action is still going. This time the sentence says you go, rather than that you want to go. Keep the dictionary form and the spoken form connected in your mind; they are not unrelated vocabulary.
For many verbs, the last vowel in the stem helps choose the joining sound. A stem whose last vowel has the ah or oh sound usually joins with 아요. Other stems normally join with 어요. You will hear this in full syllables, not a spelling quiz. 먹 has the uh sound in its vowel, so 먹어요 uses the second version. A stem already ending in the ah vowel can merge with the same vowel in the ending. 가요 is the short natural result, rather than two separate ah sounds.
Use the models as evidence for the pattern. You will not be asked to guess a hidden exception. When a verb changes in another way, the lesson will tell you. For these first actions, listen to the stem, choose the joining version, and say the result as one smooth thought.''',
['go','eat'],['bread','go-daily','eat-now','morning-bread'],
'The useful distinction is meaning. Wanting to eat keeps the longer wanting pattern. Saying that you eat uses the everyday polite action form. Do not append both endings to one stem. Later mixed situations will require you to choose which thought you actually mean.',
[Q('Does the dictionary ending stay when you build the spoken sentence?','No. Remove 다 and work from the stem.'),
 Q('The eating stem uses the uh vowel. Which model shows its ordinary polite form?','먹어요 is the ordinary polite form.'),
 Q('If you mean I want to eat rather than I eat, should you use the same final pattern?','No. Wanting is 먹고 싶어요. The ordinary action is 먹어요.')]),
B('familiar-changes','Hear the short form and keep its source',
'''The doing verb has a very useful short form. 하다 becomes 해요. Treat that as the small sound change belonging to this verb, not as a reason to forget its stem. You already used the stem 하 before the wanting pattern. You can now choose between 해요, do, and 하고 싶어요, want to do. With 공부, study, the same doing verb produces 공부해요. With 운동 it produces 운동해요.
Another joining change is useful for drinking. 마시다 has the stem 마시. When that final ee vowel joins with the ending, you hear 마셔요. Keep the full spoken example as your guide. This is the same everyday action ending, smoothly joined; it is not a new meaning. 만나다, meet, keeps the ah vowel in 만나요. Compare the action you want before worrying about a label for the sound change.
Now add a little of your routine. 매일 means every day and 보통 means usually. 아침에 means in the morning, and 저녁에 means in the evening. You can use those time pieces as they are today. They go before the action. The verb ending does not need to change when you move an activity from morning to evening.''',
['do','drink','meet'],['study','morning-bread','evening-exercise','daily-study'],
'Each useful spoken form still has a source. When you hear 해요, connect it back to 하다. When you hear 마셔요, connect it back to 마시다. That connection is what lets you reuse a verb with another ending later, instead of learning a separate phrase every time.',
[Q('If the activity word changes from exercise to study, what happens to the doing verb?','It stays the same doing verb. You hear 운동해요 and 공부해요.'),
 Q('Which action is inside the spoken form 마셔요?','Drinking: 마시다. Its stem is 마시.'),
 Q('Do every day and usually describe a new tense?','No. They describe how often the ordinary action happens.')]),
B('ask-about-life','Use the same pieces to ask about someone else',
'''Use your voice to turn an ordinary polite action into a question. 커피 마셔요? asks whether your friend drinks coffee. An open question gives the other person more room. You already know 뭐, what. 뭐 해요? asks what they do. 요즘 means these days, so 요즘 뭐 해요? invites them to tell you what is happening in their life recently.
The ordinary polite form can cover a routine or an action relevant now. The surrounding words and the conversation make the meaning clear. 매일 points to a routine. 요즘 can describe a current period of study. You do not need to force an English choice between do and am doing onto every Korean sentence. A later lesson gives you an explicit pattern for an action in progress.
Make a small exchange rather than a list of personal facts. Ask what someone does in the evening, hear the activity, and react with interest. 정말요? means really? It can show that you are listening. Then offer your own related activity. The response should connect to what your friend said, rather than start a memorised speech on a different topic.''',
['what-do','these-days-question'],['coffee-question','exercise-question','daily-question','morning-question','evening-question'],
'A question is not successful merely because its ending is correct. Leave room for an answer and listen to which activity the other person names. You can repeat the activity as a short checking question or respond with an interested reaction before giving your own answer.',
[Q('What does 뭐 ask the other person to supply?','It asks what: the action or information that is missing.'),
 Q('Does the same polite form always mean a permanent habit?','No. Context can make it an ordinary routine or an action relevant now.'),
 Q('Your friend says they study Korean. What is the job of 정말요? here?','It shows interested surprise and invites them to continue.')]),
],
[T('find-transfer','find','find','This new stem ends in a consonant and its last vowel is the ah sound. Use the joining version that matches that vowel.','Your friend asks what you are doing. Build the simple action: I am looking for it.',form='찾아요'),
 T('wear-transfer','wear','wear','This new stem ends in a consonant and its last vowel is the ee sound, not ah or oh. Choose the other joining version.','You are describing what you wear. Build: I wear it.',form='입어요')],
LL('''
these-days-question|these-days-study|You have started studying Korean. Listen and tell your friend what you are doing these days.
morning-question|morning-bread|Your breakfast is bread. Listen and answer about the morning.
evening-question|evening-exercise|You exercise in the evening. Answer the question you hear.
coffee-question|usually-coffee|You usually drink coffee. Give that answer.
daily-question|daily-study|You study Korean every day. Answer with the activity and frequency.
what-do|friend|Your plan is to meet a friend. Answer with the action.
what-find|find-key|You are searching for your key. Explain what you are looking for.
exercise-question|exercise|You do exercise. Give a full short answer.
'''),
[D('Catch up with a friend','Two friends talk about what they do these days. Take the second part.',
 ['these-days-question','these-days-study','daily-question','daily-study','really','evening-question','exercise','really']),
 D('A morning conversation','A colleague asks about breakfast, then you notice they are looking for something. Take the second part.',
 ['morning-question','morning-bread','coffee-question','usually-coffee','evening-question','evening-exercise','daily-exercise-question','daily-exercise'])],
['daily-study','coffee-question','morning-bread','exercise','these-days-question','usually-coffee','evening-exercise','friend','find-key','wear-shirt','what-find','wear-daily','evening-question','study','meet','bread'],
['wear-shirt','find-key','these-days-question','daily-study','evening-exercise','coffee-question','morning-bread','friend'],
'Ask a friend what they are doing these days. Give one ordinary activity from your own life, then ask about a time or frequency. Keep the stem connected to the everyday spoken form.',
['The ordinary polite form is context-sensitive and is not an exact one-to-one equivalent of English simple present.','The vowel rule is a useful regular pattern, not a claim that every Korean verb is regular.']
))

UNITS.append(U(
3,'Say what you do not do','Explain preferences and routines with a clear negative, and respond to a question without simply agreeing.',
'negative','안 + ordinary action; activity noun + 안 해요',['present','want'],
[V('eat','먹다','eat','먹'),V('drink','마시다','drink','마시'),V('go','가다','go','가'),
 V('do','하다','do','하'),V('like','좋아하다','like','좋아하'),
 V('wait','기다리다','wait','기다리','The ordinary action form is 기다려요. Use that as the base for today’s new meaning.'),
 V('send','보내다','send','보내','The ordinary action form is 보내요. Use that as the base for today’s new meaning.')],
[W('tea','차','tea'),W('meat','고기','meat'),W('weekend','주말','weekend'),
 W('weekend-time','주말에','at the weekend'),W('often','자주','often'),
 W('instead','대신','instead'),W('message','메시지','message'),W('either','저도요.','Me too.'),
 W('but','하지만','but'),W('not-today','오늘은','as for today')],
RR('negative','''
not-eat|안 먹어요.|I do not eat it.|Say that you do not eat it.|eat
not-drink|안 마셔요.|I do not drink it.|Say that you do not drink it.|drink
not-go|안 가요.|I am not going.|Say that you are not going.|go
not-do|안 해요.|I do not do it.|Say that you do not do the activity.|do
not-meat|고기 안 먹어요.|I do not eat meat.|Your friend asks about food. Say you do not eat meat.|eat
not-coffee|커피 안 마셔요.|I do not drink coffee.|Your friend offers coffee. Say you do not drink coffee.|drink
tea|차 마셔요.|I drink tea.|Offer your alternative: you drink tea.|drink
not-exercise|운동 안 해요.|I do not exercise.|Say that you do not exercise.|do
not-study|공부 안 해요.|I do not study.|Say you do not study in the situation discussed.|do
not-today|오늘은 안 가요.|I am not going today.|Make it specific to today: you are not going.|go
not-weekend-study|주말에 공부 안 해요.|I do not study at the weekend.|Say that you do not study at the weekend.|do
not-evening-coffee|저녁에 커피 안 마셔요.|I do not drink coffee in the evening.|Say that you avoid coffee in the evening.|drink
like|좋아해요.|I like it.|Say you like the thing being discussed.|like
not-like|안 좋아해요.|I do not like it.|Say you do not like it.|like
not-coffee-like|커피 안 좋아해요.|I do not like coffee.|Give your preference: you do not like coffee.|like
tea-like|차 좋아해요.|I like tea.|Give your preference: you like tea.|like
coffee-question|커피 마셔요?|Do you drink coffee?|Ask whether your friend drinks coffee.|drink
meat-question|고기 먹어요?|Do you eat meat?|Ask whether your friend eats meat.|eat
weekend-question|주말에 공부해요?|Do you study at the weekend?|Ask whether your friend studies at the weekend.|do
today-question|오늘 가요?|Are you going today?|Ask whether your friend is going today.|go
like-question|커피 좋아해요?|Do you like coffee?|Ask whether your friend likes coffee.|like
instead-question|대신 뭐 마셔요?|What do you drink instead?|Ask what your friend drinks instead.|drink
not-wait|안 기다려요.|I am not waiting.|Say that you are not waiting.|wait
not-send|안 보내요.|I am not sending it.|Say that you are not sending it.|send
not-message|메시지 안 보내요.|I do not send a message.|Say that you are not sending a message.|send
not-wait-today|오늘은 안 기다려요.|I am not waiting today.|Make it specific to today: you are not waiting.|wait
positive-wait|기다려요.|I am waiting.|Say that you are waiting.|wait
negative-choice|커피 안 마셔요. 차 마셔요.|I do not drink coffee. I drink tea.|Give both parts: no coffee, but tea.|drink
no|아니요.|No.|Give a simple no.
me-too|저도요.|Me too.|Say that the same is true for you.
really|정말요?|Really?|React with interest.
'''),
[
B('one-small-negative','Keep the action and add the negative',
'''You already have an ordinary polite action. To say that you do not do it, put 안 before that action. 먹어요 becomes 안 먹어요. The eating verb keeps the same spoken form; the new small word supplies the negative meaning. The pattern is useful because you can change your position in a conversation without learning a new negative word for every verb.
Try drinking as a second action. The ordinary form is 마셔요, with the joining change you heard last time. The negative does not undo that joining change. It becomes 안 마셔요. If the object is coffee, name the object before the negative action. This keeps the negative close to what you are not doing.
Pay attention to meaning, not just placement. Today’s 안 says you are not doing an action or do not do it as a routine. It does not automatically mean you lack the ability. A later lesson will help you distinguish cannot from do not. For now, explain an ordinary choice or habit clearly, then give a positive alternative when that helps your friend.''',
['not-eat','not-drink'],['not-meat','not-coffee','tea','negative-choice'],
'The negative did not require you to reconstruct the entire verb. Keep the ordinary action form and place the negative with it. You can now make a more informative response than a bare no by adding what you do instead.',
[Q('Which part carries the negative meaning in 안 먹어요?','안 supplies the negative; 먹어요 still names the action.'),Q('Does the drinking form go back to its dictionary ending when you make it negative?','No. Keep 마셔요 and put 안 before it.'),Q('Does today’s negative necessarily mean you cannot perform the action?','No. It can describe what you do not do or choose not to do.')]),
B('doing-activities','Put the negative with the doing part',
'''Some activities use a noun plus the doing verb. You have already built 공부해요 and 운동해요. To make these everyday activities negative, put 안 before the doing part: 공부 안 해요, 운동 안 해요. The activity noun comes first, and the negative sits with 해요. This is a natural pattern for the activity nouns you are using here.
Do not turn that observation into a rule that every word ending in 하다 can be pulled apart in the same way. 좋아하다 means like, and its ordinary form is 좋아해요. Its negative is 안 좋아해요. You are keeping this lexical verb together. The lesson will tell you which item is a separate activity noun and which is a whole verb, so you do not have to guess from the spelling alone.
Now decide how broad your statement should be. 오늘은 makes today the point of contrast: as for today. You might go on another day, but not today. 주말에 means at the weekend. 저녁에 means in the evening. These time pieces make a negative routine precise. Not drinking coffee in the evening is different from never drinking coffee at all.''',
['not-do','not-exercise','not-like'],['not-study','not-weekend-study','not-evening-coffee','not-coffee-like','tea-like'],
'Keep the scope of the statement honest. If you mean only today, include today. If you dislike coffee but enjoy tea, give both sides. You are building an answer suited to the situation rather than searching for a single fixed phrase meaning no.',
[Q('In the activity study, where does the negative go?','With the doing part: 공부 안 해요.'),Q('Should 좋아하다 be split into an activity noun and a separate doing verb today?','No. Keep 좋아해요 together and put 안 before it.'),Q('What does adding today prevent the other person from assuming?','It prevents them from assuming the negative describes every day or a permanent habit.')]),
B('keep-talking','A negative answer can still invite conversation',
'''When your friend asks a question, you do not have to adopt its assumption. A coffee question can receive a tea answer. Start with a brief no if useful, then state your own preference. The useful skill is to hear the activity or object in the question and decide which part your reply needs to change.
대신 means instead. Instead of ending the exchange when someone says they do not drink coffee, ask 대신 뭐 마셔요? What do you drink instead? You already know the question word and the drinking action. You have added one connecting idea. Listen to the answer and react to it. 저도요 means me too; use it when the same preference or habit applies to you.
A negative question in Korean can make yes and no responses more complicated, so today the questions themselves stay positive. Give a full short answer when you want to avoid ambiguity. If you heard a question about studying at the weekend, say your actual weekend habit. If you heard a question about going today, keep the time in your answer. This is how familiar pieces become responsive conversation.''',
['coffee-question','instead-question'],['meat-question','weekend-question','today-question','like-question'],
'Your aim is not to disagree often; it is to have a choice. You can agree, give a different preference, or ask about an alternative. Each response should connect to the question that was actually asked.',
[Q('After someone says they do not drink coffee, what can instead help you ask?','You can ask what they drink instead: 대신 뭐 마셔요?'),Q('When is me too a relevant response?','When the same preference or habit applies to you.'),Q('Why might you give a full negative action instead of only no?','It makes the action and meaning clear, especially if you are unsure how the question was framed.')]),
],
[T('wait-transfer','wait','not-wait','You have heard the new verb’s ordinary action form. Keep that form intact and add the negative in the same place as with eating or drinking.','A friend assumes you are waiting for someone. Build: I am not waiting.',form='안 기다려요'),
 T('send-transfer','send','not-send','You have heard the ordinary action form of this new verb. The negative does not change the verb’s joining form.','Your friend asks about sending something. Build: I am not sending it.',form='안 보내요')],
LL('''
coffee-question|not-coffee|You do not drink coffee. Answer the question you hear.
instead-question|tea|Your alternative is tea. Answer your friend’s follow-up.
meat-question|not-meat|You do not eat meat. Give a clear short answer.
weekend-question|not-weekend-study|You do not study at the weekend. Keep the time in your answer.
today-question|not-today|You are not going today. Answer with that limited meaning.
like-question|not-coffee-like|You do not like coffee. State that preference.
coffee-question|negative-choice|Give a negative answer followed by your positive alternative, tea.
not-evening-coffee|me-too|Your friend says they do not drink coffee in the evening. The same is true for you.
'''),
[D('Different drinks, same conversation','Two friends compare what they drink. Give the second person’s preference.',
 ['coffee-question','not-coffee','instead-question','tea','tea-like','me-too','like-question','not-coffee-like']),
 D('A weekend routine','A friend asks about your routine and plans. Reply with the times that matter.',
 ['weekend-question','not-weekend-study','instead-do-question','exercise-positive','often-exercise-question','not-often-exercise','me-too','really'])],
['not-meat','tea','not-today','not-exercise','coffee-question','negative-choice','not-coffee-like','tea-like','weekend-question','not-message','not-wait-today','instead-question','not-evening-coffee','not-study','today-question','not-send'],
['not-message','not-wait-today','negative-choice','instead-question','not-weekend-study','not-today','tea-like','not-exercise'],
'Ask a friend about a simple routine. If yours differs, say so clearly and offer an alternative or a follow-up question. A negative answer can be the beginning of an exchange.',
['안 is not taught as inability; 못 and ability patterns come later.','Only the explicitly taught activity-noun-plus-하다 combinations are split around 안; lexical 좋아하다 stays together.']
))

UNITS.append(U(
4,'Get acquainted','Introduce yourself, identify people and things, correct an assumption, and hand a question back.',
'identity','noun + 이에요 / 예요; noun + 이/가 아니에요',['present','negative','want'],
[V('learn','배우다','learn','배우'),V('meet','만나다','meet','만나')],
[W('i-topic','저는','as for me / I'),W('name','이름','name'),W('jisu','지수','Jisu'),
 W('minsu','민수','Minsu'),W('student','학생','student'),W('office-worker','회사원','office worker'),
 W('colleague','동료','colleague'),W('friend','친구','friend'),W('teacher','선생님','teacher'),
 W('who','누구','who'),W('this','이거','this thing'),W('language','한국어','Korean language'),
 W('english','영어','English language'),W('my','제','my'),W('name-address','민수 씨','Minsu, addressed politely as a peer')],
RR('identity','''
name-jisu|저는 지수예요.|I am Jisu.|Introduce yourself using the practice name Jisu.
name-minsu|저는 민수예요.|I am Minsu.|Introduce yourself using the practice name Minsu.
student|학생이에요.|I am a student.|Say that you are a student.
worker|회사원이에요.|I am an office worker.|Say that you are an office worker.
friend|제 친구예요.|This is my friend.|Introduce the person beside you as your friend.
colleague|제 동료예요.|This is my colleague.|Introduce the person beside you as your colleague.
teacher|선생님이에요.|They are a teacher.|Say the person being discussed is a teacher.
my-name|제 이름은 지수예요.|My name is Jisu.|Give your name as Jisu using the word name.
name-question|이름이 뭐예요?|What is your name?|Ask the other person’s name.
who-question|누구예요?|Who is that?|Ask who the person being discussed is.
student-question|학생이에요?|Are you a student?|Ask whether the other person is a student.
worker-question|회사원이에요?|Are you an office worker?|Ask whether the other person is an office worker.
friend-question|친구예요?|Is that your friend?|Ask whether the person is your conversation partner’s friend.
colleague-question|동료예요?|Is that your colleague?|Ask whether the person is your conversation partner’s colleague.
not-student|학생이 아니에요.|I am not a student.|Correct an assumption that you are a student.
not-worker|회사원이 아니에요.|I am not an office worker.|Correct an assumption that you are an office worker.
not-friend|친구가 아니에요.|They are not my friend.|Say the person is not your friend.
not-colleague|동료가 아니에요.|They are not my colleague.|Say the person is not your colleague.
this-korean|이거 한국어예요.|This is Korean.|Identify the language of the text as Korean.
this-english|이거 영어예요.|This is English.|Identify the language of the text as English.
not-english|영어가 아니에요.|It is not English.|Correct an assumption that the language is English.
what-this|이거 뭐예요?|What is this?|Ask what the thing is.
hand-back|민수 씨는요?|And you, Minsu?|After answering Minsu’s question about your role, ask the same question back.
learn-want|배우고 싶어요.|I want to learn.|Say that you want to learn.|learn
meet-want|만나고 싶어요.|I want to meet them.|Say that you want to meet them.|meet
learn-korean|한국어 배우고 싶어요.|I want to learn Korean.|Tell your new friend that you want to learn Korean.|learn
meet-friend|친구 만나고 싶어요.|I want to meet a friend.|Say that you want to meet a friend.|meet
student-contrast|학생이 아니에요. 회사원이에요.|I am not a student. I am an office worker.|Correct the assumption and give your actual role: office worker.
colleague-contrast|친구가 아니에요. 동료예요.|They are not my friend. They are my colleague.|Correct the relationship: the person is a colleague.
hello|안녕하세요.|Hello.|Greet the person you are meeting.
really|정말요?|Really?|React with interest to the introduction.
'''),
[
B('name-something','A noun needs a different kind of ending',
'''A sentence can name what someone is rather than describe an action. In English you might use am or is. Korean attaches a short identifying ending to the noun. Listen to 학생이에요, I am a student, and 친구예요, this is a friend. The noun carries the identity; the ending turns that noun into the statement.
The form follows the noun’s last sound. After a consonant, use 이에요. After a vowel, use 예요. 학생 ends in a consonant, so you hear 학생이에요. 친구 ends in a vowel, so you hear 친구예요. This choice is different from the action-verb vowel choice in lesson two. Here you are checking whether the noun ends in any consonant, not whether its last vowel sounds like ah or oh.
Give your own name with the same pattern. 저는 means as for me and sets up your introduction. Your practice name is 지수, ending in a vowel, so 저는 지수예요 introduces you. Once the person knows who you are talking about, Korean can leave out that topic. Try identifying a role and a relationship without adding an action verb such as do.''',
['student','friend','name-jisu'],['worker','colleague','teacher','name-minsu'],
'An identity sentence and an action sentence use different building blocks. You do not need to force the doing verb into a sentence meaning I am a student. Keep the noun and give it the ending that identifies what someone is.',
[Q('Are you choosing the identifying ending by the last vowel quality or by whether the noun ends in a consonant?','Check whether the noun ends in a consonant. That is the distinction for this pattern.'),Q('Why does student take the longer version?','학생 ends in a consonant, so it becomes 학생이에요.'),Q('After introducing yourself, must every sentence begin with 저는?','No. You can leave it out when the topic remains clear.')]),
B('correct-an-identity','Correct the assumption without changing the topic',
'''You learned 안 for an ordinary action. To say that someone is not a student, use a different identifying pattern: 학생이 아니에요. 아니에요 means is not or am not with a noun. The little link before it is 이 after a consonant and 가 after a vowel. Compare 학생이 아니에요 with 친구가 아니에요.
This is a useful limit to the previous lesson’s rule. You cannot make every Korean sentence negative just by placing 안 somewhere. First ask what kind of thought you are building. An action such as drinking can use 안 마셔요. A noun identity such as student uses 학생이 아니에요. The choice follows the job of the sentence, not the English word not alone.
After correcting an assumption, add the actual information. If someone thinks you are a student but you are an office worker, give both parts. If a person is your colleague rather than your friend, correct the relationship and name the right one. You are helping the other person update their understanding, not merely refusing their question.''',
['not-student','not-friend'],['not-worker','not-colleague','student-contrast','colleague-contrast'],
'Listen for what is being identified. A role, a relationship, and a language are all nouns here, so the same identifying pattern can work across them. Keep the positive and negative patterns connected by their shared job.',
[Q('Would the action negative alone make the noun student into I am not a student?','No. Use the noun pattern 학생이 아니에요.'),Q('Which link comes before 아니에요 after the vowel-ending noun 친구?','Use 가: 친구가 아니에요.'),Q('What can you add after correcting an incorrect role?','State the correct role, so the listener has useful new information.')]),
B('introduce-and-return','Ask who, ask what, and hand the turn back',
'''Use the same identifying endings in questions. 누구 means who, so 누구예요? asks who a person is. 뭐 means what, so 이거 뭐예요? asks what this thing is. These are different missing pieces. Choose who for a person’s identity and what for a thing or category.
이름이 뭐예요? asks the other person’s name. You can answer with your name directly or use 제 이름은, my name. 제 means my. Notice that the answer does not have to copy every word in the question. Your name with the identifying ending is enough in an introduction.
A short follow-up can make this reciprocal. After you answer a peer named Minsu, 민수 씨는요? means and you, Minsu? It carries the previous question back to that person. The name and 씨 politely address a peer here; do not attach 씨 to your own name in your introduction. You do not need to rebuild the whole original question when both people know which question is being passed back.''',
['name-question','who-question','hand-back'],['my-name','student-question','worker-question','what-this','colleague-question'],
'Give an answer, then create an opening for the other person. The short and-you question works because it relies on shared context. If the topic has changed, use a complete question instead of expecting the other person to guess what you mean.',
[Q('Which question word asks for a person’s identity?','누구 means who.'),Q('Why can an introduction omit my name is and simply use a name plus the identifying ending?','The question already makes the missing information clear.'),Q('What question does and you refer to?','It refers back to the question that was just asked. Keep the topic clear.')]),
],
[T('learn-transfer','learn','learn-want','Today’s main lesson identifies people with nouns. For this new action, bring back the wanting pattern from lesson one. Keep the new verb stem and attach that earlier ending.','You are getting acquainted with someone. Build: I want to learn.',pattern='want',form='배우고 싶어요'),
 T('meet-transfer','meet','meet-want','You have used this verb for an ordinary action. This time make a wanting sentence. Start again from the stem, rather than attaching wanting to the already finished polite form.','Your new acquaintance mentions someone interesting. Build: I want to meet them.',pattern='want',form='만나고 싶어요')],
LL('''
name-question|name-jisu|Your practice name is Jisu. Listen and introduce yourself.
student-question|student-contrast|You are an office worker, not a student. Correct the assumption and give your role.
who-question|colleague|The person being discussed is your colleague. Identify them.
friend-question|colleague-contrast|The person is a colleague rather than a friend. Clarify the relationship.
worker-question|student|You are taking the role of a student. Give that role.
what-this|this-korean|The text being shown is Korean. Identify it.
colleague-question|not-colleague|The person is not your colleague. Give a clear negative answer.
hand-back|worker|Take the role of Minsu. Jisu has said they are a student and asks about you. You are an office worker.
'''),
[D('Meet someone through a friend','You meet someone new. Use Jisu as your practice name and office worker as your role.',
 ['name-minsu','name-jisu','student-question','student-contrast','really','hand-back','student','really']),
 D('Introduce another person','An acquaintance asks about your colleague, then shows you a text in Korean. Take the second part.',
 ['who-question','colleague','friend-question','colleague-contrast','what-this','korean-book','learn-korean','really'])],
['name-minsu','not-student','colleague','name-question','student-contrast','this-english','not-english','hand-back','learn-korean','meet-friend','who-question','worker','not-colleague','this-korean','friend-question','colleague-contrast'],
['learn-korean','meet-friend','name-question','hand-back','student-contrast','colleague-contrast','this-korean','who-question'],
'Introduce yourself with a name and one role. Ask the other person’s name or role, listen to the answer, and hand a question back. Keep noun identity separate from the verb patterns you already know.',
['Noun identity is not formed by adding the action verb 하다.','씨 is used with the peer’s name in this scenario, not with the learner’s own introduction.']
))

UNITS.append(U(
5,'Put your day in a place','Say where you go, where an activity happens, and where you live; ask a friend about their day in return.',
'location','place + 에 for destination/location; place + 에서 for an activity',['present','identity','want'],
[V('go','가다','go','가'),V('study','공부하다','study','공부하'),V('work','일하다','work','일하'),
 V('live','살다','live','살'),V('read','읽다','read','읽'),V('drink','마시다','drink','마시'),
 V('chat','이야기하다','talk / chat','이야기하'),V('practise','연습하다','practise','연습하')],
[W('home','집','home'),W('office','회사','workplace / company'),W('park','공원','park'),
 W('cafe','카페','café'),W('library','도서관','library'),W('seoul','서울','Seoul'),
 W('where','어디','where'),W('here','여기','here'),W('there','거기','there'),
 W('school','학교','school'),W('book-object','책을','a book, marked as the object'),
 W('coffee-object','커피를','coffee, marked as the object'),W('at-home-topic','집에서는','as for at home')],
RR('location','''
home-go|집에 가요.|I go home.|Say that you are going home.|go
park-go|공원에 가요.|I go to the park.|Say that you go to the park.|go
cafe-go|카페에 가요.|I go to the café.|Say that you go to the café.|go
library-go|도서관에 가요.|I go to the library.|Say that you go to the library.|go
where-go|어디에 가요?|Where are you going?|Ask where your friend is going.|go
home-study|집에서 공부해요.|I study at home.|Say that you study at home.|study
library-study|도서관에서 공부해요.|I study at the library.|Say that you study at the library.|study
office-work|회사에서 일해요.|I work at the workplace.|Say that you work at your workplace.|work
home-work|집에서 일해요.|I work from home.|Say that you work from home.|work
where-study|어디에서 공부해요?|Where do you study?|Ask where your friend studies.|study
where-work|어디에서 일해요?|Where do you work?|Ask where your friend works.|work
seoul-live|서울에 살아요.|I live in Seoul.|Say that you live in Seoul.|live
here-live|여기에 살아요.|I live here.|Say that you live here.|live
where-live|어디에 살아요?|Where do you live?|Ask where your friend lives.|live
library-read|도서관에서 책을 읽어요.|I read a book at the library.|Say that you read a book at the library.|read
cafe-coffee|카페에서 커피를 마셔요.|I drink coffee at the café.|Say that you drink coffee at the café.|drink
home-read|집에서 책을 읽어요.|I read a book at home.|Say that you read a book at home.|read
where-coffee|어디에서 커피 마셔요?|Where do you drink coffee?|Ask where your friend drinks coffee.|drink
where-read|어디에서 책 읽어요?|Where do you read books?|Ask where your friend reads books.|read
home-negative|집에서는 공부 안 해요.|I do not study at home.|Make a contrast: at home you do not study.|study
where-question|어디예요?|Where is it?|Ask where the place just mentioned is.
here|여기예요.|It is here.|Point out that the place is here.
there|거기예요.|It is there.|Point out that the place is there.
chat|이야기해요.|I talk / chat.|Build the ordinary polite action for talking or chatting.|chat
practise|연습해요.|I practise.|Build the ordinary polite action for practising.|practise
cafe-chat|카페에서 이야기해요.|I chat at the café.|Say that you chat at the café.|chat
home-practise|집에서 연습해요.|I practise at home.|Say that you practise at home.|practise
where-practise|어디에서 연습해요?|Where do you practise?|Ask where your friend practises.|practise
home-want|집에 가고 싶어요.|I want to go home.|Say you want to go home.|go
park-together|같이 공원에 가요.|We go to the park together.|Say you go to the park together.|go
really|정말요?|Really?|React with interest.
me-too|저도요.|Me too.|Say that the same is true for you.
'''),
[
B('a-destination','Attach the place to the job it does',
'''A place name alone does not tell the listener how it belongs in a sentence. 집 is home. 집에 가요 says you go home. The small piece 에 marks the destination with this going verb. Keep it attached to the place, and then use the ordinary action form you already know.
Change the destination while keeping the relationship. 공원에 가요 goes to the park. 카페에 가요 goes to the café. The ending on the action does not change because the destination changes. You are building a place unit and an action unit, then putting them together in a useful order.
어디 means where. To ask for the destination, put the question word into the place slot and keep its marker: 어디에 가요? The person answering supplies the place. You can also combine this destination with the wanting pattern from lesson one. 집에 가고 싶어요 means you want to go home. The place relationship and the action ending have separate jobs, so changing one does not erase the other.''',
['home-go','park-go','where-go'],['cafe-go','library-go','home-want','park-together'],
'Think of the marker as information about the place’s job. It is not a separate English word that always has one translation. In these examples it marks where you are heading. Another use of the same marker will locate where you live.',
[Q('In going home, which piece marks home as the destination?','에 attaches to 집: 집에 가요.'),Q('If you want to go rather than simply go, does the destination marker disappear?','No. Keep 집에 and change the action ending to 가고 싶어요.'),Q('Where does the question word go when you ask for the destination?','It takes the place slot: 어디에 가요?')]),
B('the-scene-of-an-action','Distinguish going there from doing something there',
'''Going to a library is different from studying at a library. For the place where an activity happens, use 에서. Compare 도서관에 가요 with 도서관에서 공부해요. In the first thought the library is your destination. In the second it is the setting of the studying. The two markers help your listener know which relationship you mean.
The same distinction works in ordinary conversations about your day. 집에서 일해요 says you work from home. 회사에서 일해요 says you work at your workplace. Ask 어디에서 일해요? to invite the other person to supply the setting. The work verb 일하다 follows the doing-verb change you know: 일해요.
A longer thought can also name the object of an action. 책을 names a book as what you read; 커피를 names coffee as what you drink. The object marker is 을 after a consonant and 를 after a vowel. These markers are often omitted in a short casual-sized sentence, as in earlier lessons, but they help make the roles clear when a thought contains a place and an object. Keep the place marker and object marker with their own nouns.''',
['library-study','home-work','library-read'],['home-study','office-work','cafe-coffee','home-read','where-study'],
'Check the roles before choosing the markers. Where the activity happens is one role; what you read or drink is another. You can now change the setting or the object independently while keeping the familiar action form.',
[Q('Does the library mark a destination or an activity setting in 도서관에서 공부해요?','It marks the setting where studying happens, so the marker is 에서.'),Q('Is the book the place of the reading or the thing being read?','It is the object, so 책을 marks what is being read.'),Q('If you change from working at the workplace to working from home, which main piece changes?','Change the place. Keep the activity-setting marker and the working action.')]),
B('home-and-follow-ups','Locate a life, then ask about a day',
'''With 살다, live, use 에 for the place where someone lives: 서울에 살아요. Do not automatically add 에서 to every sentence that contains a verb. The meaning of the verb and the relationship matter. Here you are locating someone’s home, not describing the setting of an action such as studying or drinking.
You can ask 어디에 살아요? and then follow the answer with a more specific activity question. Someone may live in Seoul, study at a library, and work from home. Those are compatible answers, not competing locations. Listen to whether the other person is telling you a home, destination, or activity setting.
여기 and 거기 mean here and there. They help you avoid repeating a place name when it is clear. A short 어디예요? asks where a mentioned place is. You already know the identifying ending from introductions. It can locate the place in this context. Keep your follow-up anchored to what your friend has just mentioned, rather than asking a memorised list of unrelated where questions.''',
['seoul-live','where-live','where-question'],['here-live','where-work','where-coffee','where-read','home-negative'],
'You now have more than a location phrase. You can ask where someone lives, hear the answer, and ask where they do an activity. Reuse the right relationship each time, and let the answer determine your next question.',
[Q('Which marker goes with the home location in 서울에 살아요?','에. Living in a place is the location relationship taught here.'),Q('Can someone live in Seoul and study at a library without contradicting themselves?','Yes. One answer gives their home location; the other gives an activity setting.'),Q('When is the shorter question 어디예요? useful?','When a place has just been mentioned and you are asking where that place is.')]),
],
[T('chat-transfer','chat','chat','Bring back the ordinary action change for the doing verb. This longer dictionary verb ends with the same doing stem, so use the familiar short polite action form.','Build the ordinary action: I chat.',pattern='present',form='이야기해요'),
 T('practise-transfer','practise','practise','This is another activity using the doing verb. Keep the activity part and make the ordinary polite action in the way you already know.','Build: I practise.',pattern='present',form='연습해요')],
LL('''
where-go|library-go|You are going to the library. Listen and give the destination.
where-study|library-study|You study at the library. Answer with the activity setting.
where-work|home-work|You work from home. Listen and say where.
where-live|seoul-live|You live in Seoul. Use the home-location pattern.
where-coffee|cafe-coffee|You drink coffee at a café. Answer with the activity setting.
where-read|home-read|You read at home. Give the place and activity.
where-practise|home-practise|You practise at home. Answer the question.
where-question|here|Your friend asks where the place you mentioned is. It is right here.
'''),
[D('Where your day happens','A new colleague asks about your home and work. Take the second part.',
 ['where-live','seoul-live','where-work','home-work','really','where-study','library-study','me-too']),
 D('Find a place to talk','A friend asks about your destination and activities. Continue the exchange.',
 ['where-go','cafe-go','where-coffee','cafe-coffee','where-question','here','where-practise','home-practise'])],
['home-go','home-study','seoul-live','where-work','library-read','cafe-coffee','where-live','home-negative','cafe-chat','home-practise','where-practise','home-want','park-together','where-go','office-work','home-read'],
['cafe-chat','home-practise','where-live','home-work','library-read','where-go','home-want','where-study'],
'Tell a friend one place you go, one place where you do an activity, and where you live. Then ask a relevant where question about their day. Choose the marker by the place’s role, not by an English preposition alone.',
['에 and 에서 have additional uses; this lesson teaches destination/home location versus activity setting only.']
))

UNITS.append(U(
6,'Talk about activities you enjoy','Turn an action into an activity you can like, ask about a friend’s interests, and follow up on a shared preference.',
'enjoy','verb stem + 는 걸 좋아해요',['present','negative','location'],
[V('read','읽다','read','읽'),V('drink','마시다','drink','마시'),V('exercise','운동하다','exercise','운동하'),
 V('listen','듣다','listen','듣','Before the ending used in this lesson, keep the stem 듣. A different joining change will be introduced when it is needed.'),
 V('cook','요리하다','cook','요리하'),V('draw','그리다','draw','그리')],
[W('music','음악','music'),W('kind','어떤','what kind of / which'),W('novel','소설','novel'),
 W('alone','혼자','alone'),W('also','저도','I also'),W('not-much','별로','not very much, with a negative'),
 W('listen-object','음악을','music, marked as the object'),W('reading-object','책을','a book, marked as the object'),
 W('activity','것','thing / the fact or activity being described'),W('pop','팝 음악','pop music')],
RR('enjoy','''
read-like|읽는 걸 좋아해요.|I like reading.|Say that you like reading.|read
coffee-like|커피 마시는 걸 좋아해요.|I like drinking coffee.|Say that you like drinking coffee.|drink
exercise-like|운동하는 걸 좋아해요.|I like exercising.|Say that you like exercising.|exercise
music-like|음악 듣는 걸 좋아해요.|I like listening to music.|listen
book-like|책 읽는 걸 좋아해요.|I like reading books.|Say that you like reading books.|read
novel-like|소설 읽는 걸 좋아해요.|I like reading novels.|Say that you like reading novels.|read
alone-read|혼자 책 읽는 걸 좋아해요.|I like reading books alone.|Say that you like reading books alone.|read
together-exercise|같이 운동하는 걸 좋아해요.|I like exercising together.|Say that you like exercising with someone.|exercise
home-music|집에서 음악 듣는 걸 좋아해요.|I like listening to music at home.|Say that you like listening to music at home.|listen
morning-coffee|아침에 커피 마시는 걸 좋아해요.|I like drinking coffee in the morning.|Say that you like drinking coffee in the morning.|drink
not-exercise|운동하는 걸 안 좋아해요.|I do not like exercising.|Say that exercising is not an activity you like.|exercise
not-much-coffee|커피 마시는 걸 별로 안 좋아해요.|I do not like drinking coffee very much.|Soften the degree: you do not like drinking coffee very much.|drink
read-question|책 읽는 걸 좋아해요?|Do you like reading books?|Ask whether your friend likes reading books.|read
music-question|음악 듣는 걸 좋아해요?|Do you like listening to music?|Ask whether your friend likes listening to music.|listen
exercise-question|운동하는 걸 좋아해요?|Do you like exercising?|Ask whether your friend likes exercising.|exercise
what-like|뭐 하는 걸 좋아해요?|What do you like doing?|Ask your friend what they like doing.
what-read|어떤 책을 읽어요?|What kind of books do you read?|Follow up by asking what kind of books your friend reads.|read
what-music|어떤 음악을 들어요?|What kind of music do you listen to?|Ask what kind of music your friend listens to.|listen
pop|팝 음악을 들어요.|I listen to pop music.|Answer that you listen to pop music.|listen
novels|소설을 읽어요.|I read novels.|Answer that you read novels.|read
where-read|어디에서 책 읽어요?|Where do you read books?|Ask where your friend reads books.|read
home-read|집에서 책을 읽어요.|I read at home.|Say that you read at home.|read
cook-like|요리하는 걸 좋아해요.|I like cooking.|Say that you like cooking.|cook
draw-like|그리는 걸 좋아해요.|I like drawing.|Say that you like drawing.|draw
home-cook|집에서 요리하는 걸 좋아해요.|I like cooking at home.|Say that you like cooking at home.|cook
alone-draw|혼자 그리는 걸 좋아해요.|I like drawing alone.|Say that you like drawing alone.|draw
cook-question|요리하는 걸 좋아해요?|Do you like cooking?|Ask whether your friend likes cooking.|cook
also-read|저도 책 읽는 걸 좋아해요.|I like reading books too.|Say you share your friend’s liking for reading books.|read
me-too|저도요.|Me too.|Say that you share the preference.
really|정말요?|Really?|React with interest.
'''),
[
B('an-activity-slot','Turn doing into an activity you can like',
'''You can already say you like coffee. To talk about liking an activity, you need to make the action fit the thing-you-like slot. Keep the verb stem and add 는 걸. Then add 좋아해요. With 읽다, read, you get 읽는 걸 좋아해요, I like reading. The new piece packages the action as an activity, so you can talk about it.
걸 is a common spoken contraction of 것을. 것 supplies the idea of a thing or activity, and the object marker makes that activity what you like. You do not need the whole family of noun-describing endings yet. Use this one reusable activity pattern and keep its job clear: it lets you put an action where a thing can be liked.
The ending goes straight after the stems you are using today. 읽 takes 는 even though it ends in a consonant. 마시 also takes 는. Do not borrow the extra vowel from a different pattern. When the stem is 운동하, the activity becomes 운동하는 걸. Listen to the complete models, then build a preference by choosing an action and wrapping it in the same activity slot.''',
['read-like','coffee-like','exercise-like'],['book-like','novel-like','alone-read','together-exercise'],
'This is more flexible than a phrase for one hobby. You can name a new action, keep its stem, and turn it into the activity you like. The ending on like stays the same while the activity inside the sentence changes.',
[Q('What job does 는 걸 do before like?','It packages the action as an activity that can be the thing you like.'),Q('Do the consonant-ending and vowel-ending stems here need different versions of 는?','No. The stems used here both take 는 directly.'),Q('If you change reading to exercising, do you replace the whole sentence?','No. Change the action stem and keep the activity pattern and like.')]),
B('context-and-scope','Say what you like doing, where, and with whom',
'''An activity can contain more information than one verb. You might like reading books alone, listening to music at home, or exercising together. Build the inside thought first, keeping the object, place, or company before the action. Then put the activity ending on that action and say you like it.
For listening, the dictionary form is 듣다. Before 는, keep 듣: 듣는 걸. You will also hear 들어요 when the same verb takes the ordinary polite action ending. This is a lexical joining change of this verb, not a new meaning. Keep the two contexts connected: 듣는 걸 packages listening as an activity, while 들어요 states the action. We will supply the joining form when a verb has a change like this rather than ask you to guess.
To say you do not like an activity, put the negative with liking: 읽는 걸 안 좋아해요. You are not saying that you enjoy not reading. The place of the negative tells you which action is being negated. 별로 with the negative means not very much, so it lets you state a milder preference while still being clear.''',
['music-like','home-music','not-exercise'],['morning-coffee','not-much-coffee','home-read','also-read'],
'Before speaking, decide whether the negative belongs to the activity or to liking. Today’s examples deny that you like the activity. The added place or company stays inside the activity you are talking about.',
[Q('Why is the negative next to like when you mean I do not like reading?','Because liking is what you are denying, not the act of reading inside the activity.'),Q('Does 듣는 걸 use the same joining change as 들어요?','No. Before 는 keep 듣. Before the ordinary polite action ending this verb changes to 들어요.'),Q('Where does at home belong when you describe the activity of listening to music at home?','It belongs before the listening action, inside the activity you like.')]),
B('a-real-interest','Ask a question the answer makes possible',
'''A broad question such as 뭐 하는 걸 좋아해요? lets a friend choose an activity. After they answer, use the answer to make a narrower question. If they like reading, 어떤 책을 읽어요? asks what kind of books they read. 어떤 means what kind of or which, and it comes before the noun you are asking about.
If they like music, ask 어떤 음악을 들어요? The ordinary listening form is 들어요, which you have just heard. Your reply might name a kind of music instead of repeating the whole longer activity sentence. That is normal conversation: once the topic is established, a short relevant answer can do the work.
When you share an interest, say 저도요 or give a full related thought with 저도, I also. Sharing a preference is useful information, but do not stop there every time. Ask where the activity happens, what kind of books or music they choose, or whether they like doing it alone or together. You already have several of those pieces. Use them to make the other person’s answer matter.''',
['what-like','what-read','what-music'],['read-question','music-question','exercise-question','where-read','pop'],
'Build one follow-up from the content of the answer. If your friend says music, do not ask what kind of book they read unless you are deliberately changing the topic. Relevance is a conversation skill you can practise with the same small set of grammar.',
[Q('What new information does 어떤 ask for before books or music?','It asks which kind, rather than asking whether the activity happens at all.'),Q('Must an answer repeat the entire activity-liking pattern every time?','No. Once the topic is clear, a shorter relevant answer can be natural.'),Q('Your friend says they like reading. What earlier question pattern can you reuse for a follow-up?','Ask where they read, or use 어떤 to ask what kind of books.')]),
],
[T('cook-transfer','cook','cook-like','Here is a new activity. Keep its stem, attach the activity piece, and make that activity the thing you like. The stem ends with the familiar doing verb.','Build: I like cooking.',form='요리하는 걸 좋아해요'),
 T('draw-transfer','draw','draw-like','Keep the new stem and attach the same activity piece directly. This pattern does not ask for the ordinary polite action form first.','Build: I like drawing.',form='그리는 걸 좋아해요')],
LL('''
read-question|book-like|You like reading books. Give that preference.
what-read|novels|Your friend follows up about reading. You read novels.
music-question|music-like|You enjoy listening to music. Give a full activity preference.
what-music|pop|The kind you listen to is pop music. Answer the follow-up.
exercise-question|not-exercise|You do not like exercising. Give an honest negative preference.
where-read|home-read|You read at home. Answer with the place.
what-like|home-cook|Your preferred activity is cooking at home. Tell your friend.
cook-question|home-cook|You enjoy cooking, particularly at home. Give that preference.
'''),
[D('Find a shared interest','Two friends discover that they both like books. Take the second person’s turns.',
 ['what-like','book-like','what-read','novels','also-read','where-read','home-read','me-too']),
 D('Let the answer guide you','A colleague asks about your interests. Respond and ask a relevant question about theirs.',
 ['music-question','music-like','what-music','pop','cook-question','home-cook','book-like','what-read'])],
['book-like','what-read','not-exercise','home-music','music-question','alone-read','morning-coffee','together-exercise','home-cook','alone-draw','cook-question','what-like','novels','pop','not-much-coffee','also-read'],
['home-cook','alone-draw','what-like','what-read','home-music','not-exercise','also-read','music-question'],
'Ask what a friend likes doing. Make one follow-up from the answer, then share a related activity of your own. Reuse the activity slot with another verb instead of searching for a memorised hobby sentence.',
['는 걸 is introduced as a reusable activity slot here; the broader noun-modifier system comes later.','The lexical joining change 듣다 → 들어요 is supplied explicitly; 듣는 remains unchanged before 는.']
))

# Noun/place lessons bring an earlier verb pattern back for genuine verb transfer.
UNITS[3]['refs'].append(R('known-want','가고 싶어요.','I want to go.',
    'Bring back the earlier pattern: say you want to go.',pattern='want'))
UNITS[3]['blocks'][2]['models'].append('known-want')
for r in UNITS[3]['refs']:
    if r['id'] in ['learn-want','meet-want','learn-korean','meet-friend']:
        r['pattern']='want'
for r in UNITS[4]['refs']:
    if r['id'] in ['home-go','chat','practise','cafe-chat','home-practise','where-practise']:
        r['pattern']='present'

# Extra turns make the conversations follow the answer instead of changing topics.
UNITS[1]['refs'] += [
 R('daily-exercise-question','매일 운동해요?','Do you exercise every day?','Follow up by asking whether your friend exercises every day.','do','present'),
 R('daily-exercise','매일 운동해요.','I exercise every day.','Say that you exercise every day.','do','present'),
]
UNITS[2]['refs'] += [
 R('instead-do-question','대신 뭐 해요?','What do you do instead?','Ask what your friend does instead.','do','negative'),
 R('exercise-positive','운동해요.','I exercise.','Give your alternative activity: exercise.','do','present'),
 R('often-exercise-question','자주 운동해요?','Do you exercise often?','Ask how often your friend exercises.','do','present'),
 R('not-often-exercise','자주 운동 안 해요.','I do not exercise often.','Say that you do not exercise often.','do','negative'),
]
UNITS[3]['refs'].append(R('korean-book','한국어 책이에요.','It is a Korean-language book.','Identify the book as a Korean-language book.',pattern='identity'))

UNITS.append(U(
7,'Keep the conversation understandable','Ask for repetition, a slower pace, or help with a message by building requests from familiar action forms.',
'request','아/어 joining form + 주세요',['present','location','identity'],
[V('speak','말하다','say / speak','말하'),V('read','읽다','read','읽'),
 V('wait','기다리다','wait','기다리','The ordinary polite form is 기다려요.'),
 V('do','하다','do','하'),V('check','확인하다','check','확인하'),
 V('write','쓰다','write','쓰','Before the vowel-joining pattern in this lesson, this verb changes its joining form to 써. Keep that supplied joining form for the new request.')],
[W('again','다시','again'),W('slowly','천천히','slowly'),W('briefly','잠시','a moment'),
 W('softener','좀','a little / a request softener'),W('meaning','뜻','meaning'),
 W('which','무슨','what kind of / what, before a noun'),W('how','어떻게','how'),
 W('in-korean','한국어로','in Korean'),W('message','메시지','message'),
 W('understood','알겠어요.','I understand / okay'),W('name','이름','name')],
RR('request','''
speak|말해 주세요.|Please say it / speak.|Ask the person to speak or say it.|speak
read|읽어 주세요.|Please read it.|Ask your friend to read it.|read
wait|기다려 주세요.|Please wait.|Ask your friend to wait.|wait
do|해 주세요.|Please do it.|Ask the person to do the agreed action.|do
again|다시 말해 주세요.|Please say it again.|You missed the last sentence. Ask for it again.|speak
slow|천천히 말해 주세요.|Please speak slowly.|The pace is too fast. Ask the person to speak slowly.|speak
soft-again|다시 좀 말해 주세요.|Please say it again.|Make a softened request to hear it again.|speak
read-again|다시 읽어 주세요.|Please read it again.|Ask your friend to read the line again.|read
read-message|메시지 읽어 주세요.|Please read the message.|Ask your friend to read the message.|read
wait-moment|잠시 기다려 주세요.|Please wait a moment.|You need a moment to finish. Ask your friend to wait.|wait
slow-again|다시 천천히 말해 주세요.|Please say it again slowly.|Ask both for a repeat and for a slower pace.|speak
meaning|무슨 뜻이에요?|What does it mean?|You heard the sound but do not know its meaning. Ask what it means.
how-say|한국어로 어떻게 말해요?|How do you say it in Korean?|Ask how to say the thing being discussed in Korean.|speak
this-how|이거 한국어로 어떻게 말해요?|How do you say this in Korean?|Point to the thing and ask how to say it in Korean.|speak
slow-echo|천천히요?|Slowly?|Check that your friend wants you to speak slowly.
friend-echo|친구요?|A friend?|Check that the person said a friend.
meet-today|오늘 친구 만나요.|I am meeting a friend today.|Say you are meeting a friend today.
yes-friend|네, 친구 만나요.|Yes, I am meeting a friend.|Confirm that you said a friend.
understood|알겠어요.|I understand.|Acknowledge the request.
thanks|고마워요.|Thank you.|Thank your friend for helping.
what-practise|뭐 연습해요?|What are you practising?|Ask what your friend is practising.
practise-korean|한국어 연습해요.|I am practising Korean.|Say that you are practising Korean.
message|메시지예요.|It is a message.|Identify the thing as a message.
what-this|이거 뭐예요?|What is this?|Ask what the thing is.
name-question|이름이 뭐예요?|What is your name?|Ask the person’s name.
name|지수예요.|I am Jisu.|Give the practice name Jisu.
name-echo|지수요?|Jisu?|Check that you heard the name Jisu.
check|확인해 주세요.|Please check.|Ask someone to check.|check
write|써 주세요.|Please write it.|Ask someone to write it.|write
check-message|메시지 확인해 주세요.|Please check the message.|Ask your friend to check the message.|check
write-name|이름 써 주세요.|Please write the name.|Ask your friend to write the name.|write
check-again|다시 확인해 주세요.|Please check again.|Ask the person to check again.|check
'''),
[
B('a-request-from-an-action','Ask someone to do the action for you',
'''You know how to state an action politely. To request that action for you, keep its joining form and add 주세요. A useful route from the form you already know is to remove the final 요 and add 주세요. 말해요 becomes 말해 주세요. You are not putting an English-style please anywhere in the sentence; you are building a request around the action.
The same route works with 읽어요: keep 읽어 and add 주세요. 기다려요 gives 기다려 주세요. The verb’s joining change has already happened, so preserve it. Do not go back to the dictionary form and attach 주세요 directly after 다. Start from the stem and its joining form, or use the known polite form as a bridge.
These requests are practical ways to ask a friend or colleague for help. The action is something the other person does. The model is not a statement about what you yourself are doing. Think about who needs to act before you choose between an ordinary action sentence and a request. Then keep the action clear and use a normal, unhurried voice.''',
['speak','read','wait'],['again','read-again','wait-moment','do'],
'An existing spoken form can help you build another pattern, but keep the source stem in view. That is why the same action remains recognisable in 말하다, 말해요, and 말해 주세요.',
[Q('What do you keep from 말해요 before adding 주세요?','Keep 말해. The request is 말해 주세요.'),Q('Should the dictionary ending remain in the new request?','No. Do not keep 다. Use the verb’s joining form.'),Q('Who performs the action in the request taught here?','The person you are asking performs the action for you.')]),
B('repair-the-problem','Choose a request that fixes the actual difficulty',
'''A request is most useful when it solves the problem you have. 다시 means again. If you missed the sentence, ask for it again. 천천히 means slowly. If the speed prevented you from following, ask for a slower pace. Those words change how the speaking action should happen; they do not replace the request ending.
You can combine them when both are needed: 다시 천천히 말해 주세요. If the difficulty is understanding a written message, choose the reading action instead. 메시지 읽어 주세요 asks the person to read the message. Keeping the object with the action makes your request specific.
좀 can soften a small request. It often means a little, but in a request it need not specify a measurable amount. Use it naturally with the request rather than treating it as a compulsory translation of please. You can also make a request easier to answer by keeping it modest and concrete: repeat this line, wait a moment, or read this message. The sentence pattern is reusable across those situations.''',
['slow','soft-again','read-message'],['slow-again','read-again','wait-moment','again'],
'First diagnose the communication problem. Do you need another hearing, a slower pace, a meaning, or a different action? The same grammar is useful only if you choose the action that helps the conversation continue.',
[Q('If you heard the sentence but the speed was too fast, which word targets that problem?','천천히 means slowly.'),Q('When you change speaking to reading a message, does the request ending change its basic job?','No. It still asks the other person to perform the action for you.'),Q('Does 좀 always ask for a measured small quantity?','No. In a request it can soften the request without specifying an amount.')]),
B('check-what-you-heard','Clarification is part of a conversation',
'''If you heard a word but do not know what it means, repeating it louder may not help. 무슨 뜻이에요? asks what it means. 뜻 is meaning, and the identifying ending is the one you already used after a consonant-ending noun. 무슨 asks what kind of or what before this noun. Choose this question when meaning, rather than hearing, is the missing piece.
어떻게 means how. 한국어로 어떻게 말해요? asks how to say something in Korean. You know the speaking action; the new question word asks for a way to express the thought. 한국어로 is the language piece, in Korean. Use the question to obtain a word you need, then try it in a sentence you can already build.
Sometimes a tiny echo is enough to check your hearing. 친구요? means a friend? in this context. Repeat the key word with 요 and a questioning voice. 천천히요? can check a request for a slower pace. This is not a full new grammar system: it is a short conversational check that relies on the turn you just heard. After the other person confirms, acknowledge it and move the conversation forward.''',
['meaning','how-say','friend-echo'],['this-how','slow-echo','meaning','soft-again'],
'A repair is successful when both people can continue. You can repeat the key word, ask for its meaning, or request a more useful version of the sentence. Do not feel that needing clarification means the conversation has failed.',
[Q('Which question asks for meaning rather than another hearing?','무슨 뜻이에요? asks what it means.'),Q('What missing information does 어떻게 ask for in the language question?','It asks how to express or say the thought.'),Q('Why can a short echo such as 친구요? work?','The previous turn supplies the context; you are checking one key piece you heard.')]),
],
[T('check-transfer','check','check','This new action uses the doing verb. Make its familiar joining form, then add the request piece. Do not keep the dictionary ending.','A friend can help verify something. Build: Please check.',form='확인해 주세요'),
 T('write-transfer','write','write','You were given this verb’s special joining form. Keep that form and add the same request piece. The special joining change does not create a new request meaning.','You need the word in writing. Build: Please write it.',form='써 주세요')],
LL('''
meet-today|again|You missed the person’s sentence. Listen, then ask them to say it again.
meet-today|slow|This time the speed is the difficulty. Ask for slower speech.
slow-echo|slow|Your friend checks whether you mean slowly. Repeat the full request to make it clear.
friend-echo|yes-friend|Your friend checks the word friend. Confirm that you are meeting a friend.
what-practise|practise-korean|You are practising Korean. Answer the question.
what-this|message|The thing being shown is a message. Identify it.
name-question|name|Your practice name is Jisu. Answer the question.
understood|thanks|Your friend acknowledges your request and helps. Thank them.
'''),
[D('Repair and continue','A friend tells you about today. Practise asking for a repeat and checking the key word.',
 ['meet-today','again','meet-today','slow','meet-today','friend-echo','yes-friend','thanks']),
 D('Make a message clear','You and a friend are preparing a message together. Give your name and ask for it to be written.',
 ['what-this','message','name-question','name','name-echo','write-name','understood','thanks'])],
['again','slow','read-message','wait-moment','meaning','this-how','friend-echo','soft-again','check-message','write-name','check-again','slow-again','read-again','name-echo','how-say','thanks'],
['write-name','check-message','meaning','slow-again','this-how','read-message','wait-moment','friend-echo'],
'In your next conversation, repair one difficulty precisely. Ask for a repeat, a slower pace, or the meaning, and then use the answer to continue. Try building the same request with another action you know.',
['A request with 주세요 is built from the verb’s joining form, not its dictionary ending.','The special joining form 써 is supplied before transfer; the complete request is withheld until the attempt.']
))

UNITS.append(U(
8,'Make a plan together','Suggest an activity, negotiate when to meet, and build a new suggestion from a verb you have just heard.',
'suggest','vowel stem + ㄹ까요; consonant stem + 을까요',['present','want','location'],
[V('go','가다','go','가'),V('eat','먹다','eat','먹'),V('do','하다','do','하'),
 V('meet','만나다','meet','만나'),V('drink','마시다','drink','마시'),
 V('sit','앉다','sit','앉'),V('start','시작하다','start','시작하')],
[W('when','언제','when'),W('what-time','몇 시','what time'),W('at-two','두 시에','at two o’clock'),
 W('at-three','세 시에','at three o’clock'),W('afternoon','오후','afternoon'),
 W('then','그럼','then / in that case'),W('good','좋아요.','That sounds good.'),
 W('busy','바빠요.','I am busy.'),W('not-work','안 돼요.','That does not work / it is not possible.'),
 W('okay','괜찮아요.','That is fine.'),W('this-place','여기','here')],
RR('suggest','''
go|갈까요?|Shall we go?|Suggest going together.|go
eat|먹을까요?|Shall we eat?|Suggest eating together.|eat
do|할까요?|Shall we do it?|Suggest doing the activity together.|do
meet|만날까요?|Shall we meet?|Suggest meeting.|meet
drink|마실까요?|Shall we drink?|Suggest having a drink.|drink
together-go|같이 갈까요?|Shall we go together?|Ask whether to go together.|go
lunch|같이 점심 먹을까요?|Shall we have lunch together?|Suggest having lunch together.|eat
coffee|커피 마실까요?|Shall we have coffee?|Suggest having coffee.|drink
exercise|같이 운동할까요?|Shall we exercise together?|Suggest exercising together.|do
park|공원에 갈까요?|Shall we go to the park?|Suggest going to the park.|go
cafe|카페에 갈까요?|Shall we go to the café?|Suggest going to the café.|go
when-meet|언제 만날까요?|When shall we meet?|Ask when to meet.|meet
what-time|몇 시에 만날까요?|What time shall we meet?|Ask what clock time to meet.|meet
at-two|두 시에 만날까요?|Shall we meet at two?|Suggest meeting at two.|meet
at-three|세 시에 만날까요?|Shall we meet at three?|Suggest meeting at three.|meet
tomorrow|내일 만날까요?|Shall we meet tomorrow?|Suggest meeting tomorrow.|meet
where-meet|어디에서 만날까요?|Where shall we meet?|Ask where to meet.|meet
cafe-meet|카페에서 만날까요?|Shall we meet at the café?|Suggest meeting at the café.|meet
then-three|그럼 세 시에 만날까요?|Then shall we meet at three?|Offer three as an alternative time.|meet
today-busy|오늘은 바빠요.|I am busy today.|Explain that you are busy today.
two-no|두 시는 안 돼요.|Two does not work for me.|Say that two does not work for you.
three-okay|세 시는 괜찮아요.|Three is fine.|Say that three works for you.
good|좋아요.|Sounds good.|Accept the suggestion.
sit|앉을까요?|Shall we sit?|Suggest sitting.|sit
start|시작할까요?|Shall we start?|Suggest starting.|start
sit-here|여기에 앉을까요?|Shall we sit here?|Suggest sitting here.|sit
start-now|지금 시작할까요?|Shall we start now?|Suggest starting now.|start
what-do|뭐 할까요?|What shall we do?|Invite your friend to choose an activity.|do
now-no|지금은 안 돼요.|Now does not work.|Say that now does not work.
ready|준비됐어요.|I am ready.|Say that you are ready.
'''),
[
B('offer-a-shared-action','Ask for the other person’s view',
'''Wanting an activity is your preference. A suggestion invites the other person to decide with you. Start from the verb stem and use the suggestion ending. With 가, you hear 갈까요? Shall we go? With 먹, you hear 먹을까요? Shall we eat? These are shared-plan questions in the conversations we are practising.
The form follows the stem’s ending sound. After a vowel, the final syllable gains an l sound before 까요. 가 becomes 갈까요 and 하 becomes 할까요. After an ordinary consonant-ending stem, use 을까요, as in 먹을까요. Listen to the full forms and compare them. You do not need to pronounce the name of a written consonant to build the spoken result.
This is a useful place to choose meaning before form. 가고 싶어요 states that you want to go. 갈까요? asks whether you should go together. Both contain the going action, but they do different jobs in the conversation. Give your friend a chance to accept, suggest another time, or choose a different activity. A suggestion is not already an agreement.''',
['go','eat','do'],['together-go','lunch','exercise','park'],
'The same stem can carry your wish, your ordinary action, or a proposal. Keep those meanings separate. Today you are asking for a shared decision, so leave space for the other person’s reply.',
[Q('What is the difference in conversational job between wanting to go and shall we go?','One states your wish. The other asks the other person to decide with you.'),Q('Why does the eating model have an extra syllable before 까요?','Its stem ends in an ordinary consonant, so it uses 을까요.'),Q('Does asking a suggestion mean the plan is settled?','No. The other person still needs a chance to respond.')]),
B('choose-the-missing-part','Ask when, what time, and where',
'''You can agree on an activity without agreeing on all the details. 언제 means when. 언제 만날까요? asks when to meet. If you need a clock time, use 몇 시: 몇 시에 만날까요? The time marker 에 attaches to that time expression, just as you used it with morning and evening earlier.
두 시에 means at two o’clock; 세 시에 means at three. We are using these two concrete times so you can practise negotiating rather than reciting a number chart. 두 시에 만날까요? proposes two. If that does not work, change the time and keep the meeting action and proposal ending.
The location question reuses your earlier place relationship. Meeting is an activity that happens at a place, so 어디에서 만날까요? asks where the meeting should happen. 카페에서 만날까요? suggests the café as the meeting setting. Going to the café instead uses the destination relationship, 카페에 갈까요? Listen for whether you are choosing a destination or the setting for meeting.''',
['meet','when-meet','where-meet'],['what-time','at-two','at-three','cafe-meet','coffee'],
'Ask for the detail that is actually missing. When can allow a day or a time; what clock time is more specific. Where fills a different slot. You can negotiate one slot at a time without abandoning the whole plan.',
[Q('Which question is more specific about clock time: when or what time?','몇 시 asks specifically for the clock time.'),Q('Why does the café take 에서 when you propose meeting there?','It is the setting where the meeting activity happens.'),Q('If two does not work but three does, what main piece changes?','Change the time. Keep the meeting verb and suggestion pattern.')]),
B('negotiate-kindly','An alternative keeps the plan moving',
'''좋아요 can accept a suggestion: sounds good. If the proposed time does not work, say which time is the problem. 두 시는 안 돼요 makes two the point of contrast. It does not have to reject the whole idea of meeting. 세 시는 괜찮아요 says three is fine.
그럼 means then or in that case. It connects your next suggestion to the reply you just heard. 그럼 세 시에 만날까요? is useful because you have actually listened to the problem and offered a relevant alternative. You are not asking the same question again and hoping for a different answer.
The fixed support phrase 바빠요 means I am busy. Today we use it to explain a constraint, not to launch a separate lesson on every descriptive verb. 오늘은 바빠요 is limited to today. After hearing that, you can ask about tomorrow. Build a short path to agreement: activity, time, place, and confirmation. Once those details are agreed, stop negotiating and move on to another part of the conversation.''',
['two-no','then-three','good'],['tomorrow','three-okay','today-busy','what-do','cafe'],
'The value of the pattern is collaboration. A different answer is information you can use. Choose an alternative that fits the reply, and confirm the agreement instead of repeating isolated proposal sentences.',
[Q('Does two does not work necessarily mean I do not want to meet you?','No. It can reject only that time.'),Q('What does then connect your next suggestion to?','It connects the suggestion to the situation or reply you have just heard.'),Q('Your friend is busy today. Which time change makes a relevant follow-up?','Ask about another day, such as tomorrow, rather than repeating the same proposal for today.')]),
],
[T('sit-transfer','sit','sit','This new stem ends in a consonant. Choose the suggestion version used after an ordinary consonant-ending stem.','You and a friend are choosing whether to sit. Build: Shall we sit?',form='앉을까요'),
 T('start-transfer','start','start','This new action ends with the familiar doing stem. Give that stem the same suggestion form you used for doing an activity.','Your friend is ready for an activity. Build: Shall we start?',form='시작할까요')],
LL('''
what-do|lunch|You want to suggest lunch together. Listen to the open planning question and make that suggestion.
when-meet|tomorrow|Suggest tomorrow as the day to meet.
what-time|at-two|Propose two o’clock.
two-no|then-three|Your friend says two does not work. Propose three instead.
where-meet|cafe-meet|Suggest meeting at the café.
today-busy|tomorrow|Your friend is busy today. Offer tomorrow instead.
three-okay|good|Your friend says three is fine. Accept the agreement.
ready|start-now|Your friend says they are ready. Suggest starting now.
'''),
[D('Find a time that works','Two friends want to meet. Listen to the time constraint and adjust your proposal.',
 ['when-meet','tomorrow','what-time','at-two','two-no','then-three','three-okay','good']),
 D('Settle in and begin','You and a friend have agreed to study together at a café. Choose a seat, then begin.',
 ['where-meet','cafe-meet','good','sit-here','good','start-now','ready','good'])],
['coffee','where-meet','then-three','lunch','cafe','what-time','tomorrow','three-okay','sit-here','start-now','what-do','park','exercise','two-no','cafe-meet','together-go'],
['sit-here','start-now','what-time','then-three','cafe-meet','lunch','tomorrow','what-do'],
'Make a small plan with a friend: suggest an activity, ask for a missing detail, respond to a constraint, and confirm what you agree. Use a new action with the same suggestion pattern.',
['The ending also has speculative-question uses; this lesson deliberately teaches shared proposals.','Stems ending in an l sound and irregular stems need their own joining guidance when introduced.']
))

UNITS.append(U(
9,'Say what is happening now','Describe an action in progress, ask what a friend is doing, and respond without confusing a current activity with a routine.',
'ongoing','verb stem + 고 있어요',['present','location','enjoy'],
[V('read','읽다','read','읽'),V('study','공부하다','study','공부하'),V('wait','기다리다','wait','기다리'),
 V('cook','요리하다','cook','요리하'),V('work','일하다','work','일하'),
 V('prepare','준비하다','prepare','준비하'),V('make','만들다','make','만들')],
[W('right-now','지금','now'),W('still','아직','still / not yet, depending on the sentence'),
 W('dinner','저녁','dinner / evening'),W('at-moment','지금은','as for right now'),
 W('what','뭐','what'),W('who','누구','who'),W('friend-object','친구를','a friend, marked as the object'),
 W('meal','밥','a meal / cooked rice'),W('presentation','발표','presentation'),W('tea','차','tea')],
RR('ongoing','''
read|읽고 있어요.|I am reading.|Say that reading is in progress now.|read
study|공부하고 있어요.|I am studying.|Say that studying is in progress.|study
wait|기다리고 있어요.|I am waiting.|Say that you are waiting now.|wait
cook|요리하고 있어요.|I am cooking.|Say that you are cooking now.|cook
work|일하고 있어요.|I am working.|Say that you are working now.|work
book|책을 읽고 있어요.|I am reading a book.|Say that you are reading a book.|read
korean|한국어를 공부하고 있어요.|I am studying Korean.|Say that you are studying Korean.|study
friend-wait|친구를 기다리고 있어요.|I am waiting for a friend.|Say that you are waiting for a friend.|wait
home-cook|집에서 요리하고 있어요.|I am cooking at home.|Say that you are cooking at home.|cook
home-work|집에서 일하고 있어요.|I am working from home.|Say that you are working from home right now.|work
library-read|도서관에서 책을 읽고 있어요.|I am reading a book at the library.|Describe your current reading activity and place.|read
still-study|아직 공부하고 있어요.|I am still studying.|Say that studying is still in progress.|study
still-wait|아직 기다리고 있어요.|I am still waiting.|Say that you are still waiting.|wait
now-read|지금은 책을 읽고 있어요.|Right now I am reading a book.|Contrast now with another time: you are reading.|read
what-now|지금 뭐 하고 있어요?|What are you doing now?|Ask what your friend is doing now.
what-read|뭐 읽고 있어요?|What are you reading?|Ask what your friend is reading.|read
who-wait|누구를 기다리고 있어요?|Who are you waiting for?|Ask who your friend is waiting for.|wait
where-work|어디에서 일하고 있어요?|Where are you working?|Ask where your friend is working right now.|work
still-question|아직 공부하고 있어요?|Are you still studying?|Check whether your friend is still studying.|study
cook-question|요리하고 있어요?|Are you cooking?|Ask whether your friend is cooking.|cook
routine-read|매일 책을 읽어요.|I read books every day.|State an ordinary daily reading routine.|read
routine-work|보통 회사에서 일해요.|I usually work at my workplace.|Describe your usual workplace.|work
not-now|지금은 안 해요.|I am not doing it right now.|Say that the action is not happening right now.
prepare|준비하고 있어요.|I am preparing.|Say that preparation is in progress.|prepare
make|만들고 있어요.|I am making it.|Say that making something is in progress.|make
prepare-presentation|발표를 준비하고 있어요.|I am preparing a presentation.|Say that you are preparing a presentation.|prepare
make-tea|차를 만들고 있어요.|I am making tea.|Say that you are making tea.|make
what-make|뭐 만들고 있어요?|What are you making?|Ask what your friend is making.|make
wait-request|잠시 기다려 주세요.|Please wait a moment.|Ask your friend to wait a moment.|wait
okay|괜찮아요.|That is fine.|Reassure your friend.
really|정말요?|Really?|React with interest.
'''),
[
B('an-action-underway','Keep the stem and show the action continuing',
'''The ordinary polite form can describe a routine or an action relevant now. To make the in-progress meaning explicit, keep the verb stem and add 고 있어요. 읽다 becomes 읽고 있어요. You are not just naming reading as a habit; you are describing an activity that is underway.
Compare the shape with your first wanting pattern. Both begin after the stem, but the whole endings mean different things. 읽고 싶어요 says you want to read. 읽고 있어요 says you are reading. Listen past the shared first syllable and notice the rest of the pattern. A small sound difference can change your message from a wish to a current action.
The stems in this lesson keep their shape before 고. 공부하 becomes 공부하고 있어요, and 기다리 becomes 기다리고 있어요. Do not first turn the action into 공부해요 or 기다려요 and then add the new pattern. Return to the stem. This is another reason to keep the dictionary form, stem, and spoken result connected rather than memorising each full form separately.''',
['read','study','wait'],['book','korean','friend-wait','cook'],
'Ask yourself whether the activity is something you want, something you do as a routine, or something currently happening. Choose the ending for that meaning. The same action stem can support all three thoughts.',
[Q('What does 고 있어요 add to the action in today’s examples?','It presents the action as ongoing or in progress.'),Q('Does wanting to read mean the same thing as being in the middle of reading?','No. 읽고 싶어요 is wanting; 읽고 있어요 is the ongoing activity.'),Q('Should the ordinary polite action ending remain before 고 있어요?','No. Return to the stem and attach the new pattern there.')]),
B('current-scene','Build the scene around the ongoing action',
'''A current action can have an object and a setting. 친구를 기다리고 있어요 tells you who is being waited for. 집에서 요리하고 있어요 tells you where cooking is happening. Keep the noun roles you have already learned, and change only the ending on the action to show that it is underway.
아직 can mean still in an affirmative ongoing sentence. 아직 기다리고 있어요 says the waiting has continued. That is useful when a friend checks on you. Do not treat 아직 as having the same English translation in every negative sentence; today we use its affirmative still meaning so you can hear one clear relationship.
Contrast a routine with the current scene. 보통 회사에서 일해요 tells you the usual place of work. 지금은 집에서 일하고 있어요 says that right now you are working from home. Both can be true. The time words and the ongoing pattern help the listener understand that you are not contradicting yourself. Build those contrasts around situations that could happen in your own day.''',
['home-cook','home-work','still-wait'],['library-read','still-study','now-read','routine-work'],
'Your sentence can now answer several useful questions at once: what is happening, where, and whether it is still continuing. Add only the details the other person needs, rather than making every answer as long as possible.',
[Q('Which marker identifies the person you are waiting for as the object?','를 in 친구를 marks the person being waited for.'),Q('What does 아직 add to an affirmative waiting-in-progress statement?','It says that the waiting is still continuing.'),Q('Can you usually work at the workplace and be working from home now?','Yes. The routine and the current situation are different time frames.')]),
B('ask-and-answer-now','Let the ongoing action guide a follow-up',
'''지금 뭐 하고 있어요? asks what your friend is doing now. After hearing the answer, choose a narrower question. If they are reading, ask 뭐 읽고 있어요? If they are waiting, ask 누구를 기다리고 있어요? The question word takes the place of the information you are missing, while the rest of the ongoing pattern stays intact.
누구 means who. In the waiting question it is the person being waited for, so it takes the object marker. Where a current activity happens uses 어디에서, just as an ordinary activity did. The new ending does not change those noun relationships. This lets you build a follow-up without learning a separate whole question for every activity.
Sometimes the person is busy with the current activity and needs a moment. They can use the request pattern you already know: 잠시 기다려 주세요. You can answer 괜찮아요 to reassure them. A real conversation includes these small adjustments in timing. Asking what someone is doing is useful only if you take their answer into account before demanding a long exchange.''',
['what-now','who-wait','where-work'],['what-read','still-question','cook-question','wait-request','routine-read'],
'Notice the difference between a topic change and a follow-up. A follow-up uses the activity you just heard to ask for a missing piece. Then let the other person’s circumstances shape how much you say next.',
[Q('Your friend says they are waiting. Which question word asks for the missing person?','누구 asks who; 누구를 marks that person as the object of waiting.'),Q('Does the new ongoing ending change 에서 into a different place marker?','No. The place remains the setting of the activity.'),Q('If the person asks you to wait a moment, what does a relevant response do?','It acknowledges that need, rather than ignoring their current activity and pressing on.')]),
],
[T('prepare-transfer','prepare','prepare','Keep this new doing-verb stem and attach the ongoing pattern directly. Do not first turn it into the ordinary polite action form.','A friend asks what is happening. Build: I am preparing.',form='준비하고 있어요'),
 T('make-transfer','make','make','This new stem ends in an l sound. Before the pattern beginning with 고, keep that stem intact; there is no special change to make here.','Something is taking shape in front of you. Build: I am making it.',form='만들고 있어요')],
LL('''
what-now|book|You are reading a book now. Answer the broad question.
what-read|book|The thing you are reading is a book. Answer the follow-up.
who-wait|friend-wait|You are waiting for a friend. Say who.
where-work|home-work|Today you are working from home. Give the current setting.
still-question|still-study|You are still studying. Confirm that the action continues.
cook-question|home-cook|You are cooking at home. Give the action and setting.
what-make|make-tea|You are making tea. Answer with the object and ongoing action.
wait-request|okay|Your friend needs a moment. Reassure them that it is fine.
'''),
[D('Check in during the day','A friend checks on your studying. Answer, then ask about their current activity.',
 ['what-now','korean','still-question','still-study','really','what-now','home-cook','cook-question']),
 D('A brief pause together','Your friend asks what you are making, then needs a moment. Keep your replies relevant.',
 ['what-now','make-tea','what-make','make-tea','wait-request','okay','what-now','prepare-presentation'])],
['book','routine-read','friend-wait','what-read','home-work','routine-work','still-study','who-wait','prepare-presentation','make-tea','what-make','now-read','where-work','home-cook','wait-request','korean'],
['prepare-presentation','make-tea','what-now','who-wait','home-work','still-study','routine-read','library-read'],
'Ask what a friend is doing now, and make a follow-up from the action you hear. Describe a current action of your own, then contrast it with a normal routine if that adds useful information.',
['The lesson uses ongoing actions, not the result-state interpretation found with some verbs such as wearing clothes.','Do not use an ongoing sitting-down action as a blanket translation of being seated.']
))

UNITS.append(U(
10,'Tell someone about your day','Move a familiar action into the past, answer questions about yesterday, and connect a short account to a friend’s experience.',
'past','verb stem + 았/었어요; 하다 → 했어요',['present','location','negative','ongoing'],
[V('go','가다','go','가'),V('eat','먹다','eat','먹'),V('do','하다','do','하'),
 V('meet','만나다','meet','만나'),V('read','읽다','read','읽'),
 V('receive','받다','receive','받'),V('buy','사다','buy','사')],
[W('yesterday','어제','yesterday'),W('last-weekend','지난 주말에','last weekend'),
 W('last-night','어젯밤에','last night'),W('morning','아침에','in the morning'),
 W('lunch','점심','lunch'),W('message-object','메시지를','a message, marked as the object'),
 W('book-object','책을','a book, marked as the object'),W('how-was','어땠어요?','How was it?'),
 W('interesting','재미있었어요.','It was interesting / enjoyable.'),W('with-friend','친구하고','with a friend'),
 W('and','그리고','and / and then'),W('you','민수 씨는요?','And you, Minsu?')],
RR('past','''
go|갔어요.|I went.|Say that you went.|go
eat|먹었어요.|I ate.|Say that you ate.|eat
do|했어요.|I did it.|Say that you did the activity.|do
meet|만났어요.|I met them.|Say that you met the person.|meet
read|읽었어요.|I read it.|Say that you read it, in the past.|read
yesterday-home|어제 집에 갔어요.|I went home yesterday.|Say that you went home yesterday.|go
yesterday-park|어제 공원에 갔어요.|I went to the park yesterday.|Say that you went to the park yesterday.|go
lunch|점심 먹었어요.|I had lunch.|Say that you had lunch.|eat
exercise|운동했어요.|I exercised.|Say that you exercised.|do
study|한국어 공부했어요.|I studied Korean.|Say that you studied Korean.|do
friend|친구를 만났어요.|I met a friend.|Say that you met a friend.|meet
weekend-friend|지난 주말에 친구를 만났어요.|I met a friend last weekend.|Say that you met a friend last weekend.|meet
last-night-read|어젯밤에 책을 읽었어요.|I read a book last night.|Say that you read a book last night.|read
home-study|집에서 한국어 공부했어요.|I studied Korean at home.|Say that you studied Korean at home.|do
not-study|어제 공부 안 했어요.|I did not study yesterday.|Say that you did not study yesterday.|do
not-go|어제 안 갔어요.|I did not go yesterday.|Say that you did not go yesterday.|go
what-yesterday|어제 뭐 했어요?|What did you do yesterday?|Ask your friend what they did yesterday.|do
where-go|어디에 갔어요?|Where did you go?|Ask where your friend went.|go
who-meet|누구를 만났어요?|Who did you meet?|Ask who your friend met.|meet
what-read|뭐 읽었어요?|What did you read?|Ask what your friend read.|read
lunch-question|점심 먹었어요?|Have you had lunch?|Ask whether your friend has had lunch.|eat
weekend-question|지난 주말에 뭐 했어요?|What did you do last weekend?|Ask what your friend did last weekend.|do
how|어땠어요?|How was it?|Ask how the experience was.
interesting|재미있었어요.|It was enjoyable.|Say the experience was enjoyable.
hand-back|민수 씨는요?|And you, Minsu?|Ask Minsu the same question back.
receive|받았어요.|I received it.|Say that you received it.|receive
buy|샀어요.|I bought it.|Say that you bought it.|buy
receive-message|메시지를 받았어요.|I received a message.|Say that you received a message.|receive
buy-book|책을 샀어요.|I bought a book.|Say that you bought a book.|buy
buy-yesterday|어제 책을 샀어요.|I bought a book yesterday.|Say that you bought a book yesterday.|buy
what-buy|뭐 샀어요?|What did you buy?|Ask what your friend bought.|buy
friend-lunch|친구하고 점심 먹었어요.|I had lunch with a friend.|Say that you had lunch with a friend.|eat
really|정말요?|Really?|React with interest.
'''),
[
B('move-the-action-back','Use a familiar joining shape for the past',
'''You have talked about ordinary actions and actions happening now. To talk about something that happened, Korean puts a past piece into the verb before the polite ending. Listen to 먹어요 and 먹었어요. The eating action is still there. The past version tells your listener that you ate rather than presenting the ordinary action.
For regular stems, choose the past ending by the stem’s last vowel. After the ah or oh vowel, use 았어요. After other vowels, use 었어요. 먹 keeps its consonant and takes 었어요, giving 먹었어요. When a vowel-ending stem joins, the vowels can merge: 가 joins 았어요 and becomes 갔어요. You already heard 가요 for the ordinary action; now listen for the extra past sound in 갔어요. The doing verb has its own supplied form, 했어요, which we will use next.
Do not make the past by adding a separate Korean word for yesterday to an unchanged ordinary form and assuming that is the whole system. A time word helps locate the event, but the verb itself carries the past pattern in these sentences. Use yesterday together with the past form when it makes the time clear. Later you can leave out the time word when the conversation already supplies it.''',
['eat','go','read'],['lunch','yesterday-home','yesterday-park','last-night-read'],
'Listen for the action and then for the past piece. You are changing when the action is presented, not learning a new verb meaning. Keep that connection available when you move back to present or future later.',
[Q('What remains the same between 먹어요 and 먹었어요?','The eating action remains the same; the second form adds the past meaning.'),Q('Does yesterday alone replace the need to form the past verb in today’s examples?','No. The time word locates the event, and the verb uses the past pattern.'),Q('What is the past form of the going action in the model?','갔어요. Listen for the extra past sound compared with 가요.')]),
B('make-the-day-specific','Keep the people and places; change the time',
'''The doing verb has a compact past form: 했어요. You already connected 하다 with 해요. Now connect it with 했어요 as well. 공부했어요 and 운동했어요 keep the activity noun and use that same past doing form. The action has not become a different vocabulary item because the time changed.
만나다, meet, gives 만났어요. The last ah vowel joins with the past ending. Use the people and place markers you already know to make the event specific. 친구를 만났어요 says you met a friend. 집에서 공부했어요 says where studying happened. Those noun roles do not need new markers just because the action is past.
You can also keep a negative while changing time. 공부 안 해요 becomes 공부 안 했어요. The negative stays with the doing part, and the verb changes to the past. 어제 공부 안 했어요 says you did not study yesterday. That is different from saying you do not study as a normal routine. Make your meaning precise before choosing the form.''',
['do','meet','not-study'],['exercise','study','weekend-friend','home-study','not-go'],
'Build the event in layers: who or what, where if useful, then the action in the past. You can add a negative or a time without losing those relationships. That is the same construction habit you have been practising from the first lesson.',
[Q('Which part changes when the studying activity moves into the past?','The doing verb becomes 했어요; the activity part stays 공부.'),Q('Does the object marker on a friend change simply because meeting happened yesterday?','No. The person is still the object of the meeting action.'),Q('Where does the negative remain in 공부 안 했어요?','It stays before the doing part, just as it did in the ordinary action sentence.')]),
B('invite-a-story','Ask for an event, then ask how it was',
'''어제 뭐 했어요? asks what someone did yesterday. After hearing the event, use a relevant follow-up. If your friend went somewhere, ask 어디에 갔어요? If they met someone, ask 누구를 만났어요? The question word supplies the missing role and the verb stays in the past. You are reusing both the question patterns and the time pattern.
어땠어요? means how was it? It invites an evaluation of an experience that has already been mentioned. 재미있었어요 is a useful answer: it was interesting or enjoyable. Learn that short evaluation alongside the action pattern today. It helps you give more than a bare report of where you went.
A short account can use separate connected thoughts. Say the event, add who was involved, and then say how it was. 그리고 can connect a further event, but you do not need to make one long sentence yet. When your friend has listened, ask the same question back with their name and 는요. Give them room for an experience of their own rather than turning the conversation into an interview.''',
['what-yesterday','where-go','how'],['who-meet','what-read','weekend-question','lunch-question','friend-lunch'],
'One event plus one relevant detail can sustain an exchange. Ask a question that follows from the answer, offer your own reaction or experience, and then return the turn. Accurate endings help, but listening to the event is what makes the next question useful.',
[Q('Your friend says they met someone. Which follow-up asks for the missing person?','누구를 만났어요? asks who they met.'),Q('What kind of information does how was it invite?','An evaluation or impression of the experience already mentioned.'),Q('Must a short account of yesterday be one long Korean sentence?','No. Several clear connected thoughts can make a natural account.')]),
],
[T('receive-transfer','receive','receive','This regular stem ends in a consonant and has the ah vowel. Choose the past joining version that fits that vowel, then finish politely.','A friend asks whether something arrived. Build: I received it.',form='받았어요'),
 T('buy-transfer','buy','buy','This new stem ends in the ah vowel, like the going and meeting examples. Join it smoothly with the past pattern.','You are talking about a purchase already made. Build: I bought it.',form='샀어요')],
LL('''
what-yesterday|yesterday-park|You went to the park yesterday. Tell your friend.
where-go|yesterday-park|The place was the park. Answer the follow-up about where.
who-meet|friend|You met a friend. Answer who.
what-read|last-night-read|You read a book last night. Say what you read and when.
lunch-question|friend-lunch|You have had lunch with a friend. Answer with that detail.
weekend-question|weekend-friend|You met a friend last weekend. Give that event.
how|interesting|The experience was enjoyable. Give that impression.
what-buy|buy-book|You bought a book. Answer the follow-up.
'''),
[D('A small account of yesterday','Two friends catch up about yesterday. Take the second part and keep your answers connected.',
 ['what-yesterday','friend','who-meet','friend','how','interesting','really','hand-back']),
 D('A book becomes a conversation','A friend asks about a book you bought and read. Answer, then invite their experience.',
 ['what-yesterday','buy-yesterday','what-buy','buy-book','what-read','last-night-read','how','interesting'])],
['yesterday-park','what-yesterday','not-study','friend-lunch','where-go','home-study','weekend-friend','how','receive-message','buy-book','what-buy','buy-yesterday','last-night-read','lunch-question','who-meet','exercise'],
['receive-message','buy-book','what-yesterday','not-study','friend-lunch','how','weekend-question','home-study'],
'Tell a friend one thing you did yesterday and one detail about it. Ask about their day, then choose a follow-up from the event they actually mention. Keep the action stem connected to its past form.',
['The pattern taught here is the ordinary polite past, not every English perfect-tense distinction.','The fixed support evaluation 재미있었어요 is explained as a useful past impression, without a separate adjective-conjugation lecture.']
))

# Conversational follow-ups ask for information not already supplied.
UNITS[7]['words'].append(W('ready','준비됐어요.','I am ready.'))
UNITS[8]['refs'] += [
 R('what-cook','뭐 요리하고 있어요?','What are you cooking?','Ask what your friend is cooking.','cook','ongoing'),
 R('what-prepare','뭐 준비하고 있어요?','What are you preparing?','Ask what your friend is preparing.','prepare','ongoing'),
]
UNITS[8]['dialogues'][0]['turns']=['what-now','korean','still-question','still-study','really','what-now','home-cook','what-cook']
UNITS[8]['dialogues'][1]['turns']=['what-now','make','what-make','make-tea','wait-request','okay','prepare','what-prepare']
UNITS[9]['words'].append(W('shopping','쇼핑','shopping'))
UNITS[9]['refs'] += [
 R('shopping','쇼핑했어요.','I went shopping.','Say that you went shopping.','do','past'),
 R('read-question','읽었어요?','Did you read it?','Ask whether your friend read the book.','read','past'),
]
UNITS[9]['dialogues'][0]['context']='Your friend Minsu asks about yesterday. Take the second part and then return the question to Minsu.'
UNITS[9]['dialogues'][0]['turns']=['what-yesterday','meet','who-meet','friend','how','interesting','really','hand-back']
UNITS[9]['dialogues'][1]['turns']=['what-yesterday','shopping','what-buy','buy-book','read-question','last-night-read','how','interesting']

UNITS[6]['refs'] += [
 R('message-name','이름은 지수예요.','The name is Jisu.','Read the name in the message as Jisu.',pattern='identity'),
 R('confirm-name','네, 지수예요.','Yes, it is Jisu.','Confirm that the name is Jisu.',pattern='identity'),
]
UNITS[6]['dialogues'][1]['context']='Your friend helps you read a message. Check the name, then ask the friend to write it clearly for you.'
UNITS[6]['dialogues'][1]['turns']=['message','read-message','message-name','name-echo','confirm-name','write-name','understood','thanks']
