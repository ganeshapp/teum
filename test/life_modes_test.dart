import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/life_course.dart';
import 'package:teum/core/life_modes.dart';

void main() {
  final catalog =
      jsonDecode(File('assets/data/life_course.json').readAsStringSync())
          as Map<String, dynamic>;
  final lessons =
      (catalog['packs'] as List)
          .map((pack) => LifeLesson(Map<String, dynamic>.from(pack['course'])))
          .toList();

  test('all 30 recordings expose complete, distinct rehearsal and review', () {
    expect(lessons, hasLength(30));
    for (final lesson in lessons) {
      expect(
        LifePlaybackPlan.availableModes(lesson),
        LifeLessonMode.values,
        reason: lesson.id,
      );
      final guided = LifePlaybackPlan.forLesson(lesson, LifeLessonMode.guided);
      final rehearsal = LifePlaybackPlan.forLesson(
        lesson,
        LifeLessonMode.rehearsal,
      );
      final review = LifePlaybackPlan.forLesson(lesson, LifeLessonMode.review);
      expect(guided.sourceStartMs, 0);
      expect(guided.durationMs, lesson.durationMs);
      expect(guided.timeline, lesson.timeline);
      expect(rehearsal.sourceEndMs, review.sourceStartMs);
      expect(rehearsal.durationMs, inInclusiveRange(60000, 600000));
      expect(review.durationMs, inInclusiveRange(60000, 600000));
      expect(rehearsal.chapters.map((c) => c['id']), contains('roleplay'));
      expect(review.chapters.map((c) => c['id']), [
        lesson.id == 'life-02' ? 'transfer' : 'recall',
      ]);
      for (final plan in [rehearsal, review]) {
        expect(plan.timeline.first['startMs'], 0);
        expect(plan.timeline.last['endMs'], plan.durationMs);
        expect(plan.timeline.any((s) => s['recall'] == true), isTrue);
        for (final step in plan.timeline) {
          final original = lesson.timeline.singleWhere(
            (source) =>
                source['startMs'] ==
                (step['startMs'] as int) + plan.sourceStartMs,
          );
          expect(step['text'], original['text']);
          expect(
            step['endMs'] - step['speechEndMs'],
            original['endMs'] - original['speechEndMs'],
          );
          expect(
            step['speechEndMs'] - step['startMs'],
            original['speechEndMs'] - original['startMs'],
          );
          expect(step['endMs'], lessThanOrEqualTo(plan.durationMs));
        }
      }
    }
  });

  test('missing chapter metadata never fabricates short lesson modes', () {
    final broken = LifeLesson({...lessons.first.json, 'chapters': []});
    expect(LifePlaybackPlan.availableModes(broken), [LifeLessonMode.guided]);
    expect(
      () => LifePlaybackPlan.forLesson(broken, LifeLessonMode.review),
      throwsFormatException,
    );
    final empty = LifeLesson({...lessons.first.json, 'timeline': []});
    expect(LifePlaybackPlan.availableModes(empty), isEmpty);
  });

  test('a chapter boundary may not cut a model or its thinking pause', () {
    final lesson = lessons.first;
    final moved =
        lesson.chapters
            .map(
              (chapter) => {
                ...chapter,
                if (chapter['id'] == 'recall')
                  'startMs': (chapter['startMs'] as int) + 1,
              },
            )
            .toList();
    final broken = LifeLesson({...lesson.json, 'chapters': moved});
    expect(
      () => LifePlaybackPlan.forLesson(broken, LifeLessonMode.review),
      throwsFormatException,
    );
  });

  test('mode histories never overwrite original guided progress', () {
    final library = LifeLibrary();
    library.progress = {
      'life-01': const LifeProgress(positionMs: 60000, revision: 1),
      'life-01::rehearsal': const LifeProgress(
        positionMs: 25000,
        revision: 1001,
        completed: true,
      ),
      'life-01::review': const LifeProgress(
        positionMs: 10000,
        durationMs: 180000,
        revision: 1001,
      ),
    };
    expect(library.state('life-01').positionMs, 60000);
    expect(library.state('life-01').completed, isFalse);
    expect(
      library.state('life-01', mode: LifeLessonMode.rehearsal).completed,
      isTrue,
    );
    final review = library.state('life-01', mode: LifeLessonMode.review);
    expect(review.resumeAt(LifeLessonMode.review.progressRevision(1)), 8000);
    expect(review.resumeAt(LifeLessonMode.review.progressRevision(2)), 0);
    expect(LifeLessonMode.guided.progressRevision(1), 1);
    expect(LifeLessonMode.guided.progressKey('life-01'), 'life-01');
    expect(LifeLessonMode.fromName('unknown'), LifeLessonMode.guided);
    library.dispose();
  });
}
