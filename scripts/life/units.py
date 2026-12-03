"""Authored Life in Korea units 3–30. Each prompt has a concrete speaking purpose."""
UNITS={}
def unit(n, scene, sentences, words, grammar, dialogue, review, challenge, pairs=None):
    UNITS[n]=dict(scene=scene,sentences=sentences,words=words,grammar=grammar,dialogue=dialogue,review=review,challenge=challenge,pairs=pairs or [])
def s(ko,en,task,parts='',note=''):
    return dict(ko=ko,en=en,task=task,parts=parts.split('|') if parts else [],note=note)
def g(title,pattern,explanation,*examples):return dict(title=title,pattern=pattern,explanation=explanation,examples=list(examples))

unit(3,'A neighbour uses a word you do not know. You keep the exchange going instead of pretending to understand.',[
s('잘 모르겠어요.','I’m not sure / I don’t really understand.','You are unsure what the person means. Say you do not really understand.','모르겠어요.|잘 모르겠어요.'),
s('무슨 뜻이에요?','What does it mean?','Ask what the word means.','뜻이에요?|무슨 뜻이에요?'),
s('이게 뭐예요?','What is this?','Point at an unfamiliar object and ask what it is.','뭐예요?|이게 뭐예요?'),
s('한국어로 뭐예요?','What is it in Korean?','Ask for the Korean word.','뭐예요?|한국어로 뭐예요?'),
s('영어로 말해 주세요.','Please say it in English.','Ask them to say it in English.','말해 주세요.|영어로 말해 주세요.'),
s('한 번 더 말해 주세요.','Please say it one more time.','Ask to hear it one more time.','말해 주세요.|한 번 더 말해 주세요.'),
s('여기에 써 주세요.','Please write it here.','Show your notebook and ask them to write it here.','써 주세요.|여기에 써 주세요.'),
s('이렇게 말하면 돼요?','Is it okay to say it like this?','Try the expression and check if saying it this way works.','돼요?|말하면 돼요?|이렇게 말하면 돼요?'),
s('네, 맞아요.','Yes, that’s right.','Confirm that their understanding is right.'),
s('아, 이제 알겠어요.','Oh, now I understand.','The explanation helped. Say you understand now.','알겠어요.|이제 알겠어요.'),
s('다시 설명해 주세요.','Please explain it again.','You heard the words but still need the explanation again.','설명해 주세요.|다시 설명해 주세요.'),
s('도와주셔서 감사합니다.','Thank you for helping me.','Thank the person specifically for helping you.','감사합니다.|도와주셔서 감사합니다.'),
], [('뜻','meaning'),('한국어로','in Korean'),('영어로','in English'),('한 번 더','one more time'),('여기에','here; to this place'),('이렇게','like this'),('이제','now'),('설명','explanation')], [
g('Ask about a word','무슨 뜻이에요? · 한국어로 뭐예요?','Use the first question when you hear an unfamiliar word. Use the second when you know the thing but need its Korean name. 로 after a language tells us which language to use.',2,3,4,5),
g('Change the requested action','말해 주세요 · 써 주세요 · 설명해 주세요','You already know the request ending 주세요. Keep it and change the action: say it, write it, or explain it. The action form changes, so learn each short chunk as a whole.',5,6,7,11),
g('Check your understanding','이렇게 말하면 돼요? · 맞아요','The longer question means: does it work if I say it like this? For now use it as a ready-made check. 맞아요 confirms that something is right. You can recover a conversation without understanding every word.',8,9,10),
], [1,2,9,10,6,9,12,9], [(1,'little-ko'),(1,'slow'),(1,'again'),(1,'ask-en'),(2,'name-question'),(2,'from-india'),(2,'seoul'),(2,'nice')], 'Ask someone for the Korean name of one object around you. Ask them to write it if the sound is hard to catch.',[(2,1),(3,4),(8,9),(5,10)])

unit(4,'At a small café, order a drink and answer whether you are staying or taking it away.',[
s('커피 한 잔 주세요.','One coffee, please.','Order one coffee.','주세요.|한 잔 주세요.|커피 한 잔 주세요.'),
s('차 한 잔 주세요.','One tea, please.','Order one tea instead.'),
s('물도 주세요.','Water too, please.','Add water to your order.','주세요.|물도 주세요.'),
s('따뜻한 걸로 주세요.','A hot one, please.','Choose the hot option.','걸로 주세요.|따뜻한 걸로 주세요.'),
s('차가운 걸로 주세요.','A cold one, please.','Choose a cold drink.'),
s('여기서 드세요?','Are you having it here?','Take the café worker’s role. Ask if the customer is having it here.','드세요?|여기서 드세요?'),
s('여기서 마실게요.','I’ll drink it here.','Tell the worker you will drink it here.','마실게요.|여기서 마실게요.'),
s('포장해 주세요.','To go, please.','Ask for your order to go.','주세요.|포장해 주세요.'),
s('커피 두 잔 주세요.','Two coffees, please.','Order coffee for yourself and a friend: two cups.'),
s('설탕은 빼 주세요.','Please leave out the sugar.','Ask for the sugar to be left out.','빼 주세요.|설탕은 빼 주세요.'),
s('이거 주세요.','This one, please.','Point to a drink on the menu and choose it.'),
s('네, 알겠습니다.','Yes, understood.','Take the worker’s role and acknowledge the order.'),
], [('커피','coffee'),('차','tea'),('물','water'),('한 잔','one cup / glass'),('두 잔','two cups / glasses'),('포장','takeaway; wrapping'),('설탕','sugar'),('따뜻한','warm / hot, before a noun')], [
g('Order with a useful frame','음료 + 한 잔 / 두 잔 + 주세요','Put the drink first, then the number of cups, then 주세요. 잔 counts cups or glasses. One and two take the forms 한 and 두 before this counter.',1,2,9),
g('Choose an option','따뜻한 걸로 · 차가운 걸로','These chunks mean the hot one or the cold one as your choice. At a café, pointing is also enough: 이거 주세요. You can be concise and still polite.',4,5,11),
g('Staying or taking away','여기서 마실게요 · 포장해 주세요','여기서 means here as the place of an action. 마실게요 announces what you will do. The worker may use the respectful 드세요 about the customer. You do not need to use that respectful verb about yourself.',6,7,8),
], [1,6,7,12,3,12], [(1,'hello'),(1,'thanks'),(1,'slow'),(3,2),(3,5),(3,9),(2,'seoul'),(3,12)], 'Order a drink with one quantity and one choice. Listen for the question about staying or taking away.',[(6,7),(6,8),(1,12),(9,12)])

unit(5,'Buy a few everyday items at a convenience store, check the price, and pay.',[
s('이거 얼마예요?','How much is this?','Ask the price of the item in your hand.','얼마예요?|이거 얼마예요?'),
s('삼천 원이에요.','It’s three thousand won.','Take the cashier’s role. Say the price is three thousand won.','원이에요.|삼천 원이에요.'),
s('오천 원이에요.','It’s five thousand won.','Say the price is five thousand won.'),
s('이거 하나 주세요.','One of these, please.','Point at an item behind the counter and ask for one.'),
s('이거 두 개 주세요.','Two of these, please.','Ask for two of the same item.','두 개 주세요.|이거 두 개 주세요.'),
s('카드로 할게요.','I’ll pay by card.','Say that you will pay by card.','할게요.|카드로 할게요.'),
s('현금으로 할게요.','I’ll pay in cash.','This time say you will pay in cash.'),
s('봉투 필요하세요?','Do you need a bag?','Take the cashier’s role. Ask whether the customer needs a bag.','필요하세요?|봉투 필요하세요?'),
s('봉투 주세요.','A bag, please.','Ask for a bag.'),
s('영수증 주세요.','A receipt, please.','Ask for a receipt.','주세요.|영수증 주세요.'),
s('아니요, 괜찮아요.','No, thank you.','Politely decline the offered bag.'),
s('물은 어디에 있어요?','Where is the water?','Ask where the water is in the shop.','어디에 있어요?|물은 어디에 있어요?'),
], [('얼마','how much'),('원','won'),('천','thousand'),('삼천','three thousand'),('오천','five thousand'),('카드','card'),('현금','cash'),('봉투','bag'),('영수증','receipt'),('두 개','two items')], [
g('Listen for the price','삼천 원 · 오천 원','Prices use the number series 일, 이, 삼, 사, 오. 천 means thousand: 삼천 is three thousand, 오천 is five thousand. We will keep today’s price practice to these amounts.',1,2,3),
g('Count things, then choose how to pay','하나 · 두 개 · 카드로','For one item, 하나 can stand on its own in this short request. For two items use 두 개. 카드로 and 현금으로 specify the means of payment. Keep each payment phrase as a useful chunk.',4,5,6,7),
g('Answer an offer politely','필요하세요? · 아니요, 괜찮아요','The cashier asks about what you need using a respectful question form. A short request accepts the offer. 아니요, 괜찮아요 politely declines it; it does not mean you are angry or dissatisfied.',8,9,10,11),
], [1,2,6,8,9,3,10,11], [(4,1),(4,9),(4,8),(4,11),(3,6),(1,'thanks'),(2,'here'),(3,7)], 'When you buy something, listen for the price and the question about a bag. Ask for a receipt if you need one.',[(1,2),(1,3),(8,9),(8,11)])

