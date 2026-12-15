import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/audio.dart';
import 'package:teum/core/life_course.dart';
import 'package:teum/core/packs.dart';
import 'package:teum/screens/life_course.dart';
import 'package:teum/ui/design.dart';
import 'packs_test.dart' show TestClient, TestResponse;

final source = File('assets/data/life_course.json').readAsStringSync();

class LifeShelf extends PackStore {
  LifeShelf() {
    catalog = parsePackCatalog(source);
    root = '/test/life';
  }
  @override
  Future<void> initialize() async {}
  @override
  Future<void> remove(String id) async {
    installed.remove(id);
    notifyListeners();
  }
}

class LifeAudio extends OfflineAudio {
  LifeAudio(LifeLibrary library) : super(life: library);
  String? reference;
  @override
  bool get supported => false;
  @override
  Future<void> playReference(String path) async {
    reference = path;
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
      .setMockMethodCallHandler(
        const MethodChannel('app.teum/device'),
        (call) async => <String, dynamic>{},
      );
  final packs = parsePackCatalog(source);
  test(
    '30 complete half-hour lessons with playable references and prior-only review',
    () {
      final outline = (jsonDecode(source)['course'] as List);
      expect(outline.length, 30);
      expect(packs.length, 30);
      expect(
        packs.map((p) => p.json['course']['number']),
        List.generate(30, (i) => i + 1),
      );
      expect(utf8.encode(source).length, lessThan(32000000));
      for (final l in outline) {
        expect(l['available'], true);
        expect(
          (l['reviewLessons'] as List).every((n) => n < l['number']),
          true,
        );
        expect(l['outcome'], isNotEmpty);
      }
      for (final p in packs) {
        final l = LifeLesson(Map<String, dynamic>.from(p.json['course']));
        expect(l.durationMs, closeTo(1800000, 100));
        expect(l.references.length, greaterThan(20));
        expect(l.grammar.length, greaterThanOrEqualTo(3));
        expect(l.timeline.length, greaterThan(250));
        final ids = l.references.map((r) => r['id']).toSet();
        expect(ids.length, l.references.length);
        for (final r in l.references) {
          expect(p.files, contains(r['audio']));
          expect(r['ko'], isNotEmpty);
          expect(r['en'], isNotEmpty);
        }
        for (final g in l.grammar) {
          for (final id in g['examples']) {
            expect(ids, contains(id));
          }
        }
        var end = 900;
        for (final step in l.timeline) {
          expect(step['startMs'], closeTo(end, 1));
          expect(step['speechEndMs'], greaterThan(step['startMs']));
          expect(step['endMs'], greaterThan(step['speechEndMs']));
          expect(step['endMs'] - step['speechEndMs'], lessThanOrEqualTo(15000));
          if (step['role'] == 'prompt') {
            expect(step['korean'], '');
            expect(
              step['endMs'] - step['speechEndMs'],
              greaterThanOrEqualTo(4500),
            );
          }
          end = step['endMs'];
        }
        expect(end, l.durationMs);
      }
    },
  );
  test(
    'Every new sentence is taught and recalled; review has an earlier source',
    () {
      final plan =
          jsonDecode(
                File('assets/data/life_course_plan.json').readAsStringSync(),
              )['lessons']
              as List;
      for (final p in packs.skip(2)) {
        final l = LifeLesson(Map<String, dynamic>.from(p.json['course']));
        final authored = plan[l.number - 1] as Map;
        expect(authored['available'], true);
        expect(l.json['reviewLessons'], authored['reviewLessons']);
        expect(
          l.references.map((r) => r['id']),
          (authored['references'] as List).map((r) => r['id']),
        );
        for (final r in l.references) {
          final id = r['id'] as String;
          if (id.startsWith('s')) {
            final appearances = l.timeline.where(
              (e) => e['refId'] == id && e['role'] == 'model',
            );
            expect(
              appearances.length,
              greaterThanOrEqualTo(3),
              reason: '${l.id}: $id needs teaching and later retrieval',
            );
            expect(appearances.every((e) => e['korean'] == r['ko']), true);
          }
          final review = RegExp(r'^r(\d+)-(.+)$').firstMatch(id);
          if (review != null) {
            final previousNumber = int.parse(review[1]!);
            expect(previousNumber, lessThan(l.number));
            final previous = LifeLesson(
              Map<String, dynamic>.from(
                packs[previousNumber - 1].json['course'],
              ),
            );
            final original = previous.references.singleWhere(
              (r) => r['id'] == review[2],
            );
            expect(r['ko'], original['ko']);
            expect(r['en'], original['en']);
            // 1.4 labels review:true as "from lesson 1"; use the explicit note.
            expect(r['review'], isNot(true));
            expect(
              r['note'],
              startsWith('Review from lesson $previousNumber.'),
            );
          }
        }
        for (final step in l.timeline.where(
          (e) => e['role'] == 'repeat' || e['role'] == 'respond',
        )) {
          expect(
            step['endMs'] - step['speechEndMs'],
            greaterThanOrEqualTo(4500),
          );
        }
      }
    },
  );
  test(
    'A two-lesson install refreshes to all 30 and retains the catalog offline',
    () async {
      final dir = Directory.systemTemp.createTempSync('teum-life-refresh-');
      addTearDown(() => dir.deleteSync(recursive: true));
      final oldCatalog = jsonDecode(source) as Map<String, dynamic>;
      oldCatalog['packs'] = (oldCatalog['packs'] as List).take(2).toList();
      for (final outline in oldCatalog['course']) {
        outline['available'] = outline['number'] <= 2;
      }
      final bundled = jsonEncode(oldCatalog);
      PackStore shelf(int status) => PackStore(
        directoryName: 'life-packs',
        catalogUrl: lifeCatalogUrl,
        directoryProvider: () async => dir,
        catalogProvider: () async => bundled,
        clientFactory:
            () => TestClient(TestResponse(utf8.encode(source), status)),
      );
      final first = LifeLibrary(packs: shelf(200), source: () async => bundled);
      await first.initialize();
      expect(first.packs.catalog.length, 2);
      await first.refreshCatalog();
      expect(first.packs.error, isEmpty);
      expect(first.packs.catalog.length, 30);
      expect(first.lessons.last.references, isNotEmpty);
      expect(first.lessons.last.matches('검은색 지갑'), true);
      first.dispose();

      final offline = LifeLibrary(
        packs: shelf(503),
        source: () async => bundled,
      );
      addTearDown(offline.dispose);
      await offline.initialize();
      expect(offline.packs.catalog.length, 30);
      expect(offline.lessons.last.grammar.length, 3);
      await offline.refreshCatalog();
      expect(offline.packs.error, contains('still work offline'));
      expect(offline.lessons.last.matches('검은색 지갑'), true);
    },
  );
  test(
    'Resume survives stored JSON; completion and revisions start safely',
    () {
      final p = LifeProgress.fromJson({
        'positionMs': 1200000,
        'durationMs': 1800000,
        'revision': 1,
        'completed': false,
      });
      expect(p.resumeAt(1), 1198000);
      expect(p.resumeAt(2), 0);
      expect(
        LifeProgress.fromJson({
          'positionMs': 9999999,
          'durationMs': 1800000,
        }).positionMs,
        1800000,
      );
      expect(
        const LifeProgress(
          positionMs: 1800000,
          durationMs: 1800000,
          completed: true,
        ).resumeAt(1),
        0,
      );
    },
  );
  test(
    'Course media allowlist rejects wrong paths and mismatched lesson identity',
    () {
      final json = packs.first.json;
      expect(
        () => AssetPack.fromJson({
          ...json,
          'course': {...json['course'] as Map, 'id': 'life-99'},
        }),
        throwsFormatException,
      );
      expect(
        () => AssetPack.fromJson({
          ...json,
          'files': {'lesson.m4a': 1, 'reference/../../escape.m4a': 1},
          'installedBytes': 2,
        }),
        throwsFormatException,
      );
    },
  );
  test(
    'Deleting a download preserves reference data and progress; search spans notes',
    () async {
      final shelf = LifeShelf();
      final library = LifeLibrary(packs: shelf, source: () async => source);
      addTearDown(library.dispose);
      await library.initialize();
      shelf.installed[shelf.catalog.first.id] = shelf.catalog.first;
      library.progress['life-01'] = const LifeProgress(
        positionMs: 1200000,
        durationMs: 1800000,
        lastPlayed: 123,
      );
      expect(library.nextLessonFor(LifeTrack.bonus)!.id, 'life-01');
      expect(library.nextLesson, isNull);
      expect(library.lessons.first.matches('천천히'), true);
      expect(library.lessons.first.matches('polite request'), true);
      await shelf.remove('life-01');
      expect(library.state('life-01').positionMs, 1200000);
      expect(library.lessons.first.references, isNotEmpty);
      expect(library.file('life-01', 'lesson.m4a'), isNull);
    },
  );
  testWidgets(
    'Pilot reference tabs fit narrow large-text phones; previews keep bookmark',
    (tester) async {
      final shelf = LifeShelf();
      final library = LifeLibrary(packs: shelf, source: () async => source);
      await library.initialize();
      shelf.installed[shelf.catalog.first.id] = shelf.catalog.first;
      library.progress['life-01'] = const LifeProgress(
        positionMs: 1200000,
        durationMs: 1800000,
      );
      final audio = LifeAudio(library);
      addTearDown(audio.dispose);
      tester.view.physicalSize = const Size(360, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      await tester.pumpWidget(
        MaterialApp(
          theme: appTheme(),
          home: MediaQuery(
            data: const MediaQueryData(textScaler: TextScaler.linear(1.5)),
            child: LifeLessonScreen(
              audio: audio,
              lesson: library.lessons.first,
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);
      await tester.ensureVisible(find.text('Sentences'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Sentences'));
      await tester.pumpAndSettle();
      await tester.scrollUntilVisible(
        find.byType(TextField),
        200,
        scrollable:
            find
                .descendant(
                  of: find.byType(ListView),
                  matching: find.byType(Scrollable),
                )
                .first,
      );
      await tester.pumpAndSettle();
      await tester.enterText(find.byType(TextField), 'slowly');
      await tester.pumpAndSettle();
      await tester.scrollUntilVisible(
        find.text('천천히 말해 주세요.'),
        200,
        scrollable:
            find
                .descendant(
                  of: find.byType(ListView),
                  matching: find.byType(Scrollable),
                )
                .first,
      );
      await tester.pumpAndSettle();
      expect(find.text('Please speak slowly.'), findsOneWidget);
      await tester.tap(find.byTooltip('Hear Please speak slowly.'));
      await tester.pumpAndSettle();
      expect(audio.reference, endsWith('/reference/slow.m4a'));
      expect(library.state('life-01').positionMs, 1200000);
      expect(tester.takeException(), isNull);
      await tester.pumpWidget(const SizedBox());
    },
  );
}
