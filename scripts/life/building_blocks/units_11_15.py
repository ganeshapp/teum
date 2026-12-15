"""Original social-conversation lessons 11–15."""
from authoring import V,W,R,B,T,L,D,U,Q,RR,LL
UNITS=[]

UNITS.append(U(
11,'Talk about what comes next','Explain a future plan, ask about a friend’s next weekend, and distinguish a plan from a wish or a past experience.',
'future','vowel stem + ㄹ 거예요; consonant stem + 을 거예요',['present','past','suggest','want'],
[V('go','가다','go','가'),V('eat','먹다','eat','먹'),V('do','하다','do','하'),
 V('meet','만나다','meet','만나'),V('read','읽다','read','읽'),
 V('rest','쉬다','rest','쉬'),V('listen','듣다','listen','듣','Before this vowel-joining family, 듣 changes to 들. You have heard the same lexical change in 들어요; keep the supplied joining stem 들 for the new pattern.')],
[W('this-weekend','이번 주말에','this coming weekend'),W('next-week','다음 주에','next week'),
 W('morning','오전에','in the morning'),W('afternoon','오후에','in the afternoon'),
 W('plan','계획','plan'),W('music-object','음악을','music, marked as the object'),
 W('not-sure','아직 모르겠어요.','I am not sure yet.'),W('and-you','민수 씨는요?','And you, Minsu?'),
 W('with-friend','친구하고','with a friend'),W('at-home','집에서','at home')],
RR('future','''
go|갈 거예요.|I am going to go.|Say that going is your plan.|go
eat|먹을 거예요.|I am going to eat.|Say that you plan to eat.|eat
do|할 거예요.|I am going to do it.|Say that you plan to do the activity.|do
meet|만날 거예요.|I am going to meet them.|Say that you plan to meet the person.|meet
read|읽을 거예요.|I am going to read.|Say that you plan to read.|read
tomorrow-park|내일 공원에 갈 거예요.|I am going to the park tomorrow.|Tell your friend your plan to go to the park tomorrow.|go
weekend-friend|이번 주말에 친구를 만날 거예요.|I am going to meet a friend this weekend.|Say that you plan to meet a friend this weekend.|meet
next-week-study|다음 주에 한국어 공부할 거예요.|I am going to study Korean next week.|Say that next week you plan to study Korean.|do
morning-exercise|오전에 운동할 거예요.|I am going to exercise in the morning.|Say that your plan is to exercise in the morning.|do
afternoon-read|오후에 책을 읽을 거예요.|I am going to read a book in the afternoon.|Say that your afternoon plan is reading a book.|read
home-read|집에서 책을 읽을 거예요.|I am going to read a book at home.|Say that you plan to read at home.|read
lunch-friend|친구하고 점심 먹을 거예요.|I am going to have lunch with a friend.|Say that you plan to have lunch with a friend.|eat
not-go|내일은 안 갈 거예요.|I am not going tomorrow.|Say that your plan does not include going tomorrow.|go
not-study|주말에는 공부 안 할 거예요.|I am not going to study at the weekend.|Say that you do not plan to study at the weekend.|do
what-tomorrow|내일 뭐 할 거예요?|What are you going to do tomorrow?|Ask about your friend’s plan for tomorrow.|do
what-weekend|이번 주말에 뭐 할 거예요?|What are you going to do this weekend?|Ask about the coming weekend.|do
where-go|어디에 갈 거예요?|Where are you going to go?|Ask the destination of your friend’s plan.|go
who-meet|누구를 만날 거예요?|Who are you going to meet?|Ask who your friend plans to meet.|meet
when-meet|언제 만날 거예요?|When are you going to meet?|Ask when the meeting is planned.|meet
when-study|언제 공부할 거예요?|When are you going to study?|Ask when your friend plans to study.|do
where-read|어디에서 책을 읽을 거예요?|Where are you going to read?|Ask where your friend plans to read the book.|read
past-weekend|지난 주말에 친구를 만났어요.|I met a friend last weekend.|Report the previous weekend rather than a future plan.|meet
wish-go|가고 싶어요.|I want to go.|Express a wish to go, without saying it is a settled plan.|go
rest|쉴 거예요.|I am going to rest.|Say that you plan to rest.|rest
listen|들을 거예요.|I am going to listen.|Say that you plan to listen.|listen
weekend-rest|이번 주말에 쉴 거예요.|I am going to rest this weekend.|Say that this weekend you plan to rest.|rest
music|음악을 들을 거예요.|I am going to listen to music.|Say that you plan to listen to music.|listen
home-music|집에서 음악을 들을 거예요.|I am going to listen to music at home.|Give your plan to listen to music at home.|listen
not-sure|아직 모르겠어요.|I am not sure yet.|Say that the plan is not decided yet.
hand-back|민수 씨는요?|And you, Minsu?|Ask Minsu the same planning question back.
really|정말요?|Really?|React with interest.
'''),
[
B('a-plan-after-the-stem','Reuse a familiar joining shape for a new meaning',
'''To state a future plan, start from the verb stem and use 거예요 after its joining form. 가 gives 갈 거예요; 먹 gives 먹을 거예요. The beginning resembles 갈까요 and 먹을까요, but this ending states a plan instead of inviting a joint decision.
After a vowel-ending stem, add the l sound to its last syllable before 거예요. After an ordinary consonant-ending stem, use 을 거예요. 하 becomes 할 거예요; 읽 becomes 읽을 거예요. Build from the stem, not the finished ordinary polite form.
Today we use this expression for plans. It can also make predictions, but that is outside this lesson's focus. A time word locates your plan: tomorrow, this weekend, or next week. Keep that time separate from the action so you can change either.''',
['go','eat','do'],['tomorrow-park','next-week-study','morning-exercise','lunch-friend'],
'The joining shape is familiar; the final piece changes a shared proposal into a stated plan.',
[Q('Which earlier pattern had a similar joining shape after going and eating?','The suggestion forms 갈까요 and 먹을까요 used the same kind of stem joining.'),Q('Does a similar beginning make the proposal and future plan mean the same thing?','No. The final part changes the conversational job.'),Q('Should you attach the future pattern after the finished polite action form?','No. Start from the stem and build the future joining form.')]),
B('time-and-certainty','Keep wishes, completed events, and plans apart',
'''A wish is not necessarily a plan. 가고 싶어요 says you want to go. 갈 거예요 presents going as what you are going to do. Choose the meaning you intend; wanting something does not mean you have decided to do it.
For a completed event, keep the past pattern. 지난 주말에 친구를 만났어요 reports last weekend; 이번 주말에 친구를 만날 거예요 plans the coming weekend. Both the time expression and the verb ending help your listener follow the change.
Make a plan negative with 안 갈 거예요. In 공부 안 할 거예요, the negative remains before the doing part. If the plan is undecided, 아직 모르겠어요 means you are not sure yet. An open answer is useful when certainty would be misleading.''',
['meet','past-weekend','not-go'],['weekend-friend','not-study','wish-go','not-sure','afternoon-read'],
'Distinguish what you want, what you plan, and what remains undecided.',
[Q('Does wanting to go necessarily mean you have decided to go?','No. A wish can exist before a plan is decided.'),Q('What tells you that meeting a friend belongs to last weekend rather than the coming weekend?','The time expression and the past verb form work together.'),Q('Where does the negative stay in the planned studying activity?','Before the doing part: 공부 안 할 거예요.')]),
B('ask-about-a-plan','Ask for the missing detail and return the turn',
'''내일 뭐 할 거예요? asks about tomorrow's activity. Reuse familiar question words for a missing person, place, or time. Keep the future pattern on the action so your listener knows you are still discussing the plan.
누구를 만날 거예요? asks who you will meet. 어디에서 책을 읽을 거예요? asks where reading will happen. Replace the missing noun role with a question word; its marker and the rest of the construction keep their jobs.
Ask for information the person has not already supplied. After hearing about a friend this weekend, ask which friend, where, or when. Then share a related plan or return the question. One relevant detail gives both people more to respond to than repeating the original question.''',
['what-tomorrow','where-go','who-meet'],['what-weekend','when-meet','when-study','where-read','home-read'],
'Follow the plan your friend actually describes, then give them a turn to ask about yours.',
[Q('If a plan already names an activity, should your follow-up always ask what they will do again?','No. Ask for a genuinely missing detail, such as who, where, or when.'),Q('Does the object marker change because the meeting is planned for the future?','No. 누구를 still asks for the person being met.'),Q('How can you keep this from becoming a one-sided interview?','Share a related plan or pass the same question back after listening.')]),
],
[T('rest-transfer','rest','rest','The new action has a vowel-ending stem. Use the same future joining version you used with going, followed by the future-plan piece.','Build: I am going to rest.',form='쉴 거예요'),
 T('listen-transfer','listen','listen','The original consonant-ending stem chooses the 을 joining syllable. Before that vowel-starting piece, this verb changes its stem from 듣 to 들. That gives 들을. Attach the future-plan piece to that joined form; this is not the regular stem-final-l shortcut.','Build: I am going to listen.',form='들을 거예요')],
LL('''
what-tomorrow|tomorrow-park|Your plan for tomorrow is going to the park. Tell your friend.
what-weekend|weekend-friend|You plan to meet a friend this weekend. Give that plan.
where-go|tomorrow-park|The planned destination is the park. Answer the question about where.
who-meet|weekend-friend|You are meeting a friend. Answer who, retaining the weekend context.
when-study|next-week-study|You plan to study Korean next week. Answer when.
where-read|home-read|You plan to read at home. Give the setting.
what-weekend|weekend-rest|This time your weekend plan is rest. Tell your friend.
what-tomorrow|home-music|Tomorrow you plan to listen to music at home. Give that plan.
'''),
[D('Compare plans for the coming weekend','Your friend Minsu asks about your next weekend. Take the second part and return a question.',
 ['what-weekend','friend-plan','when-meet','afternoon-meet','where-meet','cafe-meet','really','hand-back']),
 D('A quiet afternoon','A friend asks about your reading and listening plans. Keep the time frame in the future.',
 ['what-tomorrow','afternoon-read','where-read','home-read','really','hand-back','home-music','what-music-plan'])],
['tomorrow-park','past-weekend','what-weekend','wish-go','not-go','lunch-friend','when-study','afternoon-read','weekend-rest','music','home-music','not-study','where-read','next-week-study','not-sure','who-meet'],
['weekend-rest','home-music','what-weekend','not-go','afternoon-read','when-study','wish-go','lunch-friend'],
'Ask a friend about a coming day or weekend. Give one plan, distinguish it from a wish or something already done, and ask a follow-up that adds genuinely new information.',
['The future pattern is taught in first-person plan contexts here; it is not limited to those contexts in all Korean.','The lexical stem change 듣→들 is supplied before the held-out future combination.']
))