unit(6,'You are in a new neighbourhood. Find a station, a bathroom, and a place nearby.',[
s('화장실이 어디에 있어요?','Where is the bathroom?','Ask where the bathroom is.','어디에 있어요?|화장실이 어디에 있어요?'),
s('지하철역이 어디에 있어요?','Where is the subway station?','Ask where the subway station is.','어디에 있어요?|지하철역이 어디에 있어요?'),
s('이 근처에 카페 있어요?','Is there a café around here?','Ask whether there is a café nearby.','카페 있어요?|이 근처에 카페 있어요?'),
s('네, 있어요.','Yes, there is.','Say that there is one.'),
s('아니요, 없어요.','No, there isn’t.','Say there is not one.'),
s('저기에 있어요.','It’s over there.','Point out that it is over there.'),
s('여기에서 가까워요.','It’s close to here.','Explain that it is close to here.','가까워요.|여기에서 가까워요.'),
s('조금 멀어요.','It’s a little far.','Explain that it is a little far.'),
s('은행 옆에 있어요.','It’s next to the bank.','Say that it is next to the bank.','옆에 있어요.|은행 옆에 있어요.'),
s('편의점 앞에 있어요.','It’s in front of the convenience store.','Say it is in front of the convenience store.','앞에 있어요.|편의점 앞에 있어요.'),
s('여기가 맞아요?','Is this the right place?','Check whether you have found the right place.'),
s('네, 여기예요.','Yes, it’s here.','Confirm that this is the place.'),
], [('화장실','bathroom'),('지하철역','subway station'),('근처','nearby area'),('카페','café'),('은행','bank'),('편의점','convenience store'),('옆','side; next to'),('앞','front')], [
g('Find a place','어디에 있어요?','Name the place, then ask where it is. 이 follows 화장실 and 지하철역 in these examples. You will hear these little linking particles often; keep the whole questions together for now.',1,2),
g('Ask whether something exists','있어요 · 없어요','있어요 can tell you that something exists or where it is. 없어요 says it is absent. In a question about a café nearby, you can naturally leave out the particle after 카페.',3,4,5,6),
g('Use a landmark','은행 옆에 · 편의점 앞에','Put the landmark before the location word. 은행 옆에 is next to the bank. 편의점 앞에 is in front of the convenience store. The final 에 places the thing there.',9,10,11,12),
], [2,6,11,12,3,4,7,4], [(5,12),(5,1),(3,6),(1,'excuse'),(4,1),(2,'seoul'),(3,9),(1,'thanks')], 'Ask where one useful place is. Listen for a landmark rather than trying to understand every word.',[(1,6),(2,9),(3,4),(11,12)])

unit(7,'Someone gives you a short route. Understand the movements and check a landmark.',[
s('쭉 가세요.','Go straight.','Give the first instruction: go straight.'),
s('왼쪽으로 가세요.','Go to the left.','Tell someone to go to the left.','가세요.|왼쪽으로 가세요.'),
s('오른쪽으로 가세요.','Go to the right.','Tell someone to go to the right.'),
s('여기서 왼쪽으로 도세요.','Turn left here.','Ask the person to turn left at this point.','도세요.|왼쪽으로 도세요.|여기서 왼쪽으로 도세요.'),
s('저기서 오른쪽으로 도세요.','Turn right over there.','Tell them to turn right over there.'),
s('길을 건너세요.','Cross the road.','Give the instruction to cross the road.','건너세요.|길을 건너세요.'),
s('은행 뒤에 있어요.','It’s behind the bank.','Explain that it is behind the bank.'),
s('카페 맞은편에 있어요.','It’s opposite the café.','Explain that it is across from the café.','맞은편에 있어요.|카페 맞은편에 있어요.'),
s('걸어서 오 분 걸려요.','It takes five minutes on foot.','Say it takes five minutes to walk there.','걸려요.|오 분 걸려요.|걸어서 오 분 걸려요.'),
s('왼쪽이요?','To the left?','Check the direction you just heard: left?'),
s('아니요, 오른쪽이요.','No, to the right.','Correct the direction politely: right.'),
s('길을 잘 모르겠어요.','I’m not sure of the way.','Explain that you are unsure of the route.','잘 모르겠어요.|길을 잘 모르겠어요.'),
], [('쭉','straight ahead'),('왼쪽','left'),('오른쪽','right'),('길','road; way'),('뒤','back; behind'),('맞은편','opposite side'),('걸어서','on foot'),('오 분','five minutes')], [
g('Direction and movement','왼쪽으로 가세요 · 오른쪽으로 도세요','으로 points toward a direction here. 가세요 means go; 도세요 means turn. Do not confuse simply heading left with turning at a particular corner.',1,2,3,4,5),
g('Add another landmark','뒤에 · 맞은편에','Use the landmark first and the position after it, just like next to and in front of in lesson six. A short location answer is often all you need to understand.',7,8),
g('Check one detail','왼쪽이요? · 오 분 걸려요','You can repeat just the uncertain detail with polite 요 and a questioning tone. For travel time, 분 counts minutes and 걸려요 means takes time. 오 분 is five minutes.',9,10,11,12),
], [12,1,10,11,8,9], [(6,1),(6,2),(6,9),(6,11),(3,6),(3,7),(1,'thanks'),(5,12)], 'Follow a short route on a map. Say the direction back to confirm it before moving.',[(10,11),(12,1),(10,2),(12,9)])

unit(8,'Check a destination before boarding, ask where to change, and know when to get off.',[
s('이 버스 서울역 가요?','Does this bus go to Seoul Station?','Check whether this bus goes to Seoul Station.','서울역 가요?|이 버스 서울역 가요?'),
s('네, 가요.','Yes, it does.','Confirm that it goes there.'),
s('아니요, 안 가요.','No, it doesn’t.','Say that it does not go there.'),
s('어디에서 타요?','Where do I get on?','Ask where to board.','타요?|어디에서 타요?'),
s('여기에서 타세요.','Get on here.','Tell someone to board here.'),
s('어디에서 내려요?','Where do I get off?','Ask where to get off.','내려요?|어디에서 내려요?'),
s('다음 역에서 내리세요.','Get off at the next station.','Tell someone to get off at the next station.','내리세요.|다음 역에서 내리세요.'),
s('여기서 갈아타요?','Do I change here?','Check whether you should change here.','갈아타요?|여기서 갈아타요?'),
s('이 호선으로 갈아타세요.','Change to line two.','Tell someone to change to line two.','갈아타세요.|이 호선으로 갈아타세요.'),
s('몇 번 출구예요?','Which exit number is it?','Ask which numbered exit you need.','출구예요?|몇 번 출구예요?'),
s('삼 번 출구예요.','It’s exit three.','Say that it is exit three.'),
s('반대 방향이에요.','It’s the opposite direction.','Explain that this is the opposite direction.','방향이에요.|반대 방향이에요.'),
], [('버스','bus'),('서울역','Seoul Station'),('다음 역','next station'),('호선','subway line number'),('이 호선','line two'),('출구','exit'),('삼 번 출구','exit three'),('반대 방향','opposite direction')], [
g('Board, get off, change','타요 · 내려요 · 갈아타요','These are three different actions. 에서 marks where each action happens. 여기서 is a shortened form of 여기에서. The respectful instruction form ends in 세요 in these examples.',4,5,6,7,8,9),
g('Say that a service does not go there','안 가요','Place 안 before 가요 to make this simple negative. It says the bus does not go there; it does not describe your ability. Compare 잘 못해요 from lesson one.',1,2,3,12),
g('Understand line and exit numbers','이 호선 · 삼 번 출구','Line numbers and exit numbers use 일, 이, 삼. 이 호선 is line two, not this line. 몇 번 asks for a number. Knowing this question is more useful than memorising a particular station layout.',9,10,11),
], [1,2,6,7,8,9,10,11], [(6,2),(6,11),(7,1),(7,10),(7,11),(3,6),(4,8),(1,'thanks')], 'Before a journey, practise checking a destination and asking which exit to use. Use the real route information at the station.',[(1,2),(1,3),(4,5),(6,7),(10,11),(8,9)])

unit(9,'Give a taxi destination, check the journey time, and choose a safe stopping place.',[
s('서울역으로 가 주세요.','Please take me to Seoul Station.','Tell the driver your destination is Seoul Station.','가 주세요.|서울역으로 가 주세요.'),
s('이 주소로 가 주세요.','Please take me to this address.','Show an address and ask to go there.','가 주세요.|이 주소로 가 주세요.'),
s('여기서 세워 주세요.','Please stop here.','Ask the driver to stop here.','세워 주세요.|여기서 세워 주세요.'),
s('저 앞에서 세워 주세요.','Please stop up ahead.','Ask to stop a little farther ahead.','세워 주세요.|저 앞에서 세워 주세요.'),
s('얼마나 걸려요?','How long does it take?','Ask how long the journey takes.','걸려요?|얼마나 걸려요?'),
s('십 분 정도 걸려요.','It takes about ten minutes.','Take the driver’s role. Say it takes about ten minutes.','정도 걸려요.|십 분 정도 걸려요.'),
s('길이 막혀요.','There’s traffic.','Explain that traffic is congested.'),
s('여기서 내려도 돼요?','Can I get out here?','Ask if it is okay to get out here.','돼요?|내려도 돼요?|여기서 내려도 돼요?'),
s('네, 괜찮아요.','Yes, that’s fine.','Confirm that it is okay.'),
s('카드 돼요?','Can I pay by card?','Check whether card payment is accepted.'),
s('트렁크 열어 주세요.','Please open the trunk.','Ask the driver to open the trunk.','열어 주세요.|트렁크 열어 주세요.'),
s('천천히 가 주세요.','Please go slowly.','Ask the driver to go slowly.'),
], [('주소','address'),('세워 주세요','please stop a vehicle'),('얼마나','how much; how long'),('십 분','ten minutes'),('정도','about; approximately'),('트렁크','car trunk'),('막혀요','is blocked; is congested'),('내려도 돼요','it is okay to get off / out')], [
g('State the destination','서울역으로 · 이 주소로','Use 으로 after 서울역, but 로 after 주소. In these phrases the ending points toward your destination. Show the written address if the name is unfamiliar.',1,2),
g('Ask permission','내려도 돼요?','The ending 도 돼요? checks whether an action is okay. Learn 내려도 돼요? as a whole chunk for getting out. It gives the driver a chance to tell you where stopping is possible.',3,4,8,9),
g('Time and approximate answers','얼마나 걸려요? · 십 분 정도','You learned five minutes in directions. 십 분 is ten minutes. 정도 makes the amount approximate. If the driver mentions traffic, the estimate may change.',5,6,7),
], [1,9,5,6,10,9,4,9], [(8,6),(8,7),(7,3),(7,9),(5,6),(3,7),(1,'thanks'),(6,11)], 'Practise giving one destination and one stopping request. A written address is useful alongside your spoken Korean.',[(5,6),(8,9),(10,9),(2,9)])

# Dialogue replies remain natural; imported lines were already taught earlier.
UNITS[3]['sentences'].append(s('컵이에요.','It’s a cup.','Name the object: it is a cup.'))
UNITS[3]['words'].append(('컵','cup'))
UNITS[3]['review'].append((1,'okay'))
UNITS[3]['dialogue']=[3,13,6,13,8,9,12,'r01-okay']
UNITS[3]['pairs']=[(3,13),(6,13),(8,9),(12,'r01-okay')]
UNITS[5]['review'].append((4,12))
UNITS[5]['dialogue']=[1,2,6,8,11,'r04-s12']
UNITS[7]['review'] += [(3,10),(3,9)]
UNITS[7]['dialogue']=[12,1,10,11,'r03-s10','r03-s09']

