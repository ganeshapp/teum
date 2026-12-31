import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/audio.dart';
import 'package:teum/core/life_course.dart';
import 'package:teum/core/life_practice.dart';
import 'package:teum/core/packs.dart';
import 'package:teum/core/storage.dart';
import 'package:teum/screens/life_practice.dart';
import 'package:teum/ui/design.dart';

final practiceSource =
    File('assets/data/life_practice.json').readAsStringSync();
final courseSource = File('assets/data/life_course.json').readAsStringSync();

class PracticeMemoryStore extends LocalStore {
  final values = <String, String>{};
  bool failWrites = false;
  @override
  Future<String?> read(String name) async => values[name];
  @override
  Future<void> write(String name, String data) async {
    if (failWrites) throw const FileSystemException('Disk full');
    values[name] = data;
  }
}

class PracticeShelf extends PackStore {
  PracticeShelf({bool downloaded = true}) {
    catalog = parsePackCatalog(courseSource);
    root = '/practice-test';
    if (downloaded) installed[catalog.first.id] = catalog.first;
  }
  @override
  Future<void> initialize() async {}
}

class PracticeLifeLibrary extends LifeLibrary {
  PracticeLifeLibrary({bool downloaded = true})
    : super(packs: PracticeShelf(downloaded: downloaded));
  @override
  Future<void> initialize() async {}
}

class PracticeAudio extends OfflineAudio {
  final bool available;
  final played = <String>[];
  bool failPlayback = false;
  PracticeAudio({bool downloaded = true, this.available = true})
    : super(life: PracticeLifeLibrary(downloaded: downloaded));
  @override
  bool get supported => available;
  @override
  Future<void> playReference(String path) async {
    if (failPlayback) throw StateError('Missing recording');
    played.add(path);
  }
}

Future<LifePracticeLibrary> practiceLibrary({
  PracticeMemoryStore? store,
}) async {
  final result = LifePracticeLibrary(
    store: store ?? PracticeMemoryStore(),
    source: () async => practiceSource,
  );
  await result.initialize();
  return result;
}

Map<String, dynamic> reference(LifeLesson lesson, String id) =>
    lesson.references.singleWhere((r) => r['id'] == id);

Future<void> showPractice(
  WidgetTester tester,
  LifePracticeLibrary library,
  PracticeAudio audio, {
  String kind = 'reply',
  double scale = 1,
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
            ).copyWith(textScaler: TextScaler.linear(scale)),
            child: child!,
          ),
      home: LifePracticeScreen(
        audio: audio,
        library: library,
        lesson: audio.life.lessons.first,
        kind: kind,
      ),
    ),
  );
  await tester.pumpAndSettle();
}

Future<void> tapVisible(WidgetTester tester, Finder target) async {
  if (target.evaluate().isEmpty) {
    await tester.scrollUntilVisible(target, 250, maxScrolls: 60);
  }
  await tester.ensureVisible(target);
  await tester.pumpAndSettle();
  await tester.tap(target);
  await tester.pumpAndSettle();
}

