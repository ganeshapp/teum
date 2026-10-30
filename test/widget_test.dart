import 'dart:io';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:teum/core/app_model.dart';
import 'package:teum/core/audio.dart';
import 'package:teum/core/models.dart';
import 'package:teum/core/sentences.dart';
import 'package:teum/core/packs.dart';
import 'package:teum/screens/downloads.dart';
import 'package:teum/screens/sentence_reader.dart';
import 'package:teum/screens/listen.dart';
import 'package:teum/main.dart';
import 'package:teum/screens/lesson.dart';
import 'package:teum/screens/study.dart';
import 'package:teum/ui/design.dart';
import 'core_test.dart' show MemoryStore;

class PreviewAudio extends OfflineAudio {
  PreviewAudio({super.packs});
  final commands = <String>[];
  String? incoming;
  @override
  Future<String?> sharedText() async {
    final text = incoming;
    incoming = null;
    return text;
  }

  @override
  Future<void> command(String name) async {
    commands.add(name);
  }

  @override
  bool get supported => false;
}

class ShelfStore extends PackStore {
  final List<String> downloads = [];
  ShelfStore() {
    catalog = parsePackCatalog(
      File('assets/data/packs.json').readAsStringSync(),
    );
  }
  @override
  Future<void> initialize() async {}
  @override
  Future<bool> download(AssetPack pack) async {
    downloads.add(pack.id);
    installed[pack.id] = pack;
    notifyListeners();
    return true;
  }
}

