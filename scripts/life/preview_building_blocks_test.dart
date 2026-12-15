// Manual, rerunnable UI preview. Uses the current bundled catalogue and practice.
// flutter test scripts/life/preview_building_blocks_test.dart
// Optional: --dart-define=TEUM_PREVIEW_LESSON=bb-20
// Writes phone-width PNGs and a source manifest under artifacts/building-blocks/ui.
import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;
import 'package:crypto/crypto.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/audio.dart';
import 'package:teum/core/life_course.dart';
import 'package:teum/core/life_practice.dart';
import 'package:teum/core/packs.dart';
import 'package:teum/core/storage.dart';
import 'package:teum/screens/life_course.dart';
import 'package:teum/screens/life_practice.dart';
import 'package:teum/ui/design.dart';

const previewLessonId = String.fromEnvironment(
  'TEUM_PREVIEW_LESSON',
  defaultValue: 'bb-01',
);
final catalogueFile = File('assets/data/life_course_v2.json');
final practiceFile = File('assets/data/life_building_blocks_practice.json');

class _PreviewShelf extends PackStore {
  _PreviewShelf(String source) {
    catalog = parsePackCatalog(source);
    root = Directory('artifacts/building-blocks/lessons').absolute.path;
    // Represent one downloaded lesson, backed by its actual staged files.
    final pack = catalog.singleWhere((p) => p.id == previewLessonId);
    if (Directory('$root/${pack.id}-r${pack.revision}').existsSync()) {
      installed[pack.id] = pack;
    }
  }
  @override
  Future<void> initialize() async {}
}

class _PreviewLibrary extends LifeLibrary {
  _PreviewLibrary(String source)
    : super(packs: _PreviewShelf(source), source: () async => source);
  @override
  Future<void> refreshProgress() async {}
  @override
  String? file(String id, String relative) {
    final pack = packs.installed[id];
    if (pack == null || !pack.files.containsKey(relative)) return null;
    final file = File('${packs.root}/$id-r${pack.revision}/$relative');
    return file.existsSync() ? file.path : null;
  }
}

class _PreviewAudio extends OfflineAudio {
  _PreviewAudio(LifeLibrary library) : super(life: library);
  final heard = <String>[];
  @override
  bool get supported => true;
  @override
  Future<void> playReference(String path) async => heard.add(path);
}