Finder choiceButton(LifeExercise exercise, PracticeChoice choice) =>
    find.byKey(ValueKey('choice-${exercise.id}-${choice.id}'));

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets(
    'a supplied verb can be heard without revealing or grading the new sentence',
    (tester) async {
      final audio = PracticeAudio();
      final lesson = audio.life.lessons.first;
      final word = lesson.references.firstWhere((r) => r['kind'] == 'word');
      final data = jsonDecode(practiceSource) as Map<String, dynamic>;
      final task = (data['lessons'][0]['exercises'] as List).firstWhere(
        (e) => e['kind'] == 'change',
      );
      task['verbRefId'] = word['id'];
      final model = LifePracticeLibrary(
        store: PracticeMemoryStore(),
        source: () async => jsonEncode(data),
      );
      await model.initialize();
      addTearDown(model.dispose);
      addTearDown(audio.dispose);
      final exercise = model.forLesson(lesson.id, kind: 'change').first;
      await showPractice(tester, model, audio, kind: 'change', scale: 2);
      await tapVisible(tester, find.text('Hear the new verb'));
      expect(audio.played, hasLength(1));
      expect(audio.played.single, endsWith(word['audio'] as String));
      expect(
        find.text(reference(lesson, exercise.answerRefId)['ko']),
        findsNothing,
      );
      expect(model.records, isEmpty);
      await tapVisible(tester, find.text('Reveal the model'));
      await tapVisible(tester, find.text('Said it myself'));
      expect(model.records[exercise.id]?.result, 'independent');
      expect(model.records[exercise.id]?.hintsUsed, 0);
      expect(tester.takeException(), isNull);
    },
  );

  test(
    'all 30 lessons have four valid exercises using their own recorded sentences',
    () async {
      final model = await practiceLibrary();
      addTearDown(model.dispose);
      expect(model.error, isEmpty);
      expect(model.lessons.length, 30);
      expect(model.lessons.values.expand((e) => e).length, 120);
      final packs = parsePackCatalog(courseSource);
      final ids = <String>{};
      for (final pack in packs) {
        final lesson = LifeLesson(
          Map<String, dynamic>.from(pack.json['course']),
        );
        final exercises = model.forLesson(lesson.id);
        expect(exercises.map((e) => e.kind), [
          'reply',
          'reply',
          'change',
          'change',
        ]);
        for (final exercise in exercises) {
          expect(ids.add(exercise.id), isTrue);
          expect(exercise.id, startsWith('${lesson.id}-${exercise.kind}-'));
          expect(exercise.hints.length, 2);
          for (final id in [
            exercise.sourceRefId,
            exercise.answerRefId,
            if (exercise.kind == 'change') exercise.baseRefId,
          ]) {
            final phrase = reference(lesson, id);
            expect(phrase['kind'], 'sentence');
            expect(pack.files, contains(phrase['audio']));
            expect(phrase['ko'], isNotEmpty);
            expect(phrase['en'], isNotEmpty);
          }
          final answer = reference(lesson, exercise.answerRefId);
          for (final hint in exercise.hints) {
            expect(hint.text, isNot(contains(answer['ko'] as String)));
          }
          if (exercise.kind == 'reply') {
            expect(exercise.choices.length, 3);
            expect(exercise.choices.map((c) => c.text).toSet().length, 3);
            expect(
              exercise.choices.singleWhere((c) => c.correct).text,
              answer['en'],
            );
          } else {
            expect(exercise.choices, isEmpty);
            expect(exercise.sourceRefId, exercise.baseRefId);
            expect(
              reference(lesson, exercise.baseRefId)['ko'],
              isNot(answer['ko']),
            );
          }
        }
      }
      final bundled = jsonDecode(
        await rootBundle.loadString(lifePracticeAsset),
      );
      expect(
        (bundled['lessons'] as List)
            .where((l) => (l['lessonId'] as String).startsWith('life-'))
            .toList(),
        jsonDecode(practiceSource)['lessons'],
      );
    },
  );

  test(
    'malformed choices, missing bases and invalid histories never overwrite saved data',
    () async {
      for (final mutate in <void Function(Map<String, dynamic>)>[
        (j) => j['schema'] = 2,
        (j) => j['lessons'].add(j['lessons'].first),
        (j) =>
            j['lessons'][0]['exercises'][0]['choices'][1]['id'] =
                j['lessons'][0]['exercises'][0]['choices'][0]['id'],
        (j) =>
            j['lessons'][0]['exercises'][0]['choices'][1]['text'] =
                j['lessons'][0]['exercises'][0]['choices'][0]['text'],
        (j) => j['lessons'][0]['exercises'][0]['hints'][0]['text'] = ' ',
        (j) => j['lessons'][0]['exercises'][2].remove('baseRefId'),
        (j) =>
            j['lessons'][0]['exercises'][2]['answerRefId'] =
                j['lessons'][0]['exercises'][2]['baseRefId'],
      ]) {
        final json = jsonDecode(practiceSource) as Map<String, dynamic>;
        mutate(json);
        final store = PracticeMemoryStore();
        store.values['life-practice-progress-v1'] = '{unreadable';
        final model = LifePracticeLibrary(
          store: store,
          source: () async => jsonEncode(json),
        );
        await model.initialize();
        expect(model.loaded, isFalse);
        expect(model.error, isNotEmpty);
        expect(await model.record('life-01-reply-1', 'independent'), isFalse);
        expect(store.values['life-practice-progress-v1'], '{unreadable');
        model.dispose();
      }
      final store = PracticeMemoryStore();
      store.values['life-practice-progress-v1'] = '{unreadable';
      final model = await practiceLibrary(store: store);
      addTearDown(model.dispose);
      expect(model.loaded, isFalse);
      expect(await model.record('life-01-reply-1', 'independent'), isFalse);
      expect(store.values['life-practice-progress-v1'], '{unreadable');
      store.values.remove('life-practice-progress-v1');
      await model.initialize();
      expect(model.loaded, isTrue);
    },
  );

  test(
    'concurrent attempts persist separately and support cannot become independent recall',
    () async {
      final store = PracticeMemoryStore();
      store.values['some-other-progress'] = 'untouched';
      final model = await practiceLibrary(store: store);
      addTearDown(model.dispose);
      expect(
        await Future.wait([
          model.record('life-01-reply-1', 'again'),
          model.record('life-01-reply-1', 'independent', hintsUsed: 1),
          model.record('life-01-change-1', 'independent'),
          model.record('life-02-reply-1', 'independent', hintsUsed: 3),
        ]),
        everyElement(isTrue),
      );
      final restored = await practiceLibrary(store: store);
      addTearDown(restored.dispose);
      expect(restored.records['life-01-reply-1']?.attempts, 2);
      expect(restored.records['life-01-reply-1']?.result, 'withHelp');
      expect(restored.records['life-01-reply-1']?.hintsUsed, 1);
      expect(restored.records['life-01-change-1']?.result, 'independent');
      expect(restored.records['life-02-reply-1']?.hintsUsed, 3);
      expect(store.values['some-other-progress'], 'untouched');
      final previous = store.values['life-practice-progress-v1'];
      expect(await model.record('missing', 'independent'), isFalse);
      expect(await model.record('life-01-reply-1', 'invented'), isFalse);
      expect(
        await model.record('life-01-reply-1', 'again', hintsUsed: 4),
        isFalse,
      );
      expect(store.values['life-practice-progress-v1'], previous);
    },
  );

  test(
    'failed saves can retry without losing earlier history or double-counting',
    () async {
      final store = PracticeMemoryStore();
      final model = await practiceLibrary(store: store);
      addTearDown(model.dispose);
      await model.record('life-01-reply-1', 'again');
      final previous = store.values['life-practice-progress-v1'];
      store.failWrites = true;
      expect(await model.record('life-01-reply-1', 'independent'), isFalse);
      expect(model.records['life-01-reply-1']?.attempts, 1);
      expect(model.records['life-01-reply-1']?.result, 'again');
      expect(store.values['life-practice-progress-v1'], previous);
      store.failWrites = false;
      expect(await model.record('life-01-reply-1', 'independent'), isTrue);
      expect(model.records['life-01-reply-1']?.attempts, 2);
      expect(model.error, isEmpty);
    },
  );

  test('disposing during initialization does not notify or throw', () async {
    final source = Completer<String>();
    final model = LifePracticeLibrary(
      store: PracticeMemoryStore(),
      source: () => source.future,
    );
    final loading = model.initialize();
    model.dispose();
    source.complete(practiceSource);
    await loading;
    expect(model.loaded, isFalse);
  });

  testWidgets(
    'reply answer stays hidden until reveal and the first wrong choice is final',
    (tester) async {
      final model = await practiceLibrary();
      final audio = PracticeAudio();
      addTearDown(model.dispose);
      addTearDown(audio.dispose);
      final semantics = tester.ensureSemantics();
      final exercise = model.forLesson('life-01', kind: 'reply').first;
      final korean =
          reference(audio.life.lessons.first, exercise.answerRefId)['ko']
              as String;
      await showPractice(tester, model, audio);
      expect(find.text(korean), findsNothing);
      expect(find.bySemanticsLabel(korean), findsNothing);
      expect(find.text(exercise.hints[1].text), findsNothing);
      for (final choice in exercise.choices) {
        expect(
          tester
              .widget<OutlinedButton>(choiceButton(exercise, choice))
              .onPressed,
          isNull,
        );
      }
      await tapVisible(tester, find.text('Listen to the reply'));
      expect(audio.played.length, 1);
      expect(find.text(korean), findsNothing);
      final wrong = exercise.choices.firstWhere((c) => !c.correct);
      await tapVisible(tester, choiceButton(exercise, wrong));
      expect(model.records[exercise.id]?.result, 'again');
      expect(model.records[exercise.id]?.attempts, 1);
      for (final choice in exercise.choices) {
        expect(
          tester
              .widget<OutlinedButton>(choiceButton(exercise, choice))
              .onPressed,
          isNull,
        );
      }
      await tester.scrollUntilVisible(find.text(korean), 250);
      expect(find.text(korean), findsOneWidget);
      expect(find.text(wrong.feedback), findsOneWidget);
      await tapVisible(tester, find.text('Next situation'));
      final second = model.forLesson('life-01', kind: 'reply')[1];
      expect(
        find.text(
          reference(audio.life.lessons.first, second.answerRefId)['ko'],
        ),
        findsNothing,
      );
      expect(find.text('Reveal the model'), findsNothing);
      expect(model.records[exercise.id]?.attempts, 1);
      semantics.dispose();
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    'unaided listening stays independent after a failed replay; transcript use counts as help',
    (tester) async {
      final model = await practiceLibrary();
      final audio = PracticeAudio();
      addTearDown(model.dispose);
      addTearDown(audio.dispose);
      final exercises = model.forLesson('life-01', kind: 'reply');
      await showPractice(tester, model, audio);
      await tapVisible(tester, find.text('Listen to the reply'));
      await tapVisible(
        tester,
        choiceButton(
          exercises[0],
          exercises[0].choices.singleWhere((c) => c.correct),
        ),
      );
      expect(model.records[exercises[0].id]?.result, 'independent');
      expect(model.records[exercises[0].id]?.hintsUsed, 0);
      audio.failPlayback = true;
      await tapVisible(tester, find.text('Hear the model'));
      expect(model.records[exercises[0].id]?.result, 'independent');
      expect(model.records[exercises[0].id]?.attempts, 1);
      expect(find.text('Reading practice · audio unavailable'), findsNothing);
      await tapVisible(tester, find.text('Next situation'));
      await tapVisible(tester, find.text('Need the Korean transcript?'));
      expect(
        find.text(
          reference(audio.life.lessons.first, exercises[1].sourceRefId)['ko'],
        ),
        findsOneWidget,
      );
      await tapVisible(
        tester,
        choiceButton(
          exercises[1],
          exercises[1].choices.singleWhere((c) => c.correct),
        ),
      );
      expect(model.records[exercises[1].id]?.result, 'withHelp');
      expect(model.records[exercises[1].id]?.hintsUsed, 1);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    'missing audio is visibly reading practice and cannot count as independent listening',
    (tester) async {
      final model = await practiceLibrary();
      final audio = PracticeAudio(downloaded: false);
      addTearDown(model.dispose);
      addTearDown(audio.dispose);
      final exercise = model.forLesson('life-01', kind: 'reply').first;
      await showPractice(tester, model, audio);
      expect(find.text('Reading practice · audio unavailable'), findsOneWidget);
      expect(
        find.text(
          reference(audio.life.lessons.first, exercise.sourceRefId)['ko'],
        ),
        findsOneWidget,
      );
      expect(find.text('Listen to the reply'), findsNothing);
      await tapVisible(
        tester,
        choiceButton(exercise, exercise.choices.singleWhere((c) => c.correct)),
      );
      expect(model.records[exercise.id]?.result, 'withHelp');
      expect(model.records[exercise.id]?.hintsUsed, 1);
      expect(audio.played, isEmpty);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    'playback failure exposes text fallback and saving retry retains the original answer',
    (tester) async {
      final store = PracticeMemoryStore()..failWrites = true;
      final model = await practiceLibrary(store: store);
      final audio = PracticeAudio()..failPlayback = true;
      addTearDown(model.dispose);
      addTearDown(audio.dispose);
      final exercise = model.forLesson('life-01', kind: 'reply').first;
      await showPractice(tester, model, audio);
      await tapVisible(tester, find.text('Listen to the reply'));
      expect(find.text('Reading practice · audio unavailable'), findsOneWidget);
      final wrong = exercise.choices.firstWhere((c) => !c.correct);
      await tapVisible(tester, choiceButton(exercise, wrong));
      expect(model.records, isEmpty);
      expect(find.text('Next situation'), findsNothing);
      store.failWrites = false;
      await tapVisible(tester, find.text('Retry saving'));
      expect(model.records[exercise.id]?.result, 'again');
      expect(model.records[exercise.id]?.attempts, 1);
      expect(find.text('Next situation'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    'production reveals one hint at a time, self-checks honestly, and resets next time',
    (tester) async {
      final model = await practiceLibrary();
      final audio = PracticeAudio();
      addTearDown(model.dispose);
      addTearDown(audio.dispose);
      final semantics = tester.ensureSemantics();
      final exercises = model.forLesson('life-01', kind: 'change');
      final first = exercises.first;
      final korean =
          reference(audio.life.lessons.first, first.answerRefId)['ko']
              as String;
      await showPractice(tester, model, audio, kind: 'change', scale: 2);
      expect(find.text(korean), findsNothing);
      expect(find.bySemanticsLabel(korean), findsNothing);
      expect(find.text('Said it myself'), findsNothing);
      expect(find.text(first.hints[0].text), findsNothing);
      await tapVisible(tester, find.text('Give me a small hint'));
      await tester.scrollUntilVisible(find.text(first.hints[0].text), 250);
      expect(find.text(first.hints[0].text), findsOneWidget);
      expect(find.text(first.hints[1].text), findsNothing);
      await tapVisible(tester, find.text('Show the sentence pattern'));
      await tester.scrollUntilVisible(find.text(first.hints[1].text), 250);
      expect(find.text(first.hints[1].text), findsOneWidget);
      expect(find.text(korean), findsNothing);
      expect(model.records, isEmpty);
      await tapVisible(tester, find.text('Reveal the model'));
      await tester.scrollUntilVisible(find.text(korean), 250);
      expect(find.text(korean), findsOneWidget);
      expect(model.records, isEmpty);
      await tapVisible(tester, find.text('Said it with these hints'));
      expect(model.records[first.id]?.result, 'withHelp');
      expect(model.records[first.id]?.hintsUsed, 2);
      await tapVisible(tester, find.text('Next situation'));
      expect(find.text(first.hints[0].text), findsNothing);
      expect(find.text('Said it myself'), findsNothing);
      await tapVisible(tester, find.text('Reveal the model'));
      await tapVisible(tester, find.text('Said it myself'));
      expect(model.records[exercises[1].id]?.result, 'independent');
      expect(model.records[exercises[1].id]?.hintsUsed, 0);
      await tapVisible(tester, find.text('Finish practice'));
      await tapVisible(tester, find.text('Practise again'));
      expect(find.text(korean), findsNothing);
      expect(find.text(first.hints[0].text), findsNothing);
      expect(model.records[first.id]?.attempts, 1);
      semantics.dispose();
      expect(tester.takeException(), isNull);
    },
  );
}
