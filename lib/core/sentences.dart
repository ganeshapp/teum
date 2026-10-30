import 'dart:convert';
import 'dart:math' as math;
import 'models.dart';

class WorkSentence {
  final String ko, en, source, register;
  const WorkSentence({
    required this.ko,
    required this.en,
    this.source = '',
    this.register = '',
  });
  String get key => 'sentence:${canonicalKorean(ko)}';
  int get wordCount => ko.trim().split(RegExp(r'\s+')).length;
  bool get short => wordCount <= 8 && ko.length <= 70;
  factory WorkSentence.fromJson(Map<String, dynamic> j) => WorkSentence(
    ko: j['ko'],
    en: j['en'],
    source: j['source'] ?? '',
    register: j['register'] ?? '',
  );
}

class LessonChunk {
  final String ko, en, note;
  const LessonChunk(this.ko, this.en, [this.note = '']);
  factory LessonChunk.fromJson(Map<String, dynamic> j) =>
      LessonChunk(j['ko'], j['en'], j['note'] ?? '');
}

class GuidedLesson {
  final WorkSentence sentence;
  final String title, topic;
  final List<LessonChunk> chunks, words;
  final bool curated;
  const GuidedLesson({
    required this.sentence,
    required this.title,
    required this.topic,
    required this.chunks,
    required this.words,
    this.curated = true,
  });
  String get key => sentence.key;
  factory GuidedLesson.fromJson(Map<String, dynamic> j) => GuidedLesson(
    sentence: WorkSentence.fromJson(j),
    title: j['title'],
    topic: j['topic'],
    chunks: (j['chunks'] as List).map((c) => LessonChunk.fromJson(c)).toList(),
    words: (j['words'] as List).map((c) => LessonChunk.fromJson(c)).toList(),
    curated: j['curated'] != false,
  );
  static List<GuidedLesson> parse(String text) =>
      ((jsonDecode(text) as Map)['lessons'] as List)
          .map((j) => GuidedLesson.fromJson(j))
          .toList();

  /// Longer exports remain reading material. A short sentence can get a basic
  /// repeat ladder without inventing translations for arbitrary fragments.
  factory GuidedLesson.practice(WorkSentence sentence, Dataset dataset) {
    final parts = sentence.ko.split(RegExp(r'(?<=[,.!?。])\s+|\s+'));
    final chunks = <LessonChunk>[];
    for (var i = 0; i < parts.length; i += 2) {
      chunks.add(LessonChunk(parts.skip(i).take(2).join(' '), ''));
    }
    final entries = {
      for (final m in matchText(sentence.ko, dataset.terms))
        m.entry.key: m.entry,
    }.values.where((e) => !e.decode).take(3);
    return GuidedLesson(
      sentence: sentence,
      title: 'From your work',
      topic: 'Practice',
      chunks: chunks,
      words:
          entries
              .map((e) => LessonChunk(e.korean, e.shortMeaning, e.note))
              .toList(),
      curated: false,
    );
  }
}

class LessonStep {
  final String text, language, label, korean, english, lessonKey;
  final int pauseMs;
  final bool repeat, recall;
  const LessonStep({
    required this.text,
    required this.language,
    required this.label,
    this.korean = '',
    this.english = '',
    required this.lessonKey,
    this.pauseMs = 700,
    this.repeat = false,
    this.recall = false,
  });
  Map<String, dynamic> toJson() => {
    'text': text,
    'language': language,
    'label': label,
    'korean': korean,
    'english': english,
    'lessonKey': lessonKey,
    'pauseMs': pauseMs,
    'repeat': repeat,
    'recall': recall,
  };
}

int responsePause(String korean, {bool extraTime = false}) {
  final syllables =
      korean.runes.where((r) => r >= 0xac00 && r <= 0xd7a3).length;
  final latinWords = RegExp(r'[a-zA-Z]+').allMatches(korean).length;
  final seconds = (2.5 + syllables / 4.0 + latinWords / 2.5).clamp(4.0, 90.0);
  return (seconds * (extraTime ? 1.6 : 1.0) * 1000).round();
}