unit(10,'Meet a friend near a café. Combine an introduction, directions, a journey, and a simple order.',[
s('지하철역이 은행 옆에 있어요.','The subway station is next to the bank.','Explain where the subway station is: next to the bank.','옆에 있어요.|은행 옆에 있어요.|지하철역이 은행 옆에 있어요.'),
s('여기서 오른쪽으로 가세요.','Go right from here.','Give the first direction from this spot: go right.'),
s('카페가 어디에 있어요?','Where is the café?','Ask where the café is.'),
s('저기 은행 맞은편에 있어요.','It’s over there, opposite the bank.','Point out the café across from the bank.','맞은편에 있어요.|은행 맞은편에 있어요.'),
s('걸어서 십 분 정도 걸려요.','It takes about ten minutes on foot.','Tell your friend it is about a ten-minute walk.','정도 걸려요.|십 분 정도 걸려요.|걸어서 십 분 정도 걸려요.'),
s('차 두 잔 주세요.','Two teas, please.','Order tea for both of you.'),
s('여기서 마실게요.','I’ll drink it here.','Say that you will have your drink here.'),
s('물도 하나 주세요.','One water too, please.','Add one water to the order.'),
s('커피는 포장해 주세요.','The coffee to go, please.','Ask for the coffee to be packed to go.'),
s('카드로 할게요.','I’ll pay by card.','Choose to pay by card.'),
s('여기서 내려도 돼요?','Can I get off here?','Check whether it is okay to get off here.'),
s('네, 여기서 내리세요.','Yes, get off here.','Confirm that they should get off here.'),
], [('지하철역','subway station'),('은행 옆','next to the bank'),('맞은편','opposite side'),('걸어서','on foot'),('십 분 정도','about ten minutes'),('두 잔','two cups'),('포장','takeaway'),('카드로','by card')], [
g('Combine a destination and a landmark','지하철역이 은행 옆에 있어요','No new ending is needed. Name the place you are describing, then say where it is. You can reuse this frame for a bathroom, café, or station.',1,3,4),
g('Carry useful quantities between situations','두 잔 · 십 분 정도','Use 두 with cups and 십 with minutes. These belong to different number patterns you have already met. Practise the complete quantity rather than translating each number in isolation.',5,6,8),
g('Use the request that fits','포장해 주세요 · 내려도 돼요?','A request asks someone to do something; a permission question checks whether you may do something. Keep that distinction while moving between café and transport situations.',7,9,11,12),
], [3,4,'r07-s10',2,'r09-s05',5,'r01-thanks','r01-okay'], [(1,'thanks'),(1,'okay'),(2,'from-india'),(2,'seoul'),(3,6),(5,1),(7,10),(9,5)], 'Imagine meeting a friend at a café you have never visited. Say how to reach it, then order for the two of you.',[(3,4),(11,12),('r09-s05',5),('r07-s10',2)])

unit(11,'Enter a restaurant, get a table, order a simple meal, and ask for what you need.',[
s('두 명이에요.','There are two of us.','Tell the restaurant worker there are two people.','명이에요.|두 명이에요.'),
s('자리 있어요?','Do you have a table available?','Ask whether there is room for you.','있어요?|자리 있어요?'),
s('네, 이쪽으로 오세요.','Yes, please come this way.','Take the worker’s role and guide the customers this way.','오세요.|이쪽으로 오세요.'),
s('메뉴 주세요.','The menu, please.','Ask for the menu.'),
s('비빔밥 하나 주세요.','One bibimbap, please.','Order one bibimbap.','하나 주세요.|비빔밥 하나 주세요.'),
s('이거하고 이거 주세요.','This and this, please.','Point to two items and order both.','이거 주세요.|이거하고 이거 주세요.'),
s('물 좀 주세요.','Some water, please.','Ask for some water.'),
s('물 좀 더 주세요.','Some more water, please.','Ask for more water.','더 주세요.|물 좀 더 주세요.'),
s('이거 매워요?','Is this spicy?','Ask whether the dish is spicy.'),
s('조금 매워요.','It’s a little spicy.','Explain that it is a little spicy.'),
s('계산해 주세요.','The bill, please.','Ask to pay for the meal.','주세요.|계산해 주세요.'),
s('잘 먹었습니다.','Thank you for the meal.','Say the customary phrase after eating.','먹었습니다.|잘 먹었습니다.', 'Literally “I ate well”; a polite expression of appreciation after a meal.'),
], [('명','counter for people'),('자리','seat; place'),('이쪽','this way'),('메뉴','menu'),('비빔밥','bibimbap'),('하고','and, joining nouns'),('더','more'),('계산','payment; bill')], [
g('Count people','두 명이에요','Use 명 for people, rather than the cup counter 잔 or the general item counter 개. 두 stays the same. The worker may answer with a direction to your table.',1,2,3),
g('Join choices and add a little','이거하고 이거 · 좀 더','하고 connects two items in a simple order. 좀 can soften a request; it does not always ask for a tiny amount. Add 더 when you want more of something.',6,7,8),
g('Check the dish and close the meal','매워요? · 잘 먹었습니다','Raise your voice slightly at the end to ask whether it is spicy. The same description becomes an answer without the question tone. Learn the after-meal expression as one polite phrase.',9,10,11,12),
], [2,3,1,'r04-s12',5,'r04-s12',9,10], [(4,1),(4,9),(4,12),(5,6),(5,1),(6,1),(3,6),(1,'thanks')], 'At a meal, make one small request yourself and use the after-meal expression when you leave.',[(2,3),(9,10),(5,'r04-s12'),(8,'r04-s12')])

unit(12,'Ask about ingredients and explain one dietary need clearly before ordering.',[
s('이거에 고기 들어가요?','Does this contain meat?','Ask whether the dish contains meat.','들어가요?|고기 들어가요?|이거에 고기 들어가요?'),
s('네, 고기 들어가요.','Yes, it contains meat.','Take the worker’s role. Say that it contains meat.'),
s('고기는 빼 주세요.','Please leave out the meat.','Ask for the meat to be left out.','빼 주세요.|고기는 빼 주세요.'),
s('안 맵게 해 주세요.','Please make it not spicy.','Ask for a non-spicy preparation.','해 주세요.|안 맵게 해 주세요.'),
s('매운 음식은 잘 못 먹어요.','I can’t really eat spicy food.','Explain that you do not handle spicy food well.','잘 못 먹어요.|매운 음식은 잘 못 먹어요.'),
s('땅콩 알레르기가 있어요.','I have a peanut allergy.','For this practice, clearly state that you have a peanut allergy.','알레르기가 있어요.|땅콩 알레르기가 있어요.'),
s('땅콩 들어가요?','Does it contain peanuts?','Ask specifically whether it contains peanuts.'),
s('확인해 주세요.','Please check.','Ask the worker to check rather than guess.','주세요.|확인해 주세요.'),
s('우유는 안 마셔요.','I don’t drink milk.','Say that you do not drink milk.'),
s('계란도 빼 주세요.','Please leave out the egg too.','Add a request to leave out the egg.','빼 주세요.|계란도 빼 주세요.'),
s('이걸로 주세요.','I’ll have this one, please.','Choose a different item on the menu.'),
s('잠시만요. 확인해 볼게요.','One moment. I’ll check.','Take the worker’s role. Say you will check.','확인해 볼게요.|잠시만요. 확인해 볼게요.'),
], [('고기','meat'),('땅콩','peanut'),('알레르기','allergy'),('우유','milk'),('계란','egg'),('매운 음식','spicy food'),('잠시만요','one moment, please'),('확인','checking; confirmation')], [
g('Ask what goes into food','고기 들어가요?','들어가요 literally involves going in. In a food question it asks whether an ingredient is included. Replace 고기 with the ingredient you need to check.',1,2,7),
g('State a restriction clearly','안 마셔요 · 잘 못 먹어요','안 마셔요 says you do not drink it. 잘 못 먹어요 says you cannot really manage eating it. An allergy is a different statement: name it explicitly with 알레르기가 있어요. These phrases do not guarantee that a food is safe; ask the staff to check.',5,6,8,9),
g('Change the preparation','빼 주세요 · 안 맵게 해 주세요','빼 주세요 asks for an ingredient to be left out. 안 맵게 asks for the dish to be made not spicy. 도 adds another thing to your request. The kitchen may not be able to change every dish.',3,4,10,12),
], [1,2,3,12,7,12,6,12], [(11,5),(11,9),(11,10),(11,7),(4,10),(3,11),(3,7),(1,'thanks')], 'Practise stating a real preference clearly. If you have an actual allergy, use its correct name and ask the staff to check it.',[(1,2),(7,12),(8,12),(3,12)])

unit(13,'Look for the right size and colour, try something on, and make a choice.',[
s('이거 다른 색 있어요?','Does this come in another colour?','Ask whether another colour is available.','있어요?|다른 색 있어요?|이거 다른 색 있어요?'),
s('검은색 있어요?','Do you have black?','Ask for a black one.'),
s('흰색도 있어요.','We have white too.','Take the worker’s role. Offer white as another option.'),
s('좀 더 큰 거 있어요?','Do you have a slightly larger one?','Ask for a larger size.','있어요?|큰 거 있어요?|좀 더 큰 거 있어요?'),
s('좀 더 작은 거 있어요?','Do you have a slightly smaller one?','Ask for a smaller size.'),
s('입어 봐도 돼요?','May I try it on?','Ask permission to try the clothing on.','돼요?|입어 봐도 돼요?'),
s('네, 입어 보세요.','Yes, go ahead and try it on.','Take the worker’s role and invite the customer to try it on.'),
s('탈의실이 어디예요?','Where is the fitting room?','Ask where the fitting room is.','어디예요?|탈의실이 어디예요?'),
s('이거 잘 맞아요.','This fits well.','Say that the item fits well.'),
s('조금 작아요.','It’s a little small.','Explain that it is a little small.'),
s('이걸로 할게요.','I’ll take this one.','Choose the item you want to buy.'),
s('조금 더 볼게요.','I’ll look a little more.','Politely say you want to keep browsing.','볼게요.|조금 더 볼게요.'),
], [('색','colour'),('검은색','black'),('흰색','white'),('큰 거','a big one'),('작은 거','a small one'),('탈의실','fitting room'),('잘 맞아요','fits well'),('다른','another; different')], [
g('Ask for a different option','다른 색 · 더 큰 거','다른 changes which option you want. 더 makes a comparison: larger or smaller than this one. 거 stands for the thing you are discussing, so you do not need to repeat its name.',1,2,4,5),
g('Try doing something','입어 봐도 돼요?','입어 보다 is try wearing it. Add the permission question you know from getting out of a taxi. A positive reply may invite you to try with 입어 보세요.',6,7,8),
g('Choose or keep looking','이걸로 할게요 · 조금 더 볼게요','The ending 게요 lets you announce your next action politely. These two short answers help you decide without needing a long explanation.',9,10,11,12),
], [6,7,8,'r06-s06',10,7,11,'r04-s12'], [(5,1),(5,6),(4,12),(6,6),(6,9),(9,8),(12,11),(1,'thanks')], 'Describe the size or colour you want before pointing. If you are browsing, practise saying you will look a little more.',[(6,7),(1,3),(8,'r06-s06'),(11,'r04-s12')])

