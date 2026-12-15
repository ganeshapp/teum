import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'storage.dart';

class PracticeHint {
  final String label, text;
  const PracticeHint(this.label, this.text);
}

class PracticeChoice {
  final String id, text, feedback;
  final bool correct;
  const PracticeChoice(this.id, this.text, this.feedback, this.correct);
}

String _text(Map json, String key) {
  final value = json[key];
  if (value is! String || value.trim().isEmpty) {
    throw FormatException('Missing practice $key.');
  }
  return value;
}

class LifeExercise {
  final String id, kind, title, prompt, sourceRefId, baseRefId, answerRefId;
  final String verbRefId;
  final String explanation;
  final List<PracticeHint> hints;
  final List<PracticeChoice> choices;
  const LifeExercise({
    required this.id,
    required this.kind,
    required this.title,
    required this.prompt,
    required this.sourceRefId,
    required this.baseRefId,
    required this.answerRefId,
    this.verbRefId = '',
    required this.explanation,
    required this.hints,
    required this.choices,
  });

  factory LifeExercise.fromJson(Map<String, dynamic> json) {
    final kind = _text(json, 'kind');
    if (!['reply', 'change'].contains(kind)) {
      throw const FormatException('Unknown exercise kind.');
    }
    if (json['hints'] is! List ||
        (json.containsKey('choices') && json['choices'] is! List)) {
      throw const FormatException('Invalid exercise support.');
    }
    final hints =
        (json['hints'] as List).map((dynamic h) {
          if (h is! Map) throw const FormatException('Invalid exercise hint.');
          return PracticeHint(_text(h, 'label'), _text(h, 'text'));
        }).toList();
    final choices =
        ((json['choices'] as List?) ?? []).map((dynamic c) {
          if (c is! Map || c['correct'] is! bool) {
            throw const FormatException('Invalid exercise choice.');
          }
          return PracticeChoice(
            _text(c, 'id'),
            _text(c, 'text'),
            _text(c, 'feedback'),
            c['correct'],
          );
        }).toList();
    final sourceRefId = _text(json, 'sourceRefId');
    final answerRefId = _text(json, 'answerRefId');
    final baseRefId = kind == 'change' ? _text(json, 'baseRefId') : '';
    final verbRefId =
        json.containsKey('verbRefId') ? _text(json, 'verbRefId') : '';
    if (hints.length != 2 ||
        kind == 'reply' &&
            (choices.length != 3 ||
                choices.where((c) => c.correct).length != 1 ||
                choices.map((c) => c.id).toSet().length != choices.length ||
                choices.map((c) => c.text.trim()).toSet().length !=
                    choices.length) ||
        kind == 'change' &&
            (choices.isNotEmpty ||
                baseRefId != sourceRefId ||
                baseRefId == answerRefId)) {
      throw const FormatException('Invalid exercise support.');
    }
    return LifeExercise(
      id: _text(json, 'id'),
      kind: kind,
      title: _text(json, 'title'),
      prompt: _text(json, 'prompt'),
      sourceRefId: sourceRefId,
      baseRefId: baseRefId,
      answerRefId: answerRefId,
      verbRefId: verbRefId,
      explanation: _text(json, 'explanation'),
      hints: List.unmodifiable(hints),
      choices: List.unmodifiable(choices),
    );
  }
}

class PracticeRecord {
  final int attempts, updatedAt, hintsUsed;
  final String result;
  const PracticeRecord({
    this.attempts = 0,
    this.updatedAt = 0,
    this.hintsUsed = 0,
    this.result = '',
  });
  factory PracticeRecord.fromJson(Map<String, dynamic> j) {
    if (j['attempts'] is! int ||
        j['updatedAt'] is! int ||
        j['hintsUsed'] is! int ||
        !['again', 'withHelp', 'independent'].contains(j['result']) ||
        (j['attempts'] as int) < 1 ||
        (j['updatedAt'] as int) < 0 ||
        (j['hintsUsed'] as int) < 0 ||
        (j['hintsUsed'] as int) > 3 ||
        j['result'] == 'independent' && j['hintsUsed'] != 0) {
      throw const FormatException('Invalid practice history.');
    }
    return PracticeRecord(
      attempts: j['attempts'],
      updatedAt: j['updatedAt'],
      hintsUsed: j['hintsUsed'],
      result: j['result'],
    );
  }
  Map<String, dynamic> toJson() => {
    'attempts': attempts,
    'updatedAt': updatedAt,
    'hintsUsed': hintsUsed,
    'result': result,
  };
}

