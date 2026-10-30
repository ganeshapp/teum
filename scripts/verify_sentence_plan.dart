import 'dart:convert';
import 'dart:io';
import 'package:teum/core/models.dart';
import 'package:teum/core/neural_voice.dart';
import 'package:teum/core/pack_manifest.dart';
import 'package:teum/core/sentences.dart';

void main(List<String> args) {
  final plan =
      jsonDecode(
            File('artifacts/sentence-library/plan.json').readAsStringSync(),
          )
          as Map;
  final jobs = plan['jobs'] as Map;
  final dataset = Dataset.parse(
    File('assets/data/musinsa_korean_dataset.json').readAsStringSync(),
  );
  final source = {for (final s in dataset.sentences) s.key: s};
  final seen = <String>{};
  var practice = 0, curated = 0;
  String spaces(String s) => s.trim().replaceAll(RegExp(r'\s+'), ' ');
  void require(bool condition, String message) {
    if (!condition) throw StateError(message);
  }

  for (final p in plan['packs'] as List) {
    final lessons =
        (p['lessons'] as List)
            .map((j) => GuidedLesson.fromJson(Map<String, dynamic>.from(j)))
            .toList();
    final keys = (p['keys'] as List).cast<String>().toSet();
    require(
      lessons.isNotEmpty && lessons.length <= 25,
      '${p['id']}: pack size',
    );
    for (final l in lessons) {
      require(seen.add(l.key), '${p['id']}: duplicate ${l.key}');
      require(
        spaces(l.chunks.map((c) => c.ko).join(' ')) == spaces(l.sentence.ko),
        '${p['id']}: chunks lost source text',
      );
      require(
        l.chunks.every((c) => RegExp(r'[가-힣a-zA-Z0-9]').hasMatch(c.ko)),
        '${p['id']}: unpronounceable chunk',
      );
      if (l.curated) curated++;
      if (l.sentence.source == 'practice') {
        practice++;
      } else {
        require(
          source[l.key]?.en == l.sentence.en,
          '${p['id']}: translation changed',
        );
        require(
          source[l.key]?.ko == l.sentence.ko,
          '${p['id']}: Korean changed',
        );
      }
    }
    for (final coaching in [false, true]) {
      for (final s in buildGuidedSteps(lessons, spokenGuidance: coaching)) {
        final key = clipKey(s.text, s.language, 0, s.language == 'en' ? 1 : .9);
        require(
          keys.contains(key) && jobs.containsKey(key),
          '${p['id']}: missing step recording for ${s.label}',
        );
      }
    }
  }
  require(source.keys.every(seen.contains), 'Source sentences missing');
  require(
    seen.length == source.length + 1 && practice == 1,
    'Unexpected extra lessons',
  );
  require(curated == 25, 'Start here should retain the 25 authored lessons');
  for (final j in jobs.values) {
    for (final part in j['parts'] ?? []) {
      require(
        jobs.containsKey(part) && !jobs[part].containsKey('parts'),
        'Composite dependency is missing or nested',
      );
    }
  }
  stdout.writeln(
    'Verified ${seen.length} unique lessons across ${(plan['packs'] as List).length} packs; '
    'all original text, translations, and quiet/coached steps are covered.',
  );
  if (args.isNotEmpty) {
    final published = parsePackCatalog(File(args.single).readAsStringSync());
    for (final pack in published.where((p) => !p.isVoice)) {
      for (final coaching in [false, true]) {
        for (final step in buildGuidedSteps(
          pack.lessons,
          spokenGuidance: coaching,
        )) {
          require(
            pack.containsClip(
              clipKey(
                step.text,
                step.language,
                0,
                step.language == 'en' ? 1 : .9,
              ),
            ),
            '${pack.id}: published pack is missing a lesson recording',
          );
        }
      }
    }
    stdout.writeln(
      'Published catalogue accepted: '
      '${published.fold<int>(0, (n, p) => n + p.lessons.length)} lessons; '
      'quiet and coached sessions are self-contained.',
    );
  }
}