unit(14,'Arrange a simple meeting with a day, time, and place, then check the details.',[
s('몇 시에 만날까요?','What time shall we meet?','Ask what time you should meet.','만날까요?|몇 시에 만날까요?'),
s('세 시에 만나요.','Let’s meet at three.','Suggest meeting at three o’clock.'),
s('세 시 반은 어때요?','How about half past three?','Suggest half past three instead.','어때요?|세 시 반은 어때요?'),
s('네, 좋아요.','Yes, that sounds good.','Accept the suggested plan.'),
s('토요일에 시간 있어요?','Do you have time on Saturday?','Ask whether they are free on Saturday.','시간 있어요?|토요일에 시간 있어요?'),
s('토요일은 안 돼요.','Saturday doesn’t work.','Explain that Saturday does not work for you.'),
s('일요일은 괜찮아요.','Sunday is okay.','Offer Sunday as a day that works.'),
s('어디에서 만날까요?','Where shall we meet?','Ask where you should meet.','만날까요?|어디에서 만날까요?'),
s('역 앞에서 만나요.','Let’s meet in front of the station.','Suggest meeting in front of the station.'),
s('몇 시부터 몇 시까지예요?','From what time until what time is it?','Ask for the start and end time.','몇 시까지예요?|몇 시부터 몇 시까지예요?'),
s('두 시부터 다섯 시까지예요.','It’s from two until five.','Say it runs from two o’clock to five o’clock.','다섯 시까지예요.|두 시부터 다섯 시까지예요.'),
s('일요일 세 시 맞죠?','Sunday at three, right?','Check the agreed day and time: Sunday at three.'),
], [('세 시','three o’clock'),('세 시 반','half past three'),('두 시','two o’clock'),('다섯 시','five o’clock'),('토요일','Saturday'),('일요일','Sunday'),('시간','time'),('역 앞','in front of the station')], [
g('Make a suggestion','만날까요? · 어때요?','The question ending in 만날까요 invites a shared decision about meeting. 어때요 asks how an option sounds. You can use the polite present form 만나요 to suggest a meeting once you name the time.',1,2,3,4),
g('Day and clock time','토요일에 · 세 시 반','Use 에 after a day or a meeting time. Clock hours use 한, 두, 세, 네 and so on; minutes use the other series. 반 means half, so 세 시 반 is half past three.',2,3,5,7),
g('Start, finish, confirm','부터 · 까지 · 맞죠?','부터 marks the beginning and 까지 the endpoint. 맞죠? asks for confirmation of what you believe was agreed. Say the whole day and time to reduce misunderstandings.',10,11,12),
], [5,6,7,4,1,2,8,9,12,4], [(2,'seoul'),(6,9),(7,9),(9,5),(11,1),(3,6),(3,9),(1,'thanks')], 'Arrange one imaginary meeting and repeat the agreed day, time, and place aloud at the end.',[(5,6),(1,2),(3,4),(8,9),(10,11),(12,4)])

unit(15,'Plan an afternoon together: meet, find a restaurant, choose food, and stop for coffee.',[
s('일요일에 만날까요?','Shall we meet on Sunday?','Suggest getting together on Sunday.'),
s('세 시 반에 만나요.','Let’s meet at half past three.','Set the meeting time at half past three.'),
s('카페 앞에서 만나요.','Let’s meet in front of the café.','Suggest meeting outside the café.'),
s('그 카페가 어디에 있어요?','Where is that café?','Ask where the café just mentioned is.','어디에 있어요?|그 카페가 어디에 있어요?'),
s('역 맞은편에 있어요.','It’s opposite the station.','Explain that the café is opposite the station.'),
s('식당이 이 근처에 있어요?','Is there a restaurant around here?','Ask whether there is a restaurant nearby.'),
s('안 매운 거 있어요?','Do you have something that isn’t spicy?','Ask for a non-spicy option.','있어요?|안 매운 거 있어요?'),
s('고기는 빼 주세요.','Please leave out the meat.','Ask for the meat to be left out.'),
s('비빔밥 두 개 주세요.','Two bibimbaps, please.','Order two bibimbaps.'),
s('따뜻한 차 두 잔 주세요.','Two hot teas, please.','Order two cups of hot tea.','두 잔 주세요.|따뜻한 차 두 잔 주세요.'),
s('여기서 마실게요.','I’ll drink it here.','Tell the worker you are staying here to drink.'),
s('일요일 세 시 반 맞죠?','Sunday at half past three, right?','Confirm Sunday at half past three.'),
], [('일요일','Sunday'),('세 시 반','half past three'),('카페 앞','in front of the café'),('역 맞은편','opposite the station'),('식당','restaurant'),('안 매운 거','something not spicy'),('따뜻한 차','hot tea'),('두 개','two items')], [
g('Move a familiar meeting pattern','카페 앞에서 만나요','You can change the meeting place without learning a new ending. Use 에서 because meeting is an action at that place. Compare 있어요, which describes where a place is.',3,4,5),
g('Carry a preference into a new request','안 매운 거 · 고기는 빼 주세요','These are familiar choices in a new conversation. 거 can stand for an item you have not named yet. Ask about availability before making the final order.',6,7,8),
g('Combine quantity and description','따뜻한 차 두 잔','A drink description goes before the drink. The quantity follows the drink. Reuse the cup counter for tea and the general counter for the two food items.',9,10,11,12),
], [1,'r14-s04',12,'r14-s04',4,5], [(14,4),(14,8),(14,1),(11,2),(11,3),(12,4),(13,11),(3,6)], 'Talk through an afternoon out without using the same sequence as the lesson. Include a changed time or a food preference.',[(1,'r14-s04'),(4,5),(12,'r14-s04'),('r14-s08',3)])

unit(16,'Get acquainted with a neighbour or colleague, talk about work, and ask a small follow-up question.',[
s('무슨 일 하세요?','What kind of work do you do?','Ask what kind of work the other person does.','하세요?|무슨 일 하세요?'),
s('회사에 다녀요.','I work for a company.','Say that you work for a company.','다녀요.|회사에 다녀요.'),
s('재무 일을 해요.','I work in finance.','Say that you work in finance.','일을 해요.|재무 일을 해요.'),
s('어디에서 일하세요?','Where do you work?','Ask where the other person works.','일하세요?|어디에서 일하세요?'),
s('서울에서 일해요.','I work in Seoul.','Say that you work in Seoul.'),
s('가족도 한국에 있어요?','Is your family in Korea too?','Ask whether their family is in Korea too.','한국에 있어요?|가족도 한국에 있어요?'),
s('가족은 인도에 있어요.','My family is in India.','For this practice, say that your family is in India.'),
s('친구하고 같이 살아요.','I live with a friend.','Say that you live with a friend.','같이 살아요.|친구하고 같이 살아요.'),
s('혼자 살아요.','I live alone.','Say that you live alone.'),
s('저도요.','Me too.','Respond that the same is true for you.'),
s('민수 씨는요?','And you, Minsu?','Hand the question back to Minsu.'),
s('다음에 또 봐요.','See you again next time.','Finish the friendly exchange by saying you will see them again.','또 봐요.|다음에 또 봐요.'),
], [('일','work'),('회사','company'),('재무','finance'),('가족','family'),('친구','friend'),('같이','together'),('혼자','alone'),('다음에','next time')], [
g('Work and home use different place patterns','서울에서 일해요 · 서울에 살아요','Use 에서 with the action of working at a place. Use 에 with 살아요 to say where you live. Keep the complete patterns linked to their meaning instead of trying to translate the particle alone.',2,4,5),
g('Ask respectfully, answer simply','하세요? · 해요','You have heard this contrast in language questions. The same respectful question pattern appears when asking about someone’s work. Use the ordinary polite answer form for your own actions.',1,3,4),
g('Add a person or shared experience','친구하고 같이 · 저도요','하고 can mean with when used with 같이 and an action. 도 adds also or too. 저도요 is a useful short response when the previous statement is true of you as well. Let the other person choose how much family detail to share.',6,8,10,11),
], [1,3,4,5,6,7,11,9], [(2,'name'),(2,'from-india'),(2,'live-question'),(2,'seoul'),(2,'nice'),(3,6),(14,5),(1,'little-ko')], 'Give a short introduction with one work detail. Ask one follow-up question and let the other person lead the amount of personal detail.',[(1,2),(1,3),(4,5),(6,7)])

