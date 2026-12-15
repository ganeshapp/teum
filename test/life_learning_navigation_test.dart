import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/audio.dart';
import 'package:teum/core/life_course.dart';
import 'package:teum/core/life_modes.dart';
import 'package:teum/core/packs.dart';
import 'package:teum/screens/life_course.dart';
import 'package:teum/screens/life_practice.dart';
import 'package:teum/screens/visual_scenes.dart';
import 'package:teum/ui/design.dart';

final _catalog = File('assets/data/life_course.json').readAsStringSync();

class _InstalledLessons extends PackStore {
  _InstalledLessons() {
    catalog = parsePackCatalog(_catalog);
    root = '/test/life';
    for (final pack in catalog) {
      installed[pack.id] = pack;
    }
  }
  @override
  Future<void> initialize() async {}
}

class _LessonLibrary extends LifeLibrary {
  _LessonLibrary()
    : super(packs: _InstalledLessons(), source: () async => _catalog);
  @override
  Future<void> refreshProgress() async {}
}

class _LearningAudio extends OfflineAudio {
  _LearningAudio(LifeLibrary library) : super(life: library);
  final starts = <({String lessonId, LifeLessonMode mode, int? fromMs})>[];
  final commands = <String>[];
  final seeks = <int>[];
  @override
  Future<void> startCourse(
    LifeLesson lesson, {
    int? fromMs,
    LifeLessonMode mode = LifeLessonMode.guided,
  }) async {
    starts.add((lessonId: lesson.id, mode: mode, fromMs: fromMs));
  }

  @override
  Future<void> command(String name) async {
    commands.add(name);
    if (name == 'pause') playing = false;
    notifyListeners();
  }

