import 'dart:convert';
import 'dart:io';
import 'package:teum/core/models.dart';
import 'package:teum/core/neural_voice.dart';
import 'package:teum/core/sentences.dart';

// Build a complete, deterministic inventory. Source sentences/translations and
// stable sentence keys stay intact; only teaching chunks and display titles are added.
void main() {
  final dataset = Dataset.parse(
    File('assets/data/musinsa_korean_dataset.json').readAsStringSync(),
  );
  final starterJson =
      (jsonDecode(File('assets/data/guided_lessons.json').readAsStringSync())
              as Map)['lessons']
          as List;
  final starters = starterJson.map((j) => GuidedLesson.fromJson(j)).toList();
  final existing = starters.map((l) => l.key).toSet();
  final originalOrder = {
    for (var i = 0; i < dataset.sentences.length; i++)
      dataset.sentences[i].key: i,
  };
  const sources = [
    'slack-dm',
    'slack-channel',
    'gmail',
    'drive-doc',
    'drive-deck',
    'drive-sheet',
  ];
  final rest =
      dataset.sentences.where((s) => !existing.contains(s.key)).toList()
        ..sort((a, b) {
          int level(WorkSentence s) =>
              s.short
                  ? 0
                  : s.ko.length <= 100
                  ? 1
                  : 2;
          final length = level(a).compareTo(level(b));
          if (length != 0) return length;
          final source = sources
              .indexOf(a.source)
              .compareTo(sources.indexOf(b.source));
          return source != 0
              ? source
              : originalOrder[a.key]!.compareTo(originalOrder[b.key]!);
        });
  final stop = {
    '하다',
    '있다',
    '없다',
    '되다',
    '주다',
    '드리다',
    '및',
    '등',
    '것',
    '수',
    '때',
    '관련',
    '경우',
    '대해',
    '통해',
  };
  List<LessonChunk> chunks(String text) {
    // Boundaries favor punctuation, particles, and connective endings; retain
    // every original character/token rather than inventing phrase translations.
    final tokens = text.trim().split(RegExp(r'\s+'));
    final result = <LessonChunk>[];
    var group = <String>[];
    var depth = 0;
    for (var i = 0; i < tokens.length; i++) {
      final t = tokens[i];
      group.add(t);
      depth += '('.allMatches(t).length - ')'.allMatches(t).length;
      final boundary = RegExp(
        r'(?:[,.!?;:]|에서|에게|까지|으로|에는|에서는|하며|하면|지만|하고|하여|이며|되어|므로)$',
      ).hasMatch(t);
      if (i == tokens.length - 1 ||
          (depth <= 0 &&
              (group.length >= 3 || (group.length >= 2 && boundary)) &&
              RegExp(r'[가-힣a-zA-Z0-9]').hasMatch(group.join(' ')))) {
        result.add(LessonChunk(group.join(' '), ''));
        group = [];
      }
    }
    if (result.length > 1 &&
        (result.last.ko.length < 3 ||
            !RegExp(r'[가-힣a-zA-Z0-9]').hasMatch(result.last.ko))) {
      final last = result.removeLast(), previous = result.removeLast();
      result.add(LessonChunk('${previous.ko} ${last.ko}', ''));
    }
    return result;
  }

  Map<String, dynamic> make(WorkSentence s) {
    final matched =
        {for (final m in matchText(s.ko, dataset.terms)) m.entry.key: m.entry}
            .values
            .where(
              (e) =>
                  !e.decode &&
                  e.korean.length >= 2 &&
                  !stop.contains(e.korean) &&
                  e.meaning.isNotEmpty,
            )
            .toList()
          ..sort((a, b) => b.frequency.compareTo(a.frequency));
    final parts = chunks(s.ko);
    final title =
        s.en.length <= 65 ? s.en : '${s.en.substring(0, 62).trimRight()}…';
    return {
      'ko': s.ko,
      'en': s.en,
      'source': s.source,
      'register': s.register,
      'title': title,
      'topic': s.short ? 'Short work sentences' : 'Work sentences',
      'curated': false,
      'chunks': [
        for (final c in parts) {'ko': c.ko, 'en': c.en},
      ],
      'words': [
        for (final e in matched.take(2))
          {'ko': e.korean, 'en': e.shortMeaning, 'note': e.note},
      ],
    };
  }

  final lessonJson = [...starterJson, ...rest.map(make)];
  final jobs = <String, Map<String, dynamic>>{};
  String speech(String text, String language) {
    final speed = language == 'en' ? 1.0 : .9;
    final key = clipKey(text, language, 0, speed);
    // Natural full-sentence/phrase recordings take precedence over a composite.
    jobs[key] = {'text': text, 'language': language, 'speed': speed};
    return key;
  }

  final packs = <Map<String, dynamic>>[];
  for (var start = 0; start < lessonJson.length; start += 25) {
    final json = lessonJson.skip(start).take(25).toList();
    final lessons = json.map((j) => GuidedLesson.fromJson(j)).toList();
    final steps = buildGuidedSteps(lessons, spokenGuidance: true);
    final keys = <String>{};
    final composite = <String, List<String>>{};
    for (final lesson in lessons) {
      // Reuse recorded English meaning after a separately spoken recall cue.
      final meaning = speech(lesson.sentence.en, 'en');
      for (final cue in [
        'Now try it yourself.',
        'One more time, from memory.',
      ]) {
        final text = '$cue ${lesson.sentence.en}';
        composite[clipKey(text, 'en', 0, 1)] = [speech(cue, 'en'), meaning];
      }
      final parts = [for (final c in lesson.chunks) speech(c.ko, 'ko')];
      for (var count = 2; count < parts.length; count++) {
        final text = lesson.chunks
            .skip(parts.length - count)
            .map((c) => c.ko)
            .join(' ');
        composite[clipKey(text, 'ko', 0, .9)] =
            parts.skip(parts.length - count).toList();
      }
    }
    for (final step in steps) {
      final key = clipKey(
        step.text,
        step.language,
        0,
        step.language == 'en' ? 1 : .9,
      );
      keys.add(key);
      if (composite.containsKey(key) && !jobs.containsKey(key)) {
        jobs[key] = {
          'text': step.text,
          'language': step.language,
          'speed': step.language == 'en' ? 1.0 : .9,
          'parts': composite[key],
        };
      } else if (!composite.containsKey(key)) {
        speech(step.text, step.language);
      }
    }
    final number = start ~/ 25 + 1;
    packs.add({
      'id': 'work-${number.toString().padLeft(3, '0')}',
      'title':
          number == 1
              ? 'First little conversations'
              : 'Work sentences ${number.toString().padLeft(3, '0')}',
      'description':
          number == 1
              ? 'Requests, updates, and everyday moments at work.'
              : 'Sentences ${start + 1}–${start + json.length} · ${lessons.every((l) => l.sentence.short) ? 'Short thoughts' : 'Longer thoughts'} · ${lessons.map((l) => l.sentence.source.replaceAll('drive-', '').replaceAll('slack-', 'Slack ')).toSet().join(', ')}',
      'lessons': json,
      'keys': keys.toList()..sort(),
    });
  }
  final output = Directory('artifacts/sentence-library')
    ..createSync(recursive: true);
  File(
    '${output.path}/plan.json',
  ).writeAsStringSync(jsonEncode({'packs': packs, 'jobs': jobs}));
  stdout.writeln(
    jsonEncode({
      'lessons': lessonJson.length,
      'packs': packs.length,
      'speechClips': jobs.values.where((j) => !j.containsKey('parts')).length,
      'assembledClips': jobs.values.where((j) => j.containsKey('parts')).length,
      'speechCharacters': jobs.values
          .where((j) => !j.containsKey('parts'))
          .fold<int>(0, (n, j) => n + (j['text'] as String).length),
    }),
  );
}