/// Practice evidence is separate from playback completion and FSRS mastery.
class LifePracticeLibrary extends ChangeNotifier {
  final LocalStore store;
  final Future<String> Function() source;
  final Future<String> Function()? additionalSource;
  LifePracticeLibrary({
    LocalStore? store,
    Future<String> Function()? source,
    Future<String> Function()? additionalSource,
  }) : store = store ?? LocalStore(),
       source =
           source ??
           (() => rootBundle.loadString('assets/data/life_practice.json')),
       additionalSource =
           additionalSource ??
           (source == null
               ? (() => rootBundle.loadString(
                 'assets/data/life_building_blocks_practice.json',
               ))
               : null);
  static final shared = LifePracticeLibrary();
  Map<String, List<LifeExercise>> lessons = {};
  Map<String, PracticeRecord> records = {};
  bool loaded = false, _disposed = false;
  String error = '';
  Future<void>? _loading;
  Future<void> _pending = Future.value();

  void _changed() {
    if (!_disposed) notifyListeners();
  }

  Future<void> initialize() =>
      _loading ??= _load().catchError((Object e) {
        error =
            'Couldn’t open practice. Your saved history has not been changed.';
        _loading = null;
        _changed();
      });

  Future<void> _load() async {
    final sources = await Future.wait([
      source(),
      if (additionalSource != null) additionalSource!(),
    ]);
    final parsed = <String, List<LifeExercise>>{};
    final ids = <String>{};
    for (final text in sources) {
      final json = jsonDecode(text);
      if (json is! Map || json['schema'] != 1 || json['lessons'] is! List) {
        throw const FormatException('Unknown practice version.');
      }
      for (final dynamic l in json['lessons'] as List) {
        if (l is! Map || l['exercises'] is! List) {
          throw const FormatException('Invalid practice lesson.');
        }
        final lessonId = _text(l, 'lessonId');
        if (parsed.containsKey(lessonId)) {
          throw const FormatException('Duplicate lesson.');
        }
        final exercises =
            (l['exercises'] as List).map((dynamic e) {
              if (e is! Map) throw const FormatException('Invalid exercise.');
              return LifeExercise.fromJson(Map<String, dynamic>.from(e));
            }).toList();
        for (final e in exercises) {
          if (!e.id.startsWith('$lessonId-${e.kind}-') || !ids.add(e.id)) {
            throw const FormatException(
              'Invalid or duplicate exercise identity.',
            );
          }
        }
        parsed[lessonId] = List.unmodifiable(exercises);
      }
    }
    final history = <String, PracticeRecord>{};
    final saved = await store.read('life-practice-progress-v1');
    if (saved != null) {
      final data = jsonDecode(saved);
      if (data is! Map || data['schema'] != 1 || data['records'] is! Map) {
        throw const FormatException('Unknown history version.');
      }
      for (final entry in (data['records'] as Map).entries) {
        if (entry.key is! String || entry.value is! Map) {
          throw const FormatException('Invalid practice history.');
        }
        history[entry.key as String] = PracticeRecord.fromJson(
          Map<String, dynamic>.from(entry.value as Map),
        );
      }
    }
    if (_disposed) return;
    lessons = Map.unmodifiable(parsed);
    records = Map.unmodifiable(history);
    loaded = true;
    error = '';
    _changed();
  }

  List<LifeExercise> forLesson(String id, {String? kind}) =>
      (lessons[id] ?? []).where((e) => kind == null || e.kind == kind).toList();

  Future<bool> record(String exerciseId, String result, {int hintsUsed = 0}) {
    final future = _pending.then((_) => _record(exerciseId, result, hintsUsed));
    _pending = future.then<void>((_) {}, onError: (Object _) {});
    return future;
  }

  Future<bool> _record(String exerciseId, String result, int hintsUsed) async {
    if (_disposed ||
        !loaded ||
        !lessons.values.expand((l) => l).any((e) => e.id == exerciseId) ||
        !['again', 'withHelp', 'independent'].contains(result) ||
        hintsUsed < 0 ||
        hintsUsed > 3) {
      return false;
    }
    final effective =
        hintsUsed > 0 && result == 'independent' ? 'withHelp' : result;
    final next = {
      ...records,
      exerciseId: PracticeRecord(
        attempts: (records[exerciseId]?.attempts ?? 0) + 1,
        updatedAt: DateTime.now().millisecondsSinceEpoch,
        hintsUsed: hintsUsed,
        result: effective,
      ),
    };
    try {
      await store.write(
        'life-practice-progress-v1',
        jsonEncode({
          'schema': 1,
          'records': next.map((key, value) => MapEntry(key, value.toJson())),
        }),
      );
      records = Map.unmodifiable(next);
      error = '';
      _changed();
      return true;
    } catch (_) {
      error = 'Couldn’t save this attempt. Try saving it again.';
      _changed();
      return false;
    }
  }

  @override
  void dispose() {
    _disposed = true;
    super.dispose();
  }
}
