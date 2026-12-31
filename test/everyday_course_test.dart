import 'dart:convert';
import 'dart:io';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/life_course.dart';
import 'package:teum/core/life_modes.dart';
import 'package:teum/core/life_practice.dart';
import 'package:teum/core/packs.dart';
import 'package:teum/core/storage.dart';

class _OfflineStore extends LocalStore {
  @override
  Future<String?> read(String name) async => null;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test(
    'the bundled V3 catalogue keeps all earlier downloads and notes',
    () async {
      final text = await rootBundle.loadString(lifeCatalogAsset);
      expect(utf8.encode(text).length, lessThanOrEqualTo(32000000));
      final json = jsonDecode(text) as Map;
      final packs = parsePackCatalogMap(json);
      expect(packs, hasLength(90));
      final previous = jsonDecode(
        File('assets/data/life_course_v2.json').readAsStringSync(),
      );
      for (final field in ['course', 'packs']) {
        final entries = {for (final entry in json[field]) entry['id']: entry};
        expect(entries, hasLength(90));
        for (final entry in previous[field]) {
          expect(entries[entry['id']], entry, reason: entry['id']);
        }
      }
    },
  );

  test(
    'all 30 V3 recordings have three modes, searchable notes and practice',
    () async {
      final packs = parsePackCatalog(
        await rootBundle.loadString(lifeCatalogAsset),
      );
      final practice = LifePracticeLibrary(store: _OfflineStore());
      addTearDown(practice.dispose);
      await practice.initialize();
      expect(practice.error, isEmpty);
      expect(practice.lessons.keys.toSet(), packs.map((p) => p.id).toSet());
      final titles = <String>{};
      for (var number = 1; number <= 30; number++) {
        final id = 'v3-${number.toString().padLeft(2, '0')}';
        final pack = packs.singleWhere((p) => p.id == id);
        final lesson = LifeLesson(
          Map<String, dynamic>.from(pack.json['course']),
        );
        expect(lesson.track, LifeTrack.everyday);
        expect(lesson.number, number);
        expect(lesson.json['track'], lesson.track.id);
        expect(titles.add(lesson.title), isTrue, reason: id);
        expect(lesson.durationMs, closeTo(1800000, 1000), reason: id);
        final plans = LifePlaybackPlan.availablePlans(lesson);
        expect(plans.keys, LifeLessonMode.values, reason: id);
        for (final plan in plans.values) {
          expect(plan.timeline.last['endMs'], plan.durationMs, reason: id);
          expect(plan.chapters, isNotEmpty);
        }
        expect(
          plans[LifeLessonMode.rehearsal]!.sourceEndMs,
          plans[LifeLessonMode.review]!.sourceStartMs,
        );
        if (number > 1) expect(lesson.reviewLessons, isNotEmpty, reason: id);
        expect(lesson.grammar, isNotEmpty, reason: id);
        final refs = {for (final r in lesson.references) r['id']: r};
        expect(
          refs.values.map((r) => r['kind']),
          containsAll(['sentence', 'word']),
        );
        for (final ref in refs.values) {
          expect(pack.files, contains(ref['audio']), reason: id);
          expect(ref['ko'], isNotEmpty);
          expect(ref['en'], isNotEmpty);
          if (ref['reviewLesson'] != null) {
            expect(
              lesson.reviewLessons,
              contains(lesson.reviewSource(ref)),
              reason: id,
            );
          }
        }
        final exercises = practice.lessons[id]!;
        expect(exercises.map((e) => e.kind), [
          'reply',
          'reply',
          'change',
          'change',
        ]);
        if (number > 1) {
          expect(exercises.last.answerRefId, 'bridge', reason: id);
          expect(lesson.reviewSource(refs['bridge']!), isNotNull, reason: id);
        }
        for (final e in exercises) {
          for (final refId in [
            e.sourceRefId,
            e.answerRefId,
            if (e.verbRefId.isNotEmpty) e.verbRefId,
          ]) {
            expect(refs, contains(refId), reason: e.id);
          }
          final answer = refs[e.answerRefId]!;
          expect(answer['kind'], 'sentence');
          for (final hint in e.hints) {
            expect(
              hint.text,
              isNot(contains(answer['ko'] as String)),
              reason: e.id,
            );
          }
          if (e.kind == 'reply') {
            expect(e.choices.singleWhere((c) => c.correct).text, answer['en']);
          } else {
            expect(refs[e.baseRefId]!['ko'], isNot(answer['ko']), reason: e.id);
          }
        }
      }
    },
  );
}