UNITS.append(U(
12,'Say what is possible','Explain an ability or a practical constraint, distinguish cannot from do not, and work out a plan another person can actually join.',
'ability','joining form + 수 있어요 / 수 없어요',['future','present','negative','past'],
[V('go','가다','go','가'),V('come','오다','come','오'),V('read','읽다','read','읽'),
 V('do','하다','do','하'),V('meet','만나다','meet','만나'),
 V('help','돕다','help','돕','For this joining family, this verb changes to the joining stem 도우. Use the vowel-ending version after that supplied stem.'),
 V('correct','고치다','correct / fix','고치')],
[W('possibility','수','possibility, inside the ability pattern'),W('have-time','시간이 있어요.','I have time.'),
 W('no-time','시간이 없어요.','I do not have time.'),W('time','시간','time'),
 W('sentence','문장','sentence'),W('well','잘','well'),W('cannot','못','cannot, before an action'),
 W('because-busy','바빠요.','I am busy.'),W('first','먼저','first'),W('i-subject','제가','I, marking who will do it')],
RR('ability','''
go|갈 수 있어요.|I can go.|Say that going is possible for you.|go
come|올 수 있어요.|I can come.|Say that you can come.|come
read|읽을 수 있어요.|I can read it.|Say that you can read it.|read
do|할 수 있어요.|I can do it.|Say that you can do the activity.|do
not-go|갈 수 없어요.|I cannot go.|Say that going is not possible for you.|go
not-read|읽을 수 없어요.|I cannot read it.|Say that you cannot read it.|read
tomorrow-come|내일 올 수 있어요.|I can come tomorrow.|Say that you can come tomorrow.|come
today-no|오늘은 갈 수 없어요.|I cannot go today.|Limit the constraint to today: you cannot go.|go
korean-read|한국어를 읽을 수 있어요.|I can read Korean.|Say that you can read Korean.|read
not-korean|한국어를 잘 못 읽어요.|I cannot read Korean well.|Explain that you do not read Korean well.|read
cannot-short|못 가요.|I cannot go.|Use the shorter inability pattern to say you cannot go.|go
not-choice|안 가요.|I am not going.|Simply say you are not going, without claiming inability.|go
cannot-today|오늘은 못 가요.|I cannot go today.|Say that circumstances prevent you from going today.|go
could-not|어제 못 갔어요.|I could not go yesterday.|Say that you could not go yesterday.|go
have-time|시간이 있어요.|I have time.|Say that you have time.
no-time|시간이 없어요.|I do not have time.|Say that you do not have time.
can-come-question|내일 올 수 있어요?|Can you come tomorrow?|Ask whether your friend can come tomorrow.|come
can-read-question|한국어를 읽을 수 있어요?|Can you read Korean?|Ask whether your friend can read Korean.|read
when-meet|언제 만날 수 있어요?|When can you meet?|Ask when your friend can meet.|meet
tomorrow-meet|내일 만날 수 있어요.|I can meet tomorrow.|Say that you can meet tomorrow.|meet
where-meet|어디에서 만날 수 있어요?|Where can you meet?|Ask where your friend can meet.|meet
cafe-meet|카페에서 만날 수 있어요.|I can meet at the café.|Say that you can meet at the café.|meet
help|도울 수 있어요.|I can help.|Say that you can help.|help
correct|고칠 수 있어요.|I can correct it.|Say that you can correct it.|correct
i-help|제가 도울 수 있어요.|I can help.|Make clear that you are the person who can help.|help
sentence-correct|문장을 고칠 수 있어요.|I can correct the sentence.|Say that you can correct the sentence.|correct
help-question|도울 수 있어요?|Can you help?|Ask whether helping is possible.|help
correct-question|이 문장을 고칠 수 있어요?|Can you correct this sentence?|Ask whether the other person can correct this sentence.|correct
good|좋아요.|Sounds good.|Accept the workable plan.
thanks|고마워요.|Thank you.|Thank the person offering help.
'''),
[
B('from-a-plan-to-a-possibility','Keep the joining shape and change the message',
'''You have used a joining form to state a future plan. Now keep that kind of joining shape and follow it with 수 있어요. 갈 수 있어요 means I can go. 읽을 수 있어요 means I can read it. 수 contributes the idea of possibility inside this pattern. It does not mean the ordinary action do.
The same vowel-versus-consonant distinction remains useful. 가 gives 갈, followed by 수 있어요. 읽 gives 읽을 before the same final piece. 하 gives 할 수 있어요. You can focus on the new meaning because the beginning is a form you have already practised with future plans.
A plan and an ability are related but not identical. 갈 거예요 tells your friend you are going to go. 갈 수 있어요 tells them going is possible. It may be an ability, an opportunity, or a practical possibility in this situation. You have not necessarily made a promise to go just by saying you can. Use the distinction when someone is trying to work out a plan with you.''',
['go','read','do'],['come','tomorrow-come','korean-read','tomorrow-meet'],
'The joining shape stays familiar; the final piece distinguishes possibility from a plan.',
[Q('Does 수 mean the ordinary action do in this pattern?','No. It contributes the idea of possibility within the ability expression.'),Q('What earlier construction helps you form 갈 and 읽을?','The joining forms used for future plans.'),Q('Does I can go necessarily mean I have promised to go?','No. It says going is possible; a commitment needs the surrounding conversation.')]),
B('a-real-constraint','Make the negative match what you mean',
'''Change 있어요 to 없어요 inside the pattern to say the action is not possible. 갈 수 없어요 means I cannot go. The verb and joining shape stay the same; the final possibility statement becomes negative. Limit it with a time when that matters: 오늘은 갈 수 없어요 means not today, without making a claim about every day.
못 before an ordinary action is a shorter way to express inability or a blocked action. 못 가요 can describe a skill limitation or circumstances that prevent going; the context supplies the reason. It is different from 안 가요, which simply negates going. Do not assume that every sentence with 안 is a deliberate refusal or that every sentence with 못 is a permanent lack of skill.
The shorter pattern can also work with a past action: 못 갔어요, could not go. Keep 못 before the past form. 잘 못 읽어요 says you do not read well. The word 잘 means well, so the sentence can describe a limited skill rather than a total inability. Choose a clear full answer if a bare yes or no would leave the other person unsure what is possible.''',
['not-go','cannot-short','not-korean'],['today-no','not-read','cannot-today','could-not','not-choice'],
'State what is impossible and any relevant time or skill limit.',
[Q('Which part changes inside the long ability pattern when possibility becomes impossible?','있어요 changes to 없어요.'),Q('Does 못 always mean a permanent lack of skill?','No. Circumstances can also prevent the action.'),Q('What does 잘 add when you say you cannot read Korean well?','It changes the claim from total inability to not doing the action well.')]),
B('make-room-for-an-answer','Find a possibility you can share',
'''내일 올 수 있어요? asks whether your friend can come tomorrow. If the answer is no, the next useful question may be 언제 만날 수 있어요? When can you meet? The question word asks for a time that is actually possible, rather than repeating a rejected time.
시간이 있어요 says you have time; 시간이 없어요 says you do not. Here 있어요 and 없어요 describe whether time is available. Inside the ability pattern they were part of saying whether an action is possible. Notice the shared idea of availability, while keeping the whole sentence’s job clear.
An offer of help can also begin with ability. 제가 marks that you are the person who can do it. If a colleague cannot read or correct a sentence, you can say that you can help and name the concrete action you can do. Wait for their response rather than treating an ability statement as permission to take over. The point is to make the next conversational step easier for both people.''',
['can-come-question','when-meet','have-time'],['can-read-question','where-meet','cafe-meet','no-time','good'],
'When one possibility closes, offer another time, place, or kind of help.',
[Q('If tomorrow is impossible, what kind of follow-up finds a useful alternative?','Ask when meeting is possible, rather than asking about tomorrow again.'),Q('What is available in 시간이 있어요?','Time is available; the sentence means I have time in this context.'),Q('What does 제가 clarify in an offer of help?','It clarifies that you are the person who can perform the action.')]),
],
[T('help-transfer','help','help','Use the changing joining stem supplied for this verb. It now ends in a vowel, so give it the vowel-stem joining version before the possibility pattern.','Your friend needs help. Build: I can help.',form='도울 수 있어요'),
 T('correct-transfer','correct','correct','This new action has a vowel-ending stem. Keep it and build the familiar joining shape before the possibility pattern.','A sentence needs correction. Build: I can correct it.',form='고칠 수 있어요')],
LL('''
can-come-question|tomorrow-come|Tomorrow is possible for you. Answer with that possibility.
when-meet|tomorrow-meet|You can meet tomorrow. Answer the question about time.
where-meet|cafe-meet|The café works as a meeting place. Give that possibility.
can-read-question|korean-read|You can read Korean. Give a full affirmative answer.
can-read-question|not-korean|You can read some, but not well. Explain that limited skill.
help-question|i-help|You can help. Make clear that you are the person offering.
correct-question|sentence-correct|You can correct the sentence. Say so.
no-time|when-meet|Your friend says they have no time. Ask when meeting is possible rather than repeat the same proposal.
'''),
[D('Find a possible meeting','A friend asks about coming tomorrow and finding a place. Give workable answers.',
 ['can-come-question','tomorrow-come','when-meet','tomorrow-meet','where-meet','cafe-meet','good','good']),
 D('Offer a specific kind of help','A colleague is working with a Korean sentence. Say what you can do and respond to their request.',
 ['can-read-question','korean-read','correct-question','sentence-correct','help-question','i-help','thanks','good'])],
['tomorrow-come','not-choice','today-no','korean-read','not-korean','when-meet','could-not','no-time','i-help','sentence-correct','help-question','correct-question','where-meet','cafe-meet','cannot-today','have-time'],
['i-help','sentence-correct','when-meet','today-no','not-korean','tomorrow-come','could-not','where-meet'],
'Ask whether a friend can join a plan. If something is not possible, find an alternative time or a concrete kind of help. Keep do not, cannot, and plan to separate in your answers.',
['못 can reflect circumstances or skill; 안 is not categorically limited to deliberate choice.','The changing stem 돕→도우 is provided before the new ability combination.']
))

