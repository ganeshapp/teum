import 'dart:io';
import 'dart:convert';
import 'dart:typed_data';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter/services.dart';
import 'package:fsrs/fsrs.dart' as fsrs;
import 'package:teum/core/app_model.dart';
import 'package:teum/core/models.dart';
import 'package:teum/core/sentences.dart';
import 'package:teum/core/neural_voice.dart';
import 'package:teum/core/speech_worker_native.dart';
import 'package:teum/core/packs.dart';
import 'core_test.dart' show MemoryStore;

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final lessons = GuidedLesson.parse(
    File('assets/data/guided_lessons.json').readAsStringSync(),
  );
  final dataset = Dataset.parse(
    File('assets/data/musinsa_korean_dataset.json').readAsStringSync(),
  );
  test('Version 1 progress loads with new sentence fields absent', () async {
    final store = MemoryStore(),
        before = AppModel(store: MemoryStore())..dataset = dataset;
    addTearDown(before.dispose);
    await before.review(
      dataset.meanings.first,
      Skill.reading,
      fsrs.Rating.good,
    );
    before.lessons.add(0);
    before.saved.add(dataset.meanings.first.key);
    final old = before.snapshot()..remove('practisedSentences');
    store.values['progress'] = jsonEncode(old);
    store.values['dataset'] =
        File('assets/data/musinsa_korean_dataset.json').readAsStringSync();
    final after = AppModel(store: store);
    addTearDown(after.dispose);
    await after.load();
    expect(after.cards.keys, before.cards.keys);
    expect(after.totalReviews, 1);
    expect(after.lessons, {0});
    expect(after.saved, before.saved);
    expect(after.guidedLessons.length, 25);
    expect(after.practisedSentences, isEmpty);
  });
  test('Starter and downloadable pack cover every default lesson step', () {
    final keys =
        (jsonDecode(File('assets/starter/index.json').readAsStringSync())
                as List)
            .cast<String>()
            .toSet();
    for (final step in buildGuidedSteps(lessons.take(1).toList())) {
      final key = clipKey(
        step.text,
        step.language,
        0,
        step.language == 'en' ? 1 : .9,
      );
      expect(keys, contains(key));
      expect(File('assets/starter/$key.m4a').existsSync(), true);
    }
    final packs = parsePackCatalog(
      File('assets/data/packs.json').readAsStringSync(),
    );
    for (final step in buildGuidedSteps(lessons)) {
      final key = clipKey(
        step.text,
        step.language,
        0,
        step.language == 'en' ? 1 : .9,
      );
      expect(packs.any((p) => p.containsClip(key)), true);
    }
  });
  test('Concurrent cached clip requests finish and share one file', () async {
    final dir = Directory.systemTemp.createTempSync('teum-cache-test-');
    final packs = PackStore(directoryProvider: () async => dir);
    final worker = SpeechWorker(
      packs: packs,
      directoryProvider: () async => dir,
    );
    var decodes = 0;
    const channel = MethodChannel('app.teum/device');
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, (call) async {
          if (call.method == 'decodeAudio') {
            decodes++;
            final pcm = Uint8List(lessonSampleRate * 2);
            await File(
              call.arguments['output'],
            ).writeAsBytes([...waveHeader(pcm.length), ...pcm]);
          }
          return null;
        });
    try {
      final clips = await Future.wait([
        worker.clip('Listen to the whole sentence.', 'en', speed: 1),
        worker.clip('Listen to the whole sentence.', 'en', speed: 1),
      ]).timeout(const Duration(seconds: 10));
      expect(clips[0], clips[1]);
      expect(File(clips[0]).lengthSync(), greaterThan(44));
      expect(decodes, 1);
      expect(packs.hasVoice, false);
      expect(
        () => worker.requireClips([
          {
            'text': 'some unrecorded phrase',
            'language': 'en',
            'speaker': 0,
            'speed': 1.0,
          },
        ]),
        throwsA(isA<DownloadNeeded>()),
      );
      final track = await worker.assemble([
        {'path': clips[0], 'pauseMs': 4000},
      ], 'current-lesson-test');
      expect(track['durationMs'], greaterThan(4900));
      await worker.cleanupTracks(track['path']);
    } finally {
      worker.dispose();
      packs.dispose();
      TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
          .setMockMethodCallHandler(channel, null);
      dir.deleteSync(recursive: true);
    }
  });
  test('Curated lessons preserve source sentences and phrase order', () {
    expect(lessons.length, 25);
    expect(dataset.sentences.length, 5313);
    for (final l in lessons) {
      expect(
        l.chunks.map((c) => c.ko).join(' '),
        l.sentence.ko,
        reason: l.title,
      );
      expect(l.chunks.every((c) => c.en.isNotEmpty), true);
      if (l.sentence.source != 'practice') {
        expect(
          dataset.sentences.any(
            (s) => s.ko == l.sentence.ko && s.en == l.sentence.en,
          ),
          true,
          reason: l.title,
        );
      }
    }
    expect(lessons.where((l) => l.sentence.source == 'practice').length, 1);
  });
  test(
    'Guided teaching includes whole, meaning, repeat ladder and blind recall',
    () {
      final l = lessons[1],
          steps = buildGuidedSteps([lessons[1]], spokenGuidance: true);
      expect(steps[1].text, l.sentence.ko);
      expect(steps[2].text, l.sentence.en);
      expect(steps[2].english, l.sentence.en);
      expect(
        steps.firstWhere((s) => s.label == 'A useful word').korean,
        l.words.first.ko,
      );
      final ladder = steps.where((s) => s.label == 'A little more').toList();
      expect(ladder.last.text, l.chunks.skip(1).map((c) => c.ko).join(' '));
      expect(
        steps.where((s) => s.repeat).every((s) => s.pauseMs >= 4000),
        true,
      );
      final recall = steps.singleWhere((s) => s.recall);
      expect(recall.korean, isEmpty);
      expect(recall.pauseMs, greaterThan(responsePause(l.sentence.ko)));
      expect(
        responsePause(l.sentence.ko, extraTime: true),
        greaterThan(responsePause(l.sentence.ko)),
      );
      expect(
        buildGuidedSteps(
          lessons.take(3).toList(),
        ).where((s) => s.label == 'A little later: recall').length,
        3,
      );
    },
  );
  test('Word helper distinguishes particle and fallback explanations', () {
    final l = lessons[1];
    expect(explainWord('자료를', dataset, lesson: l).meaning, isNotEmpty);
    expect(explainWord('뾰쀼쮸', dataset).note, contains('No reliable'));
  });
  test(
    'Regular practice omits spoken fillers while preserving meaning, repeats and recall',
    () {
      final steps = buildGuidedSteps(lessons.take(3).toList());
      expect(steps.first.text, lessons.first.sentence.ko);
      expect(steps[1].text, lessons.first.sentence.en);
      expect(
        steps.any(
          (s) =>
              s.text == 'Good. Let that settle for a moment.' ||
              s.text == 'Listen to the whole sentence.' ||
              s.text.startsWith('Now try it yourself.') ||
              s.text.startsWith('One more time, from memory.'),
        ),
        false,
      );
      expect(steps.where((s) => s.recall).length, 6);
      expect(
        steps
            .where((s) => s.recall)
            .every((s) => s.korean.isEmpty && s.pauseMs >= 6000),
        true,
      );
      expect(steps.any((s) => s.label == 'Say this part'), true);
      expect(steps.any((s) => s.label == 'A little more'), true);
      expect(responsePause(List.filled(120, '한').join()), greaterThan(14000));
    },
  );
  test(
    'Continuous track preserves speech, real response silence, and seek markers',
    () {
      final dir = Directory.systemTemp.createTempSync('teum-track-test-');
      addTearDown(() => dir.deleteSync(recursive: true));
      final clip = File('${dir.path}/clip.wav');
      final pcm = Uint8List(lessonSampleRate * 2); // exactly one second
      ByteData.sublistView(pcm).setInt16(2000, 12345, Endian.little);
      clip.writeAsBytesSync([...waveHeader(pcm.length), ...pcm]);
      final out = assembleLessonTrack([
        {'path': clip.path, 'pauseMs': 4000, 'text': 'one', 'repeat': true},
        {'path': clip.path, 'pauseMs': 6000, 'text': 'two', 'repeat': true},
      ], '${dir.path}/lesson.wav');
      expect(out['durationMs'], 12900);
      final timeline = out['steps'] as List;
      expect(timeline[0]['startMs'], 900);
      expect(timeline[0]['speechEndMs'], 1900);
      expect(timeline[0]['endMs'], 5900);
      expect(timeline[1]['startMs'], 5900);
      final bytes = File(out['path']).readAsBytesSync();
      expect(
        ByteData.sublistView(bytes).getUint32(40, Endian.little),
        bytes.length - 44,
      );
      expect(
        bytes
            .sublist(
              44 + lessonSampleRate * 2 * 2,
              44 + lessonSampleRate * 2 * 5,
            )
            .every((b) => b == 0),
        true,
      );
      expect(timeline.every((s) => !s.containsKey('path')), true);
    },
  );
  test(
    'Practice and bookmarks do not create mastery; undo restores FSRS and counts',
    () async {
      final model = AppModel(store: MemoryStore())..dataset = dataset;
      addTearDown(model.dispose);
      await model.toggleSentence(lessons.first.sentence);
      expect(model.saved, contains(lessons.first.key));
      await model.markPractised([lessons.first.key]);
      expect(model.cards, isEmpty);
      expect(model.totalReviews, 0);
      final word = dataset.meanings.first, day = model.dayKey(DateTime.now());
      await model.review(word, Skill.reading, fsrs.Rating.good);
      expect(model.totalReviews, 1);
      await model.undoReview(
        word.cardKey(Skill.reading),
        null,
        null,
        day,
        null,
      );
      expect(model.cards, isEmpty);
      expect(model.successes, isEmpty);
      expect(model.activity, isEmpty);
    },
  );
}
