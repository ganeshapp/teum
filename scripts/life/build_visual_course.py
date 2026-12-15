#!/usr/bin/env python3
"""Build the original 30-unit Korean visual companion, with no runtime AI.

The three released scenes are retained verbatim in visual_course_base.json;
this file authors the additional vocabulary and all learning-unit sequences.
"""
import copy
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = json.loads((Path(__file__).parent / 'visual_course_base.json').read_text())
EXISTING = {s['id']: s for s in BASE['scenes']}
SCENES = []


def rows(text):
    return [line.strip().split('|') for line in text.strip().splitlines() if line.strip()]


def audio(unit, kind, ident):
    return f'assets/scenes/audio/{unit}-{kind}-{ident}.m4a'


def prompts(unit, kind, text):
    prefix = {'warmup': 'w', 'say-it': 's', 'dialogue': 'd'}[kind]
    result = []
    for index, parts in enumerate(rows(text), 1):
        ident = f'{prefix}{index}'
        if kind == 'dialogue':
            speaker, prompt, ko, en = parts
            result.append(dict(id=ident, speaker=speaker,
                role='partner' if index % 2 else 'learner',
                prompt=prompt, ko=ko, en=en, audioAsset=audio(unit, kind, ident)))
        else:
            prompt, ko, en = parts
            result.append(dict(id=ident, prompt=prompt, ko=ko, en=en,
                               audioAsset=audio(unit, kind, ident)))
    return result


