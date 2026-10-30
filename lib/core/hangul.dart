class HangulTile {
  final String glyph, sound, example, explanation;
  const HangulTile(this.glyph, this.sound, this.example, this.explanation);
}

class HangulLesson {
  final String title, subtitle, intro;
  final List<HangulTile> tiles;
  final String question;
  final List<String> choices;
  final int answer;
  const HangulLesson(
    this.title,
    this.subtitle,
    this.intro,
    this.tiles,
    this.question,
    this.choices,
    this.answer,
  );
}

const hangulLessons = <HangulLesson>[
  HangulLesson(
    'Meet the building blocks',
    'Your first three sounds',
    'Hangul is an alphabet arranged into little square blocks. Each block is one syllable. Read left to right, then top to bottom.',
    [
      HangulTile(
        'ㅁ',
        'm',
        '무',
        'Two lips together, like “m” in “moon”. This square is a consonant.',
      ),
      HangulTile(
        'ㅜ',
        'u',
        '우',
        'Like “oo” in “moon”. The short stroke points down. This is a vowel.',
      ),
      HangulTile(
        '무',
        'mu',
        '무',
        'Put ㅁ above ㅜ: m + u = mu. You just read the first block of 무신사!',
      ),
    ],
    'Which block says “mu”?',
    ['수', '무', '누'],
    1,
  ),
  HangulLesson(
    'Read your first name',
    '무 + 신 + 사 = Musinsa',
    'You already know what Musinsa means. Today you only need to unlock its letters.',
    [
      HangulTile(
        'ㅅ · ㅣ',
        's + i',
        '시',
        'ㅅ is an s sound; before ㅣ (“ee”), it sounds closer to “sh”. 시 sounds like “she”.',
      ),
      HangulTile(
        '신',
        'sin (shin)',
        '신',
        'ㄴ is n. At the bottom of a block it closes the syllable: 시 + ㄴ = 신.',
      ),
      HangulTile('사', 'sa', '사', 'ㅏ sounds like “ah”. Beside ㅅ, it makes 사.'),
      HangulTile(
        '무신사',
        'mu-sin-sa',
        '무신사',
        'Read each block: 무 · 신 · 사. Three blocks, three syllables. A familiar name, now readable.',
      ),
    ],
    'Which one is Musinsa?',
    ['무신사', '마케팅', '스토어'],
    0,
  ),
  HangulLesson(
    'Vowels, one stroke at a time',
    '아 · 어 · 오 · 우 · 으 · 이',
    'A vowel cannot stand alone in a written block. Put silent ㅇ before it. The circle is silent at the start.',
    [
      HangulTile(
        '아 · 어',
        'a · eo',
        '아 어',
        'ㅏ is “ah”. ㅓ is an open “uh” sound; it is not “oh”. Listen to the difference.',
      ),
      HangulTile(
        '오 · 우',
        'o · u',
        '오 우',
        'ㅗ points up: “oh”. ㅜ points down: “oo”. Round your lips for both.',
      ),
      HangulTile(
        '으 · 이',
        'eu · i',
        '으 이',
        'ㅡ is a close “eu” with unrounded lips. ㅣ is “ee”. English approximations are only a starting guide.',
      ),
    ],
    'Which vowel block says “oo”?',
    ['아', '우', '이'],
    1,
  ),
  HangulLesson(
    'The everyday consonants',
    'ㄱ · ㄴ · ㄷ · ㄹ · ㅂ · ㅎ',
    'Sounds shift slightly with position. Learn the shape and listen to the sample instead of treating English spellings as exact.',
    [
      HangulTile(
        '가 · 나 · 다',
        'ga · na · da',
        '가 나 다',
        'ㄱ is between g and k; ㄴ is n; ㄷ is between d and t.',
      ),
      HangulTile(
        '라 · 바 · 하',
        'ra · ba · ha',
        '라 바 하',
        'ㄹ is a light tap between r and l; ㅂ is between b and p; ㅎ is h.',
      ),
      HangulTile(
        '브랜드',
        'beu-raen-deu',
        '브랜드',
        '“Brand”, a word you already know. 브 uses ㅂ + ㅡ. You will meet the vowel in 랜 next.',
      ),
    ],
    'Which block says “na”?',
    ['가', '나', '다'],
    1,
  ),
  HangulLesson(
    'A little more air',
    'ㅈ · ㅊ · ㅋ · ㅌ · ㅍ',
    'Some consonants have an extra puff of air. Try holding your hand in front of your mouth.',
    [
      HangulTile(
        '자 · 차',
        'ja · cha',
        '자 차',
        'ㅈ is a j-like sound. ㅊ has a stronger puff, like “ch”.',
      ),
      HangulTile(
        '카 · 타 · 파',
        'ka · ta · pa',
        '카 타 파',
        'ㅋ, ㅌ and ㅍ are the airy counterparts of ㄱ, ㄷ and ㅂ.',
      ),
      HangulTile(
        '커피',
        'keo-pi',
        '커피',
        'Coffee! ㅋ + ㅓ, then ㅍ + ㅣ. A familiar loanword made of sounds you know.',
      ),
    ],
    'Which one is “coffee”?',
    ['커피', '파티', '카드'],
    0,
  ),
  HangulLesson(
    'Add a “y”',
    '야 · 여 · 요 · 유',
    'A second short stroke adds a y sound to these vowels.',
    [
      HangulTile(
        '야 · 여',
        'ya · yeo',
        '야 여',
        'ㅏ → ㅑ and ㅓ → ㅕ. Compare 아/야 and 어/여.',
      ),
      HangulTile(
        '요 · 유',
        'yo · yu',
        '요 유',
        'ㅗ → ㅛ and ㅜ → ㅠ. Compare 오/요 and 우/유.',
      ),
      HangulTile(
        '자료',
        'ja-ryo',
        '자료',
        'This workplace word means “materials” or “data”. 자 + 료. Notice the two strokes in ㅛ.',
      ),
    ],
    'Which block says “yo”?',
    ['오', '요', '우'],
    1,
  ),
  HangulLesson(
    'Vowels that team up',
    '애 · 에 · 와 · 워 · 위 · 의',
    'Some vowels combine shapes. Learn the common combinations as units.',
    [
      HangulTile(
        '애 · 에',
        'ae · e',
        '애 에',
        'Both are commonly pronounced close to “eh” in modern Seoul speech. Their spellings still differ.',
      ),
      HangulTile(
        '와 · 워 · 위',
        'wa · wo · wi',
        '와 워 위',
        'ㅗ + ㅏ = ㅘ; ㅜ + ㅓ = ㅝ; ㅜ + ㅣ = ㅟ. Add a w glide.',
      ),
      HangulTile(
        '외 · 왜 · 웨 · 의',
        'oe · wae · we · ui',
        '외 왜 웨 의',
        '외, 왜 and 웨 often sound similar, like “weh”. 의 starts “eu-ee”; as the possessive particle it often sounds “eh”.',
      ),
      HangulTile(
        '예산',
        'ye-san',
        '예산',
        '“Budget”. ㅖ is ye; ㅒ is yae. 예 + 산. A word worth recognizing in your work.',
      ),
    ],
    'Which one is “budget” (ye-san)?',
    ['자료', '예산', '비용'],
    1,
  ),
  HangulLesson(
    'Close the block',
    'Your first batchim',
    'A consonant at the bottom is called batchim. It closes the syllable; do not add a little vowel after it.',
    [
      HangulTile(
        '산 · 삼 · 상',
        'san · sam · sang',
        '산 삼 상',
        'Final ㄴ = n, ㅁ = m, ㅇ = ng. The circle is silent only at the beginning of a block.',
      ),
      HangulTile(
        '국 · 밥 · 옷',
        'guk · bap · ot',
        '국 밥 옷',
        'Final stops are unreleased: close the sound without a puff. ㄱ closes as k, ㅂ as p, and ㅅ here as t.',
      ),
      HangulTile(
        '월',
        'wol',
        '월',
        'Final ㄹ is l. 월 means “month” or “moon” and appears constantly in financial documents.',
      ),
    ],
    'What sound does final ㅇ make?',
    ['Silent', 'ng', 'm'],
    1,
  ),
  HangulLesson(
    'Firm, not louder',
    'ㄲ · ㄸ · ㅃ · ㅆ · ㅉ',
    'Double consonants are tense. Tighten the start of the sound without a big puff of air.',
    [
      HangulTile(
        '가 · 카 · 까',
        'ga · ka · kka',
        '가 카 까',
        'Plain, airy, tense. Listen for the contrast. ㄲ is a firmer onset, not simply a longer k.',
      ),
      HangulTile(
        '따 · 빠 · 싸 · 짜',
        'tta · ppa · ssa · jja',
        '따 빠 싸 짜',
        'The other tense consonants. Tense ㅆ differs from plain ㅅ.',
      ),
      HangulTile(
        '쓰다',
        'sseu-da',
        '쓰다',
        '“To write” or “to use”. ㅆ + ㅡ = 쓰. Keep the vowel unrounded.',
      ),
    ],
    'Which consonant is tense?',
    ['ㄱ', 'ㅋ', 'ㄲ'],
    2,
  ),
  HangulLesson(
    'When blocks connect',
    'Read the spelling, hear the flow',
    'Spelling stays stable, but neighboring sounds influence one another. Your word cards show pronunciation when it differs.',
    [
      HangulTile(
        '한국어 → 한구거',
        'han-gu-geo',
        '한국어',
        'Before a vowel with silent ㅇ, a final consonant often moves into the next syllable. Korean language: 한국어.',
      ),
      HangulTile(
        '합니다 → 함니다',
        'ham-ni-da',
        '합니다',
        'Before ㄴ or ㅁ, a final ㅂ often becomes m, ㄷ becomes n, and ㄱ becomes ng. 합니다 is a common polite ending.',
      ),
      HangulTile(
        '같이 → 가치',
        'ga-chi',
        '같이',
        'Some combinations change further. 같이 (“together”) sounds like 가치. Let repeated listening make these patterns familiar.',
      ),
    ],
    'How is 합니다 pronounced?',
    ['ha-beu-ni-da', 'ham-ni-da', 'ha-mi-ta'],
    1,
  ),
  HangulLesson(
    'The last few pieces',
    'Double finals & a quiet ㅎ',
    'You do not have to memorize every sound rule today. Recognizing these patterns will make real words less surprising.',
    [
      HangulTile(
        '읽다 → 익따',
        'ik-tta',
        '읽다',
        'Two consonants can share the bottom. Before a consonant, only one is usually heard. 읽다 means “to read”.',
      ),
      HangulTile(
        '읽어요 → 일거요',
        'il-geo-yo',
        '읽어요',
        'Before a vowel, a double final can split across blocks. Pronunciation depends on the whole word.',
      ),
      HangulTile(
        '좋다 · 좋아요',
        'jo-ta · jo-a-yo',
        '좋다 좋아요',
        'ㅎ can add air to the next consonant or disappear before a vowel. 좋다 (“good”) becomes 조타; 좋아요 sounds 조아요.',
      ),
    ],
    'What should you use when spelling and sound differ?',
    [
      'Only English letters',
      'The pronunciation note and audio',
      'Guess from the first block',
    ],
    1,
  ),
  HangulLesson(
    'Your work, unlocked',
    'Decode what you already know',
    'You have met the essential building blocks. Now use familiar names and loanwords to make reading more automatic.',
    [
      HangulTile(
        '데이터',
        'de-i-teo',
        '데이터',
        'Data. 데 + 이 + 터. English words take on Korean syllable shapes.',
      ),
      HangulTile(
        '마케팅',
        'ma-ke-ting',
        '마케팅',
        'Marketing. 마 + 케 + 팅. Final ㅇ is ng.',
      ),
      HangulTile(
        '스토어',
        'seu-to-eo',
        '스토어',
        'Store. 스 + 토 + 어. Your decode deck uses 907 familiar words from work—no meaning memorization needed.',
      ),
    ],
    'Which one is “data”?',
    ['마케팅', '스토어', '데이터'],
    2,
  ),
];
