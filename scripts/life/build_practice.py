"""Author and validate the offline Life in Korea practice extension.

Run from any directory with Python 3: python3 scripts/life/build_practice.py
All spoken material points to reviewed references in the existing course packs.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = json.loads((ROOT / 'assets/data/life_course.json').read_text())
COURSES = {p['id']: p['course'] for p in CATALOG['packs']}
PACKS = {p['id']: p for p in CATALOG['packs']}
LESSONS = {f'life-{n:02}': [] for n in range(1, 31)}


def reference(n, rid):
    return next(r for r in COURSES[f'life-{n:02}']['references'] if r['id'] == rid)


def add(n, kind, data):
    lid = f'life-{n:02}'
    ordinal = 1 + sum(e['kind'] == kind for e in LESSONS[lid])
    LESSONS[lid].append(dict(id=f'{lid}-{kind}-{ordinal}', kind=kind, **data))


def R(n, ref, title, prompt, wrong1, wrong2, cue, chunk, explanation):
    """A recorded interlocutor turn, followed by a meaning check."""
    correct = reference(n, ref)['en']
    options = [(correct, True), (wrong1, False), (wrong2, False)]
    # Rotate a fixed authored order; do not always place the answer first.
    offset = (n + len(LESSONS[f'life-{n:02}'])) % 3
    options = options[offset:] + options[:offset]
    add(n, 'reply', dict(
        title=title, prompt=prompt, sourceRefId=ref, answerRefId=ref,
        choices=[dict(id=f'option-{i+1}', text=text, correct=ok,
                      feedback=('Yes. ' if ok else 'Compare the meaning: ') + explanation)
                 for i, (text, ok) in enumerate(options)],
        hints=[dict(label='Listening cue', text=cue),
               dict(label='A useful piece', text=chunk)],
        explanation=explanation))


def C(n, base, answer, title, prompt, cue, chunk, explanation):
    """Change one communicative detail in a familiar source sentence."""
    add(n, 'change', dict(
        title=title, prompt=prompt, sourceRefId=base, baseRefId=base,
        answerRefId=answer,
        hints=[dict(label='Think about the change', text=cue),
               dict(label='Start with this piece', text=chunk)],
        explanation=explanation))


R(1,'little-en','Which language?','You ask which languages a new acquaintance speaks. Listen to the answer. What do they say?',
  'I speak a little Korean.','I do not speak English well.',
  'Listen for the language before the amount they speak.','영어 조금…',
  '영어 is English and 조금 is a little. The speaker says they speak a little English.')
R(1,'poor-ko','How much Korean?','Someone answers a question about their Korean. Which meaning matches?',
  'I speak Korean well.','I speak a little English.',
  'Listen for the small negative word before 해요.','잘 못…',
  '잘 못해요 means not doing something well. 한국어 identifies Korean.')
C(1,'little-ko','little-en','Change the language','Keep “I speak a little”, but change Korean to English.',
  'Keep 조금 해요. Replace the language at the beginning.','영어…',
  '한국어 changes to 영어; 조금 해요 stays the same.')
C(1,'again','slow','Ask for slower speech','You need slower speech now, rather than another repetition. Change the request.',
  'Keep 말해 주세요. Change the word that describes how to speak.','천천히…',
  '다시 asks for repetition. 천천히 asks for a slower pace.')

R(2,'from-korea','Origin or home?','You ask where someone is from. Listen to the reply.',
  'I live in Korea.','I am from India.',
  'Listen for the country and the verb at the end.','한국에서…',
  '한국에서 왔어요 gives origin: Korea. It does not say where the person currently lives.')
R(2,'busan','Which city?','You ask where a new acquaintance lives. What do you hear?',
  'I live in Seoul.','I am from Busan.',
  'The ending 살아요 tells you this is about living somewhere.','부산에…',
  '부산에 살아요 means the person lives in Busan. 왔어요 would describe where they came from.')
C(2,'seoul','busan','Change the city','Keep “I live in”, but change Seoul to Busan.',
  'The location marker 에 and 살아요 stay.','부산…',
  'Replace 서울 with 부산 and keep 에 살아요.')
C(2,'from-india','from-korea','Change the origin','Using fictional details, change “I am from India” to “I am from Korea”.',
  'Keep 에서 왔어요; replace the country.','한국…',
  'The country changes from 인도 to 한국. 에서 왔어요 stays.')

R(3,'s09','Was that right?','You try a Korean expression and ask if it is right. What does the other person answer?',
  'Please say it again.','No, I am not sure.',
  'Listen for an affirmative opening and the word about being correct.','네, …',
  '네, 맞아요 confirms that it is right. It is not a request to repeat.')
R(3,'s13','What is this?','You point to an object and ask what it is. Listen to its name.',
  'It is a bag.','It is water.',
  'The object name comes before 이에요.','컵…',
  '컵 means cup. 이에요 identifies what the object is.')
C(3,'s06','r01-slow','Change the help you need','Change “Please say it one more time” into a request to speak slowly.',
  'Keep 말해 주세요. Describe the speed instead of the number of repeats.','천천히…',
  '천천히 말해 주세요 asks for slower speech. 한 번 더 asks for one more repetition.')
C(3,'s03','s04','Ask for the Korean name','You already know what the object is. Change the question to ask what it is called in Korean.',
  'Use the word for Korean plus 로 to specify the language.','한국어로…',
  '이게 뭐예요? asks what this is. 한국어로 뭐예요? asks for the Korean word.')

R(4,'s06','Here or takeaway?','After you order coffee, the server asks a follow-up question. What are they asking?',
  'Would you like two coffees?','Would you like it cold?',
  'Listen for 여기서, the place where you will have it.','여기서…',
  '여기서 드세요? asks whether you are having it here. It does not ask about temperature or quantity.')
R(4,'s12','Did they understand?','You ask the server to leave out the sugar. Listen to the response.',
  'Please say it in English.','I am sorry; I do not understand.',
  'Listen for the affirmative opening.','네, …',
  '네, 알겠습니다 acknowledges and accepts the request: yes, understood.')
C(4,'s01','s02','Change the drink','Keep the order for one cup, but ask for tea instead of coffee.',
  'Keep 한 잔 주세요 and replace the drink.','차…',
  '커피 changes to 차. The counter 한 잔 remains one cup.')
C(4,'s01','s09','Make it two','A friend joins you. Change one coffee to two coffees.',
  'Keep 커피 and 주세요. Change the number before 잔.','커피 두…',
  '한 잔 changes to 두 잔. 잔 is the cup/glass counter.')

R(5,'s02','Hear the price','You ask the cashier how much an item costs. Which price do you hear?',
  'It is five thousand won.','It is thirty thousand won.',
  'Listen to the number before 원.','삼천…',
  '삼천 is three thousand. The cashier says 삼천 원, not 오천 원 or 삼만 원.')
R(5,'s08','The checkout question','The cashier asks one more question. What do they want to know?',
  'Do you need a receipt?','Will you pay by card?',
  'Listen for the item before 필요하세요.','봉투…',
  '봉투 is a bag. 필요하세요? asks whether you need it.')
C(5,'s06','s07','Change how you pay','You decide to use cash. Change your card-payment sentence.',
  'Replace the payment method. Cash uses 현금으로.','현금으로…',
  '카드로 changes to 현금으로. 할게요 expresses what you will do.')
C(5,'s04','s05','One more item','Change one of these to two of these.',
  'For two items, use 두 개 after 이거.','이거 두…',
  '하나 becomes 두 개 here. The counter belongs with the new number.')

R(6,'s09','Beside which place?','You ask where a café is. Listen to the location.',
  'It is behind the bank.','It is in front of the convenience store.',
  'Listen for both the landmark and the location word.','은행 옆…',
  '은행 is the bank and 옆 means beside. 뒤 would be behind; 앞 would be in front.')
R(6,'s08','Near or far?','You ask whether the place is nearby. What does the person say?',
  'It is close to here.','It is over there.',
  'Listen to the description after 조금.','조금…',
  '멀어요 means it is far. 조금 makes it a little far, not close.')
C(6,'s01','s02','Find a different place','Keep the location question, but ask for the subway station instead of the bathroom.',
  'Replace 화장실 with 지하철역. Keep 이 어디에 있어요.','지하철역이…',
  'Both nouns end in a consonant, so the marker 이 stays.')
C(6,'s04','s05','Change the answer','You discover there is no café nearby. Change the positive answer to a negative one.',
  'Change both the yes/no word and 있어요.','아니요…',
  'The matching negative is 아니요, 없어요. Keep both parts consistent.')

R(7,'s11','Hear the correction','You check whether you should go left. Listen carefully to the correction.',
  'Yes, go left.','No, go straight.',
  'The first word rejects your guess. Listen to the direction after it.','아니요, …',
  '아니요 rejects left; 오른쪽 identifies right.')
R(7,'s09','How long on foot?','You ask how far the station is. What does the person tell you?',
  'It takes ten minutes on foot.','It takes five minutes by subway.',
  'Listen for the way of travelling, then the number of minutes.','걸어서 오…',
  '걸어서 means on foot. 오 분 is five minutes.')
C(7,'s02','s03','Reverse the direction','Change the instruction from left to right.',
  'Keep 으로 가세요. Replace the direction.','오른쪽…',
  '왼쪽 and 오른쪽 are left and right; the rest of the instruction stays.')
C(7,'r06-s09','s07','Move behind the bank','The landmark is still the bank. Change beside it to behind it.',
  'Replace the position word 옆 with 뒤.','은행 뒤…',
  '은행 옆에 becomes 은행 뒤에. The landmark and 있어요 stay the same.')

R(8,'s07','Which stop?','You ask where to get off. What instruction do you hear?',
  'Get on here.','Change to line two.',
  'Listen for the stop and the action.','다음 역에서…',
  '다음 역 is the next station. 내리세요 tells you to get off there.')
R(8,'s12','Check the direction','You show someone the platform you are about to use. What do they tell you?',
  'It is exit three.','Yes, this bus goes there.',
  'Listen for a description of direction.','반대…',
  '반대 방향 means the opposite direction. Check your route before continuing.')
C(8,'s04','s06','Getting off, not on','Keep asking where, but ask where to get off.',
  'Replace 타요 with the verb for getting off.','내려요?',
  '타요 is get on or ride; 내려요 is get off.')
C(8,'s02','s03','Change the destination answer','You are answering about the bus. Change “Yes, it does” to “No, it does not go there”.',
  'Use 아니요 and place 안 before 가요.','아니요, 안…',
  'The negative answer needs both 아니요 and 안 가요.')

R(9,'s06','Hear a time estimate','You ask the taxi driver how long the trip will take. What is the estimate?',
  'It takes about five minutes.','It costs ten thousand won.',
  'Listen for the number and the unit.','십 분 정도…',
  '십 분 is ten minutes. 정도 makes it approximate; this is a duration, not a price.')
R(9,'s07','Why are we slow?','The taxi is moving slowly. Listen to the driver’s explanation.',
  'It is the opposite direction.','We are at the destination.',
  'Listen for a description of the road.','길이…',
  '길이 막혀요 means traffic is holding things up.')
C(9,'s03','s04','Stop a little further on','Change “Stop here” to “Stop up ahead”.',
  'Keep 세워 주세요. Change the place at the beginning.','저 앞에서…',
  '여기서 becomes 저 앞에서, pointing to a place up ahead.')
C(9,'s01','s02','Use the address','You have the address ready. Ask the driver to go to this address instead of Seoul Station.',
  'Keep 가 주세요. Start with this address and 로.','이 주소로…',
  '서울역으로 is replaced by 이 주소로; both introduce the destination.')

R(10,'s04','Locate the café','You ask where the café is. Listen to the answer.',
  'It is next to the bank.','It is in front of the station.',
  'Listen for the landmark and whether it is beside or across from it.','은행 맞은편…',
  '맞은편 means opposite/across from. The landmark is the bank.')
R(10,'s12','Can you get off?','You ask whether you can get off here. What do you hear?',
  'No, get off at the next station.','Please get on here.',
  'Listen for permission and the action after 여기서.','네, 여기서…',
  'The answer is yes, followed by an instruction to get off here.')
C(10,'s07','s09','Take the coffee away','Your coffee was for here. Change the plan and ask for the coffee to go.',
  'Name the coffee, then ask for takeaway.','커피는…',
  '여기서 마실게요 says you will drink here. 커피는 포장해 주세요 changes the coffee to takeaway.')
C(10,'s11','s12','Take the other part','Now you are answering the passenger. Give permission and tell them to get off here.',
  'Begin with yes. Turn the passenger’s question into an instruction.','네, 여기서…',
  '내려도 돼요? asks permission. 내리세요 gives the instruction in the reply.')

R(11,'s03','Follow the server','You ask for a table. What does the server say next?',
  'There are two of us.','Please give me the menu.',
  'Listen for a direction followed by an invitation to move.','이쪽으로…',
  '이쪽으로 오세요 invites you to come this way. Follow the server.')
R(11,'s10','How spicy?','You ask whether a dish is spicy. What is the answer?',
  'It is not spicy.','It is very spicy.',
  'Listen for the amount before 매워요.','조금…',
  '조금 means a little. The answer still says the dish is spicy.')
C(11,'s07','s08','Ask for a refill','You have already had water. Change the request to ask for more water.',
  'Add the word for more before 주세요.','물 좀 더…',
  '더 adds more. The original polite request 물 좀 주세요 stays recognizable.')
C(11,'r04-s01','r04-s09','Coffee for both of you','At the end of the meal, change the order from one coffee to two.',
  'Coffee still uses the cup counter 잔. Change 한 to 두.','커피 두…',
  '두 잔 is two cups. Keep the drink and 주세요.')

R(12,'s02','Listen to the ingredient answer','You ask whether the dish contains meat. Which answer do you hear?',
  'No, it does not contain meat.','Yes, it contains peanuts.',
  'Listen for both the yes/no word and the named ingredient.','네, 고기…',
  '네 confirms that 고기, meat, is included. This says nothing about peanuts.')
R(12,'s12','They need to check','You ask the server to check an ingredient. What is their response?',
  'I have already checked; it is fine.','Please leave out the egg too.',
  'Listen for the request to wait and a promised action.','잠시만요. 확인해…',
  'The server asks for a moment and says they will check. They have not yet confirmed the ingredient.')
C(12,'s01','s07','Check a different ingredient','Change your ingredient question from meat to peanuts.',
  'Use 땅콩 with 들어가요? to ask whether it is included.','땅콩…',
  'The ingredient changes from 고기 to 땅콩. The model uses a short natural question.')
C(12,'r04-s10','s03','Leave out a different ingredient','Keep the leave-it-out request, but change sugar to meat.',
  'Use 고기는 before 빼 주세요.','고기는…',
  '설탕은 becomes 고기는. The topic marker changes with the noun’s ending.')

R(13,'s03','Another colour','You ask about available colours. What does the shop assistant say?',
  'Do you have black?','We only have black.',
  'Listen for the colour and the small word meaning too.','흰색도…',
  '흰색 is white; 도 adds too. The assistant says white is available too.')
R(13,'s07','Trying it on','You ask permission to try on an item. Listen to the answer.',
  'It is a little small.','Please wait; you cannot try it on yet.',
  'Listen for an affirmative answer and an invitation to try.','네, 입어…',
  '입어 보세요 means go ahead and try it on. This is permission, not a comment about fit.')
C(13,'s04','s05','Change the size direction','You need the opposite size change: ask for a slightly smaller one.',
  'Keep 좀 더 and 거 있어요. Replace the size description.','좀 더 작은…',
  '큰 means larger here; 작은 means smaller. The surrounding question stays.')
C(13,'s11','s12','Keep looking','Change your decision from buying this one to looking a little more.',
  'Use the familiar 볼게요 ending for what you will do next.','조금 더…',
  '이걸로 할게요 commits to this item. 조금 더 볼게요 politely keeps the decision open.')

R(14,'s06','Does Saturday work?','You suggest Saturday. What does the other person say?',
  'Saturday works for me.','Sunday does not work.',
  'Listen for the day, then the negative before 돼요.','토요일은 안…',
  '토요일 is Saturday. 안 돼요 says that option does not work.')
R(14,'s11','Hear both times','You ask when an event starts and ends. Which answer matches?',
  'It is from five until two.','Let’s meet at half past three.',
  '부터 marks the beginning; 까지 marks the end.','두 시부터…',
  'The interval begins at two and ends at five: 두 시부터 다섯 시까지.')
C(14,'s01','s08','Ask where instead','You have settled the time. Change your meeting question to ask where.',
  'Keep 만날까요. Replace the question about time with one about place.','어디에서…',
  '몇 시에 asks when; 어디에서 asks where the meeting happens.')
C(14,'s02','s03','Suggest half an hour later','Move the proposed three o’clock meeting half an hour later, asking whether that suits them.',
  'Add 반 after 세 시, then use the familiar suggestion 어때요.','세 시 반은…',
  '세 시 반 is half past three. 은 어때요? presents the changed time as a suggestion.')

R(15,'s05','Where is that café?','You ask where the café is. Which location do you hear?',
  'It is in front of the café.','It is next to the bank.',
  'Identify the landmark before the word for opposite.','역 맞은편…',
  'The café is opposite the station: 역 맞은편. It is not described as in front of the café.')
R(15,'s12','Check the plan','Your friend checks the meeting arrangement. Which details are they confirming?',
  'Saturday at half past three, right?','Sunday at three, right?',
  'Listen for the day and whether 반 is present.','일요일 세 시 반…',
  '일요일 is Sunday and 세 시 반 is 3:30. 맞죠? checks those details.')
C(15,'r14-s01','r14-s08','Switch the missing detail','The meeting time is now settled. Ask where to meet instead.',
  'Keep 만날까요 and change the question word to a place.','어디에서…',
  '몇 시에 becomes 어디에서. This asks for the remaining location detail.')
C(15,'r12-s04','s07','Ask what is available','Instead of asking the kitchen to make a dish not spicy, ask whether a non-spicy option is available.',
  'Describe a non-spicy thing, then use 있어요?','안 매운 거…',
  '안 맵게 해 주세요 requests a change to a dish. 안 매운 거 있어요? asks what is available.')

R(16,'s07','Where is the family?','You ask whether someone’s family is in Korea too. What do they tell you?',
  'My family is in Korea.','I am from India.',
  'Listen for who is being discussed and the country after that.','가족은 인도에…',
  'The subject is the family, 가족. They are in India; the sentence does not state the speaker’s origin.')
R(16,'s09','Living arrangements','You ask about someone’s home life. What does the answer mean?',
  'I live with a friend.','I work for a company.',
  'Listen for the word describing who they live with.','혼자…',
  '혼자 means alone. 살아요 is about living, not working.')
C(16,'s08','s09','Change who you live with','Using fictional details, change living with a friend to living alone.',
  'Replace 친구하고 같이 with a single word meaning alone.','혼자…',
  '혼자 replaces 친구하고 같이. 살아요 stays.')
C(16,'r02-seoul','s05','Home or workplace?','Keep Seoul, but change living there to working there.',
  'Work takes place 서울에서. Use 일해요 for working.','서울에서…',
  '서울에 살아요 describes residence; 서울에서 일해요 describes where the activity happens.')

R(17,'s05','Which drink do they prefer?','You ask a friend about coffee. Listen to their preference.',
  'I prefer coffee.','I would like to drink coffee now.',
  'Listen for the drink before 더 좋아요.','차가 더…',
  '차 is tea. 더 좋아요 expresses a preference here.')
R(17,'s11','Can they come today?','You invite a friend to go out. What does their reply tell you?',
  'Sounds good. Let’s go together.','I was busy yesterday.',
  'Listen to the time word and the description after it.','오늘은 좀…',
  '오늘 is today; 좀 바빠요 says they are a little busy now.')
C(17,'s02','s03','Change the hobby','Keep saying what you enjoy, but change going for walks to watching movies.',
  'The ending 거 좋아해요 stays. Use 영화 보는 for the activity.','영화 보는…',
  '산책하는 changes to 영화 보는. Both activity chunks lead into 거 좋아해요.')
C(17,'s06','s07','Change what you want to do','Change wanting to have coffee to wanting to go to the park.',
  'Keep 고 싶어요. Use 공원에 가 for going to the park.','공원에 가…',
  'The activity changes while the desire pattern 고 싶어요 remains.')

R(18,'s04','Listen to the weather','You ask a neighbour about the weather outside. What do they say?',
  'It is snowing.','It is very windy.',
  'Listen to what is coming before 와요.','비가…',
  '비 is rain. 눈 would be snow; 바람 would be wind.')
R(18,'s09','The resulting plan','The weather is bad. Listen to your friend’s plan for today.',
  'So I stayed home yesterday.','So I am going to the park today.',
  'Listen for the place and the future ending.','오늘은 집에…',
  '집에 있을 거예요 means planning to stay home. 그래서 connects that plan to the earlier reason.')
C(18,'s04','s05','Change the weather','Keep the weather pattern, but change rain to snow.',
  'Replace 비 with 눈; keep 이/가 and 와요 appropriate to the noun.','눈이…',
  '비가 becomes 눈이 because 눈 ends in a consonant. 와요 stays.')
C(18,'s02','s03','A different day','Change your description of a slightly cold day to a really hot day.',
  'Keep 오늘은. Use 정말 for really and 더워요 for hot.','오늘은 정말…',
  '좀 추워요 becomes 정말 더워요. The new situation is explicitly really hot.')

R(19,'s02','The morning routine','You ask when someone usually gets up. Which reply do you hear?',
  'I start work at nine.','I usually get up at six.',
  'Listen to the hour before 에 일어나요.','보통 일곱 시에…',
  '일곱 시 is seven o’clock. 일어나요 is getting up, not starting work.')
R(19,'s12','How often at home?','You ask about someone’s working routine. What does their reply mean?',
  'I work from home every day.','I sometimes eat breakfast at home.',
  'Listen for the frequency word and the activity at the end.','가끔 집에서…',
  '가끔 means sometimes. 일해요 means work, so this is occasional work from home.')
C(19,'r16-s05','r02-seoul','Change work to home','Keep Seoul, but say you live there instead of working there.',
  'Living uses 에 살아요 after the city.','서울에…',
  '서울에서 일해요 becomes 서울에 살아요. The activity and its location marker change together.')
C(19,'r14-s01','s01','Ask about getting up','Change the time question from arranging a meeting to asking when someone usually gets up.',
  'Use 보통 for usually and 일어나요 for getting up.','보통 몇 시에…',
  'The familiar 몇 시에 question now asks about the activity 일어나요; 보통 makes it a routine.')

R(20,'s03','What happened?','You ask about the weekend. What did your friend do?',
  'I am going to rest at home.','I went to the park.',
  'Listen for the place and the past ending.','집에서…',
  '쉬었어요 is rested in the past. 쉴 거예요 would describe a future plan.')
R(20,'s09','What is planned?','You ask about tomorrow. What is the plan?',
  'I met a friend.','I am going to rest at home.',
  'Listen for the person and the future ending.','친구를 만날…',
  '만날 거예요 means going to meet. 만났어요 would mean already met.')
C(20,'s02','s09','Move it to the future','Change meeting a friend from something you did to something you are going to do.',
  'Keep 친구를. Change the past verb to the future plan.','친구를 만날…',
  '만났어요 becomes 만날 거예요. The person you meet stays the same.')
C(20,'s03','s10','Tomorrow’s rest','Change resting at home from the past to a future plan.',
  'Keep 집에서. Use 쉴 거예요 for the plan.','집에서 쉴…',
  '쉬었어요 is past. 쉴 거예요 is a future intention.')

R(21,'s03','The reservation question','You begin a restaurant booking. What does the person ask you?',
  'What time would you like?','How many people are coming?',
  'Listen for the respectful word for someone’s name.','성함이…',
  '성함 means name in respectful speech. The staff member is asking for the booking name.')
R(21,'s11','Can they change the time?','You request a new reservation time. What is the response?',
  'Yes, that time is possible.','Please wait a moment.',
  'Listen for 안 before 돼요.','그 시간은…',
  '그 시간은 안 돼요 says that particular time does not work. It does not cancel every possible time.')
C(21,'s01','s08','Change your booking decision','Instead of making a reservation, ask to cancel the reservation.',
  'Use 예약을 and the cancellation action 취소해 주세요.','예약을…',
  '예약하고 싶어요 expresses a wish to book. 예약을 취소해 주세요 requests cancellation.')
C(21,'r14-s06','s11','Reject the time, not the day','Keep saying that an option does not work, but refer to that time instead of Saturday.',
  'Keep 안 돼요. Replace the day with 그 시간.','그 시간은…',
  '토요일은 becomes 그 시간은. The negative response stays the same.')

R(22,'s01','Who is at the door?','You answer the door phone. What does the caller announce?',
  'Are you at home now?','Please ring the bell.',
  'Listen for the delivery word.','택배…',
  '택배 왔어요 announces that a delivery has arrived.')
R(22,'s12','Where will they leave it?','You give the courier instructions. Listen to what they agree to do.',
  'I will leave it with the security office.','I will receive it in person.',
  'Listen for the location before the promise.','문 앞에…',
  '문 앞에 is in front of the door. 놓을게요 is the courier’s promise to leave it there.')
C(22,'s04','s05','Change the drop-off place','Change your delivery instructions from the door to the security office.',
  'Use 경비실에. Leaving something with an office uses 맡겨 주세요.','경비실에…',
  '문 앞에 놓아 주세요 becomes 경비실에 맡겨 주세요. The natural verb changes with this kind of handover.')
C(22,'s04','s12','Answer as the courier','Take the courier’s role. Agree to leave the package at the door.',
  'Begin with 네. Change the request into your own promise.','네, 문 앞에…',
  '놓아 주세요 is a request to another person. 놓을게요 is your promise to do it.')

R(23,'s07','When can the repairer come?','You ask when someone can visit to check a problem. What do they offer?',
  'I can come this afternoon.','I can come tomorrow afternoon.',
  'Listen for the day and the part of the day.','내일 오전에…',
  '내일 is tomorrow and 오전 is morning. The offer is tomorrow morning.')
R(23,'s11','An approximate arrival','You ask around what time the repairer will arrive. Listen to the answer.',
  'I will come at exactly three.','I will come around six.',
  'Listen to the hour and the word that makes it approximate.','세 시쯤…',
  '세 시 is three. 쯤 makes it around three, rather than a promise of an exact minute.')
C(23,'s01','s02','Make the problem specific','The cold water works. Change the report to say there is no hot water.',
  'Keep 물이 안 나와요 and put hot before water.','뜨거운 물이…',
  '뜨거운 narrows the problem to hot water. The model no longer says all running water is unavailable.')
C(23,'r22-s03','s08','Change when you are away','Instead of saying you are not home now, say you are not home in the morning.',
  'Keep 집에 없어요. Change the time phrase.','오전에는…',
  '지금 becomes 오전에는. The rest still says you are not at home.')

R(24,'s07','When did it begin?','You describe pain at an appointment. What does the clinician ask next?',
  'Where does it hurt?','Does it hurt anywhere else too?',
  'Listen for the question about time and its starting point.','언제부터…',
  '언제부터 asks since when. The question is about the beginning of the pain, not its location.')
R(24,'s13','A follow-up question','After you describe one symptom, the clinician asks another question. What are they asking?',
  'When did it start hurting?','Are you allergic to this medicine?',
  'Listen for another place and the meaning of 도.','다른 데도…',
  '다른 데도 means somewhere else too. The clinician asks whether another place hurts.')
C(24,'s02','s03','Change the symptom location','Change throat pain to a headache.',
  'Keep 아파요. Use 머리 with the subject marker.','머리가…',
  '목이 becomes 머리가 because 머리 ends in a vowel.')
C(24,'r03-s11','s11','Make the request more tentative','Ask for the explanation again using the more tentative “Could you…?” form.',
  'Keep 다시 설명해. Use 주실 수 있어요 to ask about ability politely.','다시 설명해…',
  '주세요 becomes 주실 수 있어요? The request is still to explain again.')

R(25,'s02','Before the haircut','You ask whether you can get a haircut. What does the receptionist ask?',
  'How long would you like it?','Would you like to pay by card?',
  'Listen for the booking word.','예약…',
  '예약하셨어요? asks whether you made a reservation.')
R(25,'s05','How long is the wait?','You ask how long you need to wait. What is the answer?',
  'You need to wait about ten minutes.','The haircut costs twenty thousand won.',
  'Listen for the number, the unit, and the waiting verb.','이십 분 정도…',
  '이십 분 is twenty minutes. 기다리셔야 해요 says you need to wait.')
C(25,'r21-s05','s03','Change your booking status','Using a practice situation, change “I have a reservation” to “No, I haven’t booked”.',
  'Use 아니요, then put 안 before 했어요.','아니요, 예약…',
  '예약했어요 becomes 예약 안 했어요. 아니요 makes the reply to the receptionist explicit.')
C(25,'s06','s07','Show the length you want','Instead of asking for just a little to be cut, point to your desired length and ask for that length.',
  'Keep 잘라 주세요. Replace 조금만 with 이 정도로.','이 정도로…',
  '이 정도로 refers to the length you indicate. It is a different instruction from simply cutting a little.')

R(26,'s02','Hear the reason','You ask why someone prefers an item. Which reason do you hear?',
  'I like it because it is cheaper.','I like it because it is close to home.',
  'Listen for the description connected to 서.','더 편해서…',
  '편해서 gives comfort as the reason. 더 makes it more comfortable.')
R(26,'s03','Will they buy it?','You ask whether your friend will buy an item. Listen to the decision and reason.',
  'It is cheap, so I am going to buy it.','It is too expensive, but I already bought it.',
  'Listen for the price description and the negative future decision.','너무 비싸서…',
  '비싸서 gives the price reason. 안 살 거예요 says they are not going to buy it.')
C(26,'s02','s05','Change the reason','Keep saying why you like it, but make the reason being close to home instead of comfort.',
  'End with 좋아요. Use 집에서 가까워서 for the new reason.','집에서 가까워서…',
  '더 편해서 changes to 집에서 가까워서. Both clauses explain the preference.')
C(26,'r18-s04','s07','Add what happened because of it','Use the rain as a reason and add that you stayed home.',
  'Connect 비가 와 with 서, then add the past action at home.','비가 와서…',
  'The weather statement becomes a reason: 비가 와서. 집에 있었어요 tells what happened because of it.')

R(27,'s08','Have they seen it?','You ask whether someone has seen your wallet. What is their answer?',
  'Yes, I found it.','I do not know where I lost it.',
  'Listen for the negative response and the verb about seeing.','아니요, 못…',
  '못 봤어요 means they have not seen it. It is different from saying they do not know where you lost it.')
R(27,'s14','A conditional promise','You leave your number with the staff. What do they promise?',
  'I have found it and will call now.','Please contact me when you arrive.',
  'Listen for the condition before the promise.','찾으면…',
  '찾으면 means if they find it. 연락할게요 is a promise to contact you then, not confirmation that it is found.')
C(27,'s10','s14','Answer as the helper','Take the helper’s role. Promise to contact the owner if you find it.',
  'Keep 찾으면. Change the request 연락해 주세요 into your own promise.','찾으면 연락…',
  '연락해 주세요 asks the other person to contact you. 연락할게요 promises that you will contact them.')
C(27,'s01','s12','The situation is resolved','You have now found the wallet. Replace the report of losing it with a relieved reply and thanks.',
  'Use 찾았어요 for finding it, followed by thanks.','아, 찾았어요…',
  '잃어버렸어요 reports losing something. 찾았어요 reports that you found it; 감사합니다 thanks the helper.')

R(28,'s04','Will they fix the order?','You explain that the drink is not what you ordered. What does the server say?',
  'No, I cannot change it.','Please change it to a hot one.',
  'Listen for the affirmative and who is promising the change.','네, 바꿔…',
  '바꿔 드릴게요 is the server’s promise to change it for you. It is not another request from the customer.')
R(28,'s09','Your friend’s response','You say you will be late. Listen to your friend’s reply.',
  'I think I will be ten minutes late.','Please come as quickly as possible.',
  'Listen for reassurance and the pace they ask for.','괜찮아요. 천천히…',
  '괜찮아요 reassures you. 천천히 오세요 tells you to take your time coming.')
C(28,'s07','s08','Give a useful estimate','Keep saying you think you will be late, but replace “a little” with “about ten minutes”.',
  'Keep 늦을 것 같아요. Start with 십 분쯤.','십 분쯤…',
  '조금 is replaced by 십 분쯤. The uncertainty 늦을 것 같아요 remains.')
C(28,'r04-s04','s03','Correct the drink','You already received the wrong drink. Change a hot-drink request into a request to change it to a hot one.',
  'Keep 따뜻한 걸로. Insert the change action before 주세요.','따뜻한 걸로 바꿔…',
  '주세요 becomes 바꿔 주세요. This makes clear that an existing item needs changing.')

R(29,'s04','How is life going?','You ask about life in Korea. Which answer do you hear?',
  'It is always easy and interesting.','It used to be interesting, but now it is difficult.',
  'Listen for the contrast and the frequency of the difficulty.','하지만 가끔…',
  '하지만 introduces a contrast. 가끔 means sometimes, so the difficulty is not described as constant.')
R(29,'s06','Their favourite part','You ask what your friend likes most. What do they choose?',
  'I like the weather most.','I like the food a little.',
  'Listen for the thing before 제일 좋아요.','음식이…',
  '음식 is food. 제일 좋아요 means liking it most.')
C(29,'s11','r20-s01','Ask about a particular weekend','Change the question about usual weekends to a question about what they did at the weekend.',
  'Drop 보통 and use the past activity question 뭐 했어요.','주말에…',
  '보통 뭐 해요? asks about a routine. 뭐 했어요? asks about a completed occasion.')
C(29,'r19-s11','s08','Change the daily habit','Keep talking about a daily habit, but say you listen a little every day instead of exercising.',
  'Keep 매일. Use 조금씩 들어요 for listening a little at a time.','매일 조금씩…',
  'The habit changes from 운동해요 to 조금씩 들어요. 매일 keeps the daily frequency.')

R(30,'s02','Where will your friend wait?','It is raining while you are on your way to meet. Listen to your friend’s new plan.',
  'It is raining, so I will wait outside.','It rained, so I waited at home.',
  'Listen for the reason and the location before the promise.','비가 와서 안에서…',
  '비가 와서 gives rain as the reason. 안에서 기다릴게요 is a promise to wait inside.')
R(30,'s14','Keeping in touch','You suggest meeting again next weekend. What does your friend say?',
  'Sounds good. I will call when I arrive.','Please call me only if you find the wallet.',
  'Listen to the condition for contacting them.','시간 되면…',
  '시간 되면 means when you have time. The friend agrees and asks you to get in touch then.')
C(30,'r23-s05','s08','Use the polite request at a meal','Keep the polite “Could you…?” pattern, but ask to leave out the meat instead of checking something.',
  'Use 고기는 and 빼. Keep 주실 수 있어요.','고기는 빼…',
  '확인해 changes to 고기는 빼. The same polite request pattern works in the restaurant.')
C(30,'r27-s10','s14','Change the reason to get in touch','Agree to the plan, then ask the person to contact you when they have time instead of if they find something.',
  'Start with 좋아요. Change 찾으면 to 시간 되면.','좋아요. 시간 되면…',
  '찾으면 depends on finding something; 시간 되면 depends on having time. 연락해 주세요 remains the request.')


def validate(data):
    assert data['schema'] == 1
    assert len(data['lessons']) == 30
    seen = set()
    for row in data['lessons']:
        lid = row['lessonId']
        assert lid in COURSES, lid
        refs = {r['id']: r for r in COURSES[lid]['references']}
        exercises = row['exercises']
        assert len(exercises) == 4, lid
        assert [e['kind'] for e in exercises] == ['reply', 'reply', 'change', 'change'], lid
        for exercise in exercises:
            eid = exercise['id']
            assert eid.startswith(lid + '-'), eid
            assert eid not in seen, eid
            seen.add(eid)
            assert exercise['title'] and exercise['prompt'] and exercise['explanation'], eid
            for key in ('sourceRefId', 'answerRefId', 'baseRefId'):
                if key not in exercise:
                    continue
                rid = exercise[key]
                assert rid in refs, (eid, key, rid)
                assert refs[rid]['kind'] == 'sentence', (eid, rid)
                assert refs[rid]['audio'] in PACKS[lid]['files'], (eid, rid, 'missing clip')
            assert len(exercise['hints']) == 2, eid
            assert all(h['label'] and h['text'] for h in exercise['hints']), eid
            answer = refs[exercise['answerRefId']]['ko']
            assert all(answer not in h['text'] for h in exercise['hints']), (eid, 'hint reveals complete answer')
            if exercise['kind'] == 'reply':
                choices = exercise['choices']
                assert len(choices) == 3, eid
                assert len({c['id'] for c in choices}) == 3, eid
                assert len({c['text'].casefold() for c in choices}) == 3, eid
                assert sum(c['correct'] for c in choices) == 1, eid
                assert next(c['text'] for c in choices if c['correct']) == refs[exercise['sourceRefId']]['en'], eid
            else:
                assert exercise['baseRefId'] == exercise['sourceRefId'], eid
                assert exercise['baseRefId'] != exercise['answerRefId'], eid
                assert refs[exercise['baseRefId']]['ko'] != answer, eid
                assert 'choices' not in exercise, eid
    return len(seen)


def build():
    data = dict(schema=1, title='Life in Korea · Put it into practice',
                lessons=[dict(lessonId=lid, exercises=exercises) for lid, exercises in LESSONS.items()])
    count = validate(data)
    target = ROOT / 'assets/data/life_practice.json'
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    print(f'Validated {len(data["lessons"])} lessons, {count} exercises, and every referenced recording.')


if __name__ == '__main__':
    build()
