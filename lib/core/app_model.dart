import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:fsrs/fsrs.dart' as fsrs;
import 'models.dart';
import 'sentences.dart';
import 'storage.dart';
import 'pack_manifest.dart';

class AppModel extends ChangeNotifier {
  final LocalStore store;
  final fsrs.Scheduler scheduler = fsrs.Scheduler(enableFuzzing: false);
  late Dataset dataset;
  Map<String, fsrs.Card> cards = {};
  Map<String, int> successes = {};
  Map<String, int> activity = {};
  Set<int> lessons = {};
  Set<String> saved = {};
  Set<String> practisedSentences = {};
  List<GuidedLesson> guidedLessons = [];
  List<GuidedLesson>? _indexedLessons;
  Map<String, GuidedLesson> _lessonIndex = {};
  int target = 5;
  bool romanization = true;
  bool haptics = true;
  AppModel({LocalStore? store}) : store = store ?? LocalStore();

  void addPackLessons(List<AssetPack> packs) {
    final all = {for (final l in guidedLessons) l.key: l};
    for (final pack in packs) {
      for (final lesson in pack.lessons) {
        all[lesson.key] = lesson;
      }
    }
    guidedLessons = all.values.toList();
    notifyListeners();
  }

  Future<void> load() async {
    dataset = Dataset.parse(
      await store.read('dataset') ??
          await rootBundle.loadString(
            'assets/data/musinsa_korean_dataset.json',
          ),
    );
    guidedLessons = GuidedLesson.parse(
      await rootBundle.loadString('assets/data/guided_lessons.json'),
    );
    final text = await store.read('progress');
    if (text != null) {
      final state = jsonDecode(text) as Map<String, dynamic>;
      if (state['schema'] != 1) {
        throw const FormatException(
          'Unsupported progress version. Your data has been preserved.',
        );
      }
      cards = (state['cards'] as Map<String, dynamic>).map(
        (k, v) => MapEntry(k, fsrs.Card.fromMap(Map<String, dynamic>.from(v))),
      );
      successes = Map<String, int>.from(state['successes'] ?? {});
      activity = Map<String, int>.from(state['activity'] ?? {});
      lessons = Set<int>.from(state['lessons'] ?? []);
      saved = Set<String>.from(state['saved'] ?? []);
      practisedSentences = Set<String>.from(state['practisedSentences'] ?? []);
      target = state['target'] ?? 5;
      romanization = state['romanization'] ?? true;
      haptics = state['haptics'] ?? true;
    }
  }

  Map<String, dynamic> snapshot() => {
    'schema': 1,
    'cards': cards.map((k, v) => MapEntry(k, v.toMap())),
    'successes': successes,
    'activity': activity,
    'lessons': lessons.toList(),
    'saved': saved.toList(),
    'practisedSentences': practisedSentences.toList(),
    'target': target,
    'romanization': romanization,
    'haptics': haptics,
  };
  Future<void> persist() async {
    await store.write('progress', jsonEncode(snapshot()));
    notifyListeners();
  }

  String dayKey(DateTime day) =>
      '${day.year}-${day.month.toString().padLeft(2, '0')}-${day.day.toString().padLeft(2, '0')}';
  int get today => activity[dayKey(DateTime.now())] ?? 0;
  int get totalReviews => activity.values.fold(0, (a, b) => a + b);
  int get activeDays => activity.length;
  bool introduced(Entry entry, Skill skill) =>
      cards.containsKey(entry.cardKey(skill));
  bool known(Entry entry, Skill skill) {
    final key = entry.cardKey(skill), card = cards[key];
    return card != null &&
        card.state == fsrs.State.review &&
        (successes[key] ?? 0) >= 3 &&
        (card.stability ?? 0) >= 7 &&
        scheduler.getCardRetrievability(card) >= .8;
  }

  Skill readingSkill(Entry e) => e.decode ? Skill.decoding : Skill.reading;
  bool readable(Entry e) => known(e, readingSkill(e));
  int learnedCount(Skill skill) =>
      dataset.terms
          .where(
            (e) =>
                skill == Skill.reading
                    ? readable(e)
                    : !e.decode && known(e, skill),
          )
          .length;
  double coverage(Skill skill) {
    final terms =
        skill == Skill.listening
            ? dataset.terms.where((e) => !e.decode)
            : dataset.terms;
    var total = 0, covered = 0;
    for (final e in terms) {
      total += e.frequency;
      if (skill == Skill.reading ? readable(e) : known(e, skill)) {
        covered += e.frequency;
      }
    }
    return total == 0 ? 0 : covered / total;
  }

  int dueCount(Skill skill) {
    final keys =
        dataset.all
            .where((e) => skill == Skill.decoding ? e.decode : !e.decode)
            .map((e) => e.cardKey(skill))
            .toSet();
    final now = DateTime.now().toUtc();
    return cards.entries
        .where((e) => keys.contains(e.key) && !e.value.due.isAfter(now))
        .length;
  }