unit(17,'Talk about what you enjoy and suggest something simple to do together.',[
s('뭐 하는 거 좋아하세요?','What do you like doing?','Ask what the other person enjoys doing.','좋아하세요?|뭐 하는 거 좋아하세요?'),
s('산책하는 거 좋아해요.','I like going for walks.','Say that you enjoy walking.','좋아해요.|산책하는 거 좋아해요.'),
s('영화 보는 거 좋아해요.','I like watching movies.','Say that you like watching films.'),
s('커피 좋아하세요?','Do you like coffee?','Ask whether they like coffee.'),
s('차가 더 좋아요.','I prefer tea.','Say that you prefer tea.'),
s('커피 마시고 싶어요.','I want to have coffee.','Say that you would like to drink coffee.','싶어요.|마시고 싶어요.|커피 마시고 싶어요.'),
s('공원에 가고 싶어요.','I want to go to the park.','Say that you would like to go to the park.'),
s('같이 갈까요?','Shall we go together?','Suggest going together.','갈까요?|같이 갈까요?'),
s('같이 점심 먹을까요?','Shall we have lunch together?','Invite the other person to have lunch together.','먹을까요?|같이 점심 먹을까요?'),
s('좋아요. 같이 가요.','Sounds good. Let’s go together.','Accept the invitation.'),
s('오늘은 좀 바빠요.','I’m a little busy today.','Decline gently by saying you are busy today.'),
s('다음에 같이 가요.','Let’s go together next time.','Suggest doing it together another time.'),
], [('산책','walk; stroll'),('영화','movie'),('공원','park'),('점심','lunch'),('오늘','today'),('바빠요','am / is busy'),('마시고 싶어요','want to drink'),('가고 싶어요','want to go')], [
g('Likes and activities','산책하는 거 좋아해요','An activity can become the thing you like. 산책하는 거 is going for walks; 영화 보는 거 is watching movies. Learn these activity chunks before expanding to your own hobbies.',1,2,3,4),
g('Something you want to do','마시고 싶어요 · 가고 싶어요','Keep 고 싶어요 and change the action before it. The drink goes before drinking; the destination goes before going. This gives you a reusable way to express a wish.',6,7),
g('Offer an invitation without pressure','같이 갈까요? · 다음에','Use a shared-action question to invite someone. A busy reply can be a polite refusal. 다음에 keeps the exchange friendly without forcing a firm plan.',8,9,10,11,12),
], [1,2,7,8,10,'r14-s01','r14-s02',10], [(14,1),(14,2),(14,5),(16,10),(16,12),(4,1),(11,5),(1,'thanks')], 'Ask about one activity the other person enjoys. Make a small invitation and practise accepting a refusal comfortably.',[(1,2),(4,5),(8,10),(9,11)])

UNITS[13]['dialogue']=[6,7,8,'r06-s06',11,'r04-s12']

unit(18,'Talk about the weather and choose a plan that suits the day.',[
s('오늘 날씨 좋네요.','The weather is nice today.','Notice the pleasant weather aloud.','좋네요.|오늘 날씨 좋네요.'),
s('오늘은 좀 추워요.','It’s a little cold today.','Say that it is a little cold today.'),
s('오늘은 정말 더워요.','It’s really hot today.','Say that it is really hot today.'),
s('비가 와요.','It’s raining.','Say that it is raining.'),
s('눈이 와요.','It’s snowing.','Say that it is snowing.'),
s('바람이 많이 불어요.','It’s very windy.','Say that the wind is strong.','불어요.|많이 불어요.|바람이 많이 불어요.'),
s('우산 있어요?','Do you have an umbrella?','Ask whether the other person has an umbrella.'),
s('네, 우산 있어요.','Yes, I have an umbrella.','Say that you have an umbrella.'),
s('그래서 오늘은 집에 있을 거예요.','So I’m going to stay home today.','Given the bad weather, say you will stay home today.','있을 거예요.|집에 있을 거예요.|그래서 오늘은 집에 있을 거예요.'),
s('카페에 갈까요?','Shall we go to a café?','Suggest going to a café instead.'),
s('봄을 좋아해요.','I like spring.','Say that you like spring.'),
s('겨울은 좀 힘들어요.','Winter is a little difficult for me.','Say that winter is a little difficult for you.'),
], [('날씨','weather'),('비','rain'),('눈','snow'),('바람','wind'),('우산','umbrella'),('봄','spring'),('겨울','winter'),('그래서','so; therefore')], [
g('Describe what you notice','좋네요 · 추워요 · 더워요','좋네요 gives a sense of noticing something pleasant. 추워요 and 더워요 describe cold and hot weather. Keep these spoken forms together; their dictionary forms change when you make a polite sentence.',1,2,3),
g('Weather happens in familiar phrases','비가 와요 · 바람이 불어요','Korean describes rain and snow as coming. Wind uses 불어요, blows. These are short complete observations you can reuse whenever the weather changes.',4,5,6),
g('Connect weather to a plan','그래서 · 있을 거예요','그래서 introduces a result: so. 집에 있을 거예요 is a useful complete chunk for a plan to stay home. You will build more future plans in lesson twenty. A shared suggestion with 갈까요 can offer a different plan.',9,10,11,12),
], [4,2,7,8,10,'r17-s10'], [(17,2),(17,7),(17,8),(17,10),(17,11),(14,5),(14,6),(8,1)], 'Use one weather observation to start a brief exchange. Then say what you would like to do on that kind of day.',[(7,8),(10,'r17-s10'),('r17-s08',9),('r14-s05','r14-s06')])

unit(19,'Describe an ordinary workday, then ask about someone else’s routine.',[
s('보통 몇 시에 일어나요?','What time do you usually get up?','Ask when the other person usually gets up.','일어나요?|몇 시에 일어나요?|보통 몇 시에 일어나요?'),
s('보통 일곱 시에 일어나요.','I usually get up at seven.','Say that you usually get up at seven.'),
s('아침에 커피를 마셔요.','I drink coffee in the morning.','Describe your morning coffee habit.'),
s('아홉 시에 일을 시작해요.','I start work at nine.','Say that you start work at nine.','시작해요.|일을 시작해요.|아홉 시에 일을 시작해요.'),
s('여섯 시에 일이 끝나요.','Work finishes at six.','Say that work finishes at six.'),
s('지하철로 출근해요.','I take the subway to work.','Say that you commute by subway.','출근해요.|지하철로 출근해요.'),
s('집에서 아침을 먹어요.','I eat breakfast at home.','Say where you eat breakfast: at home.'),
s('점심은 회사에서 먹어요.','I eat lunch at work.','Say that you eat lunch at the company.'),
s('일 끝나고 집에 가요.','I go home after work.','Say that you go home after work.','집에 가요.|일 끝나고 집에 가요.'),
s('자기 전에 책을 읽어요.','I read before going to bed.','Describe reading before bed.','책을 읽어요.|자기 전에 책을 읽어요.'),
s('매일 운동해요.','I exercise every day.','Say that you exercise every day.'),
s('가끔 집에서 일해요.','I sometimes work from home.','Say that you sometimes work at home.'),
], [('보통','usually'),('일곱 시','seven o’clock'),('아홉 시','nine o’clock'),('여섯 시','six o’clock'),('아침','morning; breakfast'),('출근','going to work'),('매일','every day'),('가끔','sometimes'),('책','book')], [
g('Put a habit in time','보통 · 매일 · 가끔','These words tell us how often something happens. Put them near the beginning of a short sentence. Clock times still use 에. New hours today are 일곱, 아홉, and 여섯.',1,2,4,5,11,12),
g('Where, and how you get there','집에서 · 지하철로','에서 marks the place where an action happens, such as eating or working. 로 after 지하철 gives the means of travel. 출근해요 is going to work, not simply working.',6,7,8,12),
g('Connect parts of a day','일 끝나고 · 자기 전에','The first chunk is after work finishes. The second is before going to sleep. You can use these as anchors and add a familiar action after them. No need to describe the whole day in one sentence.',9,10),
], [1,2,'r16-s04','r16-s05',6,12], [(16,4),(16,5),(16,2),(17,2),(14,1),(14,2),(8,4),(2,'seoul')], 'Describe three points in your own day: getting up, one daytime action, and what happens after work.',[(1,2),('r16-s04','r16-s05'),(1,2),('r14-s01','r14-s02')])

unit(20,'Talk about yesterday, ask about a weekend, and make a small plan for the next one.',[
s('주말에 뭐 했어요?','What did you do at the weekend?','Ask what the other person did at the weekend.','했어요?|뭐 했어요?|주말에 뭐 했어요?'),
s('친구를 만났어요.','I met a friend.','Say that you met a friend.'),
s('집에서 쉬었어요.','I rested at home.','Say that you stayed home and rested.'),
s('공원에 갔어요.','I went to the park.','Say that you went to the park.'),
s('비빔밥을 먹었어요.','I ate bibimbap.','Say what you ate: bibimbap.'),
s('재미있었어요.','It was fun.','Say that the experience was fun.'),
s('어제는 좀 바빴어요.','I was a little busy yesterday.','Explain that you were busy yesterday.'),
s('내일 뭐 할 거예요?','What are you going to do tomorrow?','Ask about tomorrow’s plan.','할 거예요?|뭐 할 거예요?|내일 뭐 할 거예요?'),
s('친구를 만날 거예요.','I’m going to meet a friend.','Say that you plan to meet a friend.'),
s('집에서 쉴 거예요.','I’m going to rest at home.','Say that you plan to rest at home.'),
s('같이 영화 볼까요?','Shall we watch a movie together?','Suggest watching a movie together.','볼까요?|같이 영화 볼까요?'),
s('다음 주말은 어때요?','How about next weekend?','Suggest next weekend as an alternative.'),
], [('주말','weekend'),('어제','yesterday'),('내일','tomorrow'),('다음 주말','next weekend'),('만났어요','met'),('쉬었어요','rested'),('갔어요','went'),('먹었어요','ate')], [
g('Move a familiar action into the past','갔어요 · 먹었어요 · 했어요','The action ending changes to show that it already happened. Compare 가요 with 갔어요, and 먹어요 with 먹었어요. Start with these useful pairs instead of memorising a whole chart.',1,2,3,4,5),
g('Say what it was like','재미있었어요 · 바빴어요','Descriptions can be in the past too. Adding 어제 makes the time explicit. Your listener then knows you are describing yesterday rather than your situation now.',6,7),
g('Set up a future plan','만날 거예요 · 쉴 거예요','These forms describe a plan or expectation. Compare meeting a friend in the past with planning to meet one. Use a suggestion question when the other person should help decide.',8,9,10,11,12),
], [1,4,6,'r16-s10',8,9,11,'r17-s10'], [(16,10),(17,10),(17,11),(18,9),(19,9),(14,3),(11,5),(2,'live-question')], 'Say one true thing you did yesterday and one thing you plan to do tomorrow. Ask someone about their weekend when the moment fits.',[(1,2),(1,3),(8,9),(8,10),(11,'r17-s10')])