UNITS[0]['refs'] += [
 R('friend-plan','친구를 만날 거예요.','I am going to meet a friend.','Give your plan to meet a friend.','meet','future'),
 R('afternoon-meet','오후에 만날 거예요.','I am going to meet them in the afternoon.','Say the meeting is planned for the afternoon.','meet','future'),
 R('where-meet','어디에서 만날 거예요?','Where are you going to meet?','Ask where the meeting will happen.','meet','future'),
 R('cafe-meet','카페에서 만날 거예요.','I am going to meet them at the café.','Say the meeting is planned at the café.','meet','future'),
 R('what-music-plan','어떤 음악을 들을 거예요?','What kind of music are you going to listen to?','Ask about the kind of music in your friend’s plan.','listen','future'),
]

UNITS[1]['refs'] += [
 R('two-meet','두 시에 만날 수 있어요.','I can meet at two.','Say that two o’clock is possible for meeting.','meet','ability'),
 R('this-sentence','이 문장이에요.','It is this sentence.','Indicate which sentence needs help.',pattern='identity'),
 R('not-at-all','아니에요.','Not at all.','Respond modestly after the other person thanks you.',pattern='identity'),
]
UNITS[1]['words'].append(W('not-at-all','아니에요.','Not at all, as a response to thanks.'))
UNITS[1]['dialogues'][0]['turns']=['can-come-question','tomorrow-come','when-meet','two-meet','where-meet','cafe-meet','good','good']
UNITS[1]['dialogues'][1]['turns']=['not-korean','i-help','correct-question','sentence-correct','slow-read','understood','thanks','not-at-all']