  List<Entry> queue(Skill skill, {int length = 5, List<Entry>? pool}) {
    final candidates =
        (pool ?? (skill == Skill.decoding ? dataset.decodes : dataset.meanings))
            .where((e) => skill == Skill.decoding ? e.decode : !e.decode)
            .toList();
    final now = DateTime.now().toUtc();
    final due =
        candidates.where((e) {
            final c = cards[e.cardKey(skill)];
            return c != null && !c.due.isAfter(now);
          }).toList()
          ..sort(
            (a, b) => cards[a.cardKey(skill)]!.due.compareTo(
              cards[b.cardKey(skill)]!.due,
            ),
          );
    final fresh = candidates.where((e) => !introduced(e, skill));
    return [...due, ...fresh].take(length).toList();
  }

  String interval(Entry entry, Skill skill, fsrs.Rating rating) {
    final c = cards[entry.cardKey(skill)] ?? fsrs.Card(cardId: 0);
    final due = scheduler
        .reviewCard(c, rating)
        .card
        .due
        .difference(DateTime.now().toUtc());
    if (due.inDays >= 365) return '${(due.inDays / 365).toStringAsFixed(1)}y';
    if (due.inDays >= 1) return '${due.inDays}d';
    if (due.inHours >= 1) return '${due.inHours}h';
    return '${due.inMinutes < 1 ? 1 : due.inMinutes}m';
  }

  Future<void> review(
    Entry entry,
    Skill skill,
    fsrs.Rating rating, {
    DateTime? at,
  }) async {
    if (entry.decode != (skill == Skill.decoding)) {
      throw ArgumentError('Decode words must use decoding practice.');
    }
    final key = entry.cardKey(skill),
        day = dayKey((at ?? DateTime.now()).toLocal());
    final old = cards[key],
        oldSuccess = successes[key],
        oldCount = activity[day];
    cards[key] =
        scheduler
            .reviewCard(
              old ?? fsrs.Card(cardId: DateTime.now().microsecondsSinceEpoch),
              rating,
              reviewDateTime: at?.toUtc(),
            )
            .card;
    successes[key] = rating == fsrs.Rating.again ? 0 : (oldSuccess ?? 0) + 1;
    activity[day] = (oldCount ?? 0) + 1;
    try {
      await persist();
    } catch (_) {
      if (old == null) {
        cards.remove(key);
      } else {
        cards[key] = old;
      }
      if (oldSuccess == null) {
        successes.remove(key);
      } else {
        successes[key] = oldSuccess;
      }
      if (oldCount == null) {
        activity.remove(day);
      } else {
        activity[day] = oldCount;
      }
      rethrow;
    }
  }

  Future<void> completeLesson(int index) async {
    final added = lessons.add(index);
    try {
      await persist();
    } catch (_) {
      if (added) lessons.remove(index);
      rethrow;
    }
  }

  Future<void> toggleSaved(Entry entry) async {
    final wasSaved = saved.contains(entry.key);
    if (wasSaved) {
      saved.remove(entry.key);
    } else {
      saved.add(entry.key);
    }
    try {
      await persist();
    } catch (_) {
      if (wasSaved) {
        saved.add(entry.key);
      } else {
        saved.remove(entry.key);
      }
      rethrow;
    }
  }

  GuidedLesson? lessonFor(WorkSentence sentence) {
    if (!identical(_indexedLessons, guidedLessons)) {
      _indexedLessons = guidedLessons;
      _lessonIndex = {for (final l in guidedLessons) l.key: l};
    }
    return _lessonIndex[sentence.key];
  }

  Future<void> toggleSentence(WorkSentence sentence) => toggleSaved(
    Entry(id: '', korean: sentence.ko, meaning: sentence.en, kind: 'sentence'),
  );
  Future<void> markPractised(Iterable<String> keys) async {
    final old = Set<String>.of(practisedSentences);
    practisedSentences.addAll(keys);
    try {
      await persist();
    } catch (_) {
      practisedSentences = old;
      rethrow;
    }
  }

  Future<void> undoReview(
    String key,
    Map<String, dynamic>? card,
    int? successful,
    String day,
    int? count,
  ) async {
    final oldCard = cards[key],
        oldSuccess = successes[key],
        oldCount = activity[day];
    if (card == null) {
      cards.remove(key);
    } else {
      cards[key] = fsrs.Card.fromMap(card);
    }
    if (successful == null) {
      successes.remove(key);
    } else {
      successes[key] = successful;
    }
    if (count == null) {
      activity.remove(day);
    } else {
      activity[day] = count;
    }
    try {
      await persist();
    } catch (_) {
      if (oldCard != null) cards[key] = oldCard;
      if (oldSuccess != null) successes[key] = oldSuccess;
      if (oldCount != null) activity[day] = oldCount;
      rethrow;
    }
  }

  Future<int> importDataset(String text) async {
    // Fully validate before replacing anything. Progress and retired cards stay intact.
    final next = Dataset.parse(text);
    final preserved =
        next.all.where((e) => Skill.values.any((s) => introduced(e, s))).length;
    await store.write('dataset', text);
    dataset = next;
    notifyListeners();
    return preserved;
  }
}