List<LessonStep> buildGuidedSteps(
  List<GuidedLesson> lessons, {
  bool extraTime = false,
  bool spokenGuidance = false,
}) {
  final result = <LessonStep>[];
  for (final lesson in lessons) {
    final key = lesson.key, s = lesson.sentence;
    void english(
      String text,
      String label, {
      int pause = 700,
      bool recall = false,
      String? target,
    }) => result.add(
      LessonStep(
        text: text,
        language: 'en',
        label: label,
        korean: recall ? '' : target ?? s.ko,
        english: recall ? s.en : text,
        lessonKey: key,
        pauseMs: pause,
        recall: recall,
      ),
    );
    void korean(
      String text,
      String meaning,
      String label, {
      bool repeat = true,
    }) => result.add(
      LessonStep(
        text: text,
        language: 'ko',
        label: label,
        korean: text,
        english: meaning,
        lessonKey: key,
        pauseMs: repeat ? responsePause(text, extraTime: extraTime) : 1000,
        repeat: repeat,
      ),
    );
    if (spokenGuidance) {
      english('Listen to the whole sentence.', 'Listen first');
    }
    korean(s.ko, s.en, 'The whole sentence', repeat: false);
    english(s.en, 'What it means', pause: 1200);
    if (spokenGuidance) {
      english(
        'Let’s take it in small pieces. Listen, then repeat.',
        'Build it together',
      );
    }
    for (final word in lesson.words.take(3)) {
      english(word.en, 'A useful word', target: word.ko);
      korean(word.ko, word.en, 'Say this word');
    }
    // Teach each meaningful chunk, then build from the end in Korean word order.
    for (final chunk in lesson.chunks) {
      if (chunk.en.isNotEmpty) {
        english(chunk.en, 'Understand this part', target: chunk.ko);
      }
      korean(chunk.ko, chunk.en, 'Say this part');
    }
    if (lesson.chunks.length > 1) {
      if (spokenGuidance) {
        english('Now put the pieces together.', 'Build the sentence');
      }
      for (
        var count = math.min(2, lesson.chunks.length);
        count < lesson.chunks.length;
        count++
      ) {
        final joined = lesson.chunks
            .skip(lesson.chunks.length - count)
            .map((c) => c.ko)
            .join(' ');
        korean(joined, '', 'A little more');
      }
    }
    korean(s.ko, s.en, 'The whole sentence');
    english(
      spokenGuidance ? 'Now try it yourself. ${s.en}' : s.en,
      'Your turn from English',
      pause: responsePause(s.ko, extraTime: extraTime) + 2000,
      recall: true,
    );
    korean(s.ko, s.en, 'Listen and compare');
    if (spokenGuidance) {
      english(
        'Good. Let that settle for a moment.',
        'A little breathing room',
        pause: 1800,
      );
    }
  }
  if (lessons.length > 1) {
    for (final lesson in lessons) {
      final s = lesson.sentence;
      result.add(
        LessonStep(
          text: spokenGuidance ? 'One more time, from memory. ${s.en}' : s.en,
          language: 'en',
          label: 'A little later: recall',
          english: s.en,
          lessonKey: lesson.key,
          pauseMs: responsePause(s.ko, extraTime: extraTime) + 2000,
          recall: true,
        ),
      );
      result.add(
        LessonStep(
          text: s.ko,
          language: 'ko',
          label: 'Listen and compare',
          korean: s.ko,
          english: s.en,
          lessonKey: lesson.key,
          pauseMs: responsePause(s.ko, extraTime: extraTime),
          repeat: true,
        ),
      );
    }
  }
  return result;
}

class WordHelp {
  final String surface, meaning, note;
  final Entry? entry;
  const WordHelp(this.surface, this.meaning, this.note, [this.entry]);
}

WordHelp explainWord(String token, Dataset dataset, {GuidedLesson? lesson}) {
  final clean = token.replaceAll(RegExp(r'[.,!?~:;()“”"\[\]]'), '');
  // Authored inflected forms take precedence over mechanical dictionary matches.
  for (final gloss in lesson?.words ?? <LessonChunk>[]) {
    if (clean == gloss.ko ||
        clean == gloss.ko.replaceAll(RegExp(r'[.!?]'), '')) {
      return WordHelp(token, gloss.en, gloss.note);
    }
  }
  final exact = dataset.terms.where((e) => e.korean == clean);
  if (exact.isNotEmpty) {
    final e = exact.first;
    return WordHelp(token, e.meaning, e.note, e);
  }
  const particles = {
    '까지': '까지 marks an endpoint: until / as far as / by a deadline.',
    '에서': '에서 marks where an action happens, or where it starts.',
    '에게': '에게 marks the recipient: to someone.',
    '으로': '으로 can mean by, with, toward, or as.',
    '은': '은 marks the topic: “as for …”.',
    '는': '는 marks the topic: “as for …”.',
    '이': '이 marks the grammatical subject.',
    '가': '가 marks the grammatical subject.',
    '을': '을 marks the object of the action.',
    '를': '를 marks the object of the action.',
    '에': '에 can mark a time, destination or location.',
    '로': '로 can mean by, with, toward, or in a language.',
    '도': '도 means also / too.',
    '의': '의 links nouns, often like “of” or possessive ’s.',
    '만': '만 means only.',
  };
  for (final p in particles.entries) {
    if (clean.length > p.key.length && clean.endsWith(p.key)) {
      final stem = clean.substring(0, clean.length - p.key.length);
      final match = dataset.terms.where((e) => e.korean == stem);
      if (match.isNotEmpty) {
        final e = match.first;
        return WordHelp(
          token,
          '${e.korean} · ${e.shortMeaning}',
          '${p.value}\n\n${e.note}',
          e,
        );
      }
    }
  }
  // Only whole prefixes, with an explicit limit: no claim to full morphology.
  final matches =
      dataset.terms
          .where((e) => e.korean.length >= 2 && clean.startsWith(e.korean))
          .toList()
        ..sort((a, b) => b.korean.length.compareTo(a.korean.length));
  if (matches.isNotEmpty) {
    final e = matches.first;
    return WordHelp(
      token,
      '${e.korean} · ${e.shortMeaning}',
      'This word contains ${e.korean}. The complete ending is not explained in this dictionary.\n\n${e.note}',
      e,
    );
  }
  for (final chunk in lesson?.chunks ?? <LessonChunk>[]) {
    if (chunk.ko.split(' ').contains(token) && chunk.en.isNotEmpty) {
      return WordHelp(
        token,
        chunk.en,
        'Meaning of the full phrase: ${chunk.ko}',
      );
    }
  }
  return WordHelp(
    token,
    'Listen to this word',
    'No reliable word gloss is available yet. Use the full sentence translation for context.',
  );
}
