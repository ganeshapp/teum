"""Original bridge lessons: necessity, attempts, sequence, conditions, descriptions."""
from authoring import V, W, R, B, T, L, D, U, Q


def rr(pattern, text):
    return [R(*line.split('|'), pattern=pattern)
            for line in text.strip().splitlines() if line.strip()]


UNITS = []

UNITS.append(U(
    16, 'What needs to happen?',
    'Explain a practical need, ask what someone needs to do, and find a plan that works around real commitments.',
    'need', '아/어 joining form + 야 해요',
    ['present', 'past', 'ability', 'suggest', 'reason'],
    [V('go', '가다', 'go', '가'), V('eat', '먹다', 'eat', '먹'),
     V('rest', '쉬다', 'rest', '쉬'), V('prepare', '준비하다', 'prepare', '준비하'),
     V('work', '일하다', 'work', '일하'), V('meet', '만나다', 'meet', '만나'),
     V('check', '확인하다', 'check or confirm', '확인하'),
     V('charge', '충전하다', 'charge a battery', '충전하')],
    [W('early', '일찍', 'early'), W('snack', '간식', 'snack'),
     W('water', '물', 'water'), W('phone', '휴대전화', 'mobile phone'),
     W('six', '여섯 시', "six o'clock"), W('seven', '일곱 시', "seven o'clock"),
     W('station-front', '역 앞', 'in front of the station'), W('tomorrow', '내일', 'tomorrow'),
     W('why', '왜', 'why'), W('first', '먼저', 'first')],
    rr('need', '''
meal-suggest|오늘 같이 밥을 먹을까요?|Shall we eat together today?|Suggest having a meal together today.|eat
time-question|좋아요. 몇 시에 만날까요?|Sounds good. What time shall we meet?|Accept the meal idea and ask what time to meet.|meet
six-question|여섯 시에 만날 수 있어요?|Can you meet at six?|Ask whether six is possible.|meet
work-six|미안해요. 여섯 시에는 일해야 해요.|Sorry. I have to work at six.|Explain that you cannot meet at six because you have to work.|work
seven-question|그럼 일곱 시는 어때요?|Then how about seven?|Offer seven as an alternative.|
seven-yes|네, 일곱 시에는 만날 수 있어요.|Yes, I can meet at seven.|Say seven works for you.|meet
where-question|어디에서 만날까요?|Where shall we meet?|Ask where to meet.|meet
station|역 앞에서 만나요.|Let's meet in front of the station.|Suggest meeting in front of the station.|meet
go-need|지금 가야 해요.|I need to go now.|Say you need to leave now.|go
eat-need|먼저 밥을 먹어야 해요.|I need to eat first.|Say you need to eat before doing anything else.|eat
rest-need|오늘은 쉬어야 해요.|I need to rest today.|Explain that today you need to rest.|rest
prepare-need|내일 준비해야 해요.|I need to prepare tomorrow.|Say tomorrow is when you need to prepare.|prepare
go-question|언제 가야 해요?|When do we need to go?|Ask when you need to go.|go
go-morning|아침에 일찍 가야 해요.|We need to go early in the morning.|Say you need to leave early in the morning.|go
why-early|왜 일찍 가야 해요?|Why do we need to go early?|Ask why an early departure is necessary.|go
meet-need|친구를 만나야 해요.|I need to meet a friend.|Explain that you need to meet a friend.|meet
what-prepare|뭘 준비해야 해요?|What do we need to prepare?|Ask what preparations are necessary.|prepare
water-snacks|물하고 간식을 준비해야 해요.|We need to prepare water and snacks.|Say that water and snacks need to be prepared.|prepare
tomorrow-question|내일 뭐 해야 해요?|What do we need to do tomorrow?|Ask about tomorrow’s necessary tasks.|
check-time|시간을 확인해야 해요.|I need to check the time.|Say you need to confirm the time.|check
charge-phone|휴대전화를 충전해야 해요.|I need to charge my phone.|Say you need to charge your phone.|charge
charge-question|휴대전화도 충전해야 해요?|Do we need to charge our phones too?|Check whether phone charging is also necessary.|charge
charge-today|네, 오늘 충전해야 해요.|Yes, we need to charge them today.|Say yes, charging needs to happen today.|charge
work-yesterday|어제 일해야 했어요.|I had to work yesterday.|Explain that yesterday you had to work.|work
worked-yesterday|어제 일했어요.|I worked yesterday.|State the completed fact that you worked yesterday.|work
cannot-today|오늘은 만날 수 없어요.|I cannot meet today.|Say that meeting today is not possible.|meet
want-tomorrow|내일 만나고 싶어요.|I would like to meet tomorrow.|Say you would like to meet tomorrow instead.|meet
rest-why|왜 쉬어야 해요?|Why do you need to rest?|Ask why your friend needs rest.|rest
work-reason|오늘 많이 일해서 쉬어야 해요.|I need to rest because I worked a lot today.|Give your heavy workday as the reason you need rest.|rest
can-tomorrow|내일 만날 수 있어요?|Can you meet tomorrow?|Ask whether tomorrow is possible.|meet
'''),
    [B('need-build', 'Name a need, not just an action',
       """You already distinguish going, wanting, and ability. For necessity, take the familiar present joining form, remove 요, and add 야 해요. Thus 가요 becomes 가야 해요. This says the situation requires the action, rather than merely making it possible.
Keep the joining vowel: 먹어요 gives 먹어야 해요. The 어 stays. For a do verb, 해요 becomes 해야 해요. So 준비해야 해요 means preparation is necessary. Do not attach this construction to the complete dictionary form.
Time and order stay outside the ending. 지금 가야 해요 names a need now. 먼저 밥을 먹어야 해요 puts eating first. 오늘은 쉬어야 해요 explains today's need for rest. These can describe your situation without commanding someone else. Choose necessity only when that is what you mean.""",
       ['go-need', 'eat-need', 'prepare-need'],
       ['rest-need', 'go-need', 'eat-need', 'prepare-need'],
       "Reuse the joining form, but choose necessity only when you mean a need. Add a time or order that helps your listener understand the situation.",
       [Q('What do you keep from 먹어요 before adding the need expression?', 'Keep 먹어 and add 야 해요: 먹어야 해요.'),
        Q('Does 할 수 있어요 mean the same as 해야 해요?', 'No. The first says an action is possible. The second says it is necessary.'),
        Q('If the need changes from today to tomorrow, which part changes?', 'Change the time word. The necessity construction can remain the same.')]),
     B('need-questions', 'Ask what, when, and why',
       """Turn a necessity statement into a question by asking for the missing detail. 언제 가야 해요? asks when going is necessary. 뭘 준비해야 해요? asks what needs preparing. Keep the action and ending; change the detail you want to discover.
Match your answer to that detail. 아침에 일찍 가야 해요 supplies a time. 친구를 만나야 해요 can explain why an early departure matters. You can connect a reason with earlier grammar, but a separate clear sentence also works.
For shared preparations, 물하고 간식을 준비해야 해요 names water and snacks. It does not assign both jobs to you. Establish the need before dividing responsibility. Today's construction identifies a requirement; it does not report completion or make a promise. Those are separate conversational jobs.""",
       ['go-question', 'what-prepare', 'why-early'],
       ['go-morning', 'water-snacks', 'meet-need', 'tomorrow-question'],
       "Listen for the missing detail: time, reason, or required items. Answer that question before adding more information. A need does not automatically assign responsibility.",
       [Q('Your friend asks 언제 가야 해요. Should your first answer name a time or a reason?', 'A time. 아침에 일찍 가야 해요 answers when.'),
        Q('Does 뭘 준비해야 해요 ask whether preparation is enjoyable?', 'No. It asks which things need to be prepared for the situation.'),
        Q('If you say water and snacks need preparing, have you necessarily promised to do both jobs yourself?', 'No. You have named the need. Who will take each job is another part of the conversation.')]),
     B('need-arrange', 'Explain a limit and offer another possibility',
       """A need can explain a conflict: 여섯 시에는 일해야 해요 says work occupies six. Offer a workable alternative with 일곱 시에는 만날 수 있어요. A need at one time does not rule out a possibility at another.
For past necessity, put the final do expression in the past: 일해야 했어요. Compare 어제 일했어요, which reports working, with 어제 일해야 했어요, which emphasizes the obligation. A past need does not always prove the action was completed; listen to the context.
Adding 안 before the action does not mean do not have to. It can make not doing the action necessary. Later, permission grammar will express lack of obligation. For now, use positive needs, and familiar cannot or want statements for limits and alternatives.""",
       ['work-six', 'work-yesterday', 'cannot-today'],
       ['seven-yes', 'worked-yesterday', 'want-tomorrow', 'work-reason'],
       "Keep obligation, completed action, and possibility separate. Next, apply the necessity construction to two new do verbs before hearing their complete forms.",
       [Q('Why can you say you have to work at six but can meet at seven without contradicting yourself?', 'The times differ. A need at six does not rule out a meeting at seven.'),
        Q('What does 일해야 했어요 emphasize that 일했어요 does not?', 'It emphasizes that working was necessary. 일했어요 directly states that the work happened.'),
        Q('Can you safely translate do not have to by adding 안 to today’s necessity expression?', 'No. That can make not doing the action necessary. A separate permission construction will express lack of obligation.')])],
    [T('check-need', 'check', 'check-time', 'This is a do verb. Use its familiar do joining shape, then the necessity expression. Put the time as the thing being checked.', 'Before arranging the meeting, say you need to confirm the time.', form='확인해야 해요', base='prepare-need'),
     T('charge-need', 'charge', 'charge-phone', 'This is another do verb. Keep the same necessity construction and change the action. Put your phone before the verb.', 'You are preparing to go out. Say you need to charge your phone.', form='충전해야 해요', base='prepare-need')],
    [L('meal-suggest', 'time-question', "You like the meal idea. Accept and ask when to meet."),
     L('six-question', 'work-six', "You have to work at six. Explain the conflict."),
     L('seven-question', 'seven-yes', "Seven works for you. Respond to the alternative."),
     L('go-question', 'go-morning', "You need to leave early in the morning. Say when."),
     L('why-early', 'meet-need', "You must leave early to meet a friend. Explain why."),
     L('what-prepare', 'water-snacks', "Water and snacks need preparing. Name those items."),
     L('charge-question', 'charge-today', "The phones need charging today. Confirm that."),
     L('rest-why', 'work-reason', "You worked a lot today and need rest. Explain why.")],
    [D('Rehearse: find a workable dinner time', "You want dinner together. Six conflicts with work; seven works. Suggest meeting in front of the station.",
       ['meal-suggest', 'time-question', 'six-question', 'work-six', 'seven-question', 'seven-yes', 'where-question', 'station']),
     D('Switch: prepare for tomorrow', "Tomorrow you must leave early to meet a friend. Prepare water and snacks, and charge the phones today.",
       ['tomorrow-question', 'go-morning', 'why-early', 'meet-need', 'what-prepare', 'water-snacks', 'charge-question', 'charge-today'])],
    ['check-time', 'work-six', 'rest-need', 'go-question', 'charge-phone', 'seven-yes', 'water-snacks', 'worked-yesterday', 'eat-need', 'want-tomorrow', 'work-yesterday', 'why-early', 'prepare-need', 'meet-need', 'cannot-today', 'work-reason'],
    ['check-time', 'charge-phone', 'work-six', 'seven-yes', 'what-prepare', 'rest-need', 'work-yesterday', 'go-question'],
    "Tell a friend one thing you need to do, then offer a time or alternative that still makes a shared plan possible. When you hear a need, ask a useful follow-up: what, when, or why? Keep the conversation about this situation instead of turning the grammar into instructions for everyone.",
    ['Negating the action does not mean that the action is optional. Lack of obligation is taught with permission later.',
     'The past necessity form describes a past need; it does not always establish that the action was completed.']
))