unit(21,'Make a restaurant reservation, confirm it, and change it when your plans move.',[
s('예약하고 싶어요.','I’d like to make a reservation.','Say that you would like to book.','싶어요.|예약하고 싶어요.'),
s('내일 저녁 일곱 시에 두 명이요.','Tomorrow at seven in the evening, for two.','Give the booking details: tomorrow evening at seven, two people.','두 명이요.|일곱 시에 두 명이요.|내일 저녁 일곱 시에 두 명이요.'),
s('성함이 어떻게 되세요?','May I have your name?','Take the worker’s role and politely ask the customer’s name.','어떻게 되세요?|성함이 어떻게 되세요?'),
s('민수로 예약해 주세요.','Please make the reservation under Minsu.','Use the practice name Minsu for the booking.','예약해 주세요.|민수로 예약해 주세요.'),
s('예약했어요.','I have a reservation.','On arrival, say that you already booked.'),
s('시간을 바꿀 수 있어요?','Can I change the time?','Ask whether it is possible to change the time.','있어요?|바꿀 수 있어요?|시간을 바꿀 수 있어요?'),
s('여덟 시로 바꿔 주세요.','Please change it to eight.','Ask to move the booking to eight o’clock.','바꿔 주세요.|여덟 시로 바꿔 주세요.'),
s('예약을 취소해 주세요.','Please cancel the reservation.','Ask to cancel the reservation.','취소해 주세요.|예약을 취소해 주세요.'),
s('잠시만 기다려 주세요.','Please wait a moment.','Take the worker’s role and ask the caller to wait briefly.'),
s('네, 가능해요.','Yes, it’s possible.','Confirm that the requested change is possible.'),
s('그 시간은 안 돼요.','That time doesn’t work.','Explain that the requested time is not available.'),
s('그럼 아홉 시는 어때요?','Then how about nine?','Suggest nine o’clock as another option.'),
], [('예약','reservation'),('저녁','evening; dinner'),('일곱 시','seven o’clock'),('여덟 시','eight o’clock'),('아홉 시','nine o’clock'),('성함','name, respectful'),('취소','cancellation'),('가능해요','is possible')], [
g('Give the booking details','내일 저녁 일곱 시에 두 명','Lead with the date, then the time, then the number of people. The details can form a short polite reply without a full verb sentence. 일곱 is seven and 여덟 is eight.',1,2,3,4),
g('Check possibility before requesting a change','바꿀 수 있어요? · 바꿔 주세요','The first asks whether changing is possible. The second asks the person to make the change. 수 있어요 is useful for ability or possibility; it is different from simply stating your plan.',6,7,10,11),
g('Choose another option','그럼 …는 어때요?','그럼 means then in this exchange: given that answer, what about another option? Use it to adapt a plan. 취소해 주세요 is the separate request for cancellation.',8,9,12),
], [1,3,4,'r04-s12',2,10,6,9,7,10], [(4,12),(14,3),(14,6),(14,12),(19,2),(20,8),(11,1),(3,6)], 'Practise making a booking, then changing just one detail. Repeat the final time to confirm it.',[(1,3),(6,10),(7,11),(12,10)])

unit(22,'A delivery driver calls. Give a practice address and explain where to leave the parcel.',[
s('택배 왔어요.','Your delivery is here.','Take the driver’s role and announce the delivery.'),
s('지금 집에 있어요?','Are you at home now?','Ask whether the customer is home.'),
s('지금 집에 없어요.','I’m not at home now.','Say that you are not home at the moment.'),
s('문 앞에 놓아 주세요.','Please leave it in front of the door.','Ask the driver to leave the parcel at the door.','놓아 주세요.|문 앞에 놓아 주세요.'),
s('경비실에 맡겨 주세요.','Please leave it with the security office.','Ask the driver to leave it at the security office.','맡겨 주세요.|경비실에 맡겨 주세요.'),
s('백일 동 삼백일 호예요.','It’s building 101, apartment 301.','Give the practice address: building 101, apartment 301.','삼백일 호예요.|백일 동 삼백일 호예요.', 'A practice address, not a real address you need to memorise.'),
s('어느 동이에요?','Which building is it?','Ask which building the customer means.'),
s('입구가 어디예요?','Where is the entrance?','Ask where the entrance is.','어디예요?|입구가 어디예요?'),
s('편의점 옆이에요.','It’s next to the convenience store.','Explain that the entrance is beside the convenience store.'),
s('벨을 눌러 주세요.','Please ring the bell.','Ask the driver to ring the bell.','눌러 주세요.|벨을 눌러 주세요.'),
s('직접 받을게요.','I’ll receive it in person.','Say you will receive the parcel yourself.'),
s('네, 문 앞에 놓을게요.','Okay, I’ll leave it at the door.','Take the driver’s role and confirm the drop-off location.'),
], [('택배','parcel delivery'),('문 앞','in front of the door'),('경비실','security office'),('동','building number in an apartment complex'),('호','unit / room number'),('입구','entrance'),('벨','bell'),('직접','in person; directly'),('백일','one hundred one'),('삼백일','three hundred one')], [
g('Locate the delivery','문 앞에 · 경비실에','Name where the parcel should go, then request the action. 놓아 주세요 means put or leave it there. 맡겨 주세요 means leave it in someone’s care.',3,4,5,12),
g('Hear building and room numbers','백일 동 · 삼백일 호','These numbers use the same series as prices. 백 is a hundred, 백일 is one hundred one, and 삼백일 is three hundred one. 동 identifies the building; 호 identifies the unit. Substitute your own address when using this outside the lesson.',6,7),
g('State what you will do','직접 받을게요 · 놓을게요','Use 게요 to announce the action you will take in response to the other person. The driver’s confirmation should match your requested location. If it does not, repeat the location.',8,9,10,11,12),
], [1,3,2,3,7,6,8,9,12,'r01-thanks'], [(1,'thanks'),(2,'here'),(6,9),(7,4),(9,2),(9,4),(3,6),(21,9)], 'Practise saying your building and unit numbers separately. Then give one clear instruction for a delivery.',[(2,3),(7,6),(8,9),(4,12)])

unit(23,'Explain a small problem at home and arrange a time for someone to check it.',[
s('물이 안 나와요.','There’s no running water.','Report that water is not coming out.','안 나와요.|물이 안 나와요.'),
s('뜨거운 물이 안 나와요.','There’s no hot water.','Explain that the problem is specifically hot water.'),
s('보일러가 고장 났어요.','The boiler has broken down.','Report that the boiler is broken.','고장 났어요.|보일러가 고장 났어요.'),
s('불이 안 켜져요.','The light won’t turn on.','Explain that the light does not turn on.','안 켜져요.|불이 안 켜져요.'),
s('확인해 주실 수 있어요?','Could you check it?','Ask whether the person could check the problem.','수 있어요?|확인해 주실 수 있어요?'),
s('언제 오실 수 있어요?','When can you come?','Ask when the person can come.','오실 수 있어요?|언제 오실 수 있어요?'),
s('내일 오전에 갈 수 있어요.','I can come tomorrow morning.','Take the repair worker’s role. Say tomorrow morning is possible.'),
s('오전에는 집에 없어요.','I’m not home in the morning.','Explain that you are away in the morning.'),
s('오후에 와 주세요.','Please come in the afternoon.','Ask them to come in the afternoon.'),
s('몇 시쯤 오세요?','Around what time are you coming?','Ask approximately what time they will arrive.'),
s('세 시쯤 갈게요.','I’ll come around three.','Take the worker’s role and offer around three o’clock.'),
s('비용이 얼마나 나와요?','How much will it cost?','Ask about the cost.','얼마나 나와요?|비용이 얼마나 나와요?'),
], [('뜨거운 물','hot water'),('보일러','boiler'),('고장','breakdown'),('불','light'),('오전','morning; before noon'),('오후','afternoon; after noon'),('쯤','approximately, after a time'),('비용','cost')], [
g('Describe what is not happening','안 나와요 · 안 켜져요','Name the thing first, then describe the problem. The negative 안 works with these actions. A simple description is enough; you do not need to diagnose the cause.',1,2,3,4),
g('Ask whether someone can help','주실 수 있어요? · 오실 수 있어요?','This is a respectful way to ask whether the other person can do something. You learned 수 있어요 for changing a booking. Here it asks about checking the problem or coming to your home.',5,6,7),
g('Negotiate a time','오전 · 오후 · 쯤','Separate morning from afternoon, and add 쯤 when the time is approximate. Confirm a time when you will actually be home. Cost can be a separate short question.',8,9,10,11,12),
], [2,7,8,11,10,11,'r14-s04','r04-s12'], [(4,12),(14,4),(21,6),(21,10),(22,3),(22,6),(3,7),(9,5)], 'Describe one household problem in a short sentence, then practise arranging a time to have it checked.',[(6,7),(10,11),(9,11),(5,7)])

unit(24,'At a clinic or pharmacy, explain how you feel and ask for clear instructions.',[
s('어디가 아프세요?','Where does it hurt?','Take the staff member’s role and ask where it hurts.','아프세요?|어디가 아프세요?'),
s('목이 아파요.','My throat hurts.','Say that your throat hurts.'),
s('머리가 아파요.','My head hurts.','Say that you have a headache.'),
s('배가 아파요.','My stomach hurts.','Say that your stomach hurts.'),
s('기침이 나요.','I have a cough.','Say that you have a cough.'),
s('열이 나요.','I have a fever.','Say that you have a fever.'),
s('언제부터 아팠어요?','When did it start hurting?','Ask when the symptoms started.','아팠어요?|언제부터 아팠어요?'),
s('어제부터 아팠어요.','It has hurt since yesterday.','Say that the pain started yesterday.'),
s('이 약에 알레르기가 있어요.','I’m allergic to this medicine.','Point to the medicine and state that you are allergic to it.','알레르기가 있어요.|이 약에 알레르기가 있어요.'),
s('먹는 방법을 써 주세요.','Please write down how to take it.','Ask the pharmacist to write down how to take the medicine.','써 주세요.|먹는 방법을 써 주세요.'),
s('다시 설명해 주실 수 있어요?','Could you explain it again?','Ask for the instructions to be explained again.','주실 수 있어요?|다시 설명해 주실 수 있어요?'),
s('병원에 가야 해요?','Do I need to go to a clinic or hospital?','Ask the pharmacist whether you need to see a doctor.','가야 해요?|병원에 가야 해요?'),
], [('목','throat; neck'),('머리','head'),('배','stomach; abdomen'),('기침','cough'),('열','fever; heat'),('약','medicine'),('약국','pharmacy'),('병원','clinic; hospital'),('먹는 방법','how to take something by mouth')], [
g('Name the symptom simply','목이 아파요 · 기침이 나요','아파요 describes pain. 기침이 나요 describes coughing, and 열이 나요 describes a fever. These are descriptions to communicate, not a diagnosis.',1,2,3,4,5,6),
g('Say when it started','언제부터 · 어제부터','부터 marks the starting point. You can connect it to yesterday or another time. 아팠어요 is the past form of 아파요; the problem may still be continuing when you say 어제부터 아팠어요.',7,8),
g('Get instructions you understand','써 주세요 · 설명해 주실 수 있어요?','Ask the pharmacist or clinician to explain and write down the actual instructions for you. 야 해요 asks about necessity. The lesson practises communication and does not choose a medicine or dose.',9,10,11,12),
], [1,2,7,8,1,3,'r03-s06','r01-okay'], [(3,6),(1,'okay'),(3,7),(3,11),(12,6),(6,1),(20,7),(23,5)], 'Practise describing a symptom and when it started. If you need real care, use the repeat and writing requests to check the professional’s instructions.',[(1,2),(1,3),(7,8),(1,4)])