void main() {
  late AppModel model;
  late OfflineAudio audio;
  setUp(() async {
    final latin = FontLoader('Manrope')
      ..addFont(rootBundle.load('assets/fonts/Manrope-400.ttf'));
    await latin.load();
    final korean = FontLoader('NotoSansKR')
      ..addFont(rootBundle.load('assets/fonts/NotoSansKR-400.ttf'));
    await korean.load();
    final icons = FontLoader('MaterialIcons')
      ..addFont(rootBundle.load('fonts/MaterialIcons-Regular.otf'));
    await icons.load();
    model = AppModel(store: MemoryStore())
      ..dataset = Dataset.parse(
        File('assets/data/musinsa_korean_dataset.json').readAsStringSync(),
      );
    model.guidedLessons = GuidedLesson.parse(
      File('assets/data/guided_lessons.json').readAsStringSync(),
    );
    audio = PreviewAudio();
  });
  tearDown(() {
    model.dispose();
    audio.dispose();
  });
  Future<void> phone(
    WidgetTester tester,
    Widget child, {
    double width = 390,
    double scale = 1,
  }) async {
    tester.view.physicalSize = Size(width, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await tester.pumpWidget(
      MaterialApp(
        theme: appTheme(),
        home: MediaQuery(
          data: MediaQueryData(
            size: Size(width, 844),
            textScaler: TextScaler.linear(scale),
          ),
          child: child,
        ),
      ),
    );
    await tester.pumpAndSettle();
  }

  testWidgets('Home, every tab, and search fit a narrow phone', (tester) async {
    await phone(tester, AppShell(model: model, audio: audio), width: 360);
    expect(find.text('A little Korean.\nA little closer.'), findsOneWidget);
    for (final label in ['Learn', 'Listen', 'Reader', 'You', 'Today']) {
      await tester.tap(find.text(label).last);
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull, reason: '$label layout');
    }
  });
  testWidgets(
    'Audio shelf fits large text and continues only after the requested pack is ready',
    (tester) async {
      final shelf = ShelfStore();
      final audio = PreviewAudio(packs: shelf);
      addTearDown(audio.dispose);
      await phone(
        tester,
        DownloadsScreen(audio: audio, requestedPack: 'work-001'),
        width: 360,
        scale: 1.5,
      );
      expect(find.text('Continue'), findsNothing);
      for (
        var i = 0;
        i < 6 && find.text('Download pack').evaluate().isEmpty;
        i++
      ) {
        await tester.drag(find.byType(Scrollable).first, const Offset(0, -300));
        await tester.pumpAndSettle();
      }
      await tester.ensureVisible(find.text('Download pack').first);
      await tester.pumpAndSettle();
      await tester.tap(find.text('Download pack').first);
      await tester.pumpAndSettle();
      expect(shelf.downloads, ['work-001']);
      expect(find.text('Continue'), findsOneWidget);
      expect(find.text('Remove download'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
  testWidgets('Hangul lesson completes a real knowledge check and persists', (
    tester,
  ) async {
    await phone(tester, LessonScreen(model: model, audio: audio, index: 0));
    await tester.tap(find.text('Show me'));
    await tester.pumpAndSettle();
    for (var i = 0; i < 2; i++) {
      await tester.ensureVisible(find.text('Got it. Next block.'));
      await tester.tap(find.text('Got it. Next block.'));
      await tester.pumpAndSettle();
    }
    await tester.ensureVisible(find.text('Try a tiny check'));
    await tester.tap(find.text('Try a tiny check'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('수'));
    await tester.pumpAndSettle();
    expect(model.lessons, isEmpty);
    await tester.tap(find.text('무'));
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.text('Save my little win'));
    await tester.tap(find.text('Save my little win'));
    await tester.pumpAndSettle();
    expect(model.lessons.contains(0), true);
    expect(find.text('Keep this little win'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
  testWidgets(
    'Quiet coaching is the default and the optional switch is saved',
    (tester) async {
      SharedPreferences.setMockInitialValues({});
      expect(audio.spokenGuidance, false);
      await phone(
        tester,
        Scaffold(
          body: Builder(
            builder:
                (context) => TextButton(
                  onPressed: () => showVoiceOptions(context, audio),
                  child: const Text('Open voices'),
                ),
          ),
        ),
      );
      await tester.tap(find.text('Open voices'));
      await tester.pumpAndSettle();
      final coaching = find.widgetWithText(SwitchListTile, 'Spoken coaching');
      await tester.ensureVisible(coaching);
      await tester.tap(coaching);
      await tester.pumpAndSettle();
      expect(audio.spokenGuidance, true);
      expect(
        (await SharedPreferences.getInstance()).getBool('teum.spokenGuidance'),
        true,
      );
      await tester.tap(coaching);
      await tester.pumpAndSettle();
      expect(audio.spokenGuidance, false);
      expect(
        (await SharedPreferences.getInstance()).getBool('teum.spokenGuidance'),
        false,
      );
      expect(tester.takeException(), isNull);
    },
  );
  testWidgets(
    'Large catalogue pages, searches sentence text, and filters downloads',
    (tester) async {
      final shelf = ShelfStore();
      final original = shelf.catalog.first.json;
      shelf.catalog = List.generate(
        213,
        (i) => AssetPack.fromJson({
          ...original,
          'id': 'work-${(i + 1).toString().padLeft(3, '0')}',
          'title': 'Sentence pack ${i + 1}',
          'lessons': [
            {
              ...(original['lessons'] as List).first as Map<String, dynamic>,
              'en': 'A distinctive sentence ${i + 1}.',
            },
          ],
        }),
      );
      shelf.installed[shelf.catalog.last.id] = shelf.catalog.last;
      final audio = PreviewAudio(packs: shelf);
      addTearDown(audio.dispose);
      model.addPackLessons(shelf.catalog);
      await phone(
        tester,
        DownloadsScreen(audio: audio, model: model),
        width: 360,
      );
      await tester.ensureVisible(find.byType(TextField));
      await tester.pumpAndSettle();
      await tester.enterText(
        find.byType(TextField),
        'distinctive sentence 211.',
      );
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Sentence pack 211'));
      expect(find.text('Sentence pack 1'), findsNothing);
      expect(find.text('Sentence pack 211'), findsOneWidget);
      await tester.ensureVisible(find.byType(TextField));
      await tester.enterText(find.byType(TextField), '');
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.byTooltip('Next packs').first);
      await tester.tap(find.byTooltip('Next packs').first);
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Page 2 of 27').first);
      expect(find.text('Page 2 of 27'), findsWidgets);
      await tester.ensureVisible(
        find.widgetWithText(ChoiceChip, 'On this phone'),
      );
      await tester.tap(find.widgetWithText(ChoiceChip, 'On this phone'));
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Sentence pack 213'));
      expect(find.text('Sentence pack 213'), findsOneWidget);
      expect(find.text('Sentence pack 9'), findsNothing);
      await tester.ensureVisible(find.text('Explore 1 sentences'));
      await tester.tap(find.text('Explore 1 sentences'));
      await tester.pumpAndSettle();
      expect(find.byType(PackLessonsScreen), findsOneWidget);
      await tester.ensureVisible(find.text('Read this pack'));
      await tester.tap(find.text('Read this pack'));
      await tester.pumpAndSettle();
      expect(find.byType(SentenceReadScreen), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
  testWidgets(
    'A complete five-card session saves each answer and ends gently',
    (tester) async {
      await phone(
        tester,
        StudyScreen(
          model: model,
          audio: audio,
          skill: Skill.reading,
          entries: model.queue(Skill.reading),
        ),
      );
      for (var i = 0; i < 5; i++) {
        await tester.ensureVisible(find.text('Reveal the meaning'));
        await tester.tap(find.text('Reveal the meaning'));
        await tester.pumpAndSettle();
        await tester.ensureVisible(find.text('Good'));
        await tester.tap(find.text('Good'));
        await tester.pumpAndSettle();
      }
      expect(model.totalReviews, 5);
      expect(model.cards.length, 5);
      expect(find.text('Lovely. I’m done.'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
  testWidgets('Large text remains usable', (tester) async {
    await phone(
      tester,
      AppShell(model: model, audio: audio),
      width: 390,
      scale: 1.5,
    );
    expect(tester.takeException(), isNull);
  });
  testWidgets('Swipe cards directly and undo the persistent review', (
    tester,
  ) async {
    await phone(
      tester,
      StudyScreen(
        model: model,
        audio: audio,
        skill: Skill.reading,
        entries: model.queue(Skill.reading),
      ),
    );
    await tester.drag(find.byType(ListView).first, const Offset(260, 0));
    await tester.pumpAndSettle();
    expect(model.totalReviews, 1);
    await tester.tap(find.byTooltip('Undo last card'));
    await tester.pumpAndSettle();
    expect(model.totalReviews, 0);
    expect(model.cards, isEmpty);
    expect(find.text('1 / 5'), findsOneWidget);
  });
  testWidgets('Sentence reader offers word help, meaning, save and swipe', (
    tester,
  ) async {
    await phone(
      tester,
      SentenceReadScreen(
        model: model,
        audio: audio,
        sentences: model.guidedLessons.take(2).map((l) => l.sentence).toList(),
      ),
    );
    await tester.tap(find.text('대시보드').first);
    await tester.pumpAndSettle();
    expect(find.text('Hear this word'), findsOneWidget);
    expect(find.text('dashboard'), findsOneWidget);
    Navigator.of(tester.element(find.text('Hear this word'))).pop();
    await tester.pumpAndSettle();
    await tester.tap(find.byTooltip('Save sentence'));
    await tester.pumpAndSettle();
    expect(model.saved, contains(model.guidedLessons.first.key));
    await tester.tap(find.text('Tap when you want a little help.'));
    await tester.pumpAndSettle();
    expect(find.text(model.guidedLessons.first.sentence.en), findsOneWidget);
    await tester.drag(find.byType(PageView), const Offset(-300, 0));
    await tester.pumpAndSettle();
    expect(find.text('2 / 2'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
  testWidgets('Five-second controls and repeat part issue distinct commands', (
    tester,
  ) async {
    audio
      ..active = true
      ..playing = true
      ..durationMs = 120000
      ..positionMs = 30000
      ..title = 'By tomorrow morning'
      ..phase = 'Say this part'
      ..currentKorean = '자료를'
      ..currentEnglish = 'the materials';
    await phone(
      tester,
      Scaffold(
        body: SingleChildScrollView(
          child: PlayerPanel(model: model, audio: audio),
        ),
      ),
      width: 360,
      scale: 1.5,
    );
    for (final label in ['Back 5s', 'Forward 5s', 'Repeat this part']) {
      await tester.ensureVisible(find.text(label));
      await tester.tap(find.text(label));
      await tester.pumpAndSettle();
    }
    expect((audio as PreviewAudio).commands, [
      'back5',
      'forward5',
      'repeatPart',
    ]);
    expect(tester.takeException(), isNull);
  });
  testWidgets('Incoming shared text opens the reader over a pushed lesson', (
    tester,
  ) async {
    await phone(tester, AppShell(model: model, audio: audio));
    await tester.tap(find.text('Read first'));
    await tester.pumpAndSettle();
    expect(find.text('One thought at a time'), findsOneWidget);
    (audio as PreviewAudio).incoming = '비용 확인';
    tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.inactive);
    tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.resumed);
    await tester.pumpAndSettle();
    expect(find.text('One thought at a time'), findsNothing);
    expect(find.text('Sentence library'), findsOneWidget);
    expect(find.text('비용 확인'), findsWidgets);
    expect(tester.takeException(), isNull);
  });
  testWidgets('Render local home preview with bundled typography', (
    tester,
  ) async {
    final font = FontLoader('Manrope')
      ..addFont(rootBundle.load('assets/fonts/Manrope-400.ttf'));
    await font.load();
    final key = GlobalKey();
    await phone(
      tester,
      RepaintBoundary(key: key, child: AppShell(model: model, audio: audio)),
    );
    await tester.runAsync(() async {
      final image = await (key.currentContext!.findRenderObject()
              as RenderRepaintBoundary)
          .toImage(pixelRatio: 2);
      final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
      await Directory('artifacts').create(recursive: true);
      await File(
        'artifacts/teum-home.png',
      ).writeAsBytes(bytes!.buffer.asUint8List());
      image.dispose();
    });
    expect(tester.takeException(), isNull);
  });
}