UNITS.append(U(
13,'Connect your thoughts','Link two activities, give a short connected account, and keep the final action’s time frame clear.',
'connect','verb stem + 고 + next thought',['present','past','future','negative','location'],
[V('eat','먹다','eat','먹'),V('drink','마시다','drink','마시'),V('read','읽다','read','읽'),
 V('meet','만나다','meet','만나'),V('go','가다','go','가'),V('do','하다','do','하'),
 V('wash','씻다','wash / wash up','씻'),V('tidy','정리하다','tidy / organise','정리하')],
[W('breakfast','아침','breakfast'),W('then-and','그리고','and / and then'),W('but','하지만','but'),
 W('room','방','room'),W('bookshop','서점','bookshop'),W('jisu','지수 씨','Jisu, a peer'),
 W('rest','쉬어요.','I rest.'),W('everyday-echo','매일요?','Every day?'),W('then','그다음에','after that / next')],
RR('connect','''
eat-drink|먹고 마셔요.|I eat and drink.|Link eating and drinking in one thought.|eat
breakfast-coffee|아침 먹고 커피 마셔요.|I have breakfast and drink coffee.|Describe breakfast followed by coffee.|eat
read-exercise|책을 읽고 운동해요.|I read a book and exercise.|Connect reading a book with exercising.|read
meet-coffee|친구를 만나고 커피 마셔요.|I meet a friend and drink coffee.|Connect meeting a friend with having coffee.|meet
go-read|도서관에 가고 책을 읽어요.|I go to the library and read a book.|Connect going to the library with reading there.|go
study-rest|공부하고 쉬어요.|I study and rest.|Connect studying with resting.|do
work-read|일하고 책을 읽어요.|I work and read a book.|Describe work and reading as two activities.|do
morning-chain|아침 먹고 운동해요.|I have breakfast and exercise.|Describe breakfast and exercise.|eat
evening-chain|저녁에 책을 읽고 운동해요.|I read a book and exercise in the evening.|Describe two evening activities.|read
past-friend|친구를 만나고 커피 마셨어요.|I met a friend and had coffee.|Tell the connected event in the past.|meet
past-read|책을 읽고 운동했어요.|I read a book and exercised.|Report reading and exercising in the past.|read
future-friend|친구를 만나고 점심 먹을 거예요.|I am going to meet a friend and have lunch.|Give a connected future plan.|meet
future-study|공부하고 쉴 거예요.|I am going to study and rest.|Give a plan with studying followed by rest.|do
not-coffee|커피 안 마시고 차 마셔요.|I do not drink coffee; I drink tea.|Connect the negative choice with the positive alternative.|drink
not-study|공부 안 하고 쉬어요.|I am not studying; I am resting.|State what you are doing instead of studying.|do
what-morning|아침에 뭐 해요?|What do you do in the morning?|Ask about your friend’s morning activities.
what-evening|저녁에 뭐 해요?|What do you do in the evening?|Ask about your friend’s evening activities.
what-yesterday|어제 뭐 했어요?|What did you do yesterday?|Ask for yesterday’s events.|do
what-tomorrow|내일 뭐 할 거예요?|What are you going to do tomorrow?|Ask for tomorrow’s plans.|do
who-met|누구를 만났어요?|Who did you meet?|Ask which person your friend met.|meet
jisu-met|지수 씨를 만났어요.|I met Jisu.|Specify that the person you met was Jisu.|meet
where-coffee|어디에서 커피 마셨어요?|Where did you have coffee?|Ask where your friend had coffee.|drink
cafe-coffee|카페에서 커피 마셨어요.|I had coffee at a café.|Say where you had coffee.|drink
how|어땠어요?|How was it?|Ask for an impression of the experience.
interesting|재미있었어요.|It was enjoyable.|Say the experience was enjoyable.
every-day|매일요?|Every day?|Check whether your friend means every day.
yes-daily|네, 매일 해요.|Yes, I do it every day.|Confirm that you do the activities every day.|do
wash-rest|씻고 쉬어요.|I wash up and rest.|Link washing up with resting.|wash
tidy-read|정리하고 책을 읽어요.|I tidy up and read a book.|Link tidying up with reading.|tidy
room-tidy|방을 정리하고 쉬어요.|I tidy the room and rest.|Describe tidying your room and resting.|tidy
wash-eat|씻고 밥 먹어요.|I wash up and have a meal.|Describe washing up and having a meal.|wash
what-next|그다음에 뭐 해요?|What do you do after that?|Ask what your friend does next.
'''),
[
B('a-bridge-between-actions','Keep the first action open for another thought',
'''To connect two activities, keep the first verb stem and add 고. Then say the next thought. 먹고 마셔요 links eating and drinking. The first action does not take its own finished polite ending in this simple connection. The sentence reaches its polite ending on the final action.
You have heard the syllable 고 inside longer patterns for wanting and being in progress. Today it connects the first action to another action. Listen to what follows. 먹고 싶어요 is a wish to eat; 먹고 있어요 is eating in progress; 먹고 마셔요 links eating and drinking. The whole construction, not one syllable alone, tells you the meaning.
The stems you are using keep their shape before 고. 만나 becomes 만나고. 읽 becomes 읽고. The ending does not need the ah-or-uh joining choice that you used in the ordinary polite action. Go back to the stem and connect it directly. This gives you a compact way to add a second activity without beginning a completely separate sentence every time.''',
['eat-drink','meet-coffee','read-exercise'],['breakfast-coffee','go-read','study-rest','work-read'],
'Keep the first action clear, then finish the thought with the second action. A connected sentence is useful when the activities belong together, not simply because a longer sentence sounds more advanced.',
[Q('Does the first action keep its finished polite ending in the simple connection pattern here?','No. Keep the stem and connect it with 고 before the next action.'),Q('Why is the syllable 고 alone not enough to identify the whole meaning?','It also appears inside longer patterns; listen to what follows it.'),Q('Do you choose an ah or uh joining vowel before today’s connector?','No. The stems used here take 고 directly.')]),
B('keep-time-clear','Let the connected account share a time frame',
'''A connected thought can describe yesterday or tomorrow as well as a routine. 친구를 만나고 커피 마셨어요 reports meeting a friend and having coffee. In this simple same-time-frame account, the final past form helps present both activities as past. You do not have to put a separate past marker on every action in these examples.
For a plan, use the future form on the final activity: 친구를 만나고 점심 먹을 거예요. The person you are meeting and the meal you plan to have stay in their noun roles. The time frame changes at the end. If you need to make different times explicit, separate the thoughts or add the necessary time words instead of assuming the listener will guess.
The connector can list activities or present a sequence that the context makes natural. Having breakfast and drinking coffee can be understood in order, but 고 itself is not a universal guarantee that one action finished immediately before the next. A later lesson will give you more explicit before-and-after tools. Today use it for a clear simple connection between events that belong in the same account.''',
['past-friend','future-friend','past-read'],['morning-chain','evening-chain','future-study','cafe-coffee'],
'A useful connected account still needs a clear time frame. Listen to the last action and any time words. If you mean one event happened yesterday and another will happen tomorrow, do not hide that important difference inside an ambiguous chain.',
[Q('In the simple account ending with 마셨어요, what time frame do the connected events share?','They are presented as past events in that account.'),Q('Does 고 by itself always guarantee immediate completion before the next action?','No. Context can suggest sequence, but the connector is not that exact timing guarantee.'),Q('How can you make a change of time frame clearer?','Use explicit time words or separate thoughts when the events belong to different times.')]),
B('connect-with-purpose','Use a connection to add useful information',
'''You can connect a negative activity with a positive alternative. 커피 안 마시고 차 마셔요 says you do not drink coffee and drink tea instead. Keep 안 with the action you are denying. The next action supplies what you do. This is more informative than ending the conversation with a bare negative.
그리고 can connect a new sentence as and or and then. 하지만 introduces a contrast. You already heard these small words, and they remain useful even when you can build a connected verb sentence. You do not have to make every thought one long chain. Choose the connection that helps your listener follow your meaning.
After someone describes two activities, ask about a detail that is still missing. If they met a friend and had coffee, ask which friend or where they had coffee. If they describe a routine, an echo such as 매일요? can check the frequency. A follow-up should add information, not simply ask them to repeat a fact they just gave. Use the longer sentence as a starting point for exchange, not as a performance to recite.''',
['not-coffee','what-next','every-day'],['not-study','what-morning','what-evening','what-yesterday','what-tomorrow'],
'Connect thoughts because they help each other make sense. Then leave a space for the other person to ask or contribute. A clear two-part account is often more conversational than a long chain without a turn for the listener.',
[Q('Which action is negated in 커피 안 마시고 차 마셔요?','Drinking coffee is negated; drinking tea is the positive alternative.'),Q('Must every added thought use a connected verb ending?','No. Separate sentences with a clear connector can be easier to follow.'),Q('After hearing met a friend and had coffee, what information might still be missing?','Which friend, where they had coffee, or how the meeting was.')]),
],
[T('wash-transfer','wash','wash-rest','Keep the new stem unchanged and add the connector. Then use the familiar ordinary action for resting as the final action.','Build a connected thought: I wash up and rest.',form='씻고'),
 T('tidy-transfer','tidy','tidy-read','The new action uses the doing stem. Keep that stem rather than changing it to the finished polite form, and connect it to reading a book.','Build: I tidy up and read a book.',form='정리하고')],
LL('''
what-morning|breakfast-coffee|Your morning includes breakfast and coffee. Give the connected thought.
what-evening|evening-chain|You read and exercise in the evening. Tell your friend.
what-yesterday|past-friend|Yesterday you met a friend and had coffee. Give the connected account.
who-met|jisu-met|The friend was Jisu. Answer the follow-up with the specific person.
where-coffee|cafe-coffee|You had coffee at a café. Answer the place question.
how|interesting|The meeting was enjoyable. Give that impression.
what-tomorrow|future-study|Tomorrow you plan to study and rest. Give that plan.
what-next|wash-rest|After the activity already mentioned, you wash up and rest. Say what comes next.
'''),
[D('A routine with two parts','A friend asks about your morning and evening. Give connected activities and check the frequency.',
 ['what-morning','breakfast-coffee','what-evening','evening-chain','every-day','yes-daily','what-next','study-rest']),
 D('Let a short account grow','A friend follows up on yesterday’s meeting. Supply genuinely new details.',
 ['what-yesterday','past-friend','who-met','jisu-met','where-coffee','cafe-coffee','how','interesting'])],
['breakfast-coffee','past-friend','future-friend','what-yesterday','not-coffee','who-met','cafe-coffee','future-study','wash-rest','tidy-read','room-tidy','wash-eat','what-next','read-exercise','not-study','evening-chain'],
['wash-rest','room-tidy','past-friend','future-study','not-coffee','what-next','breakfast-coffee','who-met'],
'Tell a friend two connected activities from your day. Make the time frame clear, then ask a follow-up that adds information to their account. Use the same connector with a new action.',
['고 can connect a list or a contextually ordered sequence; it is not taught as an exact immediate-before marker.','Final tense scopes over the simple same-time-frame examples, not every possible connected clause.']
))

