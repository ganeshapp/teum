import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:fsrs/fsrs.dart' as fsrs;
import 'package:teum/core/app_model.dart';
import 'package:teum/core/models.dart';
import 'package:teum/core/storage.dart';

class MemoryStore extends LocalStore {
  final values = <String, String>{};
  bool fail = false;
  @override
  Future<String?> read(String key) async => values[key];
  @override
  Future<void> write(String key, String value) async {
    if (fail) throw const FileSystemException('Disk full');
    values[key] = value;
  }
}

String fixture({String id = 't1', String korean = '비용', bool decode = false}) =>
    jsonEncode({
      'generated': '2026-10-30',
      'terms': [
        {
          'id': id,
          'term': korean,
          'meaning': 'cost',
          'study_mode': decode ? 'decode' : 'meaning',
          'freq': 100,
          'learn_order': 1,
          'rank': 1,
          'examples': [
            {'sid': 's1'},
          ],
        },
        {
          'id': 't2',
          'term': '지급수수료',
          'meaning': 'fees paid',
          'study_mode': 'meaning',
          'freq': 50,
          'learn_order': 2,
        },
        {
          'id': 't3',
          'term': '수수료',
          'meaning': 'fee',
          'study_mode': 'meaning',
          'freq': 25,
          'learn_order': 3,
        },
        {
          'id': 't4',
          'term': '무신사',
          'meaning': 'Musinsa',
          'study_mode': 'decode',
          'freq': 200,
          'decode_order': 1,
        },
      ],
      'sentences': [
        {
          'id': 's1',
          'ko': '비용 확인',
          'en': 'Check the cost',
          'source': 'slack-channel',
        },
      ],
    });
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test(
    'Entire supplied dataset validates with resolved workplace examples',
    () {
      final data = Dataset.parse(
        File('assets/data/musinsa_korean_dataset.json').readAsStringSync(),
      );
      expect(data.terms.length, 3840);
      expect(data.meanings.length, 2933);
      expect(data.decodes.length, 907);
      expect(data.phrases.length, 359);
      expect(data.grammar.length, 64);
      expect(data.sentenceCount, 5313);
      expect(data.meanings.first.korean, '드리다');
      expect(data.meanings.first.examples.first.en, isNotEmpty);
    },
  );
  test('Stable Korean identity composes Hangul and normalizes whitespace', () {
    expect(
      canonicalKorean('  \u1106\u116e\u1109\u1175\u11ab\u1109\u1161  '),
      '무신사',
    );
    expect(canonicalKorean('확인\n  부탁'), '확인 부탁');
  });
  test(
    'FSRS reviews reading and listening independently; progress survives import IDs',
    () async {
      final store = MemoryStore();
      final model = AppModel(store: store)..dataset = Dataset.parse(fixture());
      final entry = model.dataset.terms.first;
      final now = DateTime.now().toUtc();
      await model.review(entry, Skill.reading, fsrs.Rating.good, at: now);
      expect(model.cards[entry.cardKey(Skill.reading)]!.due.isAfter(now), true);
      expect(model.cards.containsKey(entry.cardKey(Skill.listening)), false);
      final before = jsonEncode(
        model.cards[entry.cardKey(Skill.reading)]!.toMap(),
      );
      final preserved = await model.importDataset(
        fixture(id: 'new_export_992'),
      );
      expect(preserved, 1);
      expect(model.dataset.terms.first.id, 'new_export_992');
      final restored = AppModel(store: store);
      await restored.load();
      expect(
        jsonEncode(restored.cards[entry.cardKey(Skill.reading)]!.toMap()),
        before,
      );
      expect(restored.totalReviews, 1);
    },
  );
  test(
    'Retired progress survives removal and return in a future dataset',
    () async {
      final model = AppModel(store: MemoryStore())
        ..dataset = Dataset.parse(fixture());
      final entry = model.dataset.terms.first;
      await model.review(entry, Skill.reading, fsrs.Rating.easy);
      await model.importDataset(fixture(korean: '예산'));
      expect(model.cards.containsKey(entry.cardKey(Skill.reading)), true);
      await model.importDataset(fixture(id: 'back'));
      expect(model.introduced(model.dataset.terms.first, Skill.reading), true);
    },
  );
  test('Decode terms cannot become meaning cards', () async {
    final model = AppModel(store: MemoryStore())
      ..dataset = Dataset.parse(fixture());
    final decode = model.dataset.decodes.first;
    expect(model.queue(Skill.reading).every((e) => !e.decode), true);
    expect(model.queue(Skill.listening).every((e) => !e.decode), true);
    expect(model.queue(Skill.decoding).every((e) => e.decode), true);
    await expectLater(
      model.review(decode, Skill.reading, fsrs.Rating.good),
      throwsArgumentError,
    );
    await model.review(decode, Skill.decoding, fsrs.Rating.good);
    expect(model.introduced(decode, Skill.decoding), true);
  });
  test(
    'Failed writes roll back review state and do not replace dataset',
    () async {
      final store = MemoryStore();
      final model = AppModel(store: store)..dataset = Dataset.parse(fixture());
      final before = model.dataset;
      store.fail = true;
      await expectLater(
        model.review(before.terms.first, Skill.reading, fsrs.Rating.good),
        throwsA(isA<FileSystemException>()),
      );
      expect(model.cards, isEmpty);
      expect(model.totalReviews, 0);
      await expectLater(
        model.importDataset(fixture(korean: '예산')),
        throwsA(isA<FileSystemException>()),
      );
      expect(identical(model.dataset, before), true);
    },
  );
  test('Bad imports do not overwrite current data or progress', () async {
    final model = AppModel(store: MemoryStore())
      ..dataset = Dataset.parse(fixture());
    final old = model.dataset;
    await expectLater(
      model.importDataset('{"terms":[]}'),
      throwsFormatException,
    );
    expect(identical(model.dataset, old), true);
    final broken = jsonDecode(fixture());
    broken['terms'][0]['examples'] = [
      {'sid': 'missing'},
    ];
    await expectLater(
      model.importDataset(jsonEncode(broken)),
      throwsFormatException,
    );
    final duplicate = jsonDecode(fixture());
    duplicate['terms'].add(duplicate['terms'][0]);
    await expectLater(
      model.importDataset(jsonEncode(duplicate)),
      throwsFormatException,
    );
  });
  test(
    'Longest dictionary matches avoid counting compound components twice',
    () {
      final matches = matchText('지급수수료 및 비용', Dataset.parse(fixture()).terms);
      expect(matches.map((e) => e.entry.korean), ['지급수수료', '비용']);
      expect(matches.first.start, 0);
      expect(matches.first.end, 5);
    },
  );
  test(
    'Coverage uses retained occurrence weight, not cards merely opened',
    () async {
      final model = AppModel(store: MemoryStore())
        ..dataset = Dataset.parse(fixture());
      final e = model.dataset.terms.first;
      expect(model.coverage(Skill.reading), 0);
      await model.review(e, Skill.reading, fsrs.Rating.easy);
      expect(model.coverage(Skill.reading), 0);
      await model.review(e, Skill.reading, fsrs.Rating.easy);
      await model.review(e, Skill.reading, fsrs.Rating.easy);
      expect(model.known(e, Skill.reading), true);
      expect(model.coverage(Skill.reading), closeTo(100 / 375, .001));
      expect(model.coverage(Skill.listening), 0);
      await model.review(e, Skill.reading, fsrs.Rating.again);
      expect(model.coverage(Skill.reading), 0);
    },
  );
  test(
    'Due cards precede new cards and future cards are not prematurely repeated',
    () async {
      final model = AppModel(store: MemoryStore())
        ..dataset = Dataset.parse(fixture());
      final e = model.dataset.meanings[1];
      await model.review(
        e,
        Skill.reading,
        fsrs.Rating.again,
        at: DateTime.now().toUtc().subtract(const Duration(minutes: 5)),
      );
      expect(model.queue(Skill.reading).first.key, e.key);
      await model.review(e, Skill.reading, fsrs.Rating.easy);
      expect(model.queue(Skill.reading).any((c) => c.key == e.key), false);
    },
  );
}