  @override
  Future<void> seekTo(int milliseconds) async => seeks.add(milliseconds);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    await (FontLoader('Manrope')
      ..addFont(rootBundle.load('assets/fonts/Manrope-400.ttf'))).load();
    await (FontLoader('NotoSansKR')
      ..addFont(rootBundle.load('assets/fonts/NotoSansKR-400.ttf'))).load();
  });

  Future<(_LearningAudio, LifeLesson)> setup() async {
    final library = _LessonLibrary();
    await library.initialize();
    final lesson = library.lessons[3];
    for (final (mode, position) in [
      (LifeLessonMode.guided, 600000),
      (LifeLessonMode.rehearsal, 12000),
      (LifeLessonMode.review, 20000),
    ]) {
      library.progress[mode.progressKey(lesson.id)] = LifeProgress(
        positionMs: position,
        durationMs: LifePlaybackPlan.forLesson(lesson, mode).durationMs,
        revision: mode.progressRevision(1),
      );
    }
    final audio = _LearningAudio(library);
    addTearDown(audio.dispose);
    return (audio, lesson);
  }

  Future<void> showLesson(
    WidgetTester tester,
    _LearningAudio audio,
    LifeLesson lesson, {
    double textScale = 1,
  }) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await tester.pumpWidget(
      MaterialApp(
        theme: appTheme(),
        builder:
            (context, child) => MediaQuery(
              data: MediaQuery.of(
                context,
              ).copyWith(textScaler: TextScaler.linear(textScale)),
              child: child!,
            ),
        home: LifeLessonScreen(audio: audio, lesson: lesson),
      ),
    );
    await tester.pumpAndSettle();
  }

  testWidgets(
    'three sessions show their own duration and resume bookmark at 200% text',
    (tester) async {
      final (audio, lesson) = await setup();
      final guided = audio.life.state(lesson.id);
      await showLesson(tester, audio, lesson, textScale: 2);
      for (final mode in LifeLessonMode.values) {
        await revealInLesson(tester, find.text(mode.label));
        await tester.tap(find.text(mode.label));
        await tester.pumpAndSettle();
        final state = audio.life.state(lesson.id, mode: mode);
        final duration = LifePlaybackPlan.forLesson(lesson, mode).durationMs;
        final progress = find.text(
          '${lifeTime(state.positionMs)} / ${lifeTime(duration)}',
        );
        await revealInLesson(tester, progress);
        expect(progress, findsOneWidget);
        final resume = find.text('Resume at ${lifeTime(state.positionMs)}');
        await revealInLesson(tester, resume);
        await tester.tap(resume);
        await tester.pumpAndSettle();
        expect(audio.starts.last, (
          lessonId: lesson.id,
          mode: mode,
          fromMs: null,
        ));
        expect(identical(audio.life.state(lesson.id), guided), isTrue);
        expect(audio.life.state(lesson.id).completed, isFalse);
        expect(tester.takeException(), isNull);
      }
      expect(audio.starts.map((s) => s.mode), LifeLessonMode.values);
      await tester.pumpWidget(const SizedBox());
    },
  );

  testWidgets(
    'switching from a playing lesson pauses it and chapters use rehearsal offsets',
    (tester) async {
      final (audio, lesson) = await setup();
      audio.courseId = lesson.id;
      audio.courseMode = LifeLessonMode.guided;
      audio.active = true;
      audio.playing = true;
      audio.positionMs = 650000;
      await showLesson(tester, audio, lesson);
      await revealInLesson(tester, find.text('Conversation rehearsal'));
      await tester.tap(find.text('Conversation rehearsal'));
      await tester.pumpAndSettle();
      expect(audio.commands, ['pause']);
      expect(find.byTooltip('Resume lesson'), findsNothing);
      final plan = LifePlaybackPlan.forLesson(lesson, LifeLessonMode.rehearsal);
      final chapter = plan.chapters.last;
      final title = find.text(chapter['title']);
      await revealInLesson(tester, title);
      await tester.tap(title);
      await tester.pumpAndSettle();
      expect(audio.starts.single, (
        lessonId: lesson.id,
        mode: LifeLessonMode.rehearsal,
        fromMs: chapter['startMs'] as int,
      ));
      expect(
        audio.seeks,
        isEmpty,
        reason: 'The paused guided player is a different mode.',
      );
      expect(audio.life.state(lesson.id).positionMs, 600000);
      expect(audio.life.state(lesson.id).completed, isFalse);
      expect(tester.takeException(), isNull);
      await tester.pumpWidget(const SizedBox());
    },
  );

  testWidgets(
    'lesson practice opens both exercise kinds and related visual scenes',
    (tester) async {
      final (audio, lesson) = await setup();
      final guided = audio.life.state(lesson.id);
      await showLesson(tester, audio, lesson, textScale: 2);
      await revealInLesson(tester, find.text('Put it into practice'));
      await tester.tap(find.text('Put it into practice'));
      await tester.pumpAndSettle();
      expect(
        tester
            .widget<ChoiceChip>(find.widgetWithText(ChoiceChip, 'Practise'))
            .selected,
        isTrue,
      );
      expect(
        tester
            .state<ScrollableState>(
              find
                  .descendant(
                    of: find.byType(ListView),
                    matching: find.byType(Scrollable),
                  )
                  .first,
            )
            .position
            .pixels,
        0,
        reason:
            'Entering practice starts at its introduction, not the old scroll offset.',
      );
      for (final (label, kind) in [
        ('Understand the reply', 'reply'),
        ('Change one thing', 'change'),
      ]) {
        await revealInLesson(tester, find.text(label));
        await tester.tap(find.text(label));
        await tester.pump();
        await tester.pump(const Duration(milliseconds: 400));
        final screen = tester.widget<LifePracticeScreen>(
          find.byType(LifePracticeScreen),
        );
        expect(screen.kind, kind);
        expect(screen.lesson.id, lesson.id);
        expect(identical(screen.audio, audio), isTrue);
        expect(tester.takeException(), isNull);
        await tester.pageBack();
        await tester.pumpAndSettle();
      }
      await revealInLesson(tester, find.text('Visual lessons'));
      await tester.tap(find.text('Visual lessons'));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 400));
      final scenes = tester.widget<VisualScenesScreen>(
        find.byType(VisualScenesScreen),
      );
      expect(scenes.lessonId, lesson.id);
      expect(identical(scenes.audio, audio), isTrue);
      expect(identical(audio.life.state(lesson.id), guided), isTrue);
      expect(audio.life.state(lesson.id).completed, isFalse);
      expect(tester.takeException(), isNull);
      await tester.pumpWidget(const SizedBox());
    },
  );

  testWidgets(
    'the course shelf opens illustrated vocabulary independently of a lesson',
    (tester) async {
      final (audio, _) = await setup();
      await tester.pumpWidget(
        MaterialApp(theme: appTheme(), home: LifeCourseScreen(audio: audio)),
      );
      await tester.pumpAndSettle();
      await revealInLesson(tester, find.text('Visual lessons'));
      await tester.tap(find.text('Visual lessons'));
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 400));
      expect(
        tester
            .widget<VisualScenesScreen>(find.byType(VisualScenesScreen))
            .lessonId,
        isNull,
      );
      expect(audio.starts, isEmpty);
      expect(tester.takeException(), isNull);
      await tester.pumpWidget(const SizedBox());
    },
  );
}

Future<void> revealInLesson(WidgetTester tester, Finder target) async {
  final scrollable =
      find
          .descendant(
            of: find.byType(ListView).first,
            matching: find.byType(Scrollable),
          )
          .first;
  // Return to the start before searching, since changing session can retain a
  // previous position and the lazily built target may be above the viewport.
  tester.state<ScrollableState>(scrollable).position.jumpTo(0);
  await tester.pumpAndSettle();
  await tester.scrollUntilVisible(target, 180, scrollable: scrollable);
  await tester.ensureVisible(target);
  await tester.pumpAndSettle();
}