UNITS.append(U(
    17, 'Give it a try',
    'Suggest a manageable first attempt, say what you have tried, and follow a friend’s recommendation with a real response.',
    'try', '아/어 joining form + 봐요 / 봤어요 / 보고 싶어요',
    ['present', 'past', 'want', 'suggest', 'enjoy'],
    [V('eat', '먹다', 'eat', '먹'), V('go', '가다', 'go', '가'),
     V('read', '읽다', 'read', '읽'), V('cook', '요리하다', 'cook', '요리하'),
     V('ride', '타다', 'ride', '타'), V('use', '사용하다', 'use', '사용하')],
    [W('once', '한번', 'as a try; give it a go'), W('yet', '아직', 'yet'),
     W('spicy-food', '매운 음식', 'spicy food', 'A useful food phrase; its adjective description is supplied as a whole.'),
     W('stew', '김치찌개', 'kimchi stew'), W('bicycle', '자전거', 'bicycle'),
     W('app', '앱', 'app'), W('map', '지도', 'map'), W('first', '처음', 'first time'),
     W('how', '어땠어요?', 'How was it?'), W('fun', '재미있었어요', 'It was fun')],
    rr('try', '''
eat-tried-question|이거 먹어 봤어요?|Have you tried eating this?|Ask whether your friend has tried this food.|eat
eat-not-yet|아니요, 아직 안 먹어 봤어요.|No, I have not tried it yet.|Say this food is still new to you.|eat
eat-try|한번 먹어 봐요.|Give it a try.|Encourage your friend to try eating it once.|eat
eat-want|네, 먹어 보고 싶어요.|Yes, I would like to try it.|Say you would like to try the food.|eat
spicy-question|매운 음식을 좋아해요?|Do you like spicy food?|Ask whether your friend likes spicy food.|
like-yes|네, 좋아해요.|Yes, I do.|Say yes, you like it.|
kimchi-try|그럼 이 김치도 먹어 봐요.|Then try this kimchi too.|Knowing your friend likes spicy food, suggest trying this kimchi.|eat
together-eat|좋아요. 같이 먹어요.|Sounds good. Let's eat together.|Accept the food suggestion and invite your friend to eat with you.|eat
go-try|한번 가 봐요.|Try going there.|Suggest giving a place a visit.|go
read-try|이 책을 읽어 봐요.|Try reading this book.|Recommend a book by suggesting a first reading attempt.|read
cook-try|김치찌개를 요리해 봐요.|Try cooking kimchi stew.|Suggest trying to cook kimchi stew.|cook
go-tried|그 카페에 가 봤어요.|I have tried visiting that café.|Say you have visited that café before.|go
read-tried|이 책을 읽어 봤어요.|I have tried reading this book.|Say you have tried reading this book.|read
cook-tried|김치찌개를 요리해 봤어요.|I have tried cooking kimchi stew.|Say you have tried cooking kimchi stew.|cook
read-want|이 책을 읽어 보고 싶어요.|I would like to try reading this book.|Express interest in trying this book.|read
go-want|그 카페에 가 보고 싶어요.|I would like to visit that café.|Say you would like to try visiting that café.|go
cook-question|한국 음식을 요리해 봤어요?|Have you tried cooking Korean food?|Ask whether your friend has tried cooking Korean food.|cook
how|어땠어요?|How was it?|Ask how the attempt went.|
fun|재미있었어요.|It was fun.|Say the activity was fun.|
ride-try|자전거를 타 봐요.|Try riding a bicycle.|Suggest trying a bike ride.|ride
use-try|이 앱을 사용해 봐요.|Try using this app.|Suggest giving this app a try.|use
use-question|이 앱을 사용해 봤어요?|Have you tried using this app?|Ask about your friend's experience with this app.|use
first-time|아니요, 처음이에요.|No, this is my first time.|Say the app is new to you.|
map-question|지도를 볼 수 있어요?|Can I see a map?|Ask whether you can see a map in the app.|
map-yes|네, 여기에서 볼 수 있어요.|Yes, you can see it here.|Show your friend where the map is available.|
use-suggest|그럼 한번 사용해 볼까요?|Then shall we give it a try?|Suggest trying the app together.|use
use-together|좋아요. 같이 사용해 봐요.|Sounds good. Let's try using it together.|Accept and suggest trying the app together.|use
ride-suggest|내일 자전거를 탈까요?|Shall we ride bicycles tomorrow?|Suggest a bike ride tomorrow.|ride
ride-want|네, 한번 타 보고 싶어요.|Yes, I would like to try riding.|Accept with interest in trying the bike ride.|ride
cook-together|같이 요리해 볼까요?|Shall we try cooking together?|Suggest trying a cooking activity together.|cook
'''),
    [B('try-action', 'Make the first step smaller',
       """To offer a first attempt, keep an action's joining form and add 봐요. Thus 먹어요 gives 먹어 봐요. Here the added verb means trying the eating action, not looking at food. 한번 makes that trial meaning clear.
Reuse known joining forms. 가요 gives 가 봐요; 읽어요 gives 읽어 봐요. A do verb uses 해, so 요리하다 becomes 요리해 봐요. Do not attach the try expression to the complete dictionary form.
Context gives the sentence its purpose. When recommending food or a book, 먹어 봐요 and 읽어 봐요 invite a trial. To explicitly suggest a shared attempt, use 같이 요리해 볼까요? The action stays in its joining form; the final ending makes the whole idea a question about doing it together.""",
       ['eat-try', 'read-try', 'cook-together'],
       ['go-try', 'cook-try', 'kimchi-try', 'read-try'],
       "Keep the action's joining form. The final ending makes the trial a suggestion, question, or report.",
       [Q('In 먹어 봐요, does 봐요 mean look at the food or try eating it?', 'It means try the eating action. It is part of a combined construction.'),
        Q('What joining form links a do verb such as 요리하다 to the try expression?', 'Use 해: 요리해 봐요.'),
        Q('How can you make the suggestion explicitly about trying an activity together?', 'Use the shared suggestion ending on the try verb: 같이 요리해 볼까요?')]),
     B('try-past', 'Talk about the attempt you made',
       """To report a past attempt, change the final try verb to 봤어요. Keep the action's joining form: 먹어 봤어요. With a questioning voice, 먹어 봤어요? asks whether someone has tried it. A later turn can locate the event in time.
The parts have separate jobs: 요리해 names cooking, while 봤어요 makes the attempt past. Do not add another past ending to 요리해. After 김치찌개를 요리해 봤어요, a friend can ask 어땠어요? You can answer 재미있었어요 if it was fun.
Trying does not guarantee success or enjoyment. Ask how it went rather than assuming the result. If the food is new, 아직 안 먹어 봤어요 says so. Offer a first attempt instead of asking details about an experience that never happened.""",
       ['go-tried', 'cook-tried', 'eat-not-yet'],
       ['eat-tried-question', 'read-tried', 'cook-question', 'how', 'fun'],
       "An attempt is not proof of success. Keep past marking on the final try verb and follow the answer you hear.",
       [Q('Which part changes to put 요리해 봐요 in the past?', 'The final try verb changes: 요리해 봤어요. The cooking joining form stays the same.'),
        Q('Does saying you tried a recipe prove you cooked it successfully?', 'No. It reports an attempt. Ask how it went to learn the result.'),
        Q('Your friend says they have not tried the food yet. What is a useful next move?', 'Offer a first try or ask about their interest, rather than asking when they ate it.')]),
     B('try-interest', 'Combine trying with wanting',
       """You already attach 고 싶어요 to an action stem to express wanting. That action can be trying: 먹어 보고 싶어요 means you would like to try eating it. Keep 먹어 as the joining part, then put the want expression after the try verb's stem.
Change the activity while keeping that structure. 읽어 보고 싶어요 expresses interest in a book; 가 보고 싶어요 expresses interest in a visit. Neither claims a completed attempt or promises immediate action. You can still discuss when it might work.
Make recommendations fit the listener. Ask about a food preference, or explain one useful feature of an unfamiliar app. Listen for past experience, current interest, or an invitation: the same action can carry each meaning, and each calls for a different response.""",
       ['eat-want', 'read-want', 'go-want'],
       ['cook-together', 'eat-want', 'go-want', 'together-eat'],
       "Distinguish tried, want to try, and suggest trying together. Next, build two invitations with new actions.",
       [Q('Does 먹어 보고 싶어요 say the attempt has already happened?', 'No. It expresses interest in trying it. 먹어 봤어요 reports an attempt in the past.'),
        Q('Which stem takes 고 싶어요 in the combined try-and-want construction?', 'The stem of 보다, the try verb. Keep the earlier action in its joining form, as in 읽어 보고 싶어요.'),
        Q('Why ask whether someone likes spicy food before recommending a kimchi tasting?', 'The preference helps the recommendation fit the person. The grammar should support their interests, not replace listening.')])],
    [T('ride-attempt', 'ride', 'ride-try', 'The action has the same joining vowel as go. Keep that joining form and add the try expression. Put bicycle before the action.', 'Suggest giving a bicycle ride a try.', form='타 봐요', base='go-try'),
     T('use-attempt', 'use', 'use-try', 'This is a do verb. Reuse the joining shape you practiced for cooking, followed by the try expression. Name this app first.', 'Suggest that your friend try using this app.', form='사용해 봐요', base='cook-try')],
    [L('eat-tried-question', 'eat-not-yet', "You have not tried this food. Say it is new."),
     L('eat-try', 'eat-want', "You want to try the food. Express that interest."),
     L('spicy-question', 'like-yes', "You like spicy food. Answer the question."),
     L('cook-question', 'cook-tried', "You have tried cooking kimchi stew. Share that experience."),
     L('how', 'fun', "The cooking was fun. Give your reaction."),
     L('use-question', 'first-time', "The app is new to you. Say so."),
     L('map-question', 'map-yes', "The map is available here. Point it out."),
     L('ride-suggest', 'ride-want', "You want to try riding. Respond to the invitation.")],
    [D('Rehearse: try a food together', "The food is new to you and you want to try it. You like spicy food. Accept kimchi too, and invite your friend to eat together.",
       ['eat-tried-question', 'eat-not-yet', 'eat-try', 'eat-want', 'spicy-question', 'like-yes', 'kimchi-try', 'together-eat']),
     D('Switch: an app and a bike ride', "Your friend introduces a cycling app. Ask about its map, accept trying it together, then express interest in riding tomorrow.",
       ['use-question', 'first-time', 'use-try', 'map-question', 'map-yes', 'use-together', 'ride-suggest', 'ride-want'])],
    ['ride-try', 'cook-tried', 'eat-want', 'go-try', 'use-try', 'eat-not-yet', 'read-tried', 'go-want', 'cook-together', 'how', 'read-want', 'go-tried', 'kimchi-try', 'cook-question', 'eat-tried-question', 'fun'],
    ['ride-try', 'use-try', 'cook-tried', 'eat-not-yet', 'read-want', 'cook-together', 'go-try', 'how'],
    "Make one recommendation that fits something your friend enjoys, or say what you would like to try yourself. If they have already tried it, ask how it went. If it is new, leave room for curiosity or refusal. A small attempt is an invitation to a conversation, not a test of enthusiasm.",
    ['A tried action does not guarantee success or completion.',
     'The past ending belongs on the final try verb; the earlier action keeps its joining form.']
))

