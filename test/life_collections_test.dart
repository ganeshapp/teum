import 'dart:convert';
import 'dart:io';
import 'package:crypto/crypto.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/audio.dart';
import 'package:teum/core/life_course.dart';
import 'package:teum/core/life_modes.dart';
import 'package:teum/core/life_practice.dart';
import 'package:teum/core/packs.dart';
import 'package:teum/core/storage.dart';
import 'package:teum/screens/life_course.dart';
import 'package:teum/ui/design.dart';
import 'packs_test.dart' show TestClient, TestResponse;

final legacySource = File('assets/data/life_course.json').readAsStringSync();
final legacyPracticeSource =
    File('assets/data/life_practice.json').readAsStringSync();

Map<String, dynamic> fixtureCatalog({
  bool includeV3 = true,
  bool includeMain = true,
  bool includeBonus = true,
}) {
  final old = jsonDecode(legacySource) as Map<String, dynamic>;
  final packs = <Map<String, dynamic>>[];
  for (var i = 0; i < 2; i++) {
    final original = Map<String, dynamic>.from(old['packs'][i]);
    final tiny = {
      ...original,
      'files': {'lesson.m4a': 4, 'reference.json': 2},
      'installedBytes': 6,
    };
    if (includeBonus) packs.add(tiny);
    if (includeV3) {
      final course = {
        ...Map<String, dynamic>.from(original['course']),
        'id': 'v3-0${i + 1}',
        'track': 'v3',
        'title': i == 0 ? 'Getting around town' : 'Lunch with a friend',
        'outcome': 'Ask for directions to a meeting place.',
        'reviewLessons': [if (i == 1) 1],
      };
      if (i == 1) {
        final references = List.from(course['references']);
        references[0] = {...references[0] as Map, 'reviewLesson': 1};
        course['references'] = references;
      }
      packs.add({
        ...tiny,
        'id': course['id'],
        'course': course,
        'title': course['title'],
      });
    }
    if (includeMain) {
      final course = {
        ...Map<String, dynamic>.from(original['course']),
        'id': 'bb-${(i + 1).toString().padLeft(2, '0')}',
        'track': 'building-blocks',
        'title': i == 0 ? 'Talk about your weekend' : 'Plans with a colleague',
        'outcome': 'Adapt a familiar pattern to a new conversation.',
      };
      packs.add({
        ...tiny,
        'id': course['id'],
        'course': course,
        'title': course['title'],
      });
    }
  }
  return {
    ...old,
    'packs': packs,
    'course': packs.map((p) => p['course']).toList(),
  };
}

String get combinedSource => jsonEncode(fixtureCatalog());
String get addedPracticeSource {
  final source = jsonDecode(legacyPracticeSource) as Map;
  final first = Map<String, dynamic>.from(source['lessons'][0]);
  return jsonEncode({
    'schema': 1,
    'lessons': [
      {
        ...first,
        'lessonId': 'bb-01',
        'exercises':
            (first['exercises'] as List)
                .map(
                  (e) => {
                    ...Map<String, dynamic>.from(e),
                    'id': (e['id'] as String).replaceFirst(
                      'life-01-',
                      'bb-01-',
                    ),
                  },
                )
                .toList(),
      },
    ],
  });
}

class CollectionShelf extends PackStore {
  CollectionShelf() {
    root = '/test/life-packs';
    catalog = parsePackCatalog(combinedSource);
    for (final pack in catalog.where(
      (p) => ['life-01', 'bb-02', 'v3-01'].contains(p.id),
    )) {
      installed[pack.id] = pack;
    }
  }
  @override
  Future<void> initialize() async {}

  void finishDownload(String id) {
    installed[id] = catalog.singleWhere((p) => p.id == id);
    notifyListeners();
  }

  @override
  Future<void> remove(String id) async {
    installed.remove(id);
    notifyListeners();
  }
}

class CollectionLibrary extends LifeLibrary {
  CollectionLibrary()
    : super(packs: CollectionShelf(), source: () async => combinedSource);
  @override
  Future<void> refreshProgress() async {}
}

class CollectionAudio extends OfflineAudio {
  CollectionAudio(LifeLibrary library) : super(life: library);
}

class CollectionMemoryStore extends LocalStore {
  final values = <String, String>{};
  @override
  Future<String?> read(String name) async => values[name];
  @override
  Future<void> write(String name, String value) async {
    values[name] = value;
  }
}

