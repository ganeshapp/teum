import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/life_course.dart';
import 'package:teum/core/life_modes.dart';
import 'package:teum/core/life_practice.dart';
import 'package:teum/core/packs.dart';

void main() {
  final source = File('assets/data/life_course_v2.json').readAsStringSync();
  final catalogue = jsonDecode(source) as Map<String, dynamic>;
  final original =
      jsonDecode(File('assets/data/life_course.json').readAsStringSync())
          as Map<String, dynamic>;
  final packs = parsePackCatalog(source);
  final practice =
      jsonDecode(
            File(
              'assets/data/life_building_blocks_practice.json',
            ).readAsStringSync(),
          )
          as Map<String, dynamic>;

  test(
    'all new recordings and three modes are usable; bonus metadata is exact',
    () {
      expect(utf8.encode(source).length, lessThan(32000000));
      expect(packs, hasLength(60));
      expect(catalogue['course'], hasLength(60));
      expect(
        packs
            .where((p) => p.id.startsWith('life-'))
            .map((p) => p.json)
            .toList(),
        original['packs'],
      );
      expect(
        (catalogue['course'] as List)
            .where((l) => (l['id'] as String).startsWith('life-'))
            .toList(),
        original['course'],
      );
      for (final pack in packs.where((p) => p.id.startsWith('bb-'))) {
        final lesson = LifeLesson(
          Map<String, dynamic>.from(pack.json['course']),
        );
        expect(lesson.track, LifeTrack.buildingBlocks);
        expect(lesson.durationMs, 1800000);
        expect(lesson.references.length, greaterThan(35));
        expect(lesson.timeline.length, greaterThan(250));
        expect(lesson.json['transferChecks'], hasLength(2));
        final modes = LifePlaybackPlan.availableModes(lesson);
        expect(modes, LifeLessonMode.values);
        for (final mode in modes) {
          final plan = LifePlaybackPlan.forLesson(lesson, mode);
          expect(plan.timeline, isNotEmpty);
          expect(plan.timeline.last['endMs'], plan.durationMs);
          expect(plan.durationMs, greaterThan(60000));
          if (mode != LifeLessonMode.guided) {
            expect(plan.durationMs, lessThan(600000));
            expect(plan.timeline.first['startMs'], 0);
          }
        }
        for (final ref in lesson.references) {
          expect(pack.files, contains(ref['audio']));
        }
        var previousEnd = 900;
        for (final step in lesson.timeline) {
          expect(step['startMs'], closeTo(previousEnd, 1));
          expect(step['speechEndMs'], greaterThan(step['startMs']));
          final gap = (step['endMs'] as int) - (step['speechEndMs'] as int);
          expect(gap, inInclusiveRange(0, 15000));
          if (['prompt', 'respond', 'repeat'].contains(step['role'])) {
            expect(gap, greaterThanOrEqualTo(4500));
          }
          previousEnd = step['endMs'] as int;
        }
        expect(previousEnd, 1800000);
      }
    },
  );

  test(
    'new practice uses its own audio and matching taught transfer patterns',
    () {
      expect(practice['lessons'], hasLength(30));
      final unique = <String>{};
      for (final unit in practice['lessons']) {
        final pack = packs.singleWhere((p) => p.id == unit['lessonId']);
        final lesson = LifeLesson(
          Map<String, dynamic>.from(pack.json['course']),
        );
        final refs = {for (final r in lesson.references) r['id']: r};
        final exercises =
            (unit['exercises'] as List)
                .map((j) => LifeExercise.fromJson(Map<String, dynamic>.from(j)))
                .toList();
        expect(exercises.map((e) => e.kind), [
          'reply',
          'reply',
          'change',
          'change',
        ]);
        for (final e in exercises) {
          expect(unique.add(e.id), isTrue);
          for (final id in [e.sourceRefId, e.answerRefId]) {
            expect(refs, contains(id));
            expect(pack.files, contains(refs[id]!['audio']));
          }
          if (e.kind == 'change') {
            expect(refs[e.verbRefId]!['kind'], 'word');
            expect(pack.files, contains(refs[e.verbRefId]!['audio']));
            final transfer = (lesson.json['transferChecks'] as List)
                .singleWhere((t) => t['answerRefId'] == e.answerRefId);
            expect(refs[e.baseRefId]!['patternId'], transfer['patternId']);
            expect(e.prompt, contains(transfer['lemma']));
            expect(e.prompt, contains(transfer['stem']));
          } else {
            expect(
              e.choices.singleWhere((c) => c.correct).text,
              refs[e.answerRefId]!['en'],
            );
          }
        }
      }
      expect(unique, hasLength(120));
    },
  );
}