UNITS.append(U(
    18, 'Before this, after that',
    'Put two actions in a clear order, ask about a friend’s next step, and arrange a meeting around the things you both need to do.',
    'sequence', 'verb stem + 기 전에; verb stem + (으)ㄴ 후에',
    ['present', 'past', 'future', 'request', 'need', 'connect'],
    [V('eat', '먹다', 'eat', '먹'), V('go', '가다', 'go', '가'),
     V('finish', '끝내다', 'finish something', '끝내'), V('meet', '만나다', 'meet', '만나'),
     V('arrive', '도착하다', 'arrive', '도착하'),
     V('depart', '출발하다', 'set off or depart', '출발하')],
    [W('before', '전에', 'before'), W('after', '후에', 'after'),
     W('work', '일', 'work'), W('lunch', '점심', 'lunch'), W('time', '시간', 'time'),
     W('station', '역', 'station'), W('first', '먼저', 'first'),
     W('call', '전화해요', 'call on the phone'), W('understood', '알겠어요', 'I understand; okay')],
    rr('sequence', '''
after-work-question|오늘 일을 끝낸 후에 뭐 할 거예요?|What will you do after finishing work today?|Ask about your friend's plan after work today.|finish
meet-plan|친구를 만날 거예요.|I am going to meet a friend.|Say you plan to meet a friend.|meet
before-meet-question|만나기 전에 밥을 먹을 거예요?|Are you going to eat before meeting?|Ask whether your friend will eat before the meeting.|meet
after-meet-eat|아니요, 친구를 만난 후에 같이 먹을 거예요.|No, after meeting my friend we will eat together.|Correct the order: meet the friend first, then eat together.|meet
where-meet|어디에서 만날 거예요?|Where are you going to meet?|Ask the planned meeting place.|meet
station-meet|역 앞에서 만날 거예요.|We will meet in front of the station.|Say where you plan to meet.|meet
before-home-call|집에 가기 전에 전화해 주세요.|Please call before going home.|Ask your friend to call before heading home.|go
understood|네, 알겠어요.|Okay, I understand.|Acknowledge the request.|
before-eat|밥을 먹기 전에 물을 마셔요.|I drink water before eating.|Describe drinking water before your meal.|eat
before-meet-call|친구를 만나기 전에 전화해요.|I call before meeting my friend.|Say you call your friend before meeting them.|meet
before-go-eat|가기 전에 밥을 먹어야 해요.|I need to eat before going.|Say eating needs to happen before you leave.|go
before-finish-question|일을 끝내기 전에 전화할 수 있어요?|Can you call before finishing work?|Ask whether a call before finishing work is possible.|finish
after-eat-coffee|밥을 먹은 후에 커피를 마셔요.|I drink coffee after eating.|Place coffee after the meal.|eat
after-finish-meet|일을 끝낸 후에 친구를 만나요.|I meet a friend after finishing work.|Say work finishes before you meet a friend.|finish
after-meet-home|친구를 만난 후에 집에 가요.|I go home after meeting my friend.|Put the meeting before going home.|meet
after-eat-past|밥을 먹은 후에 커피를 마셨어요.|I drank coffee after eating.|Tell a past sequence: food, then coffee.|eat
before-go-past|가기 전에 밥을 먹었어요.|I ate before going.|Say that before you left, you ate.|go
after-work-plan|일을 끝낸 후에 친구를 만날 거예요.|I will meet a friend after finishing work.|Plan to finish work first and then meet a friend.|finish
after-arrive-call|집에 도착한 후에 전화해요.|I call after arriving home.|Say you call once you have arrived home.|arrive
before-depart-call|출발하기 전에 전화해 주세요.|Please call before setting off.|Ask for a call before the journey starts.|depart
depart-when|언제 출발할까요?|When shall we set off?|Ask when to start the trip.|depart
after-lunch-depart|점심을 먹은 후에 출발해요.|Let's set off after lunch.|Suggest lunch first, departure afterwards.|eat
before-depart-what|출발하기 전에 뭐 해야 해요?|What do we need to do before setting off?|Ask what needs doing before the trip starts.|depart
check-time|시간을 확인해야 해요.|We need to confirm the time.|Say that the time needs checking.|
after-station-question|역에 도착한 후에 뭐 할까요?|What shall we do after arriving at the station?|Ask for the next action after station arrival.|arrive
meet-friend|친구를 만나요.|Let's meet our friend.|Suggest meeting your friend.|meet
before-meet-coffee|친구를 만나기 전에 커피를 마실까요?|Shall we have coffee before meeting our friend?|Suggest a coffee before the meeting.|meet
coffee-first|좋아요. 먼저 커피를 마셔요.|Sounds good. Let's have coffee first.|Accept coffee as the first step.|
eat-first|먼저 밥을 먹어요.|Let's eat first.|Clarify that eating is the first action.|eat
after-eat-what|밥을 먹은 후에 뭐 해요?|What do you do after eating?|Ask what follows the meal.|eat
'''),
    [B('sequence-before', 'Name what happens before an action',
       """Attach 기 전에 to the action stem. 먹다 becomes 먹기 전에. In 밥을 먹기 전에 물을 마셔요, drinking happens first. Eating is mentioned first but provides the anchor that the drinking happens before.
Use the stem directly: 가다 becomes 가기 전에, and 만나다 becomes 만나기 전에. You do not select a present joining vowel. The same 기 전에 connects each anchor to the main action that must happen earlier.
The final clause supplies the purpose. 집에 가기 전에 전화해 주세요 requests an earlier call. 가기 전에 밥을 먹어야 해요 makes eating an earlier necessity. Listen for the action attached to 전에, then identify what happens before it. Word order and event order are not always the same.""",
       ['before-eat', 'before-meet-call', 'before-home-call'],
       ['before-go-eat', 'before-finish-question', 'before-meet-question', 'before-home-call'],
       "The action before 전에 is the anchor. The final clause happens earlier. If confused, use 먼저 for the first step, then rebuild the sequence.",
       [Q('In 밥을 먹기 전에 물을 마셔요, does eating or drinking happen first?', 'Drinking happens first. Eating is the anchor that the drinking happens before.'),
        Q('Do you need the present joining vowel before 기 전에?', 'No. Attach it directly to the stem: 가기 전에, 먹기 전에, 만나기 전에.'),
        Q('Which part of 집에 가기 전에 전화해 주세요 makes the sentence a request?', '전화해 주세요 at the end. The first part only sets the required order.')]),
     B('sequence-after', 'Make the first action complete',
       """Before 후에, use a completed-action description. 먹다 has a consonant-ending stem, giving 먹은 후에. In 밥을 먹은 후에 커피를 마셔요, food comes first. Compare 먹기 전에: changing the connector reverses the order.
After a vowel, add the final consonant heard in 만난 and 끝낸. Thus 만나다 gives 만난 후에, and 끝내다 gives 끝낸 후에. 일을 끝낸 후에 친구를 만나요 puts completed work before meeting. Complete here means relative to the next action, not necessarily yesterday.
The final verb locates the overall sequence. 밥을 먹은 후에 커피를 마셨어요 reports the past. 일을 끝낸 후에 친구를 만날 거예요 plans the future. In either case, the first action finishes before the second happens. Keep that order separate from the sentence's overall time.""",
       ['after-eat-coffee', 'after-finish-meet', 'after-work-plan'],
       ['after-meet-home', 'after-eat-past', 'after-work-plan', 'after-eat-what'],
       "Choose before or after; the main verb supplies the tense.",
       [Q('How does eat differ from meet before 후에?', 'Eat has a consonant-ending stem, giving 먹은 후에. Meet has a vowel-ending stem, giving 만난 후에.'),
        Q('Does 끝낸 후에 force the whole sentence to describe something that already happened yesterday?', 'No. The work must be complete before the next action. The full sequence can still be a future plan.'),
        Q('Where do you put the past meaning when reporting that you drank coffee after eating?', 'Use the past main action at the end: 밥을 먹은 후에 커피를 마셨어요.')]),
     B('sequence-arrange', 'Check the order together',
       """Check your friend's intended order: 만나기 전에 밥을 먹을 거예요? asks whether food comes before meeting. If not, 친구를 만난 후에 같이 먹을 거예요 corrects the order. The activities stay the same; their relationship changes.
The same plan can have different anchors. Eating before leaving means leaving after eating. When asked about departure, lunch can be the completed first event. When asked about preparation, name what must happen before departure. Either is clearer than an unordered list.
Agree on one transition at a time, then confirm its place or time. Keep the order frame and change the final verb for yesterday or tomorrow. Next, arriving and setting off become new anchors. Decide which event happens first before choosing its Korean form.""",
       ['before-meet-question', 'after-meet-eat', 'before-go-past'],
       ['eat-first', 'after-eat-what', 'before-meet-coffee', 'after-work-question'],
       "Build a call after arrival and one before departure.",
       [Q('Your friend assumes you will eat before meeting. How do you correct the order without changing the two activities?', 'Say you will eat after meeting: 친구를 만난 후에 같이 먹을 거예요.'),
        Q('If eating happens before leaving, which action is complete before departure?', 'Eating. You can describe the plan as leaving after eating.'),
        Q('Why can before or after be clearer than simply connecting two actions with and?', 'They state the order explicitly. And may list activities without making the required sequence clear.')])],
    [T('arrival-after', 'arrive', 'after-arrive-call', 'Arrival is a do verb. Use its completed-action description with the after construction, then add the sentence for calling.', 'Say that you call after arriving home.', form='도착한 후에', base='after-finish-meet'),
     T('departure-before', 'depart', 'before-depart-call', 'Attach the before construction directly to the stem, then request a call. Do not add past tense.', 'Ask your friend to call before setting off.', form='출발하기 전에', base='before-home-call')],
    [L('after-work-question', 'meet-plan', "After work, you plan to meet a friend. Say so."),
     L('before-meet-question', 'after-meet-eat', "Correct the order: you will meet first, then eat together."),
     L('where-meet', 'station-meet', "You will meet in front of the station. Give the place."),
     L('before-home-call', 'understood', "You understand and accept the request. Acknowledge it."),
     L('depart-when', 'after-lunch-depart', "Suggest setting off after lunch."),
     L('before-depart-what', 'check-time', "Before departure, you need to confirm the time. Name that task."),
     L('after-station-question', 'meet-friend', "After arrival, the next step is meeting your friend. Say so."),
     L('before-meet-coffee', 'coffee-first', "Coffee before the meeting works for you. Accept that first step.")],
    [D('Rehearse: an evening in order', "After work, meet a friend at the station, then eat together. Accept the request to call before going home.",
       ['after-work-question', 'meet-plan', 'before-meet-question', 'after-meet-eat', 'where-meet', 'station-meet', 'before-home-call', 'understood']),
     D('Switch: plan a short trip', "Leave after lunch and check the time beforehand. After reaching the station, meet your friend. Agree to coffee before that meeting.",
       ['depart-when', 'after-lunch-depart', 'before-depart-what', 'check-time', 'after-station-question', 'meet-friend', 'before-meet-coffee', 'coffee-first'])],
    ['after-arrive-call', 'before-eat', 'after-work-plan', 'before-depart-call', 'before-go-past', 'after-eat-coffee', 'before-home-call', 'after-meet-eat', 'before-go-eat', 'after-eat-past', 'before-finish-question', 'after-meet-home', 'before-meet-coffee', 'after-work-question', 'eat-first', 'check-time'],
    ['after-arrive-call', 'before-depart-call', 'after-meet-eat', 'before-home-call', 'after-work-plan', 'before-go-past', 'after-eat-coffee', 'before-go-eat'],
    "Connect two real actions in a plan. Check your friend's order, and clarify any differences.",
    ['Before attaches directly to the stem; after uses a completed-action description.',
     'Completed relative to the next action is not the same as a sentence-wide past tense.']
))