unit(25,'Arrange a haircut and explain how much you want taken off.',[
s('지금 커트할 수 있어요?','Can I get a haircut now?','Ask whether a haircut is available now.','수 있어요?|커트할 수 있어요?|지금 커트할 수 있어요?'),
s('예약하셨어요?','Do you have a reservation?','Take the worker’s role and ask whether the customer booked.'),
s('아니요, 예약 안 했어요.','No, I haven’t booked.','Explain that you have not made an appointment.'),
s('얼마나 기다려야 해요?','How long do I need to wait?','Ask how long you need to wait.','기다려야 해요?|얼마나 기다려야 해요?'),
s('이십 분 정도 기다리셔야 해요.','You’ll need to wait about twenty minutes.','Take the worker’s role. Say the wait is about twenty minutes.'),
s('조금만 잘라 주세요.','Please cut just a little.','Ask for just a small trim.','잘라 주세요.|조금만 잘라 주세요.'),
s('이 정도로 잘라 주세요.','Please cut it to about this length.','Show a desired length and ask for that.','잘라 주세요.|이 정도로 잘라 주세요.'),
s('너무 짧게 자르지 마세요.','Please don’t cut it too short.','Ask them not to cut it too short.','자르지 마세요.|너무 짧게 자르지 마세요.'),
s('옆머리는 좀 더 짧게 해 주세요.','Please make the sides a little shorter.','Ask for the sides to be shorter.','해 주세요.|좀 더 짧게 해 주세요.|옆머리는 좀 더 짧게 해 주세요.'),
s('커트만 할게요.','Just a haircut, please.','Say that you only want a haircut.'),
s('이 정도면 좋아요.','This length is good.','Say that the current length is good.'),
s('커트 비용이 얼마예요?','How much is a haircut?','Ask how much the haircut costs.'),
], [('커트','haircut'),('이십 분','twenty minutes'),('조금만','just a little'),('이 정도','about this much'),('짧게','short; in a short way'),('너무','too; excessively'),('옆머리','hair at the sides'),('비용','cost')], [
g('Ask about availability and waiting','할 수 있어요? · 기다려야 해요?','The first checks possibility; the second asks about a necessary wait. 이십 분 is twenty minutes. The staff may add respectful endings when speaking about your actions.',1,2,3,4,5),
g('Make the amount clear','조금만 · 이 정도로','만 narrows the amount: just a little, or just a haircut. You can show a length with your hand or a picture and use 이 정도로. This makes the request concrete.',6,7,10,11),
g('Say what you do not want','자르지 마세요','지 마세요 is a polite request not to do an action. Here you are asking the person not to cut too short. Combine it with a positive request about what you do want.',8,9),
], [1,2,3,5,4,5,6,'r04-s12'], [(4,12),(21,1),(21,5),(21,6),(23,10),(23,11),(13,4),(5,6)], 'Use a gesture or picture with a short request. Practise both the amount you want and what you do not want.',[(1,2),(2,3),(4,5),(6,'r04-s12')])

unit(26,'Explain a preference briefly, give a reason, and offer a different choice.',[
s('왜 이게 더 좋아요?','Why do you prefer this one?','Ask why the other person prefers this option.','더 좋아요?|왜 이게 더 좋아요?'),
s('더 편해서 좋아요.','I like it because it’s more comfortable.','Explain that you like it because it is more comfortable.','좋아요.|더 편해서 좋아요.'),
s('너무 비싸서 안 살 거예요.','It’s too expensive, so I’m not going to buy it.','Explain why you will not buy it: it is too expensive.','안 살 거예요.|너무 비싸서 안 살 거예요.'),
s('이게 더 싸요.','This one is cheaper.','Point out the cheaper option.'),
s('집에서 가까워서 좋아요.','I like it because it’s close to home.','Explain why you like the place: it is close to home.','좋아요.|가까워서 좋아요.|집에서 가까워서 좋아요.'),
s('좀 멀어서 자주 못 가요.','It’s a little far, so I can’t go often.','Explain that the distance stops you going often.'),
s('비가 와서 집에 있었어요.','It rained, so I stayed home.','Explain why you stayed home: it was raining.','집에 있었어요.|비가 와서 집에 있었어요.'),
s('하지만 다음에는 가고 싶어요.','But I’d like to go next time.','Add that you would still like to go next time.'),
s('커피 말고 차 주세요.','Tea instead of coffee, please.','Change the drink choice from coffee to tea.','차 주세요.|커피 말고 차 주세요.'),
s('오늘 말고 내일은 어때요?','How about tomorrow instead of today?','Suggest tomorrow instead of today.'),
s('저는 이게 더 좋아요.','I prefer this one.','State which option you prefer.'),
s('그럼 이걸로 할게요.','Then I’ll take this one.','Make your choice after hearing the explanation.'),
], [('왜','why'),('편해요','is comfortable; is convenient'),('비싸요','is expensive'),('싸요','is cheap; is inexpensive'),('자주','often'),('하지만','but; however'),('말고','instead of; not this but'),('다음에는','next time, as a contrast')], [
g('Put a reason before the result','편해서 좋아요 · 비싸서 안 살 거예요','The connecting form with 서 links a reason to what follows. Learn the paired examples: comfortable, so I like it; expensive, so I will not buy it. The exact form before 서 changes with the word.',2,3,5,6),
g('Explain a past result','비가 와서 집에 있었어요','The final action shows the past: stayed home. In this common pattern the reason uses 와서 without a separate past ending. Keep the reason and result as two meaningful chunks.',7,8),
g('Offer an alternative','커피 말고 차 · 오늘 말고 내일','Name the rejected option before 말고 and the alternative after it. You can change a drink, day, or other choice using the same frame. 더 compares options when you want to explain which you prefer.',4,9,10,11,12),
], [11,1,2,4,3,12], [(13,11),(13,12),(17,5),(17,6),(18,4),(20,3),(20,12),(14,4)], 'Make a small choice and add one reason. Then practise changing the choice without starting the whole conversation again.',[(1,2),(1,5),(10,'r14-s04'),(11,1)])

unit(27,'You cannot find your wallet. Describe it, say where you were, and ask for help.',[
s('지갑을 잃어버렸어요.','I lost my wallet.','Tell someone that you lost your wallet.','잃어버렸어요.|지갑을 잃어버렸어요.'),
s('어디에서 잃어버렸어요?','Where did you lose it?','Ask where the wallet was lost.','잃어버렸어요?|어디에서 잃어버렸어요?'),
s('잘 모르겠어요.','I’m not sure.','Say that you are not sure where it happened.'),
s('아까 카페에 있었어요.','I was at the café earlier.','Say that you were at the café earlier.','있었어요.|아까 카페에 있었어요.'),
s('검은색 지갑이에요.','It’s a black wallet.','Describe it as a black wallet.'),
s('작은 가방도 있어요.','There’s a small bag too.','Mention a small bag as well.'),
s('혹시 지갑 보셨어요?','Have you happened to see a wallet?','Politely ask whether they have seen a wallet.','보셨어요?|지갑 보셨어요?|혹시 지갑 보셨어요?'),
s('아니요, 못 봤어요.','No, I haven’t seen it.','Take the other person’s role and say you have not seen it.'),
s('분실물 센터가 어디예요?','Where is the lost-property office?','Ask where the lost-property office is.','어디예요?|분실물 센터가 어디예요?'),
s('찾으면 연락해 주세요.','Please contact me if you find it.','Ask them to contact you if it is found.','연락해 주세요.|찾으면 연락해 주세요.'),
s('여기에 전화번호를 쓸게요.','I’ll write my phone number here.','Offer to write your phone number here.','쓸게요.|전화번호를 쓸게요.|여기에 전화번호를 쓸게요.'),
s('아, 찾았어요. 감사합니다.','Oh, I found it. Thank you.','Say that you have found it and thank them.'),
], [('지갑','wallet'),('가방','bag'),('아까','earlier, a short time ago'),('혹시','by any chance'),('분실물 센터','lost-property office'),('연락','contact'),('전화번호','phone number'),('찾았어요','found it')], [
g('Describe the lost thing','검은색 지갑 · 작은 가방','Bring back colour and size from shopping. Put the description before the object. A short description and the last place you remember are useful starting points.',1,4,5,6),
g('Ask whether someone saw it','혹시 … 보셨어요?','혹시 softens a question when you are unsure. 보셨어요 is a respectful past question about seeing. 못 봤어요 says the person did not see it; it is not a statement about being unable to see in general.',7,8),
g('Connect a condition to a request','찾으면 연락해 주세요','찾으면 means if you find it. The request follows. This gives you a compact way to say what should happen if the situation changes.',9,10,11,12),
], [7,8,1,2,3,9,4,5], [(3,1),(3,7),(6,2),(13,2),(13,5),(20,4),(22,9),(1,'thanks')], 'Describe one object you carry using a colour or size. Practise asking whether someone has seen it without needing a long story.',[(1,2),(2,3),(7,8),(10,11)])

