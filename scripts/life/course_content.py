"""Original Teum course. Deterministic scripts and reference cards; no audio generation."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'artifacts/life-build'
OUT.mkdir(parents=True, exist_ok=True)
SYLLABUS = [
('A little Korean', 'Start a polite exchange and say which languages you speak.', 'Greetings; 한국어 / 영어 + 하세요?; 조금 해요; 잘 못해요', []),
('Where we call home', 'Introduce yourself, ask where someone is from, and say where you live.', '저는; 나라 + 사람이에요; 어디에서 왔어요?; 장소 + 에 살아요', [1]),
('Help me understand', 'Ask for repetition, slower speech, and the meaning of an unfamiliar word.', '다시; 천천히; 말해 주세요; 무슨 뜻이에요?', [1,2]),
('Your first café order', 'Order a drink and respond to simple follow-up questions.', '주세요; 하나 / 두 개; 따뜻한 / 차가운; 여기서 / 포장', [1,3]),
('At the corner shop', 'Ask the price, pay, and ask for a bag or receipt.', '이거; 얼마예요?; 카드로; 필요해요 / 괜찮아요', [2,4]),
('Where is it?', 'Find a station, a bathroom, or somewhere nearby.', '어디에 있어요?; 있어요 / 없어요; 여기 / 저기; 가까워요', [1,3,5]),
('Follow the directions', 'Understand a short route and check you heard correctly.', '쭉; 왼쪽 / 오른쪽; 앞 / 뒤; 가세요; 맞아요?', [3,6]),
('Across town', 'Check a bus or subway destination and where to change.', '가요?; 타요; 내려요; 갈아타요; 몇 번', [4,6,7]),
('Taking a taxi', 'Give a destination and ask to stop at a useful place.', '으로 가 주세요; 여기서; 세워 주세요; 얼마나 걸려요?', [3,7,8]),
('Meet me there', 'Combine introductions, transport, directions, and an order.', 'Integration: no new core grammar; transfer to a new neighbourhood', [1,2,4,5,6,7,8,9]),
('A table for two', 'Get a table, choose a meal, and ask for water or the bill.', '두 명; 메뉴; 하고; 더 주세요; 계산', [4,5,10]),
('Food your way', 'Ask about ingredients and explain preferences or an allergy.', '들어가요?; 빼 주세요; 안; 못; 알레르기가 있어요', [3,5,11]),
('Finding the right one', 'Compare everyday purchases, sizes, and colours.', '큰 / 작은; 다른; 더; 입어 봐도 돼요?', [5,6,12]),
('What time works?', 'Arrange a day, time, and place to meet.', '몇 시; 요일; 에; 부터 / 까지; 어때요?', [2,6,10]),
('An afternoon together', 'Plan a meeting, get there, eat, and pay.', 'Integration: varied questions and realistic short replies', [7,9,11,12,13,14]),
('Getting acquainted', 'Talk about work, family, and how you know someone.', '무슨 일; 가족; 같이; 이에요 / 예요 in context', [1,2,3,14]),
('Things you enjoy', 'Share interests and invite someone to do something.', '좋아해요; 고 싶어요; 같이; 을까요 / ㄹ까요', [4,11,16]),
('Weather and plans', 'Talk about the weather and suggest a suitable activity.', '덥다 / 춥다 in polite forms; 비가 와요; 그래서', [8,14,17]),
('An ordinary day', 'Describe your routine and ask about someone else’s.', '에서; before / after as learned chunks; frequency words', [2,8,14,16]),
('How was your weekend?', 'Talk briefly about yesterday and the coming weekend.', '았어요 / 었어요; 할 거예요; time expressions', [11,17,18,19]),
('Changing a reservation', 'Book, confirm, or move a reservation politely.', '예약하고 싶어요; 바꿀 수 있어요?; 날짜 / 시간', [3,11,14,20]),
('A delivery at home', 'Explain an address and where a delivery should go.', '동 / 호; 앞에; 놓아 주세요; 지금 / 나중에', [2,6,7,9]),
('Something is not working', 'Report a small household problem and request help.', '안 돼요; 고장 났어요; 확인해 주세요; 언제', [3,12,19,22]),
('When you feel unwell', 'Describe a symptom and understand basic questions.', '아파요; 부터; 얼마나; 병원 / 약국; repair strategies', [3,6,14,20]),
('Everyday appointments', 'Ask for a haircut or another simple service.', '조금만; 정도; 이렇게; 예약; service requests', [13,14,21,23]),
('Why that one?', 'Explain a preference and offer an alternative.', '아서 / 어서 in useful examples; 하지만; 더; instead', [12,13,17,18]),
('Can you help me find it?', 'Describe something you lost and ask for assistance.', '잃어버렸어요; 봤어요?; 색 / 장소; description', [3,6,13,20]),
('When plans change', 'Handle a wrong order, a closed place, or a delay.', '다른; 주문한; 늦을 것 같아요; 그러면', [7,11,21,23,26]),
('Keep the conversation going', 'Ask follow-up questions and connect several thoughts.', '그리고; 그런데; 왜; 언제부터; 정말요?', [16,17,18,19,20,26]),
('A day in Korea', 'Handle connected conversations with familiar patterns in new situations.', 'Course-wide integration; varied speakers; self-assessment', list(range(1,30))),
]

def ref(id, ko, en, kind='sentence', note='', parts=None):
    return dict(id=id, ko=ko, en=en, kind=kind, note=note, parts=parts or [])

R1 = [
ref('hello','안녕하세요.','Hello.', note='A polite greeting for everyday encounters.'),
ref('excuse','저기요.','Excuse me.', note='Use this to get someone’s attention politely.'),
ref('ask-ko','한국어 하세요?','Do you speak Korean?', note='A natural polite question. You do not need to add “you”.', parts=['한국어','하세요?']),
ref('ask-en','영어 하세요?','Do you speak English?', parts=['영어','하세요?']),
ref('yes','네.','Yes.'), ref('no','아니요.','No.'),
ref('little-ko','한국어 조금 해요.','I speak a little Korean.', parts=['조금 해요.','한국어 조금 해요.']),
ref('poor-ko','한국어 잘 못해요.','I don’t speak Korean well.',note='잘 못해요 means you are not good at doing something. It is softer than saying you cannot do it at all.', parts=['못해요.','잘 못해요.','한국어 잘 못해요.']),
ref('little-en','영어 조금 해요.','I speak a little English.'),
ref('poor-en','영어 잘 못해요.','I don’t speak English well.'),
ref('okay','괜찮아요.','That’s okay.',note='Here it reassures the other person. Context can also make it mean “I’m okay” or “No, thank you”.'),
ref('thanks','감사합니다.','Thank you.',parts=['감사합니다.']),
ref('slow','천천히 말해 주세요.','Please speak slowly.', parts=['주세요.','말해 주세요.','천천히 말해 주세요.']),
ref('again','다시 말해 주세요.','Please say it again.',parts=['말해 주세요.','다시 말해 주세요.']),
ref('sorry','죄송해요.','I’m sorry.'),
ref('ko','한국어','Korean (language)','word'), ref('en','영어','English (language)','word'),
ref('little','조금','a little','word'), ref('well','잘','well','word'),
ref('slowly','천천히','slowly','word'), ref('again-word','다시','again','word'),
ref('speak','말해 주세요.','Please speak / say it.','word', 'A useful request chunk; 말하다 is the dictionary form of “speak/say”.'),
]
R2 = [
ref('name','저는 민수예요.','I’m Minsu.',note='Use a practice name for this conversation. You can substitute your own name later.',parts=['민수예요.','저는 민수예요.']),
ref('name-question','이름이 뭐예요?','What’s your name?',note='Polite everyday wording. A more deferential version is 성함이 어떻게 되세요?',parts=['뭐예요?','이름이 뭐예요?']),
ref('nice','만나서 반가워요.','Nice to meet you.',parts=['반가워요.','만나서 반가워요.']),
ref('from-question','어디에서 왔어요?','Where are you from?',note='Literally “Where did you come from?” In an introduction it asks about your origin.',parts=['왔어요?','어디에서 왔어요?']),
ref('from-india','인도에서 왔어요.','I’m from India.',parts=['왔어요.','인도에서 왔어요.']),
ref('from-korea','한국에서 왔어요.','I’m from Korea.'),
ref('indian','저는 인도 사람이에요.','I’m Indian.',parts=['사람이에요.','인도 사람이에요.','저는 인도 사람이에요.']),
ref('korean','저는 한국 사람이에요.','I’m Korean.'),
ref('live-question','어디에 살아요?','Where do you live?',parts=['살아요?','어디에 살아요?']),
ref('seoul','서울에 살아요.','I live in Seoul.',parts=['살아요.','서울에 살아요.']),
ref('busan','부산에 살아요.','I live in Busan.'),
ref('here','여기에 살아요.','I live here.'),
ref('and-you','민수 씨는요?','And you, Minsu?',note='Use the person’s given name plus 씨. This echoes the previous question politely.'),
ref('not-korean','한국 사람이 아니에요.','I’m not Korean.',note='After a noun, 아니에요 expresses “am/is not”; this differs from 잘 못해요 for not doing something well.'),
ref('india','인도','India','word'), ref('korea','한국','Korea','word'),
ref('seoul-word','서울','Seoul','word'), ref('busan-word','부산','Busan','word'),
ref('person','사람','person','word'), ref('where','어디','where','word'),
ref('name-word','이름','name','word'), ref('i','저','I / me (polite)','word'),
ref('here-word','여기','here','word'),
]
G1 = [
 dict(id='language-frame', title='Swap the language, keep the question', pattern='한국어 / 영어 + 하세요?', explanation='한국어 하세요? and 영어 하세요? are polite, natural ways to ask about speaking a language. 하세요? is a respectful question here. For your own answer, use 해요. Learn the whole pattern before trying to analyse every ending.', examples=['ask-ko','ask-en','little-ko']),
 dict(id='little-well',title='A little, or not very well',pattern='조금 해요 · 잘 못해요',explanation='조금 means a little. 잘 means well. 잘 못해요 says you do not do something well. Put the language before either chunk. Korean often leaves out I and you when the situation makes them clear.',examples=['little-ko','poor-ko','little-en']),
 dict(id='polite-request',title='Ask for help with the conversation',pattern='말해 주세요',explanation='말해 주세요 is a polite request to speak or say something. Add 천천히 for slowly or 다시 for again. Keep the ending attached to the action: this is a useful complete request, not a word-for-word replacement for English please.',examples=['slow','again']),
]
G2 = [
 dict(id='identity',title='Say who you are',pattern='저는 …이에요 / …예요',explanation='저는 sets up “as for me”. After a noun ending in a consonant, use 이에요: 사람이에요. After a noun ending in a vowel, use 예요: 민수예요. This distinction follows the Korean pronunciation of the name or word. You can omit 저는 once it is clear who you mean.',examples=['name','indian','korean']),
 dict(id='from-live',title='Keep origin and home separate',pattern='…에서 왔어요 · …에 살아요',explanation='인도에서 왔어요 says you came from India. 서울에 살아요 says you live in Seoul. 에서 marks the starting place in this pattern; 에 marks the place where you live with 살아요. These particles have other uses that later lessons introduce in context.',examples=['from-india','seoul','from-question','live-question']),
 dict(id='followup',title='Hand the question back',pattern='이름 + 씨는요?',explanation='After answering, you can ask 민수 씨는요? to mean “And you, Minsu?” Use this with a peer’s given name, rather than addressing a senior by it; do not attach 씨 to your own name when introducing yourself.',examples=['and-you']),
]

class Script:
    def __init__(self, number, refs):
        self.number=number; self.refs={r['id']:r for r in refs}; self.events=[]; self.chapter=''; self.chapter_id=''
    def section(self, id, title): self.chapter_id=id; self.chapter=title
    def say(self,text,lang='en',speaker=0,pause=600,ko='',en='',ref_id='',role='guide',recall=False):
        self.events.append(dict(text=text,language=lang,speaker=speaker,pauseMs=pause,chapter=self.chapter,chapterId=self.chapter_id,ko=ko,en=en,refId=ref_id,role=role,recall=recall))
    def guide(self,text):
        # Keep Korean examples in their own language; never ask English TTS to pronounce Hangul.
        pieces=[p.strip() for p in re.split(r'([가-힣]+(?:\s+[가-힣]+)*)',text) if p.strip()]
        for index,piece in enumerate(pieces):
            lang='ko' if re.fullmatch(r'[가-힣\s]+',piece) else 'en'
            if not re.search(r'[A-Za-z가-힣]',piece): continue
            self.say(piece,lang,pause=850 if index==len(pieces)-1 else 80)

    def model(self,id,speaker=0,pause=1000):
        r=self.refs[id]; self.say(r['ko'],'ko',speaker,pause,ko=r['ko'],en=r['en'],ref_id=id,role='model')
    def teach(self,id,explanation=''):
        r=self.refs[id]; self.model(id); self.guide(r['en'])
        if explanation:self.guide(explanation)
        parts=r['parts'] or [r['ko']]
        for part in parts:self.say(part,'ko',pause=max(4000,len(part)*260),ko=part,en=r['en'],role='repeat')
        self.ask(id,'Say: '+r['en'])
    def ask(self,id,prompt=None,speaker=0):
        r=self.refs[id]
        self.say(prompt or 'How would you say: '+r['en'],pause=max(5500,min(10000,len(r['ko'])*340)),en=r['en'],role='prompt',recall=True)
        self.model(id,speaker,pause=max(2200,len(r['ko'])*170))
    def round(self,title,items):
        self.guide(title)
        for id,prompt in items:self.ask(id,prompt)
    def dialog(self,ids):
        for i,id in enumerate(ids):self.model(id,speaker=(0 if i%2==0 else 5),pause=700)
    def respond(self,heard,answer,prompt):
        self.guide(prompt); r=self.refs[heard]; self.say(r['ko'],'ko',speaker=5,pause=max(6000,len(self.refs[answer]['ko'])*350),ko=r['ko'],en=r['en'],ref_id=heard,role='respond',recall=True); self.model(answer)

s1=Script(1,R1)
s1.section('opening','A first conversation')
s1.guide('Life in Korea. Lesson one. A little Korean. Listen to two people meeting. You will learn to take either part. You do not need to catch everything yet.')
s1.dialog(['hello','hello','ask-ko','little-ko','ask-en','little-en','thanks','okay'])
s1.guide('During this lesson, answer out loud in the pauses. When you hear the Korean answer, compare it with yours. You can pause for more time. All the phrases and short explanations are in the lesson reference.')
s1.section('greeting','Make the first move')
s1.teach('hello','This is an everyday polite greeting. Keep it as one friendly expression.')
s1.teach('excuse','Use this when you need to catch someone’s attention. Imagine asking someone near a station.')
s1.round('Try the two situations without reading.', [('hello','You meet your neighbour. Greet them.'),('excuse','Someone nearby may be able to help. Get their attention.'),('hello','They turn towards you. Say hello.')])
s1.section('languages','Ask about a language')
s1.teach('ask-ko','The first part names the Korean language. The ending makes this a polite question about speaking it. You can change the language and keep the rest.')
s1.teach('ask-en','Only the language has changed. Listen for the same question ending.')
s1.teach('yes');s1.teach('no')
s1.round('Choose the language for the situation.', [('ask-en','You need help in English. Ask whether they speak English.'),('ask-ko','You want to practise Korean with someone. Ask whether they speak Korean.'),('yes','Give a simple yes.'),('excuse','First catch a stranger’s attention.'),('ask-en','Now ask about English.'),('no','Give a simple no.'),('hello','Greet someone new.'),('ask-ko','Ask about Korean.')])
s1.section('a-little','Say how much you speak')
s1.teach('little-ko','A little is 조금. The answer uses 해요, while the polite question you learned uses 하세요. Learn those as a pair. You can leave out I; the context does that work.')
s1.teach('little-en','Replace Korean with English. Keep the rest of the sentence.')
s1.round('Build an answer for each language.', [('little-ko','Say you speak a little Korean.'),('ask-en','Ask whether the other person speaks English.'),('little-en','Imagine their reply: I speak a little English.'),('ask-ko','Ask whether they speak Korean.'),('little-ko','Answer for yourself: a little Korean.'),('yes','First say yes.'),('little-en','Now add that you speak a little English.'),('excuse','Get someone’s attention again.')])
s1.section('not-well','Make room for being a beginner')
s1.teach('poor-ko','잘 means well. 잘 못해요 means you do not do it well. You are explaining your level, not apologising for learning. The language still comes first.')
s1.teach('poor-en','The same pattern works with English. Try saying it as if you are the person helping the learner.')
s1.teach('okay');s1.teach('thanks')
s1.round('Switch between the two patterns.', [('poor-ko','Tell them you do not speak Korean well.'),('little-en','Say you speak a little English.'),('okay','Reassure someone: that is okay.'),('ask-ko','Ask whether they speak Korean.'),('little-ko','Say you speak a little Korean.'),('poor-en','Say you do not speak English well.'),('thanks','Thank them for helping.'),('ask-en','Ask about English once more.')])
s1.section('halfway','A useful stopping point')
s1.guide('You can now start an exchange, ask about two languages, and describe your level. This is a good place to pause. When you return, the app will remember your place.')
s1.respond('ask-ko','little-ko','Someone asks you about Korean. Answer that you speak a little.')
s1.respond('ask-en','poor-en','This time take the other role. You do not speak English well.')
s1.round('Bring back the opening exchange from memory.', [('hello','Begin with a greeting.'),('ask-ko','Ask whether they speak Korean.'),('little-ko','Give the learner’s answer.'),('ask-en','Ask about English.'),('little-en','Give the other person’s answer.'),('thanks','Thank them.'),('okay','Reply: that is okay.')])
s1.section('repair','Ask for a little help')
s1.teach('slow','The request at the end is 말해 주세요. Add 천천히, slowly, at the beginning. You do not need a separate word for you.')
s1.teach('again','Now replace slowly with again: 다시. The request at the end stays the same.')
s1.teach('sorry','This is useful when you did not catch something. You can follow it with a request to say it again.')
s1.round('Choose a request that fixes the problem.', [('slow','They are speaking too quickly. Ask them to speak slowly.'),('again','You missed the last sentence. Ask them to say it again.'),('poor-ko','Explain that you do not speak Korean well.'),('thanks','They slow down. Thank them.'),('sorry','Start with a brief sorry.'),('again','Ask for the sentence again.'),('ask-en','Ask whether English is possible.'),('little-ko','Explain that you speak a little Korean.')])
s1.section('mix','Build without copying')
s1.round('There are no new words in this round. Give the useful response.', [('excuse','Get the attention of someone at a counter.'),('ask-en','Ask whether they speak English.'),('okay','They say only a little. Reassure them.'),('poor-ko','Explain your Korean level: not very good yet.'),('slow','Ask them to speak slowly.'),('thanks','Thank them for taking time.'),('hello','Now you meet a neighbour. Greet them.'),('little-ko','Say you speak a little Korean.'),('again','You missed their reply. Ask them to repeat it.'),('sorry','You interrupted them. Say sorry.'),('ask-ko','Ask a new acquaintance whether they speak Korean.'),('little-en','Take their role: say you speak a little English.')])
s1.section('listening','Listen for what changed')
for heard, answer, prompt in [('ask-ko','little-ko','Listen to the language they ask about. Say you speak a little of it.'),('ask-en','little-en','Listen again. Say you speak a little of this language.'),('poor-ko','okay','Someone explains their Korean is not good. Reassure them.'),('thanks','okay','They thank you. Reply that it is okay.'),('ask-ko','poor-ko','Answer this question by saying you do not speak the language well.'),('ask-en','poor-en','Do the same for the language you hear.'),('hello','hello','Return the greeting.'),('little-en','thanks','They offer a little English. Thank them.')]:s1.respond(heard,answer,prompt)
s1.section('roleplay','Your turn in the conversation')
s1.round('At a station. You are looking for someone who can help in English.', [('excuse','Catch someone’s attention.'),('hello','Greet them.'),('ask-en','Find out whether they speak English.'),('poor-ko','Explain that you do not speak Korean well.'),('slow','Ask them to speak slowly.'),('again','You missed one part. Ask for it again.'),('thanks','Thank them for their help.')])
s1.round('Now you are the helpful neighbour. Change roles.', [('hello','Greet the new neighbour.'),('ask-ko','Ask whether they speak Korean.'),('okay','They say only a little. Reassure them.'),('little-en','Tell them you speak a little English.'),('poor-en','Add that you do not speak it well.'),('again','You did not catch something. Ask them to say it again.'),('thanks','Thank them.')])
s1.section('recall','One more stretch from memory')
s1.round('Imagine these situations in a different place tomorrow.', [('little-ko','Someone asks about your Korean. Say a little.'),('slow','Ask for slower speech.'),('ask-en','Find out if they speak English.'),('okay','Let them know it is okay.'),('poor-ko','Explain you do not speak Korean well.'),('again','Ask for a repeat.'),('hello','Greet someone politely.'),('poor-en','Say you do not speak English well.'),('excuse','Catch someone’s attention.'),('thanks','Say thank you.'),('little-en','Say you speak a little English.'),('sorry','Say sorry.'),('ask-ko','Ask whether they speak Korean.')])
s1.section('closing','Hear how much you understand')
s1.guide('Listen to the first conversation again. Notice which pieces now have meaning.')
s1.dialog(['hello','hello','ask-ko','little-ko','ask-en','little-en','thanks','okay'])
s1.guide('For a small real-world challenge, greet someone and say that you speak a little Korean. If they continue too fast, you already have a way to ask for help. You can find every expression in Sentences, Words, and Patterns. Next time, you will introduce yourself and say where you live.')

# Lesson two deliberately revisits language repair from lesson one.
s2=Script(2,R2+R1)
s2.section('opening','Meet someone new')
s2.guide('Life in Korea. Lesson two. Where we call home. Listen to two people introducing themselves. The place you come from and the place you live can be different.')
s2.dialog(['hello','hello','name','nice','from-question','from-india','live-question','seoul'])
s2.section('review','Bring yesterday with you')
s2.round('Start with a few things you already know.', [('hello','Greet the person you just met.'),('ask-en','Ask whether they speak English.'),('little-ko','Say that you speak a little Korean.'),('poor-ko','Say that you do not speak Korean well.'),('slow','Ask them to speak slowly.'),('again','Ask them to say something again.'),('thanks','Thank them.'),('okay','Reassure them: that is okay.')])
s2.section('names','Introduce yourself')
s2.teach('name','For this practice, take the name Minsu. 저는 introduces you as the topic: as for me. 민수예요 gives your name. There is no separate word for am here. Later you can use your own name.')
s2.teach('name-question','This is an everyday polite way to ask someone’s name. You may hear a more formal version in a service setting. For now, practise this complete question.')
s2.teach('nice','Use this when meeting someone for the first time.')
s2.round('Start a short introduction.', [('hello','Greet the person.'),('name','Introduce yourself using the practice name Minsu.'),('name-question','Ask their name.'),('nice','Say you are pleased to meet them.'),('little-ko','Explain you speak a little Korean.'),('slow','Ask them to speak slowly.'),('name','Introduce yourself as Minsu again, without reading.'),('nice','Say nice to meet you.')])
s2.section('origin','Where are you from?')
s2.teach('from-question','Literally, this asks where you came from. In an introduction it is a natural way to ask where you are from. Keep 어디에서 as one chunk for now.')
s2.teach('from-india','Place the country before 에서 왔어요. Here 에서 marks where you came from. Imagine the speaker is from India.')
s2.teach('from-korea','Change the country and keep the ending. 한국 is Korea; 한국어, from lesson one, is the Korean language.')
s2.round('Change the country while keeping the pattern.', [('from-question','Ask where someone is from.'),('from-india','Answer for someone from India.'),('from-korea','Now answer for someone from Korea.'),('ask-ko','Ask whether they speak Korean.'),('poor-ko','Explain that you do not speak Korean well.'),('from-india','Say you are from India again.'),('name-question','Ask their name.'),('nice','Say nice to meet you.')])
s2.section('identity','Another way to introduce yourself')
s2.teach('indian','사람 means person. 인도 사람 is an Indian person. 사람이에요 uses 이에요 because 사람 ends in a consonant. Compare 민수예요: the name ends in a vowel, so the ending is 예요. You will get used to these pairs through examples.')
s2.teach('korean','Change India to Korea. Keep 사람이에요. 한국 사람 refers to a person; 한국어 refers to the language.')
s2.teach('not-korean','After a noun, 아니에요 says am not or is not. This is different from 잘 못해요, which described not doing something well. For now, keep the whole phrase together.')
s2.round('Keep people and languages distinct.', [('indian','Say you are Indian.'),('korean','Take the other role: say you are Korean.'),('ask-ko','Ask whether they speak Korean.'),('little-ko','Say you speak a little Korean.'),('not-korean','Say you are not Korean.'),('from-india','Explain that you are from India.'),('name','Introduce yourself as Minsu.'),('nice','Say nice to meet you.')])
s2.section('halfway','Pause here if you like')
s2.guide('This is a useful stopping point. You can introduce yourself and ask where someone is from. In the second half, you will talk about where you live and put both ideas into a conversation.')
s2.respond('name-question','name','Answer using the practice name Minsu.')
s2.respond('from-question','from-india','Listen and answer for someone from India.')
s2.respond('ask-ko','little-ko','Answer this familiar question by saying a little.')
s2.round('Retrieve the introduction in a new order.', [('from-question','First ask where they are from.'),('nice','Say nice to meet you.'),('indian','Tell them you are Indian.'),('again','You missed their name. Ask them to say it again.'),('name','Give your practice name, Minsu.'),('thanks','Thank them for repeating it.')])
s2.section('home','Where do you live?')
s2.teach('live-question','This asks about your home now. The place goes with 에 살아요. Keep it separate from 에서 왔어요, where you came from.')
s2.teach('seoul','Here 에 connects Seoul to living there. You do not have to repeat I.')
s2.teach('busan','Swap Seoul for Busan. Everything after the place stays the same.')
s2.teach('here','여기 means here. The same 에 살아요 pattern still works.')
s2.round('Use the place that fits the situation.', [('live-question','Ask where they live.'),('seoul','Say you live in Seoul.'),('busan','Now take the role of someone living in Busan.'),('here','Say you live here.'),('from-india','Say you are from India.'),('seoul','Now say you live in Seoul.'),('from-question','Ask where someone is from.'),('live-question','Then ask where they live now.')])
s2.section('handoff','Hand the conversation back')
s2.teach('and-you','After answering a question, use the other person’s given name with 씨는요 to ask it back. Do not put 씨 after your own name when introducing yourself. In this example, the other person is Minsu.')
s2.round('Keep the exchange moving.', [('seoul','Say you live in Seoul.'),('and-you','Ask the same question back to Minsu.'),('from-india','Say you are from India.'),('and-you','Ask the question back to Minsu again.'),('nice','Say nice to meet you.'),('little-ko','Say you speak a little Korean.'),('slow','Ask them to speak slowly.'),('thanks','Thank them.')])
s2.section('listening','Understand the question first')
for heard,answer,prompt in [('live-question','seoul','Listen to the question. You live in Seoul.'),('from-question','from-india','Listen carefully. You came from India.'),('name-question','name','Your practice name is Minsu. Answer the question.'),('ask-ko','little-ko','You speak a little Korean. Respond to what you hear.'),('live-question','busan','Change roles. This person lives in Busan.'),('from-question','from-korea','This person came from Korea.'),('ask-en','little-en','Bring back lesson one. Say you speak a little English.'),('name-question','again','You did not catch the question. Ask to hear it again.')]:s2.respond(heard,answer,prompt)
s2.section('roleplay','Meet a neighbour')
s2.round('You meet someone in your building. Use Minsu as your practice name.', [('hello','Greet them.'),('name','Introduce yourself.'),('name-question','Ask their name.'),('nice','Say nice to meet you.'),('from-india','Say you are from India.'),('seoul','Say you live in Seoul.'),('little-ko','Explain your Korean level: a little.'),('slow','Ask for slower speech.'),('thanks','Thank them.')])
s2.round('Now ask about the other person. Their name is Minsu.', [('hello','Start with hello.'),('from-question','Ask where they are from.'),('live-question','Ask where they live.'),('ask-en','Ask whether they speak English.'),('from-korea','Take their role: answer that you came from Korea.'),('busan','Add that you live in Busan.'),('little-en','Say you speak a little English.'),('nice','Say you are pleased to meet them.')])
s2.section('transfer','Use the patterns somewhere new')
s2.round('Imagine a new acquaintance at a café. Build each answer without reading.', [('indian','Say you are Indian.'),('live-question','Ask where they live.'),('here','Tell them you live here.'),('from-question','Ask where they are from.'),('not-korean','Say you are not Korean.'),('from-india','Say where you came from: India.'),('and-you','Ask the question back to Minsu.'),('poor-ko','Explain that you do not speak Korean well.'),('again','Ask for a repeat.'),('seoul','Say you live in Seoul.'),('name','Introduce yourself using Minsu.'),('thanks','Thank them.')])
s2.section('closing','A conversation you can follow')
s2.guide('Hear the opening conversation again. Notice the difference between the question about origin and the question about home.')
s2.dialog(['hello','hello','name','nice','from-question','from-india','live-question','seoul'])
s2.guide('Your small challenge is to put together three ideas: your name, where you are from, and where you live. Use the lesson reference to change the practice details. In the next lesson, you will learn more ways to keep a conversation going when you do not understand a word. You can return to any sentence, word, or pattern without searching through this recording.')

course=[]
for i,(title,outcome,patterns,review) in enumerate(SYLLABUS,1):
    lesson=dict(id=f'life-{i:02}',number=i,title=title,outcome=outcome,patterns=patterns,reviewLessons=review,targetMinutes=30,stage=(i-1)//5,available=i<=2,references=[],grammar=[],events=[])
    if i<=2:
        refs=R1 if i==1 else R2+[dict(r,review=True) for r in R1]
        lesson.update(references=refs,grammar=G1 if i==1 else G2,events=s1.events if i==1 else s2.events)
    course.append(lesson)
plan=dict(schema=1,title='Life in Korea',lessons=course)
if __name__ == '__main__':
    (ROOT/'assets/data/life_course_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
    print('Planned',len(course),'lessons;',len(s1.events),len(s2.events),'pilot events')