def unit(ident, title, group, kind, intro, tip, lesson_ids, vocabulary,
         warmup, say_it, dialogue, visual_kind=None, visual_data=None):
    if ident in EXISTING:
        scene = copy.deepcopy(EXISTING[ident])
    else:
        scene = dict(id=ident, title=title, description=intro, lessonIds=lesson_ids, items=[])
        for index, parts in enumerate(rows(vocabulary)):
            item_id, ko, en, phrase_ko, phrase_en, *notes = parts
            item = dict(id=item_id, ko=ko, en=en, phraseKo=phrase_ko,
                        phraseEn=phrase_en, note=notes[0] if notes else '',
                        wordAudioAsset=audio(ident, 'word', item_id),
                        phraseAudioAsset=audio(ident, 'phrase', item_id))
            if kind == 'image':
                row_count = 3 if ident == 'transport' else 2
                item.update(tileIndex=index, x=(index % 4 + .5)/4,
                            y=(index // 4 + .5)/row_count)
            elif kind == 'tiles':
                item['visual'] = {'kind': visual_kind, 'code': item_id,
                                  **((visual_data or {}).get(item_id, {}))}
            elif kind == 'map':
                locations = {'hospital': (0, 0), 'department-store': (1, 0),
                    'shopping-mall': (2, 0), 'restaurant': (0, 1), 'bank': (1, 1),
                    'convenience-store': (2, 1), 'supermarket': (0, 2), 'park': (1, 2)}
                col, row = locations[item_id]
                item.update(x=(col+.5)/3, y=(row+.5)/3)
            scene['items'].append(item)
        if kind == 'image':
            scene.update(image=f'assets/scenes/{ident}.png', imageAspectRatio=1.5,
                tileColumns=4, tileRows=3 if ident == 'transport' else 2,
                imageDescription=f'{title}: separate learning pictures in reading order, left to right, then the next row.')
        elif kind == 'map':
            scene.update(imageDescription='A keyed three-by-three town map. North is up. Building fronts face south.')
    scene.update(title=title, group=group, order=len(SCENES)+1, visualKind=kind,
                 intro=intro, tip=tip,
                 warmup=prompts(ident, 'warmup', warmup),
                 sayIt=prompts(ident, 'say-it', say_it),
                 dialogue=prompts(ident, 'dialogue', dialogue))
    SCENES.append(scene)


unit('family', 'Family relationships', 'First connections', 'tiles',
     'Introduce the people in a family photo. Change viewpoint to practise words that depend on who is speaking.',
     '형 and 누나 are used by a male speaker; 오빠 and 언니 by a female speaker. All four refer to older siblings. The picture marks the speaker as “you”; age and relationship, not appearance, decide the word.',
     ['life-02', 'life-16'], '''
father|아버지|father|제 아버지예요.|This is my father.|아빠 is the familiar word “dad”; 아버지 is the more neutral or respectful choice here.
mother|어머니|mother|제 어머니예요.|This is my mother.|엄마 is the familiar word “mum”; 어머니 is the more neutral or respectful choice here.
grandfather|할아버지|grandfather|할아버지는 부산에 사세요.|My grandfather lives in Busan.
grandmother|할머니|grandmother|할머니는 서울에 사세요.|My grandmother lives in Seoul.
older-brother-male|형|older brother (male speaker)|형이 한 명 있어요.|I have one older brother.|Use 형 when the speaker is male and the brother is older.
older-brother-female|오빠|older brother (female speaker)|오빠가 한 명 있어요.|I have one older brother.|Use 오빠 when the speaker is female and the brother is older.
older-sister-male|누나|older sister (male speaker)|누나가 한 명 있어요.|I have one older sister.|Use 누나 when the speaker is male and the sister is older.
older-sister-female|언니|older sister (female speaker)|언니가 한 명 있어요.|I have one older sister.|Use 언니 when the speaker is female and the sister is older.
younger-brother|남동생|younger brother|남동생이 있어요.|I have a younger brother.|Both male and female speakers use 남동생.
younger-sister|여동생|younger sister|여동생이 있어요.|I have a younger sister.|Both male and female speakers use 여동생.
son|아들|son|아들이 한 명 있어요.|I have one son.|The picture shows “you” as the parent.
daughter|딸|daughter|딸이 한 명 있어요.|I have one daughter.|The picture shows “you” as the parent.
''', '''
Greet someone politely.|안녕하세요.|Hello.
Introduce yourself as Minsu.|제 이름은 민수예요.|My name is Minsu.
''', '''
Introduce your older brother, speaking as a man.|제 형이에요.|This is my older brother.
Introduce your older sister, speaking as a woman.|제 언니예요.|This is my older sister.
Say that you have a younger sister.|여동생이 있어요.|I have a younger sister.
''', '''
Friend|Ask who the person in the photo is.|이분은 누구예요?|Who is this person?
You (male speaker)|Introduce your father.|제 아버지예요.|This is my father.
Friend|Ask whether the learner has siblings.|형제자매가 있어요?|Do you have any brothers or sisters?
You (male speaker)|Say you have an older brother and a younger sister.|네, 형하고 여동생이 있어요.|Yes, I have an older brother and a younger sister.
Friend|Ask where his older brother lives.|형은 어디에 살아요?|Where does your older brother live?
You (male speaker)|Say your older brother lives in Seoul.|형은 서울에 살아요.|My older brother lives in Seoul.
''', 'family', {code: {'role': code, 'speaker': 'male' if code.endswith('-male') else 'female' if code.endswith('-female') else 'any'} for code in ['father','mother','grandfather','grandmother','older-brother-male','older-brother-female','older-sister-male','older-sister-female','younger-brother','younger-sister','son','daughter']})

unit('numbers', 'Numbers and quantities', 'First connections', 'tiles',
     'Count objects, then say how many you need. The pictures show the quantity before the word is revealed.',
     '하나, 둘, 셋, 넷 become 한, 두, 세, 네 before counters such as 개 (items) and 명 (people). Count aloud first, then use the counter form in the phrase.',
     ['life-04','life-05'], '''
one|하나|one|한 개 주세요.|One, please.|Before 개, 하나 becomes 한.
two|둘|two|두 개 주세요.|Two, please.|Before 개, 둘 becomes 두.
three|셋|three|세 개 주세요.|Three, please.|Before 개, 셋 becomes 세.
four|넷|four|네 개 주세요.|Four, please.|Before 개, 넷 becomes 네.
five|다섯|five|다섯 개 필요해요.|I need five.
six|여섯|six|여섯 개 있어요.|There are six.
seven|일곱|seven|일곱 개 있어요.|There are seven.
eight|여덟|eight|여덟 개 필요해요.|I need eight.
nine|아홉|nine|아홉 개 있어요.|There are nine.
ten|열|ten|열 개 주세요.|Ten, please.
''', '''
Say that this is your mother.|제 어머니예요.|This is my mother.
Say you have a younger brother.|남동생이 있어요.|I have a younger brother.
''', '''
Ask for three items.|세 개 주세요.|Three, please.
Say there are four people in your family.|우리 가족은 네 명이에요.|There are four people in my family.
Say you need two items, not one.|한 개 말고 두 개 필요해요.|I need two, not one.
''', '''
Shop assistant|Ask how many items are needed.|몇 개 필요해요?|How many do you need?
You|Say you need three.|세 개 필요해요.|I need three.
Shop assistant|Check whether three is correct.|세 개 맞아요?|Is three right?
You|Confirm three.|네, 세 개요.|Yes, three.
Shop assistant|Offer one more.|한 개 더 드릴까요?|Would you like one more?
You|Decline politely.|아니요, 괜찮아요.|No, thank you.
''', 'count', {code: {'count': i} for i, code in enumerate(['one','two','three','four','five','six','seven','eight','nine','ten'],1)})

unit('time', 'Telling the time', 'First connections', 'tiles',
     'Read the clock before uncovering the Korean. Use each time to arrange a meeting or say when something starts.',
     'Hours use native Korean numbers: 한 시, 두 시, 세 시, 네 시. Minutes use Sino-Korean numbers: 십 분, 이십 분. 반 means half past.',
     ['life-14','life-15','life-19'], '''
one-oclock|한 시|one o’clock|한 시에 만나요.|Let’s meet at one.
two-oclock|두 시|two o’clock|두 시에 시작해요.|It starts at two.
three-thirty|세 시 반|half past three|세 시 반에 만나요.|Let’s meet at half past three.
four-fifteen|네 시 십오 분|quarter past four|지금 네 시 십오 분이에요.|It is four fifteen now.
five-forty-five|다섯 시 사십오 분|quarter to six|다섯 시 사십오 분에 출발해요.|We leave at five forty-five.
six-ten|여섯 시 십 분|ten past six|여섯 시 십 분에 도착해요.|We arrive at six ten.
seven-twenty|일곱 시 이십 분|twenty past seven|일곱 시 이십 분에 만나요.|Let’s meet at seven twenty.
eight-fifty|여덟 시 오십 분|ten to nine|여덟 시 오십 분에 끝나요.|It finishes at eight fifty.
''', '''
Ask for two items.|두 개 주세요.|Two, please.
Count to three.|하나, 둘, 셋.|One, two, three.
''', '''
Ask what time it is now.|지금 몇 시예요?|What time is it now?
Suggest meeting at half past three.|세 시 반에 만나요.|Let’s meet at half past three.
Say it starts at two.|두 시에 시작해요.|It starts at two.
''', '''
Friend|Ask what time to meet.|몇 시에 만날까요?|What time shall we meet?
You|Suggest two o’clock.|두 시 어때요?|How about two?
Friend|Say two does not work.|두 시는 안 돼요.|Two doesn’t work for me.
You|Suggest half past three instead.|그럼 세 시 반 어때요?|Then how about half past three?
Friend|Accept the new time.|좋아요. 세 시 반에 만나요.|Sounds good. Let’s meet at half past three.
You|Confirm the meeting.|네, 그때 봐요.|Yes, see you then.
''', 'clock', {code: {'hour':h,'minute':m} for code,h,m in [('one-oclock',1,0),('two-oclock',2,0),('three-thirty',3,30),('four-fifteen',4,15),('five-forty-five',5,45),('six-ten',6,10),('seven-twenty',7,20),('eight-fifty',8,50)]})

unit('calendar', 'Days and plans', 'First connections', 'tiles',
     'Locate a day on the week strip, then say when you are free or when a plan happens.',
     '요일 means day of the week. Add 에 to say when: 금요일에. 주말 means the weekend; the picture highlights both Saturday and Sunday.',
     ['life-14','life-19','life-20'], '''
monday|월요일|Monday|월요일에 일해요.|I work on Monday.
tuesday|화요일|Tuesday|화요일에 만나요.|Let’s meet on Tuesday.
wednesday|수요일|Wednesday|수요일에 시간이 있어요.|I have time on Wednesday.
thursday|목요일|Thursday|목요일은 바빠요.|I am busy on Thursday.
friday|금요일|Friday|금요일에 친구를 만나요.|I am meeting a friend on Friday.
saturday|토요일|Saturday|토요일에 쉬어요.|I rest on Saturday.
sunday|일요일|Sunday|일요일에 집에 있어요.|I am at home on Sunday.
weekend|주말|weekend|주말에 뭐 해요?|What do you do at the weekend?
''', '''
Suggest meeting at two.|두 시에 만나요.|Let’s meet at two.
Say you have a younger sister.|여동생이 있어요.|I have a younger sister.
''', '''
Say you are busy on Thursday.|목요일은 바빠요.|I am busy on Thursday.
Suggest meeting on Saturday.|토요일에 만나요.|Let’s meet on Saturday.
Ask what your friend does at the weekend.|주말에 뭐 해요?|What do you do at the weekend?
''', '''
Friend|Ask whether Saturday works.|토요일에 시간 있어요?|Do you have time on Saturday?
You|Say Saturday does not work.|토요일은 안 돼요.|Saturday doesn’t work for me.
Friend|Suggest Sunday.|일요일은 어때요?|How about Sunday?
You|Say Sunday works.|일요일은 괜찮아요.|Sunday is fine.
Friend|Suggest meeting at two on Sunday.|그럼 일요일 두 시에 만나요.|Then let’s meet on Sunday at two.
You|Confirm.|네, 좋아요.|Yes, sounds good.
''', 'calendar', {code: {'day':i,'days':[i]} for i,code in enumerate(['monday','tuesday','wednesday','thursday','friday','saturday','sunday'],1)} | {'weekend':{'day':6,'days':[6,7]}})

unit('electronics', 'Everyday electronics', 'First connections', 'image',
     'Name the devices on a desk, find a missing accessory, and ask to borrow what you need.',
     '빌리다 means to borrow. 빌려도 돼요? asks permission. 충전기 is the charger; 배터리 is the battery or battery power.',
     ['life-03','life-23'], '''
mobile-phone|휴대폰|mobile phone|휴대폰이 어디에 있어요?|Where is my phone?
laptop|노트북|laptop|노트북을 가져왔어요.|I brought my laptop.
mouse|마우스|mouse|마우스가 안 돼요.|The mouse isn’t working.
keyboard|키보드|keyboard|키보드가 필요해요.|I need a keyboard.
monitor|모니터|monitor|모니터를 켜 주세요.|Please turn on the monitor.
charger|충전기|charger|충전기 좀 빌려도 돼요?|May I borrow a charger?
battery|배터리|battery|배터리가 없어요.|My battery is flat.|In this phrase, 배터리가 없어요 means there is no battery charge left.
headphones|헤드폰|headphones|헤드폰을 쓰고 있어요.|I am wearing headphones.
''', '''
Ask what time it is.|지금 몇 시예요?|What time is it now?
Say you have time on Wednesday.|수요일에 시간이 있어요.|I have time on Wednesday.
''', '''
Ask where your phone is.|휴대폰이 어디에 있어요?|Where is my phone?
Ask permission to borrow a charger.|충전기 좀 빌려도 돼요?|May I borrow a charger?
Say the mouse is not working.|마우스가 안 돼요.|The mouse isn’t working.
''', '''
Friend|Ask whether the learner needs anything.|뭐 필요해요?|What do you need?
You|Say your phone battery is flat.|휴대폰 배터리가 없어요.|My phone battery is flat.
Friend|Say you have a charger.|충전기가 있어요.|I have a charger.
You|Ask to borrow it.|좀 빌려도 돼요?|May I borrow it?
Friend|Give permission and hand it over.|네, 여기 있어요.|Yes, here you are.
You|Thank your friend.|고마워요.|Thank you.
''')

unit('cafe-counter', 'At the café counter', 'Food and shopping', 'image',
     'Order a drink, change one ingredient, and add something to eat. Use the picture to name more than the first drink you learned.',
     '한 잔 counts a cup of a drink; 하나 counts an item. 빼 주세요 asks for something to be left out. Use the noun for the ingredient you mean.',
     ['life-04','life-10','life-17'], '', '''
Ask for two items.|두 개 주세요.|Two, please.
Suggest meeting at half past three.|세 시 반에 만나요.|Let’s meet at half past three.
''', '''
Order one tea.|차 한 잔 주세요.|One tea, please.
Ask for the sugar to be left out.|설탕은 빼 주세요.|Please leave out the sugar.
Add one piece of bread to your order.|빵도 하나 주세요.|One piece of bread too, please.
''', '''
Barista|Ask what the customer would like.|뭐 드릴까요?|What would you like?
You|Order a coffee.|커피 한 잔 주세요.|One coffee, please.
Barista|Ask about sugar.|설탕 넣어 드릴까요?|Would you like sugar in it?
You|Ask to leave out sugar.|설탕은 빼 주세요.|Please leave out the sugar.
Barista|Ask whether the customer wants anything else.|더 필요한 거 있으세요?|Do you need anything else?
You|Add bread.|빵도 하나 주세요.|One piece of bread too, please.
''')

unit('restaurant-table', 'At the restaurant table', 'Food and shopping', 'image',
     'Name the food and table items, ask for something missing, and request more of what you need.',
     '좀 softens a request. 더 means more: 물 좀 더 주세요. Keep the food name distinct from the dish it is served in: 찌개 names stew, not its bowl.',
     ['life-11','life-12','life-15'], '', '''
Order a coffee.|커피 한 잔 주세요.|One coffee, please.
Ask for a cup.|컵 좀 주세요.|A cup, please.
''', '''
Ask for a spoon.|숟가락 좀 주세요.|A spoon, please.
Ask for some more side dishes.|반찬 좀 더 주세요.|Some more side dishes, please.
Ask for water and a napkin.|물하고 냅킨 좀 주세요.|Some water and a napkin, please.
''', '''
Server|Ask whether the customer needs anything.|필요한 거 있으세요?|Is there anything you need?
You|Ask for chopsticks.|젓가락 좀 주세요.|Chopsticks, please.
Server|Hand over the chopsticks.|네, 여기 있어요.|Yes, here you are.
You|Ask for more water as well.|물도 좀 더 주세요.|Some more water too, please.
Server|Agree to bring water.|네, 가져다드릴게요.|Yes, I’ll bring it for you.
You|Thank the server.|감사합니다.|Thank you.
''')

unit('food-produce', 'Fruit and vegetables', 'Food and shopping', 'image',
     'Identify individual fruit and vegetables, ask where they are, and choose a quantity.',
     '과일 means fruit and 채소 means vegetables. The picture names individual produce; a request such as 사과 두 개 주세요 adds a quantity with 개.',
     ['life-05','life-12'], '''
apple|사과|apple|사과 두 개 주세요.|Two apples, please.
banana|바나나|banana|바나나 있어요?|Do you have bananas?
potato|감자|potato|감자 세 개 주세요.|Three potatoes, please.
onion|양파|onion|양파는 어디에 있어요?|Where are the onions?
tomato|토마토|tomato|토마토 두 개 필요해요.|I need two tomatoes.
cucumber|오이|cucumber|오이 하나 주세요.|One cucumber, please.
carrot|당근|carrot|당근도 주세요.|Carrots too, please.
strawberry|딸기|strawberry|딸기 한 팩 주세요.|One pack of strawberries, please.|팩 counts a pack or punnet here.
''', '''
Ask for three items.|세 개 주세요.|Three, please.
Ask for some more water.|물 좀 더 주세요.|Some more water, please.
''', '''
Ask for two apples.|사과 두 개 주세요.|Two apples, please.
Ask where the onions are.|양파는 어디에 있어요?|Where are the onions?
Ask for one pack of strawberries.|딸기 한 팩 주세요.|One pack of strawberries, please.
''', '''
Shop assistant|Ask what the customer is looking for.|뭐 찾으세요?|What are you looking for?
You|Ask whether there are apples.|사과 있어요?|Do you have apples?
Shop assistant|Point out the apples and ask the quantity.|네, 여기 있어요. 몇 개 드릴까요?|Yes, here they are. How many would you like?
You|Ask for two apples.|두 개 주세요.|Two, please.
Shop assistant|Ask whether anything else is needed.|또 필요한 거 있으세요?|Do you need anything else?
You|Ask for one cucumber too.|오이도 하나 주세요.|One cucumber too, please.
''')

unit('supermarket', 'Around the supermarket', 'Food and shopping', 'image',
     'Recognise the main departments so you can ask where to find a whole category of food.',
     'Use the category with 은/는 어디에 있어요? to ask where it is. 생선 is fish as food; 유제품 is the broad category of dairy products.',
     ['life-05','life-12'], '''
fruit|과일|fruit|과일은 어디에 있어요?|Where is the fruit?
vegetables|채소|vegetables|채소를 사러 왔어요.|I came to buy vegetables.
meat|고기|meat|고기는 어디에 있어요?|Where is the meat?
fish|생선|fish (food)|생선 있어요?|Do you have fish?
dairy|유제품|dairy products|유제품은 어디에 있어요?|Where are the dairy products?
snacks|과자|snacks / biscuits|과자 한 봉지 주세요.|One bag of snacks, please.
frozen-food|냉동식품|frozen food|냉동식품은 저쪽에 있어요.|The frozen food is over there.
drinks|음료|drinks|음료 두 개 살게요.|I’ll buy two drinks.
''', '''
Ask where the onions are.|양파는 어디에 있어요?|Where are the onions?
Ask for one pack of strawberries.|딸기 한 팩 주세요.|One pack of strawberries, please.
''', '''
Ask where the dairy products are.|유제품은 어디에 있어요?|Where are the dairy products?
Say you came to buy vegetables.|채소를 사러 왔어요.|I came to buy vegetables.
Ask whether the shop has fish.|생선 있어요?|Do you have fish?
''', '''
Staff member|Offer help.|뭐 찾으세요?|What are you looking for?
You|Ask where the dairy products are.|유제품은 어디에 있어요?|Where are the dairy products?
Staff member|Direct the customer to the right.|오른쪽에 있어요.|They are on the right.
You|Ask about drinks as well.|음료는 어디에 있어요?|Where are the drinks?
Staff member|Point to the area by the checkout.|계산대 옆에 있어요.|They are next to the checkout.
You|Acknowledge and thank them.|네, 감사합니다.|Okay, thank you.
''')

unit('cooking', 'In the kitchen', 'Food and shopping', 'image',
     'Find the utensils and appliances you need, and ask someone to pass you an item.',
     '접시 is a plate; 그릇 is a broad word for a bowl or dish. The picture here shows a bowl. 냄비 is a cooking pot, while 프라이팬 is a frying pan.',
     ['life-11','life-16'], '''
plate|접시|plate|접시 두 개 주세요.|Two plates, please.
bowl|그릇|bowl|그릇이 어디에 있어요?|Where is the bowl?|그릇 can mean a bowl or another vessel for food. Here it labels the bowl.
knife|칼|knife|칼은 서랍에 있어요.|The knife is in the drawer.
fork|포크|fork|포크 좀 주세요.|A fork, please.
frying-pan|프라이팬|frying pan|프라이팬이 필요해요.|I need a frying pan.
pot|냄비|cooking pot|냄비에 물을 넣어요.|I put water in the pot.
chopping-board|도마|chopping board|도마 위에 양파가 있어요.|There is an onion on the chopping board.
refrigerator|냉장고|refrigerator|우유는 냉장고에 있어요.|The milk is in the refrigerator.
''', '''
Ask for a spoon.|숟가락 좀 주세요.|A spoon, please.
Say you need two tomatoes.|토마토 두 개 필요해요.|I need two tomatoes.
''', '''
Ask for two plates.|접시 두 개 주세요.|Two plates, please.
Ask where the bowl is.|그릇이 어디에 있어요?|Where is the bowl?
Say the milk is in the refrigerator.|우유는 냉장고에 있어요.|The milk is in the refrigerator.
''', '''
Friend|Ask what you are making.|뭐 만들어요?|What are you making?
You|Say you are making a salad.|샐러드를 만들어요.|I am making a salad.
Friend|Ask what you need.|뭐 필요해요?|What do you need?
You|Ask for a chopping board and a knife.|도마하고 칼 좀 주세요.|A chopping board and a knife, please.
Friend|Offer a plate too.|접시도 필요해요?|Do you need a plate too?
You|Ask for two plates.|네, 접시 두 개 주세요.|Yes, two plates, please.
''')

unit('places-town', 'Places around town', 'Finding your way', 'map',
     'Use this small town map to name buildings and describe where they are. North is up; building entrances face south.',
     'On this map, left is west and right is east. Buildings face south, so the hospital is behind the restaurant. Check the map, not a remembered sentence, before answering.',
     ['life-06','life-07','life-15'], '''
hospital|병원|hospital|병원은 식당 뒤에 있어요.|The hospital is behind the restaurant.
bank|은행|bank|은행은 공원 북쪽에 있어요.|The bank is north of the park.
park|공원|park|공원은 은행 앞에 있어요.|The park is in front of the bank.
shopping-mall|쇼핑몰|shopping mall|쇼핑몰은 편의점 뒤에 있어요.|The shopping mall is behind the convenience store.
restaurant|식당|restaurant|식당은 은행 왼쪽에 있어요.|The restaurant is to the left of the bank.
department-store|백화점|department store|백화점은 은행 뒤에 있어요.|The department store is behind the bank.
supermarket|슈퍼마켓|supermarket|슈퍼마켓은 식당 앞에 있어요.|The supermarket is in front of the restaurant.
convenience-store|편의점|convenience store|편의점은 은행 오른쪽에 있어요.|The convenience store is to the right of the bank.
''', '''
Ask where the fruit is.|과일은 어디에 있어요?|Where is the fruit?
Say the milk is in the refrigerator.|우유는 냉장고에 있어요.|The milk is in the refrigerator.
''', '''
Use the map: say where the bank is in relation to the park.|은행은 공원 북쪽에 있어요.|The bank is north of the park.
Use the map: say where the restaurant is in relation to the bank.|식당은 은행 왼쪽에 있어요.|The restaurant is to the left of the bank.
Use the map: say where the hospital is in relation to the south-facing restaurant.|병원은 식당 뒤에 있어요.|The hospital is behind the restaurant.
''', '''
Local person|Ask which place the learner is looking for.|어디 찾으세요?|Which place are you looking for?
You|Ask where the bank is.|은행이 어디에 있어요?|Where is the bank?
Local person|Use the map to explain its position.|공원 북쪽에 있어요.|It is north of the park.
You|Ask where the restaurant is.|식당은 어디에 있어요?|Where is the restaurant?
Local person|Use the map to locate the restaurant relative to the bank.|은행 왼쪽에 있어요.|It is to the left of the bank.
You|Thank the person.|감사합니다.|Thank you.
''')

unit('directions', 'Giving directions', 'Finding your way', 'tiles',
     'Turn a simple arrow or movement diagram into a useful instruction. Combine just two steps before adding more.',
     '으로/로 gives a direction: 왼쪽으로, 오른쪽으로. 건너세요 means cross to the other side; 들어가세요 and 나가세요 describe entering and leaving.',
     ['life-07','life-08','life-09'], '''
left|왼쪽|left|왼쪽으로 가세요.|Go left.
right|오른쪽|right|오른쪽으로 가세요.|Go right.
straight|곧장|straight ahead|곧장 가세요.|Go straight ahead.
cross|건너다|cross|길을 건너세요.|Cross the road.|건너다 is the dictionary form; 건너세요 is the polite instruction.
turn-around|돌아서다|turn around|뒤로 돌아서세요.|Turn around to face the other way.|This means turn to face the other direction, not return to an earlier destination.
enter|들어가다|enter|안으로 들어가세요.|Go inside.
exit|나가다|go out|밖으로 나가세요.|Go outside.
stop|멈추다|stop|여기서 멈추세요.|Stop here.
''', '''
Ask where the bank is.|은행이 어디에 있어요?|Where is the bank?
Say the restaurant is to the left of the bank.|식당은 은행 왼쪽에 있어요.|The restaurant is to the left of the bank.
''', '''
Tell someone to go straight ahead.|곧장 가세요.|Go straight ahead.
Tell someone to cross the road.|길을 건너세요.|Cross the road.
Tell someone to go right and then stop here.|오른쪽으로 가세요. 여기서 멈추세요.|Go right. Stop here.
''', '''
Local person|Ask where the learner wants to go.|어디 가세요?|Where are you going?
You|Say you are going to the bank.|은행에 가요.|I am going to the bank.
Local person|Give a straight-ahead instruction.|곧장 가세요.|Go straight ahead.
You|Check whether to turn left next.|그다음에 왼쪽으로 가요?|Then do I go left?
Local person|Correct the direction to right.|아니요, 오른쪽으로 가세요.|No, go right.
You|Acknowledge and thank the person.|네, 알겠어요. 감사합니다.|Okay, I understand. Thank you.
''', 'direction')

unit('positions', 'Where things are', 'Finding your way', 'tiles',
     'Locate a ball in relation to a box, then use a compass to distinguish north, south, east, and west.',
     'A position comes before 에 있어요: 상자 안에 있어요. The ball-and-box diagrams use your viewing direction. Cardinal directions use the compass; they do not change when you turn around.',
     ['life-06','life-07','life-22'], '''
above|위|above / on top|공이 상자 위에 있어요.|The ball is above the box.
below|아래|below|공이 상자 아래에 있어요.|The ball is below the box.
in-front|앞|in front|공이 상자 앞에 있어요.|The ball is in front of the box.
behind|뒤|behind|공이 상자 뒤에 있어요.|The ball is behind the box.
next-to|옆|next to|공이 상자 옆에 있어요.|The ball is next to the box.
between|사이|between|공이 상자 두 개 사이에 있어요.|The ball is between two boxes.
inside|안|inside|공이 상자 안에 있어요.|The ball is inside the box.
outside|밖|outside|공이 상자 밖에 있어요.|The ball is outside the box.
north|북쪽|north|은행은 공원 북쪽에 있어요.|The bank is north of the park.|This sentence also matches the town map in Places around town.
south|남쪽|south|공원은 은행 남쪽에 있어요.|The park is south of the bank.|This sentence also matches the town map in Places around town.
east|동쪽|east|편의점은 은행 동쪽에 있어요.|The convenience store is east of the bank.|This sentence also matches the town map in Places around town.
west|서쪽|west|식당은 은행 서쪽에 있어요.|The restaurant is west of the bank.|This sentence also matches the town map in Places around town.
''', '''
Tell someone to go left.|왼쪽으로 가세요.|Go left.
Say the bank is north of the park.|은행은 공원 북쪽에 있어요.|The bank is north of the park.
''', '''
Describe the inside picture: the ball is inside the box.|공이 상자 안에 있어요.|The ball is inside the box.
Describe the between picture: the ball is between two boxes.|공이 상자 두 개 사이에 있어요.|The ball is between two boxes.
Use the town map: the park is south of the bank.|공원은 은행 남쪽에 있어요.|The park is south of the bank.
''', '''
Friend|Ask where the ball is.|공이 어디에 있어요?|Where is the ball?
You|Say it is in the box.|상자 안에 있어요.|It is inside the box.
Friend|Ask whether the phone is there too.|휴대폰도 상자 안에 있어요?|Is the phone inside the box too?
You|Correct the location: it is next to the box.|아니요, 상자 옆에 있어요.|No, it is next to the box.
Friend|Say you have found it.|아, 여기 있네요.|Ah, here it is.
You|Confirm that is the one.|네, 맞아요.|Yes, that is right.
''', 'position')

unit('transport', 'Getting around', 'Finding your way', 'image',
     'Choose a vehicle, find the right departure point, and ask about a ticket or platform.',
     '역 is a station. Distinguish 지하철역 (subway station), 기차역 (train station), 버스 정류장 (bus stop), and 버스 터미널 (bus terminal). 타요 means get on or travel by a vehicle.',
     ['life-08','life-09','life-10'], '''
bus|버스|bus|버스를 타요.|I take the bus.
subway|지하철|subway train|지하철로 가요.|I go by subway.
taxi|택시|taxi|택시를 탈게요.|I’ll take a taxi.
train|기차|train (intercity)|기차로 부산에 가요.|I go to Busan by train.|기차 is the general word for a train; this picture shows an intercity train.
subway-station|지하철역|subway station|지하철역이 어디에 있어요?|Where is the subway station?
airport|공항|airport|공항에 가 주세요.|Please take me to the airport.
bus-terminal|버스 터미널|bus terminal|버스 터미널이 멀어요?|Is the bus terminal far away?
bus-stop|버스 정류장|bus stop|버스 정류장에서 기다려요.|I wait at the bus stop.
train-station|기차역|train station|기차역 앞에서 만나요.|Let’s meet in front of the train station.
platform|승강장|platform|승강장이 어디예요?|Where is the platform?
ticket|표|ticket|부산 가는 표 한 장 주세요.|One ticket to Busan, please.|장 counts flat items such as tickets.
transport-card|교통카드|transport card|교통카드를 충전하고 싶어요.|I would like to top up my transport card.
''', '''
Ask where the bank is.|은행이 어디에 있어요?|Where is the bank?
Tell someone to go straight ahead.|곧장 가세요.|Go straight ahead.
''', '''
Ask where the subway station is.|지하철역이 어디에 있어요?|Where is the subway station?
Tell a taxi driver to take you to the airport.|공항에 가 주세요.|Please take me to the airport.
Ask for one ticket to Busan.|부산 가는 표 한 장 주세요.|One ticket to Busan, please.
''', '''
Ticket clerk|Ask the destination.|어디까지 가세요?|Where are you travelling to?
You|Say you are going to Busan.|부산에 가요.|I am going to Busan.
Ticket clerk|Ask how many tickets.|표 몇 장 드릴까요?|How many tickets would you like?
You|Ask for one.|한 장 주세요.|One, please.
Ticket clerk|Hand over the ticket.|네, 표 여기 있어요.|Okay, here is your ticket.
You|Ask where the platform is.|승강장이 어디예요?|Where is the platform?
''')

unit('travel-bag', 'Ready to travel', 'Finding your way', 'image',
     'Pack the objects you need, check what is missing, and ask where an important document is.',
     '여권 is a passport; 탑승권 is a boarding pass. 물병 names the bottle, while 물 names the water. 챙겼어요? asks whether someone remembered to pack or bring an item.',
     ['life-08','life-27'], '''
passport|여권|passport|여권을 챙겼어요.|I packed my passport.
suitcase|여행 가방|suitcase|여행 가방이 무거워요.|The suitcase is heavy.
backpack|배낭|backpack|배낭에 넣었어요.|I put it in the backpack.
boarding-pass|탑승권|boarding pass|탑승권을 보여 주세요.|Please show your boarding pass.
camera|카메라|camera|카메라를 가져갈 거예요.|I am going to take a camera.
charger|충전기|charger|충전기 챙겼어요?|Did you pack the charger?
umbrella|우산|umbrella|우산을 가져가세요.|Take an umbrella.
water-bottle|물병|water bottle|물병에 물을 담았어요.|I filled the water bottle with water.
''', '''
Say you will take a taxi.|택시를 탈게요.|I’ll take a taxi.
Ask to borrow a charger.|충전기 좀 빌려도 돼요?|May I borrow a charger?
''', '''
Say you packed your passport.|여권을 챙겼어요.|I packed my passport.
Ask whether someone packed the charger.|충전기 챙겼어요?|Did you pack the charger?
Say the suitcase is heavy.|여행 가방이 무거워요.|The suitcase is heavy.
''', '''
Travel companion|Ask whether the learner packed a passport.|여권 챙겼어요?|Did you pack your passport?
You|Say it is in your backpack.|네, 배낭에 있어요.|Yes, it is in my backpack.
Travel companion|Ask about the boarding pass.|탑승권은 어디에 있어요?|Where is your boarding pass?
You|Say it is on your phone.|휴대폰에 있어요.|It is on my phone.
Travel companion|Remind the learner about the charger.|충전기도 챙기세요.|Pack your charger too.
You|Say you have already packed it.|네, 챙겼어요.|Yes, I packed it.
''')

unit('home-rooms', 'Rooms at home', 'At home', 'image',
     'Name the rooms in a home, show a visitor around, and say where you are.',
     '에 있어요 locates a person or object. 에서 marks where an action happens: 부엌에서 요리해요. 서재 is a study or room used for books and work.',
     ['life-16','life-22','life-23'], '''
living-room|거실|living room|거실에서 쉬어요.|I relax in the living room.
kitchen|부엌|kitchen|부엌에서 요리해요.|I cook in the kitchen.
bedroom|침실|bedroom|침실은 조용해요.|The bedroom is quiet.
bathroom|화장실|bathroom / toilet|화장실이 어디예요?|Where is the bathroom?
balcony|베란다|balcony / veranda|베란다에 화분이 있어요.|There is a potted plant on the veranda.|The picture labels the balcony/veranda space, not an outdoor garden.
entrance|현관|entrance hall|현관에서 기다릴게요.|I’ll wait in the entrance hall.
study|서재|study|서재에서 책을 읽어요.|I read in the study.
laundry-room|세탁실|laundry room|세탁실에 세탁기가 있어요.|There is a washing machine in the laundry room.
''', '''
Say the milk is in the refrigerator.|우유는 냉장고에 있어요.|The milk is in the refrigerator.
Say something is in your backpack.|배낭에 있어요.|It is in my backpack.
''', '''
Ask where the bathroom is.|화장실이 어디예요?|Where is the bathroom?
Say you cook in the kitchen.|부엌에서 요리해요.|I cook in the kitchen.
Say you will wait in the entrance hall.|현관에서 기다릴게요.|I’ll wait in the entrance hall.
''', '''
Host|Invite the visitor inside.|들어오세요.|Please come in.
You|Thank the host.|감사합니다.|Thank you.
Host|Suggest sitting in the living room.|거실에 앉으세요.|Please sit in the living room.
You|Ask where the bathroom is.|화장실이 어디예요?|Where is the bathroom?
Host|Say it is next to the bedroom.|침실 옆에 있어요.|It is next to the bedroom.
You|Acknowledge the directions.|네, 알겠어요.|Okay, I understand.
''')

unit('home-objects', 'Things at home', 'At home', 'image',
     'Name the furniture and objects around a room. Describe a location or ask to move something.',
     '위에 means on or above; 옆에 means next to. 탁자 is a table, while 식탁 specifically means a dining table. The picture here uses 탁자.',
     ['life-06','life-16','life-23'], '''
table|탁자|table|탁자 위에 책이 있어요.|There is a book on the table.
chair|의자|chair|의자에 앉으세요.|Please sit on the chair.
sofa|소파|sofa|소파에서 쉬어요.|I relax on the sofa.
bed|침대|bed|침대가 편해요.|The bed is comfortable.
wardrobe|옷장|wardrobe|옷장에 옷을 넣어요.|I put clothes in the wardrobe.
lamp|스탠드|lamp|스탠드를 켜 주세요.|Please turn on the lamp.|Here 스탠드 means a freestanding or desk lamp, not a display stand.
mirror|거울|mirror|거울이 어디에 있어요?|Where is the mirror?
rug|러그|rug|소파 앞에 러그가 있어요.|There is a rug in front of the sofa.
''', '''
Say you relax in the living room.|거실에서 쉬어요.|I relax in the living room.
Say the ball is next to the box.|공이 상자 옆에 있어요.|The ball is next to the box.
''', '''
Ask someone to turn on the lamp.|스탠드를 켜 주세요.|Please turn on the lamp.
Say there is a book on the table.|탁자 위에 책이 있어요.|There is a book on the table.
Say the bed is comfortable.|침대가 편해요.|The bed is comfortable.
''', '''
Friend|Ask where to put a chair.|의자를 어디에 놓을까요?|Where shall I put the chair?
You|Ask them to put it next to the table.|탁자 옆에 놓아 주세요.|Please put it next to the table.
Friend|Ask whether this spot is right.|여기요?|Here?
You|Confirm the spot.|네, 거기가 좋아요.|Yes, that spot is good.
Friend|Ask about the lamp.|스탠드는 어디에 놓을까요?|Where shall I put the lamp?
You|Ask them to put it next to the bed.|침대 옆에 놓아 주세요.|Please put it next to the bed.
''')

unit('chores', 'Everyday chores', 'At home', 'image',
     'Recognise an everyday action and say what you are doing now or what you will do next.',
     'The vocabulary uses dictionary forms such as 청소하다. The phrases use natural polite forms such as 청소해요. 고 있어요 describes an action in progress.',
     ['life-19','life-20','life-23'], '''
cleaning|청소하다|clean|거실을 청소해요.|I clean the living room.
laundry|빨래하다|do the laundry|오늘 빨래할 거예요.|I am going to do the laundry today.
dishes|설거지하다|wash the dishes|제가 설거지할게요.|I’ll wash the dishes.
cooking|요리하다|cook|지금 요리하고 있어요.|I am cooking now.
recycling|분리수거하다|sort recycling|분리수거를 해요.|I sort the recycling.|This names sorting recyclable materials; local collection rules are not taught here.
rubbish|쓰레기를 버리다|take out rubbish|쓰레기를 버릴게요.|I’ll take out the rubbish.
vacuuming|청소기를 돌리다|vacuum|청소기를 돌리고 있어요.|I am vacuuming.
watering|식물에 물을 주다|water plants|식물에 물을 줘요.|I water the plants.
''', '''
Say you cook in the kitchen.|부엌에서 요리해요.|I cook in the kitchen.
Say you put clothes in the wardrobe.|옷장에 옷을 넣어요.|I put clothes in the wardrobe.
''', '''
Say you will wash the dishes.|제가 설거지할게요.|I’ll wash the dishes.
Say you are vacuuming now.|지금 청소기를 돌리고 있어요.|I am vacuuming now.
Say you will take out the rubbish.|쓰레기를 버릴게요.|I’ll take out the rubbish.
''', '''
Housemate|Ask what the learner is doing.|지금 뭐 해요?|What are you doing now?
You|Say you are cooking.|요리하고 있어요.|I am cooking.
Housemate|Offer to wash the dishes later.|그럼 나중에 제가 설거지할게요.|Then I’ll wash the dishes later.
You|Thank them and offer to take out the rubbish.|고마워요. 제가 쓰레기를 버릴게요.|Thank you. I’ll take out the rubbish.
Housemate|Ask whether the laundry is finished.|빨래는 다 했어요?|Have you finished the laundry?
You|Say you will do it tomorrow.|아니요, 내일 할 거예요.|No, I am going to do it tomorrow.
''')

unit('clothes', 'Clothes and accessories', 'At home', 'image',
     'Name what you wear, ask for a size, and say whether an item fits.',
     'Korean uses different wearing verbs: 입다 for most clothes, 신다 for shoes and socks, 쓰다 for a hat. 가방을 메다 means carry or wear a bag on the shoulder or back.',
     ['life-13','life-26'], '''
shirt|셔츠|shirt|셔츠를 입어요.|I wear a shirt.
trousers|바지|trousers|이 바지는 좀 길어요.|These trousers are a little long.
dress|원피스|dress|이 원피스 입어 봐도 돼요?|May I try on this dress?
coat|코트|coat|코트를 입으세요.|Put on a coat.
shoes|신발|shoes|신발이 편해요.|The shoes are comfortable.
hat|모자|hat|모자를 써요.|I wear a hat.
socks|양말|socks|양말 두 켤레 주세요.|Two pairs of socks, please.|켤레 counts a pair of shoes or socks.
bag|가방|bag|가방을 메요.|I carry a bag over my shoulder.
''', '''
Say the bed is comfortable.|침대가 편해요.|The bed is comfortable.
Say you will do the laundry today.|오늘 빨래할 거예요.|I am going to do the laundry today.
''', '''
Ask to try on this dress.|이 원피스 입어 봐도 돼요?|May I try on this dress?
Say these trousers are a little long.|이 바지는 좀 길어요.|These trousers are a little long.
Ask for two pairs of socks.|양말 두 켤레 주세요.|Two pairs of socks, please.
''', '''
Shop assistant|Ask which item the customer wants.|어떤 옷 찾으세요?|What kind of clothing are you looking for?
You|Say you are looking for a shirt.|셔츠를 찾고 있어요.|I am looking for a shirt.
Shop assistant|Show a shirt.|이 셔츠는 어때요?|How about this shirt?
You|Ask to try it on.|입어 봐도 돼요?|May I try it on?
Shop assistant|Give permission.|네, 입어 보세요.|Yes, go ahead and try it on.
You|After trying it, ask for something larger.|좀 작아요. 더 큰 거 있어요?|It is a little small. Do you have a larger one?
''')

unit('colours', 'Colours and descriptions', 'At home', 'tiles',
     'Recall a colour from its swatch, then distinguish size and length using matched objects.',
     'Colour words here name colours. With a noun, 빨간색 셔츠 means a red shirt. 크다/작다 describe overall size; 길다/짧다 describe length. A small object is not necessarily short.',
     ['life-13','life-26'], '''
red|빨간색|red|빨간색 셔츠 있어요?|Do you have a red shirt?
blue|파란색|blue|파란색 가방을 찾고 있어요.|I am looking for a blue bag.
yellow|노란색|yellow|노란색으로 주세요.|The yellow one, please.
green|초록색|green|초록색을 좋아해요.|I like green.
white|흰색|white|흰색 신발 있어요?|Do you have white shoes?
black|검은색|black|검은색 모자를 살게요.|I’ll buy the black hat.
big|크다|big|이 가방은 커요.|This bag is big.|큰 가방 means a big bag; 커요 means it is big.
small|작다|small|이 가방은 작아요.|This bag is small.|작은 가방 means a small bag.
long|길다|long|이 바지는 길어요.|These trousers are long.|긴 바지 means long trousers; 길어요 means they are long.
short|짧다|short (length)|이 바지는 짧아요.|These trousers are short.|짧다 concerns length; for a person’s height, 키가 작다 is a different expression.
''', '''
Ask to try on a garment.|입어 봐도 돼요?|May I try it on?
Say the shoes are comfortable.|신발이 편해요.|The shoes are comfortable.
''', '''
Ask for a red shirt.|빨간색 셔츠 주세요.|A red shirt, please.
Say this bag is too small.|이 가방은 너무 작아요.|This bag is too small.
Ask whether there is a longer one.|더 긴 거 있어요?|Do you have a longer one?
''', '''
Shop assistant|Ask what colour the customer wants.|어떤 색으로 드릴까요?|Which colour would you like?
You|Ask for blue.|파란색으로 주세요.|The blue one, please.
Shop assistant|Show the blue item.|이거 어때요?|How about this one?
You|Say it is too small.|너무 작아요.|It is too small.
Shop assistant|Offer a larger one.|더 큰 것도 있어요.|We have a larger one too.
You|Ask to see it.|그거 보여 주세요.|Please show me that one.
''', 'colour', {code:{'kind':'size'} for code in ['big','small','long','short']})

unit('hobbies', 'Hobbies and interests', 'Free time', 'image',
     'Name an activity you enjoy and ask a new friend about their interests.',
     '취미 is a hobby. Use 좋아해요 with an activity you like. Verb-based activities can use 는 걸: 사진 찍는 걸 좋아해요 means “I like taking photos.”',
     ['life-17','life-20','life-29'], '''
reading|독서|reading|제 취미는 독서예요.|My hobby is reading.
cooking|요리|cooking|요리를 좋아해요.|I like cooking.
walking|산책|walking / a stroll|저녁에 산책해요.|I go for a walk in the evening.
hiking|등산|hiking|주말에 등산해요.|I go hiking at the weekend.
photography|사진 찍기|photography|사진 찍는 걸 좋아해요.|I like taking photos.
music|음악 듣기|listening to music|집에서 음악을 들어요.|I listen to music at home.
drawing|그림 그리기|drawing|그림 그리는 걸 좋아해요.|I like drawing.
gardening|정원 가꾸기|gardening|정원 가꾸는 걸 좋아해요.|I like gardening.
''', '''
Say you water the plants.|식물에 물을 줘요.|I water the plants.
Say you rest on Saturday.|토요일에 쉬어요.|I rest on Saturday.
''', '''
Say your hobby is reading.|제 취미는 독서예요.|My hobby is reading.
Say you like taking photos.|사진 찍는 걸 좋아해요.|I like taking photos.
Ask your friend what their hobby is.|취미가 뭐예요?|What is your hobby?
''', '''
New friend|Ask about the learner’s hobby.|취미가 뭐예요?|What is your hobby?
You|Say you like walking.|산책을 좋아해요.|I like going for walks.
New friend|Ask when the learner usually walks.|보통 언제 산책해요?|When do you usually go for a walk?
You|Say you walk in the evening.|저녁에 산책해요.|I go for a walk in the evening.
New friend|Suggest going together tomorrow.|내일 같이 산책할까요?|Shall we go for a walk together tomorrow?
You|Accept and suggest seven.|좋아요. 일곱 시 어때요?|Sounds good. How about seven?
''')

unit('sports', 'Sports and exercise', 'Free time', 'image',
     'Name a sport, describe what you do, and arrange an activity with someone.',
     'Many sports use 하다: 수영해요, 요가해요. Some use a different verb: 자전거를 타요 means ride a bicycle, and 달려요 means run.',
     ['life-17','life-19','life-29'], '''
football|축구|football / soccer|축구를 좋아해요.|I like football.
basketball|농구|basketball|친구하고 농구해요.|I play basketball with a friend.
tennis|테니스|tennis|테니스 칠 줄 알아요?|Can you play tennis?
badminton|배드민턴|badminton|같이 배드민턴 칠까요?|Shall we play badminton together?
swimming|수영|swimming|수영을 배우고 있어요.|I am learning to swim.
cycling|자전거 타기|cycling|공원에서 자전거를 타요.|I ride a bicycle in the park.
running|달리기|running|아침에 달려요.|I run in the morning.
yoga|요가|yoga|집에서 요가해요.|I do yoga at home.
''', '''
Ask about someone’s hobby.|취미가 뭐예요?|What is your hobby?
Say you go hiking at the weekend.|주말에 등산해요.|I go hiking at the weekend.
''', '''
Say you are learning to swim.|수영을 배우고 있어요.|I am learning to swim.
Invite someone to play badminton.|같이 배드민턴 칠까요?|Shall we play badminton together?
Say you ride a bicycle in the park.|공원에서 자전거를 타요.|I ride a bicycle in the park.
''', '''
Friend|Ask what exercise the learner does.|무슨 운동 해요?|What exercise do you do?
You|Say you play badminton.|배드민턴을 쳐요.|I play badminton.
Friend|Say you play too.|저도 배드민턴을 쳐요.|I play badminton too.
You|Suggest playing together on Saturday.|토요일에 같이 칠까요?|Shall we play together on Saturday?
Friend|Accept and ask the time.|좋아요. 몇 시에 만날까요?|Sounds good. What time shall we meet?
You|Suggest ten in the morning.|오전 열 시에 만나요.|Let’s meet at ten in the morning.
''')

unit('weather', 'Weather and seasons', 'Free time', 'tiles',
     'Describe what the weather looks or feels like, then use it in a simple plan.',
     'The seasons are 봄 (spring), 여름 (summer), 가을 (autumn), 겨울 (winter). 날씨 describes weather. 덥다/춥다 describe feeling hot/cold in the weather; 뜨겁다/차갑다 describe an object’s temperature.',
     ['life-18','life-26','life-30'], '''
sunny|맑다|clear / sunny|오늘 날씨가 맑아요.|The weather is clear today.
rainy|비가 오다|rain|지금 비가 와요.|It is raining now.
cloudy|흐리다|cloudy|오늘은 흐려요.|It is cloudy today.
snowy|눈이 오다|snow|밖에 눈이 와요.|It is snowing outside.
windy|바람이 불다|windy|바람이 많이 불어요.|It is very windy.
hot|덥다|hot (weather)|오늘은 더워요.|It is hot today.
cold|춥다|cold (weather)|오늘은 추워요.|It is cold today.
foggy|안개가 끼다|foggy|오늘은 안개가 꼈어요.|It is foggy today.
''', '''
Say you go for a walk in the evening.|저녁에 산책해요.|I go for a walk in the evening.
Tell someone to take an umbrella.|우산을 가져가세요.|Take an umbrella.
''', '''
Say it is raining now.|지금 비가 와요.|It is raining now.
Say you like spring.|봄을 좋아해요.|I like spring.
Suggest waiting inside because it is raining.|비가 오니까 안에서 기다려요.|It is raining, so let’s wait inside.
''', '''
Friend|Ask about today’s weather.|오늘 날씨 어때요?|What is the weather like today?
You|Say it is raining.|비가 와요.|It is raining.
Friend|Ask whether it is cold too.|춥기도 해요?|Is it cold too?
You|Say it is a little cold.|네, 조금 추워요.|Yes, it is a little cold.
Friend|Suggest waiting inside.|그럼 안에서 기다려요.|Then let’s wait inside.
You|Agree.|네, 좋아요.|Yes, good idea.
''', 'weather')

unit('outdoors', 'Outdoors', 'Free time', 'image',
     'Name the places and features you see outside, and choose where to go for a walk or a day out.',
     '바다 is the sea; 해변 is the beach beside it. 산책로 is a path for walking. Use 에 가요 for a destination and 에서 for an activity there.',
     ['life-17','life-18','life-20'], '''
mountain|산|mountain|주말에 산에 가요.|I go to the mountains at the weekend.
river|강|river|강 옆에서 산책해요.|I walk beside the river.
sea|바다|sea|바다가 보고 싶어요.|I want to see the sea.
beach|해변|beach|해변에서 걸어요.|I walk on the beach.
tree|나무|tree|나무 아래에서 쉬어요.|I rest under a tree.
flower|꽃|flower|꽃이 예뻐요.|The flowers are pretty.
lake|호수|lake|호수 근처에 있어요.|It is near the lake.
walking-trail|산책로|walking trail|산책로가 어디에 있어요?|Where is the walking trail?
''', '''
Say the weather is clear today.|오늘 날씨가 맑아요.|The weather is clear today.
Say you like taking photos.|사진 찍는 걸 좋아해요.|I like taking photos.
''', '''
Say you want to see the sea.|바다가 보고 싶어요.|I want to see the sea.
Ask where the walking trail is.|산책로가 어디에 있어요?|Where is the walking trail?
Suggest resting under a tree.|나무 아래에서 쉬어요.|Let’s rest under a tree.
''', '''
Friend|Ask where the learner wants to go.|어디에 가고 싶어요?|Where would you like to go?
You|Say you want to go to the lake.|호수에 가고 싶어요.|I would like to go to the lake.
Friend|Mention a walking trail there.|거기에 산책로가 있어요.|There is a walking trail there.
You|Suggest walking together.|그럼 같이 산책해요.|Then let’s go for a walk together.
Friend|Say the flowers there are pretty.|거기 꽃도 예뻐요.|The flowers there are pretty too.
You|Say you will bring a camera.|카메라를 가져갈게요.|I’ll bring a camera.
''')

unit('body', 'The body', 'Free time', 'tiles',
     'Identify common body parts and communicate a simple description without needing a long explanation.',
     '눈 and 귀 can refer to one or both eyes or ears; a plural ending is often unnecessary. 머리 can mean head or hair; this picture points to the whole head.',
     ['life-24'], '''
head|머리|head|머리가 아파요.|My head hurts.|머리 can mean head or hair. The diagram labels the head.
eyes|눈|eyes|눈이 피곤해요.|My eyes are tired.
ears|귀|ears|귀가 아파요.|My ear hurts.
nose|코|nose|코가 막혔어요.|My nose is blocked.
mouth|입|mouth|입을 벌려 주세요.|Please open your mouth.
teeth|이|teeth|이가 아파요.|My tooth hurts.|이 is the everyday word for a tooth or teeth; 치아 is another word you may see.
hand|손|hand|손을 씻어요.|I wash my hands.
foot|발|foot|발이 아파요.|My foot hurts.
''', '''
Say it is cold today.|오늘은 추워요.|It is cold today.
Say you run in the morning.|아침에 달려요.|I run in the morning.
''', '''
Say your head hurts.|머리가 아파요.|My head hurts.
Say your nose is blocked.|코가 막혔어요.|My nose is blocked.
Specify that your right hand hurts.|오른손이 아파요.|My right hand hurts.
''', '''
Staff member|Ask where the learner has discomfort.|어디가 불편하세요?|Where do you feel discomfort?
You|Say your hand hurts.|손이 아파요.|My hand hurts.
Staff member|Ask whether it is the right or left hand.|오른손이요, 왼손이요?|Your right hand or your left hand?
You|Specify the right hand.|오른손이요.|My right hand.
Staff member|Ask whether the foot hurts too.|발도 아파요?|Does your foot hurt too?
You|Say your foot is fine.|아니요, 발은 괜찮아요.|No, my foot is fine.
''', 'body')

unit('pharmacy', 'At the pharmacy', 'Everyday services', 'image',
     'Identify the items at a pharmacy, ask whether an item is available, and hand over a prescription.',
     '처방전 means a prescription, 약 means medicine, and 약국 means pharmacy. 있어요? asks whether an item is available. 한 상자 counts one box; 두 개 counts two individual items.',
     ['life-24'], '''
tablets|알약|tablets / pills|알약을 찾고 있어요.|I am looking for tablets.
ointment|연고|ointment|연고 있어요?|Do you have ointment?
bandage|반창고|adhesive bandage|반창고 한 상자 주세요.|One box of adhesive bandages, please.
mask|마스크|mask|마스크 두 개 주세요.|Two masks, please.
thermometer|체온계|thermometer|체온계 있어요?|Do you have a thermometer?
prescription|처방전|prescription|처방전 여기 있어요.|Here is my prescription.
crutches|목발|crutches|목발은 어디에 있어요?|Where are the crutches?
first-aid-kit|구급상자|first-aid kit|구급상자가 필요해요.|I need a first-aid kit.
''', '''
Say your hand hurts.|손이 아파요.|My hand hurts.
Ask where the hospital is.|병원이 어디에 있어요?|Where is the hospital?
''', '''
Ask for a box of adhesive bandages.|반창고 한 상자 주세요.|One box of adhesive bandages, please.
Ask whether there is a thermometer.|체온계 있어요?|Do you have a thermometer?
Hand over your prescription.|처방전 여기 있어요.|Here is my prescription.
''', '''
Pharmacy staff|Ask what the customer needs.|뭐 필요하세요?|What do you need?
You|Ask for a box of adhesive bandages.|반창고 한 상자 주세요.|One box of adhesive bandages, please.
Pharmacy staff|Hand over the box.|네, 여기 있어요.|Yes, here you are.
You|Ask whether thermometers are available too.|체온계도 있어요?|Do you have thermometers too?
Pharmacy staff|Confirm availability.|네, 있어요.|Yes, we do.
You|Ask for one thermometer as well.|체온계도 하나 주세요.|One thermometer too, please.
''')

unit('corner-shop', 'At the convenience store', 'Everyday services', 'image',
     'Find a snack or drink, choose a payment method, and ask for the things you need at the checkout.',
     '카드로 and 현금으로 say how you will pay. 봉투 is a bag here; in the post unit the same word means an envelope. The setting makes the meaning clear.',
     ['life-05','life-13','life-15'], '', '''
Ask for two drinks.|음료 두 개 주세요.|Two drinks, please.
Ask for one box of adhesive bandages.|반창고 한 상자 주세요.|One box of adhesive bandages, please.
''', '''
Ask where the water is.|물은 어디에 있어요?|Where is the water?
Say you will pay by card.|카드로 할게요.|I’ll pay by card.
Ask for a bag and a receipt.|봉투하고 영수증 주세요.|A bag and a receipt, please.
''', '''
Cashier|Ask whether the customer needs a bag.|봉투 필요하세요?|Do you need a bag?
You|Ask for a bag.|네, 봉투 주세요.|Yes, a bag, please.
Cashier|Ask how the customer will pay.|카드로 하세요?|Will you pay by card?
You|Say you will pay in cash.|현금으로 할게요.|I’ll pay in cash.
Cashier|Offer the receipt.|영수증 드릴까요?|Would you like a receipt?
You|Ask for the receipt.|네, 영수증 주세요.|Yes, a receipt, please.
''')

unit('money', 'Money and prices', 'Everyday services', 'tiles',
     'Read a won amount from a clean numeric card, say the price, and handle a simple payment exchange.',
     'Prices use Sino-Korean numbers: 십, 백, 천, 만. 만 is ten thousand, so 오만 원 is fifty thousand won. The cards show amounts, not reproductions of banknotes.',
     ['life-05','life-13'], '''
won-10|십 원|10 won|십 원이 있어요.|I have ten won.
won-50|오십 원|50 won|오십 원이 더 필요해요.|I need fifty won more.
won-100|백 원|100 won|백 원이에요.|It is one hundred won.
won-500|오백 원|500 won|오백 원이에요.|It is five hundred won.
won-1000|천 원|1,000 won|천 원짜리 있어요?|Do you have a one-thousand-won note?|짜리 describes a denomination here.
won-5000|오천 원|5,000 won|오천 원이에요.|It is five thousand won.
won-10000|만 원|10,000 won|만 원으로 낼게요.|I’ll pay with ten thousand won.
won-50000|오만 원|50,000 won|오만 원이에요.|It is fifty thousand won.
''', '''
Say you will pay in cash.|현금으로 할게요.|I’ll pay in cash.
Ask for a receipt.|영수증 주세요.|A receipt, please.
''', '''
Read the amount ₩5,000 as a price.|오천 원이에요.|It is five thousand won.
Ask how much this item costs.|이거 얼마예요?|How much is this?
Say you will pay with ten thousand won.|만 원으로 낼게요.|I’ll pay with ten thousand won.
''', '''
Shop assistant|Say the price is five thousand won.|오천 원이에요.|It is five thousand won.
You|Say you will pay in cash.|현금으로 할게요.|I’ll pay in cash.
Shop assistant|Ask whether the customer has a five-thousand-won note.|오천 원짜리 있으세요?|Do you have a five-thousand-won note?
You|Say you have a ten-thousand-won note.|만 원짜리가 있어요.|I have a ten-thousand-won note.
Shop assistant|Give five thousand won in change.|거스름돈 오천 원 여기 있어요.|Here is five thousand won in change.
You|Thank the shop assistant.|감사합니다.|Thank you.
''', 'money', {f'won-{value}':{'value':value} for value in [10,50,100,500,1000,5000,10000,50000]})

unit('post-delivery', 'Post and deliveries', 'Everyday services', 'image',
     'Name the packaging and delivery items, send a parcel, and explain where a delivery should go.',
     '봉투 means an envelope in this postal setting. 택배 can mean parcel delivery or a delivered parcel; 소포 is a parcel. 주소 labels the destination address.',
     ['life-22','life-27'], '''
parcel|소포|parcel|소포를 보내고 싶어요.|I would like to send a parcel.
envelope|봉투|envelope|봉투 하나 주세요.|One envelope, please.|Here 봉투 means an envelope for a letter, rather than a shopping bag.
stamp|우표|postage stamp|우표 두 장 주세요.|Two stamps, please.
mailbox|우체통|mailbox / postbox|우체통이 어디에 있어요?|Where is the postbox?|This is a postbox for sending letters, not a home letter slot.
delivery-van|택배차|delivery van|택배차가 왔어요.|The delivery van has arrived.
address-label|주소 라벨|address label|주소 라벨을 붙여 주세요.|Please attach the address label.
packing-tape|포장 테이프|packing tape|포장 테이프가 필요해요.|I need packing tape.
doorbell|초인종|doorbell|초인종을 눌러 주세요.|Please ring the doorbell.
''', '''
Say you will wait in the entrance hall.|현관에서 기다릴게요.|I’ll wait in the entrance hall.
Ask for one envelope, using the same word used for a bag at a shop.|봉투 하나 주세요.|One envelope, please.
''', '''
Say you would like to send a parcel.|소포를 보내고 싶어요.|I would like to send a parcel.
Ask where the postbox is.|우체통이 어디에 있어요?|Where is the postbox?
Ask the delivery person to ring the doorbell.|초인종을 눌러 주세요.|Please ring the doorbell.
''', '''
Postal clerk|Ask what the customer would like to send.|뭘 보내시겠어요?|What would you like to send?
You|Say you want to send this parcel.|이 소포를 보내고 싶어요.|I would like to send this parcel.
Postal clerk|Ask the destination.|어디로 보내세요?|Where are you sending it?
You|Say you are sending it to Busan.|부산으로 보내요.|I am sending it to Busan.
Postal clerk|Ask the customer to write the address.|주소를 여기에 써 주세요.|Please write the address here.
You|Ask to borrow a pen.|펜 좀 빌려도 돼요?|May I borrow a pen?
''')

unit('hotel', 'Staying away from home', 'Everyday services', 'image',
     'Recognise the things you need at a hotel, ask where they are, and request an extra item.',
     '예약했어요 says you have a booking. 좀 더 asks for some more. 프런트 is a hotel reception desk; 체크인 means checking in.',
     ['life-21','life-23','life-25'], '''
reception|프런트|reception desk|프런트가 어디에 있어요?|Where is the reception desk?
key-card|카드 키|room key card|카드 키를 잃어버렸어요.|I lost my room key card.
single-bed|싱글 침대|single bed|싱글 침대 두 개 있는 방 있어요?|Do you have a room with two single beds?
double-bed|더블 침대|double bed|더블 침대가 있는 방으로 주세요.|A room with a double bed, please.
towel|수건|towel|수건 좀 더 주세요.|Some more towels, please.
shower|샤워기|shower|샤워기에서 물이 안 나와요.|No water is coming out of the shower.
lift|엘리베이터|lift / elevator|엘리베이터가 어디에 있어요?|Where is the lift?
breakfast|조식 뷔페|breakfast buffet|조식 뷔페는 몇 시에 시작해요?|What time does the breakfast buffet start?
''', '''
Say you packed your passport.|여권을 챙겼어요.|I packed my passport.
Ask where the bathroom is.|화장실이 어디예요?|Where is the bathroom?
''', '''
Say you have a booking.|예약했어요.|I have a booking.
Ask for some more towels.|수건 좀 더 주세요.|Some more towels, please.
Ask what time the breakfast buffet starts.|조식 뷔페는 몇 시에 시작해요?|What time does the breakfast buffet start?
''', '''
Receptionist|Ask whether the guest has a booking.|예약하셨어요?|Do you have a booking?
You|Confirm your booking.|네, 예약했어요.|Yes, I have a booking.
Receptionist|Ask for the guest’s name.|성함이 어떻게 되세요?|What is your name?
You|Give the name Minsu Kim.|김민수예요.|I am Minsu Kim.
Receptionist|Hand over the room key card.|카드 키 여기 있습니다.|Here is your room key card.
You|Ask where the lift is.|엘리베이터가 어디에 있어요?|Where is the lift?
''')

ORDER = [
    'family','numbers','time','calendar','electronics',
    'cafe-counter','restaurant-table','food-produce','supermarket','cooking',
    'places-town','directions','positions','transport','travel-bag',
    'home-rooms','home-objects','chores','clothes','colours',
    'hobbies','sports','weather','outdoors','body',
    'pharmacy','corner-shop','money','post-delivery','hotel',
]
GROUPS = ['First connections','Food and shopping','Finding your way',
          'At home','Free time','Everyday services']
CODES = {
    'family': ['father','mother','grandfather','grandmother','older-brother-male',
               'older-brother-female','older-sister-male','older-sister-female',
               'younger-brother','younger-sister','son','daughter'],
    'count': ['one','two','three','four','five','six','seven','eight','nine','ten'],
    'clock': ['one-oclock','two-oclock','three-thirty','four-fifteen',
              'five-forty-five','six-ten','seven-twenty','eight-fifty'],
    'calendar': ['monday','tuesday','wednesday','thursday','friday','saturday','sunday','weekend'],
    'direction': ['left','right','straight','cross','turn-around','enter','exit','stop'],
    'position': ['above','below','in-front','behind','next-to','between','inside','outside',
                 'north','south','east','west'],
    'colour': ['red','blue','yellow','green','white','black'],
    'size': ['big','small','long','short'],
    'weather': ['sunny','rainy','cloudy','snowy','windy','hot','cold','foggy'],
    'body': ['head','eyes','ears','nose','mouth','teeth','hand','foot'],
    'money': ['won-10','won-50','won-100','won-500','won-1000','won-5000','won-10000','won-50000'],
}
IMAGE_ITEMS = {
    'electronics': ['mobile-phone','laptop','mouse','keyboard','monitor','charger','battery','headphones'],
    'food-produce': ['apple','banana','potato','onion','tomato','cucumber','carrot','strawberry'],
    'supermarket': ['fruit','vegetables','meat','fish','dairy','snacks','frozen-food','drinks'],
    'cooking': ['plate','bowl','knife','fork','frying-pan','pot','chopping-board','refrigerator'],
    'transport': ['bus','subway','taxi','train','subway-station','airport','bus-terminal','bus-stop',
                  'train-station','platform','ticket','transport-card'],
    'travel-bag': ['passport','suitcase','backpack','boarding-pass','camera','charger','umbrella','water-bottle'],
    'home-rooms': ['living-room','kitchen','bedroom','bathroom','balcony','entrance','study','laundry-room'],
    'home-objects': ['table','chair','sofa','bed','wardrobe','lamp','mirror','rug'],
    'chores': ['cleaning','laundry','dishes','cooking','recycling','rubbish','vacuuming','watering'],
    'clothes': ['shirt','trousers','dress','coat','shoes','hat','socks','bag'],
    'hobbies': ['reading','cooking','walking','hiking','photography','music','drawing','gardening'],
    'sports': ['football','basketball','tennis','badminton','swimming','cycling','running','yoga'],
    'outdoors': ['mountain','river','sea','beach','tree','flower','lake','walking-trail'],
    'pharmacy': ['tablets','ointment','bandage','mask','thermometer','prescription','crutches','first-aid-kit'],
    'post-delivery': ['parcel','envelope','stamp','mailbox','delivery-van','address-label','packing-tape','doorbell'],
    'hotel': ['reception','key-card','single-bed','double-bed','towel','shower','lift','breakfast'],
}
MAP_GRID = {
    'hospital': (0,0), 'department-store': (1,0), 'shopping-mall': (2,0),
    'restaurant': (0,1), 'bank': (1,1), 'convenience-store': (2,1),
    'supermarket': (0,2), 'park': (1,2),
}
MAP_CLAIMS = [
    ('hospital','behind','restaurant'), ('bank','north','park'),
    ('park','in-front','bank'), ('shopping-mall','behind','convenience-store'),
    ('restaurant','left','bank'), ('department-store','behind','bank'),
    ('supermarket','in-front','restaurant'), ('convenience-store','right','bank'),
]


def validate(data):
    assert data['schema'] == 1
    scenes = data['scenes']
    assert [s['id'] for s in scenes] == ORDER, 'All 30 complete units must appear in course order.'
    assert [s['order'] for s in scenes] == list(range(1,31))
    assert [s['group'] for s in scenes] == [g for g in GROUPS for _ in range(5)]
    assert sum(len(s['items']) for s in scenes) == 256
    assert sum(s['visualKind'] == 'image' for s in scenes) == 19
    assert sum(s['visualKind'] == 'tiles' for s in scenes) == 10
    assert sum(s['visualKind'] == 'map' for s in scenes) == 1
    seen_audio = set()
    valid_lessons = {f'life-{n:02}' for n in range(1,31)}

    def nonempty(value):
        return isinstance(value, str) and value.strip() == value and bool(value)

    def clip(path):
        assert re.fullmatch(r'assets/scenes/audio/[a-z0-9]+(?:-[a-z0-9]+)*\.m4a', path), path
        assert path not in seen_audio, f'Duplicate recording path: {path}'
        seen_audio.add(path)

    for scene in scenes:
        sid = scene['id']
        assert all(nonempty(scene[k]) for k in ['id','title','description','intro','tip','group'])
        assert set(scene['lessonIds']) <= valid_lessons and scene['lessonIds']
        items = scene['items']
        assert len({item['id'] for item in items}) == len(items)
        if sid in EXISTING:
            assert items == EXISTING[sid]['items'], f'Released items changed: {sid}'
            for key in ['image','imageDescription','imageAspectRatio','lessonIds']:
                assert scene[key] == EXISTING[sid][key], f'Released scene field changed: {sid}/{key}'
        elif scene['visualKind'] == 'image':
            assert [i['id'] for i in items] == IMAGE_ITEMS[sid], f'Atlas order: {sid}'
            assert scene['image'] == f'assets/scenes/{sid}.png'
            assert scene['imageAspectRatio'] == 1.5
            assert scene['tileColumns'] == 4
            row_count = 3 if sid == 'transport' else 2
            assert scene['tileRows'] == row_count and len(items) == row_count*4
            for index, item in enumerate(items):
                assert item['tileIndex'] == index
                assert item['x'] == (index%4+.5)/4
                assert item['y'] == (index//4+.5)/row_count
        elif scene['visualKind'] == 'map':
            assert set(i['id'] for i in items) == set(MAP_GRID)
            for item in items:
                col, row = MAP_GRID[item['id']]
                assert item['x'] == (col+.5)/3 and item['y'] == (row+.5)/3
        else:
            assert 'image' not in scene
            expected_codes = CODES['colour'] + CODES['size'] if sid == 'colours' else CODES[items[0]['visual']['kind']]
            assert [i['id'] for i in items] == expected_codes
        for item in items:
            assert all(nonempty(item[k]) for k in ['id','ko','en','phraseKo','phraseEn'])
            assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', item['id'])
            assert isinstance(item['note'], str)
            assert re.search('[가-힣]', item['ko']) and re.search('[가-힣]', item['phraseKo'])
            if scene['visualKind'] == 'tiles':
                assert 'x' not in item and 'y' not in item
                v = item['visual']
                code, kind = v['code'], v['kind']
                assert kind in CODES and code in CODES[kind] and code == item['id']
                if kind == 'count':
                    assert v['count'] == CODES['count'].index(code)+1
                elif kind == 'clock':
                    assert (v['hour'],v['minute']) == [(1,0),(2,0),(3,30),(4,15),(5,45),(6,10),(7,20),(8,50)][CODES['clock'].index(code)]
                elif kind == 'calendar':
                    day = CODES['calendar'].index(code)+1
                    assert v['day'] == (6 if code == 'weekend' else day)
                    assert v['days'] == ([6,7] if code == 'weekend' else [day])
                elif kind == 'family':
                    assert v['role'] == code
                    assert v['speaker'] == ('male' if code.endswith('-male') else 'female' if code.endswith('-female') else 'any')
                    if 'older-' in code:
                        assert f"({v['speaker']} speaker)" in item['en'] and item['note']
                elif kind == 'money':
                    assert v['value'] == int(code[4:])
            else:
                assert 0 < item['x'] < 1 and 0 < item['y'] < 1
            for key, kind in [('wordAudioAsset','word'),('phraseAudioAsset','phrase')]:
                clip(item[key])
                if sid not in EXISTING:
                    assert item[key] == audio(sid, kind, item['id'])
        prompt_ids = set()
        for key, kind, count in [('warmup','warmup',2),('sayIt','say-it',3),('dialogue','dialogue',6)]:
            assert len(scene[key]) == count, f'{sid}: {key} needs {count} authored entries'
            for index, entry in enumerate(scene[key]):
                assert all(nonempty(entry[k]) for k in ['id','prompt','ko','en','audioAsset'])
                assert entry['id'] not in prompt_ids
                prompt_ids.add(entry['id'])
                assert re.search('[가-힣]', entry['ko'])
                assert entry['audioAsset'] == audio(sid,kind,entry['id'])
                clip(entry['audioAsset'])
                if kind == 'dialogue':
                    assert nonempty(entry['speaker'])
                    assert entry['role'] == ('partner' if index%2 == 0 else 'learner')
    assert len(seen_audio) == 842
    validate_map(scenes)


def validate_map(scenes):
    """Check the truth of all map-linked vocabulary, prompts and replies."""
    lookup = {s['id']:s for s in scenes}
    town = lookup['places-town']
    items = {i['id']:i for i in town['items']}
    labels = {i['id']:i['ko'] for i in town['items']}
    terms = {'behind':'뒤','in-front':'앞','north':'북쪽','left':'왼쪽','right':'오른쪽'}
    expected_ko = []
    for subject, relation, obj in MAP_CLAIMS:
        x,y = MAP_GRID[subject]
        ox,oy = MAP_GRID[obj]
        assert {
            'behind': x==ox and y<oy,
            'in-front': x==ox and y>oy,
            'north': x==ox and y<oy,
            'left': x<ox and y==oy,
            'right': x>ox and y==oy,
        }[relation], f'Untrue map claim: {subject} {relation} {obj}'
        subject_ko = labels[subject]
        # Derive the topic particle from the final syllable’s coda.
        topic = '은' if (ord(subject_ko[-1])-0xAC00)%28 else '는'
        sentence = f'{subject_ko}{topic} {labels[obj]} {terms[relation]}에 있어요.'
        assert items[subject]['phraseKo'] == sentence, (subject,sentence)
        expected_ko.append(sentence)
    assert [e['ko'] for e in town['sayIt']] == [items[key]['phraseKo'] for key in ['bank','restaurant','hospital']]
    assert town['dialogue'][2]['ko'] == '공원 북쪽에 있어요.'
    assert town['dialogue'][4]['ko'] == '은행 왼쪽에 있어요.'
    position_items = {i['id']:i for i in lookup['positions']['items']}
    cardinal = [('north','bank','park'),('south','park','bank'),
                ('east','convenience-store','bank'),('west','restaurant','bank')]
    for code, subject, obj in cardinal:
        sx,sy = MAP_GRID[subject]
        ox,oy = MAP_GRID[obj]
        assert {'north':sy<oy and sx==ox,'south':sy>oy and sx==ox,
                'east':sx>ox and sy==oy,'west':sx<ox and sy==oy}[code]
    assert position_items['north']['phraseKo'] == items['bank']['phraseKo']
    assert position_items['south']['phraseKo'] == '공원은 은행 남쪽에 있어요.'
    assert position_items['east']['phraseKo'] == '편의점은 은행 동쪽에 있어요.'
    assert position_items['west']['phraseKo'] == '식당은 은행 서쪽에 있어요.'
    assert lookup['positions']['sayIt'][2]['ko'] == position_items['south']['phraseKo']


def build(check=False):
    data = dict(schema=1, title='Words around you', scenes=SCENES)
    validate(data)
    path = ROOT/'assets/data/visual_scenes.json'
    encoded = json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    if check:
        assert path.read_text() == encoded, 'Course JSON is stale; run the generator.'
    else:
        path.write_text(encoded)
    print(f'Validated {len(SCENES)} units, 256 vocabulary items, 330 speaking models, 842 clips.')
    print(path)
    return data


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Validate and require a byte-identical committed JSON; do not write.')
    build(check=parser.parse_args().check)