unit(28,'An order is wrong or a plan changes. Explain the problem and agree on the next step.',[
s('이거 제가 주문한 게 아니에요.','This isn’t what I ordered.','Politely explain that this is not your order.','아니에요.|주문한 게 아니에요.|이거 제가 주문한 게 아니에요.'),
s('저는 차를 주문했어요.','I ordered tea.','Clarify that you ordered tea.'),
s('따뜻한 걸로 바꿔 주세요.','Please change it to a hot one.','Ask for the drink to be changed to the hot option.'),
s('네, 바꿔 드릴게요.','Yes, I’ll change it for you.','Take the worker’s role and offer to replace it.'),
s('오늘은 영업 안 해요.','They’re not open today.','Explain that the business is not open today.','안 해요.|영업 안 해요.|오늘은 영업 안 해요.'),
s('그럼 다른 데로 갈까요?','Then shall we go somewhere else?','Suggest going somewhere else.'),
s('조금 늦을 것 같아요.','I think I’ll be a little late.','Let your friend know you may be a little late.','것 같아요.|늦을 것 같아요.|조금 늦을 것 같아요.'),
s('십 분쯤 늦을 것 같아요.','I think I’ll be about ten minutes late.','Give an approximate delay of ten minutes.'),
s('괜찮아요. 천천히 오세요.','That’s okay. Take your time getting here.','Reassure the person who is running late.'),
s('어디에서 기다릴까요?','Where should I wait?','Ask where you should wait.'),
s('역 안에서 기다릴게요.','I’ll wait inside the station.','Say that you will wait inside the station.'),
s('도착하면 연락해 주세요.','Please contact me when you arrive.','Ask the other person to contact you on arrival.'),
], [('주문','order'),('영업','being open for business'),('다른 데','somewhere else'),('늦어요','am / is late'),('십 분쯤','about ten minutes'),('기다릴게요','I will wait'),('역 안','inside the station'),('도착','arrival')], [
g('Explain the mismatch','제가 주문한 게 아니에요','The middle chunk means the thing I ordered. End with 아니에요 to say it is not that thing. Follow it with a simple statement of what you did order, so the worker can help.',1,2,3,4),
g('Respond to changed circumstances','그럼 다른 데로 갈까요?','그럼 moves the conversation forward from new information. 다른 데 means another place. You can offer a new plan using a suggestion ending you already know.',5,6),
g('Give an estimate and a next step','늦을 것 같아요 · 도착하면','것 같아요 makes the prediction less certain: I think I will be late. Add an approximate time when you can. 도착하면 can mean when you arrive in a plan for an expected event.',7,8,9,10,11,12),
], [7,9,8,10,11,12], [(4,4),(4,5),(21,7),(21,10),(23,10),(26,9),(26,10),(27,10)], 'Practise a brief message saying you will be late, roughly how late, and what you will do on arrival.',[(1,4),(3,4),(7,9),(10,11),(5,6)])

unit(29,'Keep a friendly exchange going with one follow-up question, one reaction, and a little about yourself.',[
s('한국에 온 지 얼마나 됐어요?','How long have you been in Korea?','Ask how long the person has been in Korea.','얼마나 됐어요?|온 지 얼마나 됐어요?|한국에 온 지 얼마나 됐어요?'),
s('일 년 됐어요.','It’s been a year.','For this practice, say it has been one year.'),
s('한국 생활은 어때요?','How is life in Korea?','Ask how they are finding life in Korea.'),
s('재미있어요. 하지만 가끔 어려워요.','It’s interesting, but sometimes difficult.','Give a balanced answer: interesting, but sometimes hard.'),
s('뭐가 제일 좋아요?','What do you like most?','Ask what they like most.','좋아요?|뭐가 제일 좋아요?'),
s('음식이 제일 좋아요.','I like the food most.','Say that you like the food most.'),
s('한국어는 어떻게 공부하세요?','How do you study Korean?','Ask how the other person studies Korean.','공부하세요?|어떻게 공부하세요?|한국어는 어떻게 공부하세요?'),
s('매일 조금씩 들어요.','I listen a little every day.','Say that you listen a little every day.'),
s('그리고 사람들하고 이야기해요.','And I talk with people.','Add that you also talk with people.'),
s('정말요? 저도 그래요.','Really? Me too.','React with interest and say the same is true for you.'),
s('그런데 주말에는 보통 뭐 해요?','By the way, what do you usually do at weekends?','Gently move the exchange to their weekend routine.'),
s('시간 되면 같이 커피 마셔요.','Let’s have coffee together when you have time.','Leave the door open to meeting for coffee.','커피 마셔요.|같이 커피 마셔요.|시간 되면 같이 커피 마셔요.'),
], [('온 지','since coming'),('일 년','one year'),('생활','life; everyday living'),('제일','most; best'),('조금씩','a little at a time'),('그리고','and; and then'),('그런데','by the way; but'),('정말요','really?')], [
g('Ask about elapsed time','온 지 얼마나 됐어요?','The chunk 온 지 marks time since coming. 얼마나 됐어요 asks how much time has passed. A short answer such as 일 년 됐어요 is enough. Change the amount to fit your real situation.',1,2),
g('React, then ask a follow-up','정말요? · 뭐가 제일 좋아요?','A brief reaction shows that you are listening. One follow-up question keeps the exchange connected to what the person said. 제일 asks about the strongest preference.',3,4,5,6,10),
g('Connect thoughts without making one huge sentence','그리고 · 그런데','그리고 adds something. 그런데 can introduce a contrast or gently change the topic. You can speak in short connected sentences. The last invitation leaves the timing open rather than demanding an immediate commitment.',7,8,9,11,12),
], [1,2,3,4,5,6,7,8,11,'r17-s02'], [(16,1),(16,3),(17,2),(17,11),(19,11),(20,1),(26,5),(28,9)], 'In a real exchange, try one reaction and one follow-up question. Then share one short detail of your own.',[(1,2),(3,4),(5,6),(7,8),(11,'r17-s02')])

unit(30,'Spend an imaginary day in Korea: meet someone, change a plan, order food, and deal with a small problem.',[
s('오늘 세 시에 역 앞에서 만나요.','Let’s meet in front of the station at three today.','Set today’s meeting: three o’clock, in front of the station.','만나요.|역 앞에서 만나요.|오늘 세 시에 역 앞에서 만나요.'),
s('비가 와서 안에서 기다릴게요.','It’s raining, so I’ll wait inside.','Explain that rain has made you choose to wait inside.','기다릴게요.|안에서 기다릴게요.|비가 와서 안에서 기다릴게요.'),
s('도착하면 연락할게요.','I’ll contact you when I arrive.','Say what you will do when you arrive: contact them.'),
s('십 분쯤 늦을 것 같아요.','I think I’ll be about ten minutes late.','Give an estimate that you will be ten minutes late.'),
s('괜찮아요. 천천히 오세요.','That’s okay. Take your time getting here.','Reassure your friend about the delay.'),
s('이 근처에 안 매운 음식 있어요?','Is there non-spicy food around here?','Ask whether you can find non-spicy food nearby.','있어요?|안 매운 음식 있어요?|이 근처에 안 매운 음식 있어요?'),
s('저 식당은 어때요?','How about that restaurant?','Suggest the restaurant you can see.'),
s('고기는 빼 주실 수 있어요?','Could you leave out the meat?','Politely ask whether the meat can be left out.','주실 수 있어요?|빼 주실 수 있어요?|고기는 빼 주실 수 있어요?'),
s('차 두 잔하고 물 주세요.','Two teas and water, please.','Order two teas and water together.'),
s('저는 차가 더 좋아요.','I prefer tea.','State that you prefer tea.'),
s('혹시 검은색 지갑 보셨어요?','Have you happened to see a black wallet?','Ask whether someone has seen a black wallet.','보셨어요?|검은색 지갑 보셨어요?|혹시 검은색 지갑 보셨어요?'),
s('아, 여기 있네요. 감사합니다.','Oh, here it is. Thank you.','You spot the wallet. Say here it is and thank the person.'),
s('다음 주말에도 같이 만나요.','Let’s meet again next weekend too.','Suggest meeting again next weekend.'),
s('좋아요. 시간 되면 연락해 주세요.','Sounds good. Contact me when you have time.','Accept the idea and ask them to get in touch when free.'),
], [('역 앞','in front of the station'),('안에서','inside, as the place of an action'),('도착하면','when you arrive'),('십 분쯤','about ten minutes'),('안 매운 음식','non-spicy food'),('저 식당','that restaurant over there'),('검은색 지갑','black wallet'),('다음 주말에도','next weekend too')], [
g('Build a message from familiar pieces','비가 와서 + 안에서 기다릴게요','Connect the reason for a change to the action you will take. You have already used each piece separately. A short message can carry the place, time, reason, and next action in separate sentences.',1,2,3,4,5),
g('Combine a preference with a polite request','고기는 빼 주실 수 있어요?','The food choice, leaving something out, and the polite possibility question are all familiar. Combining them gives you a new request without a new core grammar rule.',6,7,8,9,10),
g('Use the tools when a conversation changes','혹시 · 감사합니다 · 시간 되면','You can now ask for help, explain a preference, adapt a plan, and end an exchange warmly. Choose the useful pattern for the situation; you do not need to recite an entire memorised dialogue.',11,12,13,14),
], [1,2,4,5,3,5,13,14], [(3,7),(5,6),(7,4),(8,10),(12,6),(16,3),(21,6),(22,4),(23,5),(24,2),(25,6),(27,10),(29,7),(29,8)], 'Choose three real situations from your week. Say what you could ask or answer in each. Revisit the reference cards for any missing piece, then try the exchange again.',[(4,5),(6,7),(13,14),('r29-s07','r29-s08')])

# Natural follow-ups in the health conversation; this is a language example, not advice.
UNITS[24]['sentences'].append(s('다른 데도 아프세요?','Does it hurt anywhere else too?','Ask whether another place hurts too.'))
UNITS[24]['dialogue']=[1,2,7,8,13,3]

# Give the lost-property exchange distinct, connected customer and staff turns.
UNITS[27]['sentences'].extend([
    s('어떤 지갑이에요?','What kind of wallet is it?','Ask the person to describe the wallet.'),
    s('찾으면 연락할게요.','I’ll contact you if I find it.','Offer to contact the owner if you find it.','연락할게요.|찾으면 연락할게요.'),
])
UNITS[27]['dialogue']=[1,2,4,13,5,14,11,'r01-thanks']
UNITS[27]['pairs']=[(1,2),(2,4),(13,5),(10,14)]