class RecordingClient extends TestClient {
  final List<Uri> requests;
  RecordingClient(super.response, this.requests);
  @override
  Future<HttpClientRequest> getUrl(Uri uri) {
    requests.add(uri);
    return super.getUrl(uri);
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    await (FontLoader('Manrope')
      ..addFont(rootBundle.load('assets/fonts/Manrope-400.ttf'))).load();
    await (FontLoader('NotoSansKR')
      ..addFont(rootBundle.load('assets/fonts/NotoSansKR-400.ttf'))).load();
  });

  test(
    'all three editions have independent continue, counts and storage',
    () async {
      final model = CollectionLibrary();
      addTearDown(model.dispose);
      await model.initialize();
      model.progress = {
        'v3-01': const LifeProgress(completed: true),
        'v3-02::review': const LifeProgress(
          positionMs: 7000,
          durationMs: 120000,
          revision: 1001,
        ),
        'life-01': const LifeProgress(
          positionMs: 500000,
          durationMs: 1800000,
          lastPlayed: 999,
        ),
        'life-02': const LifeProgress(completed: true),
        'bb-01': const LifeProgress(completed: true),
        'bb-02': const LifeProgress(
          positionMs: 25000,
          durationMs: 1800000,
          lastPlayed: 10,
        ),
        'life-01::rehearsal': const LifeProgress(
          positionMs: 15000,
          durationMs: 300000,
          revision: 1001,
        ),
        'life-01::review': const LifeProgress(
          positionMs: 11000,
          durationMs: 120000,
          revision: 1001,
        ),
      };
      expect(model.lessonsFor(LifeTrack.everyday).map((l) => l.id), [
        'v3-01',
        'v3-02',
      ]);
      expect(model.lessonsFor(LifeTrack.buildingBlocks).map((l) => l.id), [
        'bb-01',
        'bb-02',
      ]);
      expect(model.lessonsFor(LifeTrack.bonus).map((l) => l.id), [
        'life-01',
        'life-02',
      ]);
      expect(
        model.nextLesson?.id,
        'v3-02',
        reason: 'Older editions cannot take over the main course.',
      );
      expect(model.nextLessonFor(LifeTrack.buildingBlocks)?.id, 'bb-02');
      expect(model.nextLessonFor(LifeTrack.bonus)?.id, 'life-01');
      expect(model.completedFor(LifeTrack.everyday), 1);
      expect(model.completedFor(LifeTrack.buildingBlocks), 1);
      expect(model.completedFor(LifeTrack.bonus), 1);
      expect(model.installedBytesFor(LifeTrack.everyday), 6);
      expect(model.installedBytesFor(LifeTrack.buildingBlocks), 6);
      expect(model.installedBytesFor(LifeTrack.bonus), 6);
      expect(
        model.state('life-01', mode: LifeLessonMode.rehearsal).positionMs,
        15000,
      );
      expect(
        model.state('life-01', mode: LifeLessonMode.review).positionMs,
        11000,
      );
      expect(
        model.state('bb-01', mode: LifeLessonMode.rehearsal).positionMs,
        0,
      );
      expect(model.packFor('life-01')!.folder, 'life-01-v1');
      expect(model.packFor('bb-01')!.folder, 'bb-01-v1');
      expect(model.packFor('v3-01')!.folder, 'v3-01-v1');
      expect(model.state('v3-02').positionMs, 0);
      expect(
        model.state('v3-02', mode: LifeLessonMode.review).resumeAt(1001),
        5000,
      );
    },
  );

  test(
    'old cached catalogue and installed files upgrade without moving archives or bookmarks',
    () async {
      final dir = Directory.systemTemp.createTempSync('teum-collections-');
      addTearDown(() => dir.deleteSync(recursive: true));
      final root = Directory('${dir.path}/life-packs')..createSync();
      final old = fixtureCatalog(includeV3: false);
      final olderPack = (old['packs'] as List).singleWhere(
        (p) => p['id'] == 'bb-02',
      );
      olderPack['course']['title'] = 'Old cached title';
      olderPack['course']['references'] = [];
      final oldText = jsonEncode(old);
      File('${root.path}/catalog.json').writeAsStringSync(oldText);
      final pack = AssetPack.fromJson(
        Map<String, dynamic>.from(old['packs'][0]),
      );
      final folder = Directory('${root.path}/${pack.folder}')..createSync();
      File('${folder.path}/lesson.m4a').writeAsBytesSync([1, 2, 3, 4]);
      File('${folder.path}/reference.json').writeAsBytesSync([123, 125]);
      final marker = jsonEncode(pack.json);
      File('${folder.path}/pack.json').writeAsStringSync(marker);
      final previous = AssetPack.fromJson(Map<String, dynamic>.from(olderPack));
      final previousFolder = Directory('${root.path}/${previous.folder}')
        ..createSync();
      File('${previousFolder.path}/lesson.m4a').writeAsBytesSync([4, 3, 2, 1]);
      File(
        '${previousFolder.path}/reference.json',
      ).writeAsBytesSync([123, 125]);
      File(
        '${previousFolder.path}/pack.json',
      ).writeAsStringSync(jsonEncode(previous.json));
      final progress = {
        'bb-02': {
          'positionMs': 1190000,
          'durationMs': 1800000,
          'revision': 1,
          'completed': false,
        },
        'bb-02::review': {
          'positionMs': 59000,
          'durationMs': 120000,
          'revision': 1001,
          'completed': false,
        },
        'bad-legacy-record': {'durationMs': -1, 'positionMs': 'invalid'},
        'life-01': {
          'positionMs': 120000,
          'durationMs': 1800000,
          'revision': 1,
          'completed': false,
        },
        'life-01::rehearsal': {
          'positionMs': 35000,
          'durationMs': 300000,
          'revision': 1001,
          'completed': true,
        },
        'life-01::review': {
          'positionMs': 18000,
          'durationMs': 120000,
          'revision': 1001,
          'completed': false,
        },
      };
      debugDefaultTargetPlatformOverride = TargetPlatform.android;
      addTearDown(() => debugDefaultTargetPlatformOverride = null);
      final messenger =
          TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
      messenger.setMockMethodCallHandler(
        const MethodChannel('app.teum/device'),
        (call) async => call.method == 'courseProgress' ? progress : null,
      );
      addTearDown(
        () => messenger.setMockMethodCallHandler(
          const MethodChannel('app.teum/device'),
          null,
        ),
      );
      final requests = <Uri>[];
      final bundled = parsePackCatalog(combinedSource);
      final store = PackStore(
        directoryName: 'life-packs',
        catalogUrl: lifeCatalogUrl,
        directoryProvider: () async => dir,
        bundledCatalog: () async => List.of(bundled),
        clientFactory: () => RecordingClient(TestResponse([], 503), requests),
      );
      final model = LifeLibrary(
        packs: store,
        source: () async => combinedSource,
      );
      addTearDown(model.dispose);
      await model.initialize();
      expect(model.lessons.length, 6);
      expect(
        model.packFor('v3-01'),
        same(bundled.singleWhere((p) => p.id == 'v3-01')),
      );
      expect(model.lessonsFor(LifeTrack.everyday).length, 2);
      expect(model.lessonsFor(LifeTrack.buildingBlocks).length, 2);
      expect(model.lessonsFor(LifeTrack.bonus).length, 2);
      expect(model.packs.installed.keys, unorderedEquals(['life-01', 'bb-02']));
      expect(model.nextLesson?.id, 'v3-01');
      final continuation = model.nextLessonFor(LifeTrack.buildingBlocks)!;
      expect(continuation.id, 'bb-02');
      expect(continuation.title, 'Plans with a colleague');
      expect(continuation.references, isNotEmpty);
      expect(
        model.file('bb-02', 'lesson.m4a'),
        '${previousFolder.path}/lesson.m4a',
      );
      expect(model.state('bb-02').resumeAt(1), 1188000);
      expect(
        model.state('bb-02', mode: LifeLessonMode.review).resumeAt(1001),
        57000,
      );
      expect(model.file('life-01', 'lesson.m4a'), '${folder.path}/lesson.m4a');
      expect(model.state('life-01').resumeAt(1), 118000);
      expect(
        model.state('life-01', mode: LifeLessonMode.rehearsal).completed,
        isTrue,
      );
      expect(
        model.state('life-01', mode: LifeLessonMode.review).resumeAt(1001),
        16000,
      );
      expect(model.state('bb-01').positionMs, 0);
      expect(File('${root.path}/catalog.json').readAsStringSync(), oldText);
      await model.refreshCatalog();
      expect(requests.single.toString(), endsWith('/life-course-v3.json'));
      expect(model.packs.error, isNotEmpty);
      expect(model.lessonsFor(LifeTrack.everyday).length, 2);
      expect(model.lessonsFor(LifeTrack.buildingBlocks).length, 2);
      expect(model.lessonsFor(LifeTrack.bonus).length, 2);
      expect(File('${folder.path}/pack.json').readAsStringSync(), marker);
      expect(File('${folder.path}/lesson.m4a').readAsBytesSync(), [1, 2, 3, 4]);
      expect(File('${previousFolder.path}/lesson.m4a').readAsBytesSync(), [
        4,
        3,
        2,
        1,
      ]);
      expect(model.progress.keys.toSet(), progress.keys.toSet());
    },
  );

  test(
    'deleting and restoring V3 audio preserves all three saved sessions and the notes',
    () async {
      final dir = Directory.systemTemp.createTempSync('teum-delete-course-');
      addTearDown(() => dir.deleteSync(recursive: true));
      final fixture = fixtureCatalog();
      final packJson = (fixture['packs'] as List).singleWhere(
        (p) => p['id'] == 'v3-01',
      );
      final archive = utf8.encode('test recording');
      packJson['downloadBytes'] = archive.length;
      packJson['sha256'] = sha256.convert(archive).toString();
      final source = jsonEncode(fixture);
      final shelf = PackStore(
        directoryName: 'life-packs',
        catalogUrl: lifeCatalogUrl,
        directoryProvider: () async => dir,
        catalogProvider: () async => source,
        clientFactory: () => TestClient(TestResponse(archive)),
        extract: (_, destination, files) async {
          for (final f in files.entries) {
            await File(
              '$destination/${f.key}',
            ).writeAsBytes(List.filled(f.value, 1));
          }
        },
      );
      final model = LifeLibrary(packs: shelf, source: () async => source);
      addTearDown(model.dispose);
      await model.initialize();
      final pack = model.packFor('v3-01')!;
      final saved = {
        for (final mode in LifeLessonMode.values)
          mode.progressKey(pack.id): LifeProgress(
            positionMs: (mode.index + 1) * 10000,
            durationMs: 120000,
            revision: mode.progressRevision(pack.revision),
          ),
      };
      model.progress = Map.of(saved);
      expect(await shelf.download(pack), isTrue);
      expect(model.installedBytesFor(LifeTrack.everyday), 6);
      final path = model.file(pack.id, 'lesson.m4a')!;
      expect(File(path).existsSync(), isTrue);
      await shelf.remove(pack.id);
      expect(File(path).existsSync(), isFalse);
      expect(model.installedBytesFor(LifeTrack.everyday), 0);
      expect(model.lessonsFor(LifeTrack.everyday).first.references, isNotEmpty);
      expect(model.progress, saved);
      expect(await shelf.download(pack), isTrue);
      expect(model.file(pack.id, 'lesson.m4a'), path);
      expect(model.progress, saved);
    },
  );

  test(
    'a partial refresh cannot hide bundled bonus packs or remove their reference text',
    () async {
      final dir = Directory.systemTemp.createTempSync('teum-partial-course-');
      addTearDown(() => dir.deleteSync(recursive: true));
      final model = LifeLibrary(
        source: () async => combinedSource,
        packs: PackStore(
          directoryName: 'life-packs',
          catalogUrl: lifeCatalogUrl,
          directoryProvider: () async => dir,
          catalogProvider: () async => combinedSource,
          clientFactory:
              () => TestClient(
                TestResponse(
                  utf8.encode(
                    jsonEncode(
                      fixtureCatalog(includeMain: false, includeBonus: false),
                    ),
                  ),
                ),
              ),
        ),
      );
      addTearDown(model.dispose);
      await model.initialize();
      await model.refreshCatalog();
      expect(model.packs.catalog.length, 2);
      expect(model.lessons.length, 6);
      expect(model.packFor('bb-02'), isNotNull);
      expect(model.packFor('life-02'), isNotNull);
      expect(model.lessonsFor(LifeTrack.bonus).last.references, isNotEmpty);
    },
  );

  test(
    'main practice appends to all 120 bonus exercises without changing their saved records',
    () async {
      final store = CollectionMemoryStore();
      final oldRecord = {
        'attempts': 3,
        'updatedAt': 1000,
        'hintsUsed': 1,
        'result': 'withHelp',
      };
      store.values['life-practice-progress-v1'] = jsonEncode({
        'schema': 1,
        'records': {'life-01-reply-1': oldRecord},
      });
      Future<LifePracticeLibrary> load() async {
        final model = LifePracticeLibrary(
          store: store,
          source: () async => legacyPracticeSource,
          additionalSource: () async => addedPracticeSource,
        );
        await model.initialize();
        return model;
      }

      final model = await load();
      addTearDown(model.dispose);
      expect(model.loaded, isTrue);
      expect(model.lessons.length, 31);
      expect(
        model.lessons.entries
            .where((e) => e.key.startsWith('life-'))
            .expand((e) => e.value)
            .length,
        120,
      );
      expect(model.forLesson('bb-01').length, 4);
      expect(await model.record('bb-01-change-1', 'independent'), isTrue);
      final restored = await load();
      addTearDown(restored.dispose);
      expect(restored.records['life-01-reply-1']?.toJson(), oldRecord);
      expect(restored.records['bb-01-change-1']?.result, 'independent');
      expect(restored.records.length, 2);
    },
  );

  test(
    'duplicate supplemental lesson IDs cannot replace legacy practice or history',
    () async {
      final store = CollectionMemoryStore();
      const old = '{"schema":1,"records":{}}';
      store.values['life-practice-progress-v1'] = old;
      final model = LifePracticeLibrary(
        store: store,
        source: () async => legacyPracticeSource,
        additionalSource: () async => legacyPracticeSource,
      );
      addTearDown(model.dispose);
      await model.initialize();
      expect(model.loaded, isFalse);
      expect(model.error, isNotEmpty);
      expect(store.values['life-practice-progress-v1'], old);
    },
  );

  testWidgets(
    'V3 is default and switching editions isolates search and progress at 200% text',
    (tester) async {
      final model = CollectionLibrary();
      await model.initialize();
      model.progress = {
        'life-01': const LifeProgress(
          positionMs: 300000,
          durationMs: 1800000,
          lastPlayed: 200,
        ),
        'bb-02': const LifeProgress(
          positionMs: 30000,
          durationMs: 1800000,
          lastPlayed: 100,
        ),
      };
      final audio = CollectionAudio(model);
      addTearDown(audio.dispose);
      tester.view.physicalSize = const Size(360, 850);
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
                ).copyWith(textScaler: const TextScaler.linear(2)),
                child: child!,
              ),
          home: LifeCourseScreen(audio: audio),
        ),
      );
      await tester.pumpAndSettle();
      expect(
        tester
            .widget<ChoiceChip>(
              find.widgetWithText(ChoiceChip, 'V3 · Everyday'),
            )
            .selected,
        isTrue,
      );
      await reveal(tester, find.text('Open lesson 1'));
      await reveal(tester, find.widgetWithText(ChoiceChip, 'V2 · Patterns'));
      await tester.tap(find.widgetWithText(ChoiceChip, 'V2 · Patterns'));
      await tester.pumpAndSettle();
      await reveal(tester, find.text('Continue lesson 2'));
      expect(find.text('Continue lesson 1'), findsNothing);
      await reveal(tester, find.byType(TextField));
      await tester.enterText(find.byType(TextField), 'weekend');
      await tester.pumpAndSettle();
      await reveal(tester, find.text('Talk about your weekend'));
      expect(find.text('Plans with a colleague'), findsNothing);
      await reveal(tester, find.widgetWithText(ChoiceChip, 'V1 · Original'));
      await tester.tap(find.widgetWithText(ChoiceChip, 'V1 · Original'));
      await tester.pumpAndSettle();
      await reveal(tester, find.text('Continue lesson 1'));
      expect(find.text('Continue lesson 2'), findsNothing);
      await reveal(tester, find.byType(TextField));
      expect(
        tester.widget<TextField>(find.byType(TextField)).controller!.text,
        isEmpty,
      );
      await reveal(
        tester,
        find.text(model.lessonsFor(LifeTrack.bonus).first.title),
      );
      expect(find.text('Talk about your weekend'), findsNothing);
      expect(model.state('life-01').positionMs, 300000);
      expect(model.state('bb-02').positionMs, 30000);
      expect(tester.takeException(), isNull);
      await tester.pumpWidget(const SizedBox());
    },
  );

  testWidgets(
    'a pending download can be deleted on the reopened lesson screen',
    (tester) async {
      final model = CollectionLibrary();
      await model.initialize();
      final audio = CollectionAudio(model);
      addTearDown(audio.dispose);
      final current = model.lessonsFor(LifeTrack.everyday).last;
      model.progress[current.id] = const LifeProgress(
        positionMs: 120000,
        durationMs: 1800000,
      );
      await tester.pumpWidget(
        MaterialApp(
          theme: appTheme(),
          home: LifeLessonScreen(audio: audio, lesson: current),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.byTooltip('Lesson options'), findsNothing);
      (model.packs as CollectionShelf).finishDownload(current.id);
      await tester.pumpAndSettle();
      await reveal(tester, find.text('Resume at 2:00'));
      await tester.tap(find.byTooltip('Lesson options'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Delete audio · keep progress'));
      await tester.pumpAndSettle();
      expect(find.byTooltip('Lesson options'), findsNothing);
      expect(model.packs.installed.containsKey(current.id), isFalse);
      expect(model.packs.installed.containsKey('bb-02'), isTrue);
      expect(model.state(current.id).positionMs, 120000);
      await tester.pumpWidget(const SizedBox());
    },
  );

  testWidgets('a spaced review link opens the right V3 sentences offline', (
    tester,
  ) async {
    final model = CollectionLibrary();
    await model.initialize();
    final audio = CollectionAudio(model);
    addTearDown(audio.dispose);
    final current = model.lessonsFor(LifeTrack.everyday).last;
    expect(current.reviewSource(current.references.first), 1);
    expect(current.reviewSource({'reviewLesson': 2}), isNull);
    model.packs.installed.clear();
    model.progress[current.id] = const LifeProgress(positionMs: 12000);
    await tester.pumpWidget(
      MaterialApp(
        theme: appTheme(),
        home: LifeLessonScreen(audio: audio, lesson: current),
      ),
    );
    await tester.pumpAndSettle();
    final earlier = find.text('1 · Getting around town');
    await reveal(tester, earlier);
    await tester.tap(earlier);
    await tester.pumpAndSettle();
    expect(find.text('V3 · Lesson 1'), findsOneWidget);
    expect(
      tester
          .widget<ChoiceChip>(find.widgetWithText(ChoiceChip, 'Sentences'))
          .selected,
      isTrue,
    );
    await tester.pageBack();
    await tester.pumpAndSettle();
    expect(find.text('V3 · Lesson 2'), findsOneWidget);
    expect(model.state(current.id).positionMs, 12000);
    expect(model.packs.installed, isEmpty);
    await tester.pumpWidget(const SizedBox());
  });

  for (final (id, version) in [
    ('v3-01', 'V3'),
    ('bb-01', 'V2'),
    ('life-01', 'V1'),
  ]) {
    testWidgets(
      'the active-player link opens the exact $version lesson and its saved mode on cold start',
      (tester) async {
        final model = CollectionLibrary();
        final audio =
            CollectionAudio(model)
              ..courseId = id
              ..courseMode = LifeLessonMode.review;
        addTearDown(audio.dispose);
        await tester.pumpWidget(
          MaterialApp(
            theme: appTheme(),
            home: Builder(
              builder:
                  (context) => Scaffold(
                    body: TextButton(
                      onPressed: () => openActiveLifeCourse(context, audio),
                      child: const Text('Open active player'),
                    ),
                  ),
            ),
          ),
        );
        await tester.tap(find.text('Open active player'));
        await tester.pumpAndSettle();
        final screen = tester.widget<LifeLessonScreen>(
          find.byType(LifeLessonScreen),
        );
        expect(screen.lesson.id, id);
        expect(find.text('$version · Lesson 1'), findsOneWidget);
        expect(
          tester
              .widget<ChoiceChip>(
                find.widgetWithText(ChoiceChip, 'Short review'),
              )
              .selected,
          isTrue,
        );
        expect(tester.takeException(), isNull);
        await tester.pumpWidget(const SizedBox());
      },
    );
  }
}

Future<void> reveal(WidgetTester tester, Finder target) async {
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
