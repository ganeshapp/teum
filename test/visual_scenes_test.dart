import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/audio.dart';
import 'package:teum/core/storage.dart';
import 'package:teum/core/visual_scenes.dart';
import 'package:teum/screens/visual_scenes.dart';
import 'package:teum/ui/design.dart';

class SceneMemoryStore extends LocalStore {
  final values = <String, String>{};
  bool failWrites = false;

  @override
  Future<String?> read(String key) async => values[key];

  @override
  Future<void> write(String key, String value) async {
    if (failWrites) throw const FileSystemException('Disk full');
    values[key] = value;
  }
}

class SceneTestAudio extends OfflineAudio {
  final played = <String>[];

  @override
  Future<void> playBundledReference(String asset) async => played.add(asset);
}

class DelayedSceneStore extends SceneMemoryStore {
  final started = Completer<void>();
  final release = Completer<void>();
  bool delay = true;

  @override
  Future<void> write(String key, String value) async {
    if (delay) {
      delay = false;
      started.complete();
      await release.future;
    }
    await super.write(key, value);
  }
}

String get content => File('assets/data/visual_scenes.json').readAsStringSync();

Future<VisualSceneLibrary> library({SceneMemoryStore? store}) async {
  final result = VisualSceneLibrary(
    store: store ?? SceneMemoryStore(),
    source: () async => content,
  );
  await result.initialize();
  return result;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    await (FontLoader('Manrope')
      ..addFont(rootBundle.load('assets/fonts/Manrope-400.ttf'))).load();
    await (FontLoader('NotoSansKR')
      ..addFont(rootBundle.load('assets/fonts/NotoSansKR-400.ttf'))).load();
  });

  test('complete curriculum has 30 units, six topics and varied practice', () {
    final scenes = VisualScene.parse(content);
    expect(scenes.length, 30);
    expect(scenes.expand((s) => s.items).length, 256);
    expect(scenes.map((s) => s.order), List.generate(30, (i) => i + 1));
    expect(scenes.map((s) => s.group).toSet(), VisualScene.groups.toSet());
    expect(scenes.where((s) => s.hasAtlas).length, 16);
    expect(scenes.where((s) => s.visualKind == 'tiles').length, 10);
    expect(scenes.where((s) => s.visualKind == 'map').single.id, 'places-town');
    for (final scene in scenes) {
      expect(scene.items.length, inInclusiveRange(8, 12));
      expect(scene.warmup.length, 2);
      expect(scene.sayIt.length, 3);
      expect(scene.dialogue.length, 6);
      expect(scene.dialogue.where((p) => p.role == 'learner').length, 3);
      expect(scene.intro, isNotEmpty);
      expect(scene.tip, isNotEmpty);
      for (final item in scene.items) {
        expect(item.korean, isNotEmpty);
        expect(item.english, isNotEmpty);
        expect(item.phraseKorean, isNotEmpty);
        expect(item.phraseEnglish, isNotEmpty);
      }
    }
  });

  test(
    'all course pictures and 842 unique recordings are bundled offline',
    () {
      final recordings = <String>{};
      for (final scene in VisualScene.parse(content)) {
        if (scene.visualKind == 'image') {
          expect(File(scene.image).existsSync(), isTrue, reason: scene.id);
        }
        final assets = [
          ...scene.items.expand((i) => [i.wordAudioAsset, i.phraseAudioAsset]),
          ...[
            ...scene.warmup,
            ...scene.sayIt,
            ...scene.dialogue,
          ].map((p) => p.audioAsset),
        ];
        for (final asset in assets) {
          expect(asset, startsWith('assets/scenes/audio/${scene.id}-'));
          expect(recordings.add(asset), isTrue, reason: asset);
          expect(File(asset).existsSync(), isTrue, reason: asset);
          expect(File(asset).lengthSync(), greaterThan(1000), reason: asset);
        }
      }
      expect(recordings.length, 842);
    },
    tags: ['assets'],
  );

  test('invalid identities, coordinates and asset traversal are rejected', () {
    for (final mutate in <void Function(Map<String, dynamic>)>[
      (data) => data['schema'] = 2,
      (data) => data['scenes'].add(data['scenes'].first),
      (data) => data['scenes'][0]['items'][0]['x'] = -1,
      (data) => data['scenes'][0]['items'][0]['y'] = 1,
      (data) =>
          (data['scenes'] as List).firstWhere(
                (s) => s['id'] == 'restaurant-table',
              )['image'] =
              '../private.png',
      (data) =>
          data['scenes'][0]['items'][0]['wordAudioAsset'] = '../private.m4a',
      (data) =>
          data['scenes'][0]['items'].add(data['scenes'][0]['items'].first),
    ]) {
      final data = jsonDecode(content) as Map<String, dynamic>;
      mutate(data);
      expect(() => VisualScene.parse(jsonEncode(data)), throwsFormatException);
    }
  });

  test(
    'recall notes survive reload independently by item and direction',
    () async {
      final store = SceneMemoryStore();
      final model = await library(store: store);
      addTearDown(model.dispose);
      final scene = model.scenes.singleWhere((s) => s.id == 'restaurant-table');
      final rice = scene.items.first;
      final second = scene.items[1];
      await Future.wait([
        model.rate(
          scene,
          rice,
          SceneRecallMode.korean,
          SceneRecallRating.again,
        ),
        model.rate(
          scene,
          rice,
          SceneRecallMode.english,
          SceneRecallRating.recalled,
        ),
        model.rate(
          scene,
          second,
          SceneRecallMode.korean,
          SceneRecallRating.recalled,
        ),
      ]);
      await model.rate(
        scene,
        rice,
        SceneRecallMode.korean,
        SceneRecallRating.recalled,
      );
      final restored = await library(store: store);
      addTearDown(restored.dispose);
      expect(restored.records.length, 3);
      expect(
        restored.record(scene.id, rice.id, SceneRecallMode.korean)?.attempts,
        2,
      );
      expect(
        restored.record(scene.id, rice.id, SceneRecallMode.english)?.attempts,
        1,
      );
      expect(
        restored.record(scene.id, rice.id, SceneRecallMode.picture),
        isNull,
      );
      expect(
        restored.record(scene.id, second.id, SceneRecallMode.korean)?.rating,
        SceneRecallRating.recalled,
      );
      await expectLater(
        model.rate(
          scene,
          rice,
          SceneRecallMode.learn,
          SceneRecallRating.recalled,
        ),
        throwsArgumentError,
      );
    },
  );

  test('failed saves leave prior notes unchanged and can be retried', () async {
    final store = SceneMemoryStore();
    final model = await library(store: store);
    addTearDown(model.dispose);
    final scene = model.scenes.singleWhere((s) => s.id == 'restaurant-table');
    final item = scene.items.first;
    await model.rate(
      scene,
      item,
      SceneRecallMode.korean,
      SceneRecallRating.again,
    );
    final saved = store.values['visual-scene-progress'];
    store.failWrites = true;
    await expectLater(
      model.rate(
        scene,
        item,
        SceneRecallMode.korean,
        SceneRecallRating.recalled,
      ),
      throwsA(isA<FileSystemException>()),
    );
    expect(store.values['visual-scene-progress'], saved);
    expect(
      model.record(scene.id, item.id, SceneRecallMode.korean)?.rating,
      SceneRecallRating.again,
    );
    store.failWrites = false;
    await model.rate(
      scene,
      item,
      SceneRecallMode.korean,
      SceneRecallRating.recalled,
    );
    expect(
      model.record(scene.id, item.id, SceneRecallMode.korean)?.attempts,
      2,
    );
  });

  test(
    'unreadable saved notes remain untouched while scenes are available',
    () async {
      final store = SceneMemoryStore();
      store.values['visual-scene-progress'] = '{not recoverable here';
      final model = await library(store: store);
      addTearDown(model.dispose);
      expect(model.loaded, isTrue);
      expect(model.progressError, isNotEmpty);
      final scene = model.scenes.singleWhere((s) => s.id == 'restaurant-table');
      await expectLater(
        model.rate(
          scene,
          scene.items.first,
          SceneRecallMode.korean,
          SceneRecallRating.recalled,
        ),
        throwsStateError,
      );
      expect(store.values['visual-scene-progress'], '{not recoverable here');
    },
  );

  testWidgets(
    'covering removes answers and audio from semantics until individual reveal',
    (tester) async {
      final model = await library();
      final audio = SceneTestAudio();
      addTearDown(model.dispose);
      addTearDown(audio.dispose);
      final semantics = tester.ensureSemantics();
      try {
        await tester.pumpWidget(
          MaterialApp(
            theme: appTheme(),
            home: VisualSceneScreen(
              audio: audio,
              library: model,
              scene: model.scenes.singleWhere(
                (s) => s.id == 'restaurant-table',
              ),
            ),
          ),
        );
        await tester.pumpAndSettle();
        await chooseSection(tester, 'Words');
        await chooseMode(tester, 'Cover Korean');
        expect(find.text('밥'), findsNothing);
        expect(find.text('밥 좀 주세요.'), findsNothing);
        expect(find.text('cooked rice'), findsOneWidget);
        expect(find.text('Hear the word'), findsNothing);
        expect(find.bySemanticsLabel('밥'), findsNothing);
        final riceReveal = find.byKey(const ValueKey('reveal-rice'));
        await tester.ensureVisible(riceReveal);
        await tester.tap(riceReveal);
        await tester.pumpAndSettle();
        expect(find.text('밥'), findsOneWidget);
        expect(find.text('찌개'), findsNothing);
        expect(find.text('Hear the word'), findsOneWidget);
        await tester.ensureVisible(find.text('Hear the word'));
        await tester.tap(find.text('Hear the word'));
        await tester.pumpAndSettle();
        expect(audio.played, [
          model.scenes
              .singleWhere((s) => s.id == 'restaurant-table')
              .items
              .first
              .wordAudioAsset,
        ]);
        await tester.ensureVisible(find.text('Recalled'));
        await tester.tap(find.text('Recalled'));
        await tester.pumpAndSettle();
        expect(
          model
              .record('restaurant-table', 'rice', SceneRecallMode.korean)
              ?.rating,
          SceneRecallRating.recalled,
        );
        await chooseMode(tester, 'Cover English');
        expect(find.text('밥'), findsOneWidget);
        expect(find.text('cooked rice'), findsNothing);
        expect(find.text('밥 좀 주세요.'), findsNothing);
        expect(find.text('Hear the word'), findsNothing);
        await chooseMode(tester, 'Picture only');
        expect(find.text('밥'), findsNothing);
        expect(find.text('cooked rice'), findsNothing);
        expect(find.text('Some rice, please.'), findsNothing);
        expect(tester.takeException(), isNull);
      } finally {
        semantics.dispose();
      }
    },
  );

  testWidgets(
    'markers navigate distant cards and image remains visible at 200% text',
    (tester) async {
      tester.view.physicalSize = const Size(360, 800);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final model = await library();
      final audio = SceneTestAudio();
      addTearDown(model.dispose);
      addTearDown(audio.dispose);
      await tester.pumpWidget(
        MaterialApp(
          theme: appTheme(),
          builder:
              (context, child) => MediaQuery(
                data: MediaQuery.of(
                  context,
                ).copyWith(textScaler: const TextScaler.linear(2)),
                child: child!,
              ),
          home: VisualSceneScreen(
            audio: audio,
            library: model,
            scene: model.scenes.singleWhere((s) => s.id == 'restaurant-table'),
          ),
        ),
      );
      await tester.pumpAndSettle();
      await chooseSection(tester, 'Words');
      await chooseMode(tester, 'Picture only');
      await tester.tap(find.byKey(const ValueKey('scene-marker-napkin')));
      await tester.pumpAndSettle();
      final napkinReveal = find.byKey(const ValueKey('reveal-napkin'));
      expect(napkinReveal.hitTestable(), findsOneWidget);
      expect(find.byType(Image).hitTestable(), findsOneWidget);
      await tester.tap(napkinReveal);
      await tester.pumpAndSettle();
      expect(find.text('냅킨'), findsOneWidget);
      expect(find.text('밥'), findsNothing);
      await tester.ensureVisible(find.text('Hear the sentence'));
      await tester.tap(find.text('Hear the sentence'));
      await tester.pumpAndSettle();
      expect(
        audio.played.single,
        model.scenes
            .singleWhere((s) => s.id == 'restaurant-table')
            .items
            .last
            .phraseAudioAsset,
      );
      expect(tester.takeException(), isNull);
    },
  );

  test(
    'prompt notes persist independently from word directions and other activities',
    () async {
      final store = SceneMemoryStore();
      final model = await library(store: store);
      addTearDown(model.dispose);
      final scene = model.scenes.singleWhere((s) => s.id == 'family');
      final warmup = scene.warmup.first, recall = scene.sayIt.first;
      await Future.wait([
        model.ratePrompt(scene, 'warmup', warmup, SceneRecallRating.recalled),
        model.ratePrompt(scene, 'say-it', recall, SceneRecallRating.again),
        model.rate(
          scene,
          scene.items.first,
          SceneRecallMode.korean,
          SceneRecallRating.again,
        ),
      ]);
      final restored = await library(store: store);
      addTearDown(restored.dispose);
      expect(restored.records.length, 3);
      expect(
        restored.promptRecord(scene.id, 'warmup', warmup.id)?.rating,
        SceneRecallRating.recalled,
      );
      expect(
        restored.promptRecord(scene.id, 'say-it', recall.id)?.rating,
        SceneRecallRating.again,
      );
      expect(
        restored
            .record(scene.id, scene.items.first.id, SceneRecallMode.korean)
            ?.rating,
        SceneRecallRating.again,
      );
      await expectLater(
        model.ratePrompt(scene, 'dialogue', warmup, SceneRecallRating.recalled),
        throwsArgumentError,
      );
      store.failWrites = true;
      await expectLater(
        model.ratePrompt(scene, 'say-it', recall, SceneRecallRating.recalled),
        throwsA(isA<FileSystemException>()),
      );
      expect(
        model.promptRecord(scene.id, 'say-it', recall.id)?.rating,
        SceneRecallRating.again,
      );
    },
  );

  test(
    'map positions, 4 by 3 transport atlas, and authored activities validate',
    () {
      final scenes = VisualScene.parse(content);
      final town = scenes.singleWhere((s) => s.id == 'places-town');
      VisualSceneItem place(String id) =>
          town.items.singleWhere((i) => i.id == id);
      expect(place('bank').y, lessThan(place('park').y));
      expect(place('restaurant').x, lessThan(place('bank').x));
      expect(place('hospital').y, lessThan(place('restaurant').y));
      final transport = scenes.singleWhere((s) => s.id == 'transport');
      expect(transport.atlasRows, 3);
      expect(
        transport.items.map((i) => i.tileIndex),
        List.generate(12, (i) => i),
      );
      for (final mutate in <void Function(Map<String, dynamic>)>[
        (s) => s['dialogue'][1]['role'] = 'partner',
        (s) => (s['warmup'] as List).removeLast(),
        (s) => s['sayIt'][1]['id'] = s['sayIt'][0]['id'],
        (s) => s['tileRows'] = 2,
        (s) => s['items'][11]['y'] = .5,
      ]) {
        final data = jsonDecode(content) as Map<String, dynamic>;
        final unit =
            (data['scenes'] as List).firstWhere((s) => s['id'] == 'transport')
                as Map<String, dynamic>;
        mutate(unit);
        expect(
          () => VisualScene.parse(jsonEncode(data)),
          throwsFormatException,
        );
      }
    },
  );

  testWidgets(
    'warmups and learner turns uncover individually and save recall at 200% text',
    (tester) async {
      tester.view.physicalSize = const Size(360, 800);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final model = await library();
      final audio = SceneTestAudio();
      addTearDown(model.dispose);
      addTearDown(audio.dispose);
      final scene = model.scenes.singleWhere((s) => s.id == 'family');
      final semantics = tester.ensureSemantics();
      try {
        await tester.pumpWidget(
          MaterialApp(
            theme: appTheme(),
            builder:
                (context, child) => MediaQuery(
                  data: MediaQuery.of(
                    context,
                  ).copyWith(textScaler: const TextScaler.linear(2)),
                  child: child!,
                ),
            home: VisualSceneScreen(audio: audio, library: model, scene: scene),
          ),
        );
        await tester.pumpAndSettle();
        expect(find.text(scene.warmup.first.korean), findsNothing);
        expect(find.bySemanticsLabel(scene.warmup.first.korean), findsNothing);
        await scrollToActivity(
          tester,
          find.byKey(const ValueKey('prompt-reveal-warmup-w1')),
        );
        await tester.tap(find.byKey(const ValueKey('prompt-reveal-warmup-w1')));
        await tester.pumpAndSettle();
        expect(find.text(scene.warmup.first.korean), findsOneWidget);
        expect(find.text(scene.warmup.last.korean), findsNothing);
        await scrollToActivity(
          tester,
          find.byKey(const ValueKey('audio-prompt-warmup-w1')),
        );
        await tester.tap(find.byKey(const ValueKey('audio-prompt-warmup-w1')));
        await tester.pumpAndSettle();
        expect(audio.played, [scene.warmup.first.audioAsset]);
        await scrollToActivity(
          tester,
          find.byKey(const ValueKey('recalled-warmup-w1')),
        );
        await tester.tap(find.byKey(const ValueKey('recalled-warmup-w1')));
        await tester.pumpAndSettle();
        expect(
          model.promptRecord(scene.id, 'warmup', 'w1')?.rating,
          SceneRecallRating.recalled,
        );
        (model.store as SceneMemoryStore).failWrites = true;
        await tester.tap(find.byKey(const ValueKey('revisit-warmup-w1')));
        await tester.pumpAndSettle();
        expect(find.byType(SnackBar), findsOneWidget);
        expect(
          model.promptRecord(scene.id, 'warmup', 'w1')?.rating,
          SceneRecallRating.recalled,
        );
        (model.store as SceneMemoryStore).failWrites = false;
        await chooseSection(tester, 'Conversation');
        expect(
          find.text(scene.dialogue[2].korean),
          findsNothing,
          reason:
              'A future partner response must not hint at the learner’s current reply.',
        );
        for (final prompt in scene.dialogue.where((p) => p.role == 'learner')) {
          expect(find.text(prompt.korean), findsNothing);
          expect(find.bySemanticsLabel(prompt.korean), findsNothing);
        }
        await scrollToActivity(
          tester,
          find.byKey(const ValueKey('prompt-reveal-dialogue-d2')),
        );
        await tester.tap(
          find.byKey(const ValueKey('prompt-reveal-dialogue-d2')),
        );
        await tester.pumpAndSettle();
        expect(find.text(scene.dialogue[1].korean), findsOneWidget);
        expect(find.text(scene.dialogue[3].korean), findsNothing);
        await scrollToActivity(
          tester,
          find.byKey(const ValueKey('continue-conversation')),
        );
        await tester.tap(find.byKey(const ValueKey('continue-conversation')));
        await tester.pumpAndSettle();
        await scrollToActivity(tester, find.text(scene.dialogue[2].korean));
        expect(find.text(scene.dialogue[2].korean), findsOneWidget);
        expect(find.text(scene.dialogue[3].korean), findsNothing);
        expect(
          audio.played.length,
          1,
          reason:
              'Advancing a turn never plays a concealed model automatically.',
        );
        await chooseSection(tester, 'Recall');
        expect(find.text(scene.sayIt.first.korean), findsNothing);
        await scrollToActivity(
          tester,
          find.byKey(const ValueKey('prompt-reveal-say-it-s1')),
        );
        await tester.tap(find.byKey(const ValueKey('prompt-reveal-say-it-s1')));
        await tester.pumpAndSettle();
        await scrollToActivity(
          tester,
          find.byKey(const ValueKey('revisit-say-it-s1')),
        );
        await tester.tap(find.byKey(const ValueKey('revisit-say-it-s1')));
        await tester.pumpAndSettle();
        expect(
          model.promptRecord(scene.id, 'say-it', 's1')?.rating,
          SceneRecallRating.again,
        );
        expect(
          model.promptRecord(scene.id, 'warmup', 'w1')?.rating,
          SceneRecallRating.recalled,
        );
        await chooseSection(tester, 'Conversation');
        expect(find.text(scene.dialogue[1].korean), findsNothing);
        expect(tester.takeException(), isNull);
        await tester.pumpWidget(const SizedBox());
      } finally {
        semantics.dispose();
      }
    },
  );

  testWidgets(
    'curriculum search finds words and topic filters retain related units',
    (tester) async {
      final model = await library();
      final audio = SceneTestAudio();
      addTearDown(model.dispose);
      addTearDown(audio.dispose);
      await tester.pumpWidget(
        MaterialApp(
          theme: appTheme(),
          home: VisualScenesScreen(audio: audio, library: model),
        ),
      );
      await tester.pumpAndSettle();
      final search = find.byKey(const ValueKey('visual-course-search'));
      await scrollToActivity(tester, search);
      await tester.enterText(search, '교통카드');
      await tester.pumpAndSettle();
      await scrollToActivity(tester, find.text('Getting around'));
      expect(find.text('Getting around'), findsOneWidget);
      expect(find.text('Family relationships'), findsNothing);
      await scrollToActivity(tester, search);
      await tester.enterText(search, '');
      await tester.pumpAndSettle();
      final topic = find.widgetWithText(ChoiceChip, 'First connections');
      await scrollToActivity(tester, topic);
      await tester.tap(topic);
      await tester.pumpAndSettle();
      await scrollToActivity(tester, find.text('Family relationships'));
      expect(find.text('Family relationships'), findsOneWidget);
      expect(find.text('Getting around'), findsNothing);
      expect(
        model.scenes.where((s) => s.matches('platform')).map((s) => s.id),
        contains('transport'),
      );
      expect(tester.takeException(), isNull);
      await tester.pumpWidget(const SizedBox());
    },
  );

  testWidgets(
    'default course routes share cached initialization and never dispose app history',
    (tester) async {
      final audio = SceneTestAudio();
      addTearDown(audio.dispose);
      final shared = VisualSceneLibrary.shared;
      late Future<void> initialization;
      await tester.runAsync(() async {
        initialization = shared.initialize();
        await initialization;
      });
      Future<void> open() async {
        await tester.pumpWidget(
          MaterialApp(
            theme: appTheme(),
            home: VisualScenesScreen(audio: audio),
          ),
        );
        await tester.pumpAndSettle();
      }

      await open();
      final dynamic firstState = tester.state(find.byType(VisualScenesScreen));
      expect(identical(firstState.library, shared), isTrue);
      await tester.pumpWidget(const SizedBox());
      await open();
      final dynamic secondState = tester.state(find.byType(VisualScenesScreen));
      expect(identical(secondState.library, shared), isTrue);
      expect(identical(shared.initialize(), initialization), isTrue);
      void listener() {}
      shared.addListener(listener);
      shared.removeListener(listener);
      await tester.pumpWidget(const SizedBox());
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    'leaving and reopening during a pending save preserves both queued ratings',
    (tester) async {
      final store = DelayedSceneStore();
      final shared = await library(store: store);
      addTearDown(shared.dispose);
      final audio = SceneTestAudio();
      addTearDown(audio.dispose);
      Future<void> open() async {
        await tester.pumpWidget(
          MaterialApp(
            theme: appTheme(),
            home: VisualScenesScreen(audio: audio, library: shared),
          ),
        );
        await tester.pumpAndSettle();
      }

      final scene = shared.scenes.singleWhere((s) => s.id == 'family');
      await open();
      final firstSave = shared.ratePrompt(
        scene,
        'warmup',
        scene.warmup.first,
        SceneRecallRating.recalled,
      );
      await store.started.future;
      await tester.pumpWidget(const SizedBox());
      await open();
      final secondSave = shared.ratePrompt(
        scene,
        'say-it',
        scene.sayIt.first,
        SceneRecallRating.again,
      );
      store.release.complete();
      await Future.wait([firstSave, secondSave]);
      await tester.pumpAndSettle();
      final restored = await library(store: store);
      addTearDown(restored.dispose);
      expect(restored.records.length, 2);
      expect(
        restored
            .promptRecord(scene.id, 'warmup', scene.warmup.first.id)
            ?.rating,
        SceneRecallRating.recalled,
      );
      expect(
        restored.promptRecord(scene.id, 'say-it', scene.sayIt.first.id)?.rating,
        SceneRecallRating.again,
      );
      await tester.pumpWidget(const SizedBox());
      expect(tester.takeException(), isNull);
    },
  );
}

Future<void> chooseMode(WidgetTester tester, String label) async {
  await tester.tap(find.byType(DropdownButtonFormField<SceneRecallMode>));
  await tester.pumpAndSettle();
  await tester.tap(find.text(label).last);
  await tester.pumpAndSettle();
}

Future<void> chooseSection(WidgetTester tester, String label) async {
  final target = find.widgetWithText(ChoiceChip, label);
  await tester.ensureVisible(target);
  await tester.tap(target);
  await tester.pumpAndSettle();
}

Future<void> scrollToActivity(WidgetTester tester, Finder target) async {
  final scrollable =
      find
          .descendant(
            of: find.byType(ListView).first,
            matching: find.byType(Scrollable),
          )
          .first;
  tester.state<ScrollableState>(scrollable).position.jumpTo(0);
  await tester.pumpAndSettle();
  await tester.scrollUntilVisible(target, 180, scrollable: scrollable);
  await tester.ensureVisible(target);
  await tester.pumpAndSettle();
}