class _PreviewStore extends LocalStore {
  final values = <String, String>{};
  @override
  Future<String?> read(String key) async => values[key];
  @override
  Future<void> write(String key, String value) async => values[key] = value;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  testWidgets('Render current course and new-verb practice at phone width', (
    tester,
  ) async {
    for (final (family, weights) in [
      ('Manrope', [400, 500, 600, 700, 800]),
      ('NotoSansKR', [400, 600, 700]),
    ]) {
      final loader = FontLoader(family);
      for (final weight in weights) {
        loader.addFont(rootBundle.load('assets/fonts/$family-$weight.ttf'));
      }
      await loader.load();
    }
    await (FontLoader('MaterialIcons')
      ..addFont(rootBundle.load('fonts/MaterialIcons-Regular.otf'))).load();
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final library = _PreviewLibrary(catalogueFile.readAsStringSync());
    await library.initialize();
    final lesson = library.lessons.singleWhere((l) => l.id == previewLessonId);
    final audio = _PreviewAudio(library);
    final practice = LifePracticeLibrary(
      store: _PreviewStore(),
      source: () async => practiceFile.readAsStringSync(),
    );
    await practice.initialize();
    addTearDown(audio.dispose);
    addTearDown(practice.dispose);
    final boundary = GlobalKey();
    final output = Directory('artifacts/building-blocks/ui')
      ..createSync(recursive: true);
    final screenshots = <String>[];
    // Keep textures alive until all captures finish: immediately disposing an
    // earlier capture can omit retained app-bar layers from a later test PNG.
    final capturedImages = <ui.Image>[];
    addTearDown(() {
      for (final image in capturedImages) {
        image.dispose();
      }
    });

    Future<void> show(Widget child, {double scale = 1}) async {
      await tester.pumpWidget(
        RepaintBoundary(
          key: boundary,
          child: MaterialApp(
            debugShowCheckedModeBanner: false,
            theme: appTheme(),
            builder:
                (context, child) => MediaQuery(
                  data: MediaQuery.of(
                    context,
                  ).copyWith(textScaler: TextScaler.linear(scale)),
                  child: child!,
                ),
            home: child,
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);
    }

    Future<void> capture(String name) async {
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull, reason: name);
      // Repaint retained app-bar layers as well as the changing page body.
      // The test renderer can otherwise omit unchanged layers on later PNGs.
      void repaint(RenderObject object) {
        object.visitChildren(repaint);
        object.markNeedsPaint();
      }

      repaint(boundary.currentContext!.findRenderObject()!);
      await tester.pump();
      await tester.runAsync(() async {
        final render =
            boundary.currentContext!.findRenderObject()
                as RenderRepaintBoundary;
        final image = await render.toImage(pixelRatio: 2);
        capturedImages.add(image);
        final data = await image.toByteData(format: ui.ImageByteFormat.png);
        await File(
          '${output.path}/$name.png',
        ).writeAsBytes(data!.buffer.asUint8List());
      });
      screenshots.add('$name.png');
    }

    Future<void> align(Finder target, {double alignment = 0}) async {
      // ListView builds distant cards lazily, particularly at large text sizes.
      for (var step = 0; target.evaluate().isEmpty && step < 24; step++) {
        await tester.drag(find.byType(ListView).first, const Offset(0, -320));
        await tester.pumpAndSettle();
      }
      expect(target, findsWidgets);
      await Scrollable.ensureVisible(
        tester.element(target.first),
        alignment: alignment,
        duration: Duration.zero,
      );
      await tester.pumpAndSettle();
    }

    for (final (track, name) in [
      (LifeTrack.buildingBlocks, 'main'),
      (LifeTrack.bonus, 'bonus'),
    ]) {
      await show(
        LifeCourseScreen(
          key: ValueKey(name),
          audio: audio,
          initialTrack: track,
        ),
      );
      await capture('$name-course');
      await align(find.byType(TextField));
      await capture('$name-list');
    }

    await show(
      LifeLessonScreen(
        key: const ValueKey('lesson'),
        audio: audio,
        lesson: lesson,
      ),
    );
    await align(find.widgetWithText(ChoiceChip, 'Words'));
    await tester.tap(find.widgetWithText(ChoiceChip, 'Words'));
    await tester.pumpAndSettle();
    await capture('lesson-words');
    final firstVerb = lesson.references.firstWhere(
      (r) => (r['stem'] as String? ?? '').isNotEmpty,
    );
    await align(find.text('Stem · ${firstVerb['stem']}'), alignment: .38);
    await capture('lesson-word-stems');
    await align(find.widgetWithText(ChoiceChip, 'Patterns'));
    await tester.tap(find.widgetWithText(ChoiceChip, 'Patterns'));
    await tester.pumpAndSettle();
    await capture('lesson-patterns');
    await align(find.text(lesson.grammar.first['title'] as String));
    await capture('lesson-pattern-detail');

    await show(
      LifePracticeScreen(
        key: const ValueKey('practice'),
        audio: audio,
        lesson: lesson,
        kind: 'change',
        library: practice,
      ),
    );
    final exercise = practice.forLesson(lesson.id, kind: 'change').first;
    final answer = lesson.references.singleWhere(
      (r) => r['id'] == exercise.answerRefId,
    );
    expect(find.text(answer['ko'] as String), findsNothing);
    await capture('new-verb-practice');
    final newVerb = find.text('Hear the new verb');
    final hasVerbAudio = newVerb.evaluate().isNotEmpty;
    if (hasVerbAudio) {
      await align(newVerb, alignment: .15);
      await tester.tap(newVerb);
      await tester.pumpAndSettle();
      expect(audio.heard, hasLength(1));
      expect(find.text(answer['ko'] as String), findsNothing);
    }
    await align(find.text('Reveal the model'), alignment: .85);
    await capture('new-verb-controls');
    await tester.tap(find.text('Give me a small hint'));
    await tester.pumpAndSettle();
    await align(find.text(exercise.hints.first.text), alignment: .25);
    await capture('new-verb-hint');
    expect(find.text(answer['ko'] as String), findsNothing);
    await align(find.text('Reveal the model'), alignment: .85);
    await tester.tap(find.text('Reveal the model'));
    await tester.pumpAndSettle();
    await align(find.text(answer['ko'] as String), alignment: .25);
    await capture('new-verb-model');

    await show(
      LifePracticeScreen(
        key: const ValueKey('practice-large'),
        audio: audio,
        lesson: lesson,
        kind: 'change',
        library: practice,
      ),
      scale: 2,
    );
    await capture('new-verb-large-text');
    await align(find.text('Reveal the model'), alignment: .85);
    await capture('new-verb-large-controls');

    File('${output.path}/manifest.json').writeAsStringSync(
      const JsonEncoder.withIndent('  ').convert({
        'catalogueSha256':
            sha256.convert(catalogueFile.readAsBytesSync()).toString(),
        'practiceSha256':
            sha256.convert(practiceFile.readAsBytesSync()).toString(),
        'mainLessons': library.lessonsFor(LifeTrack.buildingBlocks).length,
        'bonusLessons': library.lessonsFor(LifeTrack.bonus).length,
        'lessonId': lesson.id,
        'viewport': {'width': 360, 'height': 800, 'pixelRatio': 2},
        'downloadedLesson': library.packs.installed.containsKey(lesson.id),
        'newVerbAudioControlVisible': hasVerbAudio,
        'screenshots': screenshots,
      }),
    );
    await tester.pumpWidget(const SizedBox());
  });
}