UNITS.append(U(
14,'Give a reason','Explain why you chose an activity or could not join, and respond to a reason without treating it as a command.',
'reason','아/어 joining form + 서 for a reason',['present','past','ability','negative','connect'],
[V('work','일하다','work','일하'),V('exercise','운동하다','exercise','운동하'),
 V('like','좋아하다','like','좋아하'),V('busy','바쁘다','be busy','바쁘','The ordinary polite form is 바빠요. Its joining form for today is 바빠.'),
 V('tired','피곤하다','be tired','피곤하'),V('wait','기다리다','wait','기다리','Use the joining form 기다려, which you know from 기다려요 and 기다려 주세요.'),
 V('forget','잊다','forget','잊')],
[W('why','왜','why'),W('tired','피곤해요.','I am tired.'),W('late','늦었어요.','I was late.'),
 W('appointment','약속','an arrangement / appointment'),W('therefore','그래서','so / therefore'),
 W('rain','비가 와요.','It is raining.'),W('home-stay','집에 있어요.','I am at home.'),
 W('good-mood','기분이 좋아요.','I am in a good mood.'),W('sorry','미안해요.','I am sorry.'),
 W('because-question','왜 못 왔어요?','Why could you not come?')],
RR('reason','''
work-tired|일해서 피곤해요.|I am tired because I worked.|Give working as the reason you are tired.|work
exercise-tired|운동해서 피곤해요.|I am tired because I exercised.|Give exercising as the reason you are tired.|exercise
busy-no|바빠서 못 가요.|I cannot go because I am busy.|Explain that being busy prevents you from going.|busy
tired-rest|피곤해서 쉬어요.|I am resting because I am tired.|Give being tired as the reason you are resting.|tired
like-cafe|커피를 좋아해서 카페에 가요.|I go to the café because I like coffee.|Explain why you go to the café.|like
busy-past|바빠서 못 갔어요.|I could not go because I was busy.|Explain why you could not go in the past.|busy
tired-home|피곤해서 집에 있어요.|I am at home because I am tired.|Explain why you are at home.|tired
work-rest|일해서 지금 쉬어요.|I worked, so I am resting now.|Give work as the reason for resting now.|work
busy-today|오늘은 바빠서 못 가요.|I cannot go today because I am busy.|Explain today’s constraint with a reason.|busy
exercise-mood|운동해서 기분이 좋아요.|I am in a good mood because I exercised.|Give exercise as the reason for your good mood.|exercise
coffee-like|커피를 좋아해요.|I like coffee.|State the preference without adding a reason.|like
why-cafe|왜 카페에 가요?|Why do you go to the café?|Ask for the reason your friend goes to the café.
why-rest|왜 쉬어요?|Why are you resting?|Ask why your friend is resting.
why-no|왜 못 가요?|Why can you not go?|Ask why going is not possible.
why-past|왜 못 왔어요?|Why could you not come?|Ask why your friend could not come.
why-tired|왜 피곤해요?|Why are you tired?|Ask for the reason your friend is tired.
why-late|왜 늦었어요?|Why were you late?|Ask why your friend was late.
what-yesterday|어제 뭐 했어요?|What did you do yesterday?|Ask what your friend did yesterday.
work-past|어제 일했어요.|I worked yesterday.|Say that you worked yesterday.|work
rain-home|비가 와요. 그래서 집에 있어요.|It is raining. So I am at home.|Give the situation, then connect its result with so.
tomorrow-meet|그럼 내일 만날까요?|Then shall we meet tomorrow?|After hearing today’s constraint, suggest tomorrow.
good|좋아요.|Sounds good.|Accept the new suggestion.
okay|괜찮아요.|That is okay.|Reassure the other person.
sorry|미안해요.|I am sorry.|Apologise to your friend.
wait-late|친구를 기다려서 늦었어요.|I was late because I waited for a friend.|Explain that waiting for a friend made you late.|wait
forget-no|약속을 잊어서 못 갔어요.|I could not go because I forgot the arrangement.|Explain that you forgot the arrangement and could not go.|forget
wait-tired|기다려서 피곤해요.|I am tired because I waited.|Give waiting as the reason for being tired.|wait
forget-sorry|약속을 잊어서 미안해요.|I am sorry that I forgot the arrangement.|Give forgetting the arrangement as the reason for your apology.|forget
who-wait|누구를 기다렸어요?|Who did you wait for?|Ask which person your friend waited for.|wait
friend-wait|친구를 기다렸어요.|I waited for a friend.|Say that you waited for a friend.|wait
'''),
[
B('join-a-reason','Make the first thought explain the second',
'''You can connect two activities with 고. To make the first thought explain why the second is true, use a reason ending from the familiar vowel-joining family. 일해요 gives the joining form 일해. Add 서, then state the result: 일해서 피곤해요. The working explains the tiredness.
The doing-verb change remains useful. 운동하다 gives 운동해서. 좋아하다 gives 좋아해서. You are not learning a separate reason word for every action. Keep the predicate and its joining form, then attach the reason connector. A Korean predicate can describe an action or a state. 피곤하다 describes being tired, and 피곤해서 can explain why you rest.
바쁘다 has the supplied joining form 바빠. Use it in 바빠서 못 가요. The lesson gives that lexical change rather than asking you to guess it. Keep your attention on the causal relationship: the first part supplies the reason, and the second states the consequence. Reversing them can change the claim about what caused what.''',
['work-tired','exercise-tired','busy-no'],['tired-rest','like-cafe','busy-today','exercise-mood'],
'Check which thought is the reason and which is the result.',
[Q('Which part supplies the reason in 일해서 피곤해요?','Working supplies the reason; being tired is the result being explained.'),Q('Does this reason connector require a different arbitrary word for each verb?','No. It attaches to the appropriate joining form of the predicate.'),Q('Why were you given 바빠 before making the reason?','Because 바쁘다 has that lexical joining change; the new causal pattern should not require guessing it.')]),
B('time-and-limits','Explain an event without adding an unnecessary past piece',
'''A reason can explain a past result. 바빠서 못 갔어요 says you could not go because you were busy. In this common beginner pattern, the reason part does not need its own extra past marker. The final result and the surrounding time make the situation clear. Do not mechanically attach the complete past polite form before 서.
Compare an ordinary connection with a causal one. 일하고 쉬어요 says you work and rest. 일해서 쉬어요 says working is the reason you rest. The two thoughts may be similar in a real situation, but the connector tells the listener which relationship you are making explicit. Choose it for that relationship, not merely because two events happen next to each other.
Today’s causal pattern is used to explain statements. Do not automatically use it to introduce an instruction or a proposal. Korean has another useful reason pattern for that job, which a later lesson will introduce. You may hear the same 아서 or 어서 sound used for a sequence or a method in other contexts; that is not the causal use being practised here. Keeping this lesson’s job narrow makes the rule reliable.''',
['busy-past','tired-home','work-rest'],['work-past','rain-home','busy-no','tired-rest'],
'Explain the statement; keep its time and the causal pattern’s scope clear.',
[Q('Must you put the full past polite form before 서 when the result is past?','No. In the pattern taught here, use the joining reason form and let the result and context show the time.'),Q('How does a causal connector differ from the simple and connector?','It presents one thought as the explanation for the other, rather than merely connecting them.'),Q('Are commands and proposals the target use of today’s causal pattern?','No. This lesson explains statements; a later reason pattern handles reasons for proposals.')]),
B('listen-to-a-reason','Let an explanation change the next turn',
'왜 means why. Put it before the thought you want explained: 왜 못 가요? asks why your friend cannot go. The answer can reuse the whole result or give a clear reason that fits it. Listen to whether the problem concerns today, a past event, or a general preference.\nA reason should change what you do next in the conversation. If your friend is busy today, suggesting tomorrow may be more helpful than repeating an invitation for today. If they apologise for a mistake, you can acknowledge the explanation and reassure them when that matches the situation. The next turn should respond to the reason rather than ignore it.\n그래서 means so or therefore between thoughts. 비가 와요. 그래서 집에 있어요 gives the situation and then its result in separate sentences. Use this separate-sentence option when joining feels difficult.',
['why-no','why-rest','why-cafe'],['why-past','why-tired','why-late','tomorrow-meet','okay'],
'Let the reason guide your response.',
[Q('What does 왜 ask the other person to supply?','A reason or explanation for the thought being questioned.'),Q('If the constraint is being busy today, what kind of response uses that information?','Offer another time, such as tomorrow, instead of repeating today’s invitation.'),Q('What relationship does 그래서 make explicit between separate thoughts?','It connects a situation with a consequence: so or therefore.')]),
],
[T('wait-transfer','wait','wait-late','You know this action’s joining form from ordinary speech and requests. Keep that joining form, add the reason connector, then state that you were late.','Build: I was late because I waited for a friend.',form='기다려서'),
 T('forget-transfer','forget','forget-no','This regular consonant-ending stem does not have the ah or oh vowel. Use the other reason-joining version, then the familiar past inability result.','Build: I could not go because I forgot the arrangement.',form='잊어서')],
LL('''
why-tired|work-tired|Working is the reason you are tired. Explain it.
why-cafe|like-cafe|You go to the café because you like coffee. Give that reason.
why-rest|tired-rest|You are resting because you are tired. Explain it.
why-no|busy-today|You are busy today. Give that as the reason you cannot go.
why-past|busy-past|You could not go because you were busy. Explain the past event.
why-late|wait-late|Waiting for a friend made you late. Give that reason.
why-past|forget-no|This time you forgot the arrangement. Explain why you could not go.
busy-today|tomorrow-meet|Your friend cannot go today because they are busy. Suggest tomorrow as a relevant alternative.
'''),
[D('Respond to a constraint','Your friend asks why you cannot join today. Explain, then respond to an alternative.',
 ['why-no','busy-today','tomorrow-meet','good','why-tired','work-tired','okay','thanks']),
 D('Explain what happened','You were late because you waited for a friend. Give the reason and respond to the listener’s reaction.',
 ['why-late','wait-late-short','who-wait','jisu-wait','okay','sorry','okay','thanks'])],
['work-tired','busy-past','why-cafe','tired-rest','exercise-mood','rain-home','why-no','tomorrow-meet','wait-late','forget-no','wait-tired','forget-sorry','why-late','busy-today','like-cafe','work-rest'],
['wait-late','forget-no','why-no','busy-past','like-cafe','tired-rest','tomorrow-meet','exercise-mood'],
'Give a friend one honest reason for a preference, a choice, or a constraint. Ask why when you need an explanation, and let the answer guide your next suggestion or response.',
['This lesson limits 아/어서 to causal explanations of statements; command/proposal reasons are introduced with (으)니까 later.','The past result carries time in these beginner reason constructions; do not mechanically insert the completed polite past into the reason part.']
))