UNITS.append(U(
    19, 'If that works for you',
    'Make flexible plans, respond to changing circumstances, and connect a condition with a useful next action.',
    'condition', 'verb stem + (으)면',
    ['present', 'negative', 'future', 'request', 'suggest', 'sequence'],
    [V('go', '가다', 'go', '가'), V('eat', '먹다', 'eat', '먹'),
     V('have', '있다', 'have; exist', '있'), V('come', '오다', 'come', '오'),
     V('end', '끝나다', 'finish or come to an end', '끝나', 'The event or work ends; this differs from someone finishing a task with 끝내다.'),
     V('arrive', '도착하다', 'arrive', '도착하')],
    [W('time', '시간', 'time'), W('rain', '비', 'rain'),
     W('no-time', '시간이 없어요', 'I do not have time'), W('park', '공원', 'park'),
     W('cafe', '카페', 'café'), W('two', '두 시', "two o'clock"),
     W('six', '여섯 시', "six o'clock"), W('next-time', '다음에', 'next time'),
     W('how-handle', '어떻게 해요?', 'What do we do?'), W('understood', '알겠어요', 'I understand; okay')],
    rr('condition', '''
park-suggest|내일 같이 공원에 갈까요?|Shall we go to the park together tomorrow?|Suggest a park visit tomorrow.|go
time-go|네, 시간이 있으면 같이 가요.|Yes, if we have time, let's go together.|Accept the park idea subject to having time.|have
rain-question|내일 비가 와요?|Will it rain tomorrow?|Ask whether rain is expected tomorrow.|come
rain-yes|네, 내일 비가 와요.|Yes, it will rain tomorrow.|Say tomorrow's forecast is rain.|come
rain-where|비가 오면 어디에서 만날까요?|Where shall we meet if it rains?|Ask for a meeting place in case it rains.|come
cafe-meet|카페에서 만나요.|Let's meet at a café.|Suggest the café as your meeting place.|
meeting-time|몇 시에 만날까요?|What time shall we meet?|Ask for a meeting time.|
two-meet|두 시에 만나요.|Let's meet at two.|Suggest meeting at two.|
time-question|시간이 있으면 같이 밥을 먹을까요?|If you have time, shall we eat together?|Make the meal suggestion conditional on free time.|have
go-call|집에 가면 전화해 주세요.|Please call when you get home.|Ask for a call once your friend gets home.|go
eat-coffee|밥을 먹으면 커피를 마셔요.|When I have a meal, I drink coffee afterwards.|Describe coffee as what follows when you eat.|eat
rain-cafe|비가 오면 카페에서 만나요.|If it rains, let's meet at a café.|Propose a café as the rainy-day alternative.|come
no-time-next|시간이 없으면 다음에 만나요.|If there is no time, let's meet another time.|Offer another meeting occasion if time is short.|have
come-not|못 오면 전화해 주세요.|If you cannot come, please call.|Ask your friend to call if they cannot come.|come
go-not|안 가면 집에서 쉬어요.|If I do not go, I rest at home.|Describe what you do if you choose not to go.|go
time-film|시간이 있으면 영화를 볼 거예요.|If I have time, I will watch a film.|Make watching a film conditional on having time.|have
tomorrow-go|내일 갈 거예요.|I am going tomorrow.|State your existing plan to go tomorrow.|go
before-go-call|가기 전에 전화해 주세요.|Please call before going.|Ask for a call before departure, rather than after arrival.|go
end-call|일이 끝나면 전화해 주세요.|Please call when work finishes.|Ask for a call once work has ended.|end
arrive-coffee|카페에 도착하면 커피를 마셔요.|When we arrive at the café, let's have coffee.|Make café arrival the condition for having coffee.|arrive
end-when|오늘 일이 언제 끝나요?|When does work finish today?|Ask when your friend's work ends today.|end
end-six|여섯 시에 끝나요.|It finishes at six.|Say work finishes at six.|end
understood|네, 알겠어요.|Okay, I understand.|Acknowledge the conditional request.|
arrive-what|카페에 도착하면 뭐 할까요?|What shall we do when we arrive at the café?|Ask what follows reaching the café.|arrive
coffee-first|먼저 커피를 마셔요.|Let's have coffee first.|Suggest coffee as the first step.|
no-time-question|시간이 없으면 어떻게 해요?|What do we do if there is no time?|Ask for the fallback if you run out of time.|have
next-time|다음에 만나요.|Let's meet another time.|Offer another occasion to meet.|
time-tomorrow|내일 시간이 있어요?|Do you have time tomorrow?|Check tomorrow's availability.|have
time-no|아니요, 내일은 시간이 없어요.|No, I do not have time tomorrow.|Say tomorrow does not work.|
go-want|시간이 있으면 가고 싶어요.|If I have time, I would like to go.|Express interest with a time condition.|have
'''),
    [B('condition-build', 'Keep a plan conditional',
       """시간이 있으면 같이 가요 means let us go together if there is time. The condition makes the suggestion flexible; it does not claim that free time exists. The listener can like the idea while checking whether it works.
Attach 면 after a vowel, as in 가면. An l-final stem also keeps its final sound and takes 면. Other regular consonant stems here take 으면, as in 먹으면 or 있으면. Check other irregular changes separately. Start with the stem, then add your main message.
내일 시간이 있으면 makes tomorrow the relevant day. 집에 가면 전화해 주세요 requests a call upon getting home. English may use if or when, depending on context. The condition names the situation for the next action; it does not guarantee it.""",
       ['time-go', 'eat-coffee', 'go-call'],
       ['time-question', 'rain-cafe', 'time-film', 'go-want'],
       "Build the condition from its stem, then choose what follows. Listen to the final clause to distinguish a statement, request, or suggestion.",
       [Q('Does 시간이 있으면 assert that you definitely have free time?', 'No. It makes free time the condition for what follows.'),
        Q('Why do 가면 and 먹으면 have different forms?', '가 ends in a vowel, so add 면. 먹 ends in a consonant, so add 으면.'),
        Q('Can the condition alone tell you whether the speaker is making a request or a suggestion?', 'No. The final clause supplies that job, such as 전화해 주세요 or 같이 갈까요.')]),
     B('condition-alternative', 'Make a usable backup plan',
       """비가 오면 카페에서 만나요 makes rain the trigger for meeting at a café. It does not make the park a bad choice in every situation. Even when rain is expected, the condition can help you agree on a response.
시간이 없으면 다음에 만나요 offers another occasion if time is unavailable. Use the stem of 없다 with 으면 to make that condition. This is a limitation with an alternative, not a permanent refusal to meet.
Negatives retain their different meanings inside a condition. 못 오면 means being unable to come. 안 가면 can mean choosing not to go. Ask for a call if someone cannot attend, or describe your alternative if you do not go. Choose the actual limitation, then a useful next action.""",
       ['rain-cafe', 'no-time-next', 'come-not'],
       ['rain-where', 'no-time-question', 'go-not', 'time-no'],
       "A conditional alternative can preserve the invitation while changing its details. State the real limitation and a workable next step; revise them when circumstances change.",
       [Q('What triggers the café alternative in 비가 오면 카페에서 만나요?', 'Rain. The café is the response to that condition, not necessarily the first choice in every situation.'),
        Q('Does 시간이 없으면 다음에 만나요 reject meeting forever?', 'No. It offers another occasion if time is unavailable now.'),
        Q('How does 못 오면 differ from 안 가면?', 'The first refers to being unable to come. The second can refer to not going by choice.')]),
     B('condition-time', 'Keep condition and sequence distinct',
       """가기 전에 전화해 주세요 requests a call before leaving. 집에 가면 전화해 주세요 requests one upon getting home. Changing the connector changes the arrangement; recognizing the action alone is not enough to understand when the call belongs.
The final clause also matters. 시간이 있으면 영화를 볼 거예요 states a conditional future plan. 시간이 있으면 같이 밥을 먹을까요? makes a shared suggestion. Identify the condition, then listen for what the speaker is asking or telling you.
Use conditions for relevant follow-ups. A work finishing time can lead to a request for a call. A café meeting can lead to a question about what to do upon arrival. Choose one condition that matters now, agree on its next step, and leave room for your friend's reply.""",
       ['before-go-call', 'time-film', 'time-question'],
       ['go-call', 'meeting-time', 'rain-where', 'time-tomorrow'],
       "Condition, sequence, and settled plan do different jobs. Next, make work ending and café arrival the conditions for familiar requests or shared actions.",
       [Q('Does 가기 전에 request a call before leaving or after getting home?', 'Before leaving. 집에 가면 instead makes getting home the condition for the call.'),
        Q('If you change the main clause from 볼 거예요 to 먹을까요, does the condition itself have to change?', 'No. The same time condition can lead to a statement of your plan or a suggestion to the other person.'),
        Q('Why is one relevant condition usually better than listing every possible obstacle in a conversation?', 'It gives the other person a clear next step to respond to without burying the plan in possibilities.')])],
    [T('end-condition', 'end', 'end-call', 'This verb says that work itself ends. Its stem ends in a vowel, so use the vowel version of the condition ending. Then ask for a call.', 'Ask your friend to call when work finishes.', form='끝나면', base='go-call'),
     T('arrival-condition', 'arrive', 'arrive-coffee', 'This is a do verb with a vowel-ending stem. Attach the condition ending directly to that stem, then suggest having coffee.', 'Say that when you arrive at the café, you can have coffee together.', form='도착하면', base='rain-cafe')],
    [L('park-suggest', 'time-go', "You like the park idea if there is time. Accept conditionally."),
     L('rain-question', 'rain-yes', "The forecast is rain. Answer about tomorrow."),
     L('rain-where', 'cafe-meet', "The café is your backup meeting place. Suggest it."),
     L('meeting-time', 'two-meet', "Propose meeting at two."),
     L('end-when', 'end-six', "Your work finishes at six. Give the time."),
     L('end-call', 'understood', "You accept the request to call afterwards. Acknowledge it."),
     L('arrive-what', 'coffee-first', "At the café, you want coffee first. Suggest that."),
     L('no-time-question', 'next-time', "Another occasion is fine if time runs out. Offer that alternative.")],
    [D('Rehearse: a flexible outdoor plan', "You want a park visit if time permits, but rain is forecast. Suggest a café instead, at two.",
       ['park-suggest', 'time-go', 'rain-question', 'rain-yes', 'rain-where', 'cafe-meet', 'meeting-time', 'two-meet']),
     D('Switch: after the working day', "Work ends at six. Accept a call afterwards, suggest coffee at the café, and offer another day if time runs out.",
       ['end-when', 'end-six', 'end-call', 'understood', 'arrive-what', 'coffee-first', 'no-time-question', 'next-time'])],
    ['end-call', 'time-film', 'rain-cafe', 'before-go-call', 'arrive-coffee', 'no-time-next', 'come-not', 'go-want', 'time-question', 'go-not', 'go-call', 'tomorrow-go', 'rain-where', 'time-no', 'eat-coffee', 'time-tomorrow'],
    ['end-call', 'arrive-coffee', 'no-time-next', 'come-not', 'time-question', 'before-go-call', 'rain-cafe', 'go-call'],
    "Make one flexible plan with a friend. Name the relevant condition, propose what follows, and include a practical alternative if you need one. Listen for whether the other person is reporting a plan, making a request, or asking you to decide together. The condition is only the first half of their meaning.",
    ['A future condition normally uses the basic stem here; do not add a future ending inside it.',
     'If and when depend on the context; the connector alone does not guarantee that the condition will happen.',
     '끝나다 describes an event ending, while 끝내다 describes someone finishing something.']
))