UNITS[1]['refs'] += [
 R('slow-read','천천히 읽어 주세요.','Please read it slowly.','Ask your helper to read the sentence slowly.','read','request'),
 R('understood','알겠어요.','I understand.','Acknowledge the request.'),
]
UNITS[3]['refs'].append(R('thanks','고마워요.','Thank you.','Thank your friend for understanding.'))

UNITS.append(U(
15,'Explain which option suits you','Compare two choices, express a personal preference, and help a friend understand why one option works better for you.',
'compare','comparison baseline + 보다; 더 + description or preference',['present','reason','location','enjoy'],
[V('like','좋아하다','like','좋아하'),V('quiet','조용하다','be quiet','조용하'),
 V('comfortable','편하다','be comfortable','편하'),V('big','크다','be big','크','The ordinary polite form is 커요. Keep that supplied joining change when describing size.'),
 V('small','작다','be small','작'),V('do','하다','do','하'),
 V('compare','비교하다','compare','비교하'),V('decide','결정하다','decide','결정하')],
[W('more','더','more'),W('than','보다','than, after the comparison baseline'),
 W('this-place','여기','here / this place'),W('that-place','저기','over there / that place'),
 W('this-book','이 책','this book'),W('that-book','저 책','that book'),W('which-one','어느 게','which one, from 어느 것이'),
 W('quiet','조용해요.','It is quiet.'),W('comfortable','편해요.','It is comfortable.'),
 W('interesting','재미있어요.','It is interesting / enjoyable.'),W('good','좋아요.','It is good / I like it in context'),
 W('right','맞아요.','That is right.'),W('i-topic','저는','as for me / I')],
RR('compare','''
quiet|조용해요.|It is quiet.|Describe the place as quiet.|quiet
quieter|더 조용해요.|It is quieter.|Say the place is quieter.|quiet
comfortable|편해요.|It is comfortable.|Describe the place as comfortable.|comfortable
more-comfortable|더 편해요.|It is more comfortable.|Say it is more comfortable.|comfortable
bigger|더 커요.|It is bigger.|Say the place is bigger.|big
smaller|더 작아요.|It is smaller.|Say the place is smaller.|small
here-quiet|여기가 더 조용해요.|This place is quieter.|Say this place is the quieter option.|quiet
there-comfortable|저기가 더 편해요.|That place is more comfortable.|Say that place is the more comfortable option.|comfortable
here-than-there|여기가 저기보다 더 조용해요.|This place is quieter than that place.|Make the comparison explicit: this place is quieter than that place.|quiet
there-than-here|저기가 여기보다 더 커요.|That place is bigger than this place.|Say that place is bigger than this place.|big
book-compare|이 책이 저 책보다 더 재미있어요.|This book is more interesting than that book.|Compare the two books: this one is more interesting.
coffee-prefer|저는 차보다 커피를 더 좋아해요.|I prefer coffee to tea.|Give your personal preference for coffee over tea.|like
tea-prefer|저는 커피보다 차를 더 좋아해요.|I prefer tea to coffee.|Give your personal preference for tea over coffee.|like
this-prefer|저는 여기가 더 좋아요.|I prefer this place.|State your preference for this place.
that-prefer|저는 저기가 더 좋아요.|I prefer that place.|State your preference for that place.
which-better|어느 게 더 좋아요?|Which one do you prefer?|Ask which of the two options your friend prefers.
which-quiet|어느 게 더 조용해요?|Which one is quieter?|Ask which place is quieter.|quiet
which-book|어느 책이 더 재미있어요?|Which book is more interesting?|Ask which book is more interesting.
why-here|왜 여기가 더 좋아요?|Why do you prefer this place?|Ask for the reason behind the preference.
quiet-reason|조용해서 좋아요.|I like it because it is quiet.|Give quietness as the reason you like the place.|quiet
comfortable-reason|편해서 좋아요.|I like it because it is comfortable.|Give comfort as the reason you like the place.|comfortable
quiet-study|조용해서 여기에서 공부해요.|I study here because it is quiet.|Explain why you study at this place.|quiet
coffee-like|커피를 좋아해요.|I like coffee.|State the preference without a comparison.|like
book-like|책 읽는 걸 좋아해요.|I like reading books.|Bring back the activity preference.
known-do|해요.|I do it.|Bring back the ordinary action of doing.|do
compare|비교해요.|I compare them.|Build the ordinary action for comparing.|compare
decide|결정해요.|I decide.|Build the ordinary action for deciding.|decide
book-compare-action|책을 비교해요.|I compare the books.|Say that you compare the books.|compare
two-compare|두 곳을 비교해요.|I compare the two places.|Say that you compare the two places.|compare
now-decide|지금 결정해요.|I decide now.|Say that you decide now.|decide
not-decide|아직 결정 안 해요.|I am not deciding yet.|Say that you are not deciding yet.|decide
right|맞아요.|That is right.|Agree with the observation.
good|좋아요.|Sounds good.|Accept the choice.
'''),
[
B('more-of-a-quality','Compare the quality before you compare the noun',
'''더 means more. Put it before a description: 더 조용해요 means quieter; 더 편해요 means more comfortable. Keep the ordinary polite predicate. Korean does not need an English-style comparative ending on every describing word.
A descriptive predicate can finish the sentence without a separate word for is. 조용해요 means it is quiet; 편해요 means it is comfortable. Their dictionary forms use 하다 and the familiar 해요 change. For 크다, use the supplied 커요; 작다 gives 작아요.
Name the option being described. 여기가 더 조용해요 describes this place, while 저기가 더 편해요 describes that place. 가 marks the subject. If both options are visible, the other can remain understood. Otherwise name the comparison baseline, which we will build next.''',
['quiet','quieter','more-comfortable'],['bigger','smaller','here-quiet','there-comfortable'],
'Choose the quality that matters. Bigger, quieter, and better for you are different comparisons.',
[Q('Does Korean need a different comparative ending on each descriptive word here?','No. 더 goes before the description to express more of that quality.'),Q('Does 조용해요 need an extra verb meaning is?','No. The Korean descriptive predicate can finish the sentence itself.'),Q('What missing information might remain if you only say quieter?','The listener may need to know which place and what other place you are comparing it with.')]),
B('name-the-baseline','Attach than to the option used as the baseline',
'''보다 marks the comparison baseline: the option following than in English. In 여기가 저기보다 더 조용해요, this place is quieter and that place is the baseline. Keep 보다 with the baseline noun rather than translating the English word order.
Reverse the two places and you reverse the claim. The description can stay the same while its subject and baseline switch. Before speaking, decide which option has more of the quality. Clear noun roles prevent a fluent sentence from saying the opposite.
The structure also compares preferences. 저는 차보다 커피를 더 좋아해요 says you prefer coffee to tea. Tea is the baseline; coffee is what you like more. Coffee's object marker keeps its ordinary job. The verb still means like, now with a comparison.''',
['here-than-there','there-than-here','coffee-prefer'],['book-compare','tea-prefer','coffee-like','which-book'],
'Keep the subject or object, comparison baseline, and describing word distinct.',
[Q('Which option takes 보다 in this place is quieter than that place?','That place is the comparison baseline, so it takes 보다.'),Q('If you swap the subject and baseline, does the claim stay the same?','No. You reverse which option has more of the quality.'),Q('In preferring coffee to tea, which drink is the object of liking more?','Coffee is liked more; tea is the comparison baseline.')]),
B('a-preference-with-a-reason','Make your own view clear without speaking for everyone',
'''어느 게 comes from 어느 것이 and means which one when the options are clear. 어느 게 더 좋아요? asks for a preference. With books, name the noun: 어느 책이 더 재미있어요? Let your friend's judgment differ from yours.
저는 marks your perspective in 저는 저기가 더 좋아요. You prefer the other place; you are not denying every feature your friend mentioned. You can agree that this place is quieter while preferring the other's comfort.
Add a reason from the previous lesson: 조용해서 좋아요 means you like it because it is quiet; 편해서 좋아요 gives comfort as the reason. Then decide or leave the choice open. Our new verbs for comparing and deciding will reuse the ordinary action pattern you already know.''',
['which-better','quiet-reason','known-do'],['this-prefer','that-prefer','why-here','comfortable-reason','quiet-study'],
'A preference with a reason helps your friend understand your choice; it need not win an argument.',
[Q('When does which one have enough information to work?','When the options are already clear to both people.'),Q('What can 저는 do in a preference statement?','It can mark the statement as your own perspective rather than a universal verdict.'),Q('How can you explain the preference with an earlier building block?','Use the reason pattern, such as 조용해서 좋아요.')]),
],
[T('compare-transfer','compare','compare','Return to the ordinary polite action pattern. The new verb ends with the familiar doing stem. Keep its activity part and use the doing verb’s ordinary short form.','Build: I compare them.',pattern='present',form='비교해요',base='known-do'),
 T('decide-transfer','decide','decide','This new verb also uses the doing stem. You have not heard its finished ordinary action form in this lesson. Build it using the same change you already know.','Build: I decide.',pattern='present',form='결정해요',base='known-do')],
LL('''
which-quiet|here-quiet|This place is the quieter option in the imagined comparison. Say which one.
which-better|this-prefer|You prefer this place. Give your own preference.
why-here|quiet-reason|Quietness is the reason for your preference. Explain it.
which-book|book-compare|The book near you is more interesting than the other book. Make the comparison.
coffee-prefer|tea-prefer|Your friend prefers coffee. Your own preference is tea. State it as your perspective.
here-quiet|right|You agree that this place is quieter. Acknowledge the observation.
why-here|comfortable-reason|This time comfort is your reason for preferring the place. Give that reason.
which-better|that-prefer|You prefer the other place. Say so clearly without claiming your friend must agree.
'''),
[D('Two places, different priorities','You and a friend compare two cafés. This one is quieter; you prefer it for that reason.',
 ['which-quiet','here-quiet','which-better','this-prefer','why-here','quiet-reason','right','good']),
 D('Different preferences can coexist','Your friend likes coffee more than tea. Share your different preference, then compare books.',
 ['coffee-prefer','tea-prefer','book-like','which-book','book-compare','right','which-better','this-book-prefer'])],
['here-than-there','there-than-here','coffee-prefer','tea-prefer','which-better','quiet-reason','that-prefer','book-compare','book-compare-action','two-compare','now-decide','not-decide','comfortable-reason','which-book','here-quiet','quiet-study'],
['book-compare-action','now-decide','coffee-prefer','tea-prefer','which-better','quiet-reason','book-compare','that-prefer'],
'Compare two real choices with a friend. Say which feature differs, ask which option they prefer, and explain your own preference with one reason. Keep the comparison baseline clear.',
['보다 marks the baseline, not the object automatically; reversing the noun roles reverses the comparison.','The held-out actions compare and decide deliberately reuse the earlier ordinary-action pattern alongside the new comparison structure.']
))

UNITS[4]['words'].append(W('two-places','두 곳을','two places, marked as the object'))
for r in UNITS[4]['refs']:
    if r['id'] in ['known-do','compare','decide','book-compare-action','two-compare','now-decide','not-decide']:
        r['pattern']='present'
# Explicit bases only where a general model search could select the wrong variant.
UNITS[1]['transfers'][0]['base']='go'
UNITS[1]['transfers'][1]['base']='go'
UNITS[2]['transfers'][0]['base']='study-rest'
UNITS[2]['transfers'][1]['base']='study-rest'
UNITS[3]['transfers'][0]['base']='work-tired'
UNITS[3]['transfers'][1]['base']='work-tired'

UNITS[3]['refs'].append(R('wait-late-short','기다려서 늦었어요.','I was late because I waited.','Explain that waiting made you late.','wait','reason'))
UNITS[3]['refs'].append(R('jisu-wait','지수 씨를 기다렸어요.','I waited for Jisu.','Specify that the person you waited for was Jisu.','wait','past'))
UNITS[3]['dialogues'][0]['context']='Your friend asks why you cannot join today and suggests another day. They also notice you look tired and ask about it.'
UNITS[4]['refs'].append(R('this-book-prefer','저는 이 책이 더 좋아요.','I prefer this book.','State your preference for this book.',pattern='compare'))
UNITS[4]['dialogues'][1]['context']='At a café, you and a friend discuss the drink you prefer and then compare two books to read. Your preferences can differ.'