UNITS.append(U(
    20, 'The friend who… the place where…',
    'Identify people, books, and familiar places through actions, so you can add context without stopping the conversation.',
    'modifier', 'regular action-verb stem + 는 + noun',
    ['present', 'identity', 'location', 'enjoy', 'ongoing', 'condition'],
    [V('work', '일하다', 'work', '일하'), V('read', '읽다', 'read', '읽'),
     V('drink', '마시다', 'drink', '마시'), V('go', '가다', 'go', '가'),
     V('learn', '배우다', 'learn', '배우'), V('wait', '기다리다', 'wait', '기다리')],
    [W('friend', '친구', 'friend'), W('person', '사람', 'person'),
     W('book', '책', 'book'), W('cafe', '카페', 'café'),
     W('often', '자주', 'often'), W('these-days', '요즘', 'these days'),
     W('together', '같이', 'together'), W('every-day', '매일', 'every day'),
     W('over-there', '저기', 'over there'), W('korean', '한국어', 'the Korean language')],
    rr('modifier', '''
coffee-who|누구랑 커피를 마셔요?|Who do you have coffee with?|Ask who your friend has coffee with.|drink
work-friend-coffee|같이 일하는 친구랑 마셔요.|I drink it with a friend I work with.|Identify your coffee companion as a friend you work with.|work
friend-cafe-question|그 친구가 자주 가는 카페가 있어요?|Is there a café that friend often goes to?|Ask about a café your friend's companion visits often.|go
near-office|네, 회사 근처에 있어요.|Yes, it is near the office.|Say the café is near the office.|
cafe-do-question|거기에서 보통 뭐 해요?|What do you usually do there?|Ask what your friend usually does at the café.|
coffee-chat|커피를 마시고 이야기해요.|We drink coffee and chat.|Say you have coffee and talk there.|drink
together-next|다음에 같이 갈까요?|Shall we go together next time?|Suggest joining the café visit next time.|go
time-together|좋아요. 시간이 있으면 같이 가요.|Sounds good. If we have time, let's go together.|Accept the idea subject to having time.|go
work-friend|같이 일하는 친구예요.|This is a friend I work with.|Identify someone through working together.|work
read-friend|책을 읽는 친구예요.|This is the friend who is reading a book.|Identify a friend by the action of reading a book.|read
friend-book|친구가 읽는 책이에요.|This is the book my friend is reading.|Identify a book through your friend's reading.|read
my-book|제가 읽는 책이에요.|This is the book I am reading.|Identify the book as the one you are reading.|read
usual-cafe|제가 자주 가는 카페예요.|This is the café I often go to.|Describe a café through your own regular visits.|go
usual-coffee|제가 매일 마시는 커피예요.|This is the coffee I drink every day.|Identify your usual coffee.|drink
book-question|요즘 읽는 책이 있어요?|Is there a book you are reading these days?|Ask whether your friend currently has a book they are reading.|read
book-now-question|지금 읽는 책이 뭐예요?|What is the book you are reading now?|Ask which book is being read now.|read
korean-book|한국어 책이에요.|It is a Korean-language study book.|Identify the book as a Korean study book.|
learn-friend|한국어를 배우는 친구예요.|This is a friend who is learning Korean.|Identify your friend through learning Korean.|learn
wait-person|저기에서 기다리는 사람이에요.|It is the person waiting over there.|Identify the person you mean by where they are waiting.|wait
learn-together-question|같이 한국어를 배우는 친구가 있어요?|Do you have a friend you learn Korean with?|Ask whether your friend has a companion for learning Korean.|learn
learn-colleague|네, 회사 친구랑 같이 배워요.|Yes, I learn with a friend from work.|Say you learn Korean with a friend from work.|learn
waiting-question|저기에서 기다리는 사람이 그 친구예요?|Is the person waiting over there that friend?|Check whether the waiting person is the friend who was mentioned.|wait
learn-together-yes|네, 같이 배우는 친구예요.|Yes, that is the friend I learn with.|Confirm the person is your learning companion.|learn
chat-suggest|그럼 같이 이야기할까요?|Then shall we talk together?|Suggest talking with that person too.|
chat-yes|좋아요. 같이 이야기해요.|Sounds good. Let's talk together.|Accept the suggestion to include the friend.|
reading-now|지금 책을 읽고 있어요.|I am reading a book now.|Report the activity happening right now.|read
coffee-friend|같이 커피를 마시는 친구예요.|This is a friend I have coffee with.|Identify someone through your shared coffee habit.|drink
travel-book|여행 책을 읽어요.|I read travel books.|Say what kind of book you read.|read
cafe-location|자주 가는 카페가 어디에 있어요?|Where is the café you often go to?|Ask for the location of a familiar café.|go
work-friend-question|같이 일하는 친구예요?|Is this a friend you work with?|Check the relationship between your listener and another person.|work
'''),
    [B('modifier-person', 'Put an action before a person',
       """같이 일하는 친구 identifies a friend through working together. Add 는 to the action stem: 일하다 becomes 일하는. Place friend after the description. This is a phrase identifying someone, not a finished polite statement about working.
For our regular stems, use 는 after vowels or consonants: 마시다 gives 마시는, while 읽다 gives 읽는. 책을 읽는 친구 identifies the friend reading a book. Keep the book before the action, then place the person being described after it.
Use the whole phrase inside familiar sentences. 같이 일하는 친구예요 identifies someone; 같이 일하는 친구랑 마셔요 says whom you drink with. The identity ending or with-particle attaches to friend, not the middle action. You have made the noun phrase more informative without learning a new sentence ending.""",
       ['work-friend', 'read-friend', 'work-friend-coffee'],
       ['coffee-friend', 'work-friend-question', 'read-friend', 'work-friend-coffee'],
       "Use the action to identify someone, then finish your sentence.",
       [Q('In 같이 일하는 친구, does the description come before or after friend?', 'Before. 같이 일하는 describes which friend you mean.'),
        Q('Where does 랑 attach when you say you drink with a friend you work with?', 'It attaches to 친구: 같이 일하는 친구랑 마셔요.'),
        Q('Is 일하는 a complete polite statement about working?', 'No. It is a description that needs a following noun here. 일해요 would be a complete polite statement.')]),
     B('modifier-thing', 'Notice which word is being described',
       """책을 읽는 친구 identifies a person reading a book. 친구가 읽는 책 identifies the book that person reads. Find the final noun: that is what the phrase identifies. The preceding action tells you which one, without a separate word translating who or that.
제가 읽는 책 identifies a book through my reading; 친구가 읽는 책 identifies it through my friend's reading. The subject marker belongs to the person doing the action. Do not repeat the book as an object inside its own description.
The same structure identifies places and objects. 제가 자주 가는 카페 is my usual café; 제가 매일 마시는 커피 is my everyday coffee. Context can describe a habit or current activity. Then use the main sentence to identify it or ask its location.""",
       ['friend-book', 'my-book', 'usual-cafe'],
       ['usual-coffee', 'cafe-location', 'friend-book', 'my-book'],
       "Find the final noun and who does the action.",
       [Q('Which phrase identifies a person: 책을 읽는 친구 or 친구가 읽는 책?', '책을 읽는 친구 identifies a person. 친구가 읽는 책 identifies a book.'),
        Q('In 제가 읽는 책, who is doing the reading?', 'I am. 제가 identifies the person doing the action inside the description.'),
        Q('Why do you not need a separate Korean word translating English who in these examples?', 'The action ending and its position before the noun already create that descriptive relationship.')]),
     B('modifier-conversation', 'Add just the context your listener needs',
       """같이 일하는 친구 distinguishes one friend; 자주 가는 카페 identifies a familiar place. Add that context, then ask where it is, what happens there, or suggest a visit.
Distinguish an activity from its object. 지금 책을 읽고 있어요 reports reading now. 지금 읽는 책 identifies the book. 지금 읽는 책이 뭐예요? asks which book; 요즘 읽는 책이 있어요? asks whether there is one.
We are using regular action stems with 는. Do not apply this exact form to adjectives or every irregular verb. The next actions, learn and wait, have regular stems. Choose the person or thing you mean, describe it with an action, and finish the sentence for your purpose.""",
       ['reading-now', 'book-now-question', 'book-question'],
       ['friend-cafe-question', 'cafe-location', 'book-question', 'work-friend-question'],
       "Now describe a person with each new action.",
       [Q('Does 지금 책을 읽고 있어요 identify a particular book, or report an activity?', 'It reports the activity happening now. 지금 읽는 책 identifies the book involved.'),
        Q('How does a question about the identity of a current book differ from asking whether there is one?', '읽는 책이 뭐예요 asks which book it is. 읽는 책이 있어요 asks whether there is a book being read.'),
        Q('What should you decide before building a description with a new action?', 'Decide which noun you want to identify. Put the relevant action description before that noun, then finish the sentence for your purpose.')])],
    [T('learning-description', 'learn', 'learn-friend', 'Use the same describing ending as working. Add friend, then finish with the identity ending.', 'Identify someone as a friend who is learning Korean.', form='배우는', base='work-friend'),
     T('waiting-description', 'wait', 'wait-person', 'Place over there before the action description. Add person, then finish the identity statement.', 'Point out the person you mean: the person waiting over there.', form='기다리는', base='work-friend')],
    [L('coffee-who', 'work-friend-coffee', "Your coffee companion is a work friend. Identify them."),
     L('friend-cafe-question', 'near-office', "The café is near the office. Answer and give its location."),
     L('cafe-do-question', 'coffee-chat', "You have coffee and talk there. Name those activities."),
     L('together-next', 'time-together', "You want to go together if time permits. Accept conditionally."),
     L('book-now-question', 'korean-book', "You are reading a Korean study book. Identify it."),
     L('learn-together-question', 'learn-colleague', "You learn with a friend from work. Say so."),
     L('waiting-question', 'learn-together-yes', "The waiting person is your learning companion. Confirm that."),
     L('chat-suggest', 'chat-yes', "You want to include the friend. Accept the suggestion.")],
    [D('Rehearse: a friend and a familiar café', "You have coffee and chat with a work friend near the office. Accept another visit if time permits.",
       ['coffee-who', 'work-friend-coffee', 'friend-cafe-question', 'near-office', 'cafe-do-question', 'coffee-chat', 'together-next', 'time-together']),
     D('Switch: include someone new', "You are reading a Korean study book. You learn with a work friend waiting nearby. Confirm their identity and include them.",
       ['book-now-question', 'korean-book', 'learn-together-question', 'learn-colleague', 'waiting-question', 'learn-together-yes', 'chat-suggest', 'chat-yes'])],
    ['learn-friend', 'friend-book', 'work-friend-coffee', 'wait-person', 'usual-cafe', 'read-friend', 'book-now-question', 'usual-coffee', 'reading-now', 'my-book', 'cafe-location', 'work-friend-question', 'coffee-friend', 'book-question', 'friend-cafe-question', 'time-together'],
    ['learn-friend', 'wait-person', 'friend-book', 'read-friend', 'usual-cafe', 'work-friend-coffee', 'book-now-question', 'usual-coffee'],
    "Describe a friend through a shared activity or a place through its use. Then ask a relevant question.",
    ['The construction taught here uses regular action verbs; adjective descriptions and irregular stem changes are not silently generalized.',
     'The final noun is what the phrase identifies. The person doing the action inside it may be a different noun.']
))
