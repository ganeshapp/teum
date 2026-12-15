import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'storage.dart';

enum SceneRecallMode {
  learn('Explore', 'Read the words and listen when you want.'),
  korean('Cover Korean', 'Say the Korean, then uncover one answer.'),
  english('Cover English', 'Recall the meaning, then uncover one answer.'),
  picture('Picture only', 'Name an object from its picture, then uncover it.');

  const SceneRecallMode(this.label, this.instruction);
  final String label, instruction;
}

enum SceneRecallRating { again, recalled }

class SceneAudioReference {
  final String lessonId, referenceId;
  const SceneAudioReference(this.lessonId, this.referenceId);

  factory SceneAudioReference.fromJson(Map<String, dynamic> json) =>
      SceneAudioReference(_text(json, 'lessonId'), _text(json, 'referenceId'));
}

/// All diagram codes are explicit; an unsupported object must never fall back
/// to a plausible but unrelated picture.
class SceneVisual {
  static const codes = <String, List<String>>{
    'count': [
      'one',
      'two',
      'three',
      'four',
      'five',
      'six',
      'seven',
      'eight',
      'nine',
      'ten',
    ],
    'clock': [
      'one-oclock',
      'two-oclock',
      'three-thirty',
      'four-fifteen',
      'five-forty-five',
      'six-ten',
      'seven-twenty',
      'eight-fifty',
    ],
    'calendar': [
      'monday',
      'tuesday',
      'wednesday',
      'thursday',
      'friday',
      'saturday',
      'sunday',
      'weekend',
    ],
    'direction': [
      'left',
      'right',
      'straight',
      'cross',
      'turn-around',
      'enter',
      'exit',
      'stop',
    ],
    'position': [
      'above',
      'below',
      'in-front',
      'behind',
      'next-to',
      'between',
      'inside',
      'outside',
      'north',
      'south',
      'east',
      'west',
    ],
    'family': [
      'father',
      'mother',
      'grandfather',
      'grandmother',
      'older-brother-male',
      'older-brother-female',
      'older-sister-male',
      'older-sister-female',
      'younger-brother',
      'younger-sister',
      'son',
      'daughter',
    ],
    'colour': ['red', 'blue', 'yellow', 'green', 'white', 'black'],
    'size': ['big', 'small', 'long', 'short'],
    'weather': [
      'sunny',
      'rainy',
      'cloudy',
      'snowy',
      'windy',
      'hot',
      'cold',
      'foggy',
    ],
    'body': ['head', 'eyes', 'ears', 'nose', 'mouth', 'teeth', 'hand', 'foot'],
    'money': [
      'won-10',
      'won-50',
      'won-100',
      'won-500',
      'won-1000',
      'won-5000',
      'won-10000',
      'won-50000',
    ],
  };
  final String kind, code, speaker;
  final int? count, hour, minute, day, value;
  final List<int> days;
  const SceneVisual({
    required this.kind,
    required this.code,
    this.speaker = 'any',
    this.count,
    this.hour,
    this.minute,
    this.day,
    this.value,
    this.days = const [],
  });

  factory SceneVisual.fromJson(Map<String, dynamic> json) {
    final kind = _text(json, 'kind'), code = _text(json, 'code');
    if (!(codes[kind]?.contains(code) ?? false)) {
      throw FormatException('Unsupported visual: $kind/$code.');
    }
    int number(String key, int min, int max) {
      final n = json[key];
      if (n is! int || n < min || n > max) {
        throw FormatException('Invalid visual $key.');
      }
      return n;
    }

    int? count, hour, minute, day, value;
    var days = <int>[];
    if (kind == 'count') {
      count = number('count', 1, 10);
      if (codes[kind]!.indexOf(code) + 1 != count) {
        throw const FormatException('Count does not match picture.');
      }
    }
    if (kind == 'clock') {
      hour = number('hour', 1, 12);
      minute = number('minute', 0, 59);
      const times = [
        (1, 0),
        (2, 0),
        (3, 30),
        (4, 15),
        (5, 45),
        (6, 10),
        (7, 20),
        (8, 50),
      ];
      if (times[codes[kind]!.indexOf(code)] != (hour, minute)) {
        throw const FormatException('Clock does not match time.');
      }
    }
    if (kind == 'calendar') {
      day = number('day', 1, 7);
      days = code == 'weekend' ? (json['days'] as List).cast<int>() : [day];
      if (code == 'weekend'
          ? day != 6 || !listEquals(days, [6, 7])
          : codes[kind]!.indexOf(code) + 1 != day) {
        throw const FormatException('Calendar highlight does not match day.');
      }
    }
    if (kind == 'money') {
      value = number('value', 10, 50000);
      if (code != 'won-$value') {
        throw const FormatException('Money value does not match picture.');
      }
    }
    final speaker = json['speaker'] as String? ?? 'any';
    if (kind == 'family') {
      if (json['role'] != code ||
          !['male', 'female', 'any'].contains(speaker) ||
          code.endsWith('-female') && speaker != 'female' ||
          code.endsWith('-male') && speaker != 'male') {
        throw const FormatException(
          'Family relationship needs the correct speaker.',
        );
      }
    }
    return SceneVisual(
      kind: kind,
      code: code,
      count: count,
      hour: hour,
      minute: minute,
      day: day,
      value: value,
      days: List.unmodifiable(days),
      speaker: speaker,
    );
  }
}

class ScenePrompt {
  final String id, prompt, korean, english, audioAsset, speaker, role;
  const ScenePrompt({
    required this.id,
    required this.prompt,
    required this.korean,
    required this.english,
    required this.audioAsset,
    this.speaker = '',
    this.role = '',
  });
  factory ScenePrompt.fromJson(Map<String, dynamic> json) => ScenePrompt(
    id: _id(json, 'id'),
    prompt: _text(json, 'prompt'),
    korean: _text(json, 'ko'),
    english: _text(json, 'en'),
    audioAsset: _audioAsset(json, 'audioAsset'),
    speaker: json['speaker'] as String? ?? '',
    role: json['role'] as String? ?? '',
  );
}

class VisualSceneItem {
  final String id, korean, english, phraseKorean, phraseEnglish, note;
  final String wordAudioAsset, phraseAudioAsset;
  final double x, y;
  final int? tileIndex;
  final SceneVisual? visual;
  final SceneAudioReference? wordAudio, phraseAudio;
  const VisualSceneItem({
    required this.id,
    required this.korean,
    required this.english,
    required this.x,
    required this.y,
    required this.phraseKorean,
    required this.phraseEnglish,
    required this.note,
    required this.wordAudioAsset,
    required this.phraseAudioAsset,
    this.wordAudio,
    this.phraseAudio,
    this.tileIndex,
    this.visual,
  });

  factory VisualSceneItem.fromJson(Map<String, dynamic> json) {
    double coordinate(String key) {
      if (json['visual'] != null && json[key] == null) return .5;
      final n = json[key];
      if (n is! num || !n.isFinite || n <= 0 || n >= 1) {
        throw FormatException('Invalid scene marker $key.');
      }
      return n.toDouble();
    }

    SceneAudioReference? audio(String key) =>
        json[key] == null
            ? null
            : SceneAudioReference.fromJson(_map(json[key]));
    final tile = json['tileIndex'];
    if (tile != null && (tile is! int || tile < 0 || tile > 11)) {
      throw const FormatException('Invalid picture tile.');
    }
    return VisualSceneItem(
      id: _id(json, 'id'),
      korean: _text(json, 'ko'),
      english: _text(json, 'en'),
      x: coordinate('x'),
      y: coordinate('y'),
      phraseKorean: _text(json, 'phraseKo'),
      phraseEnglish: _text(json, 'phraseEn'),
      note: json['note'] as String? ?? '',
      wordAudioAsset: _audioAsset(json, 'wordAudioAsset'),
      phraseAudioAsset: _audioAsset(json, 'phraseAudioAsset'),
      wordAudio: audio('wordAudio'),
      phraseAudio: audio('phraseAudio'),
      tileIndex: tile as int?,
      visual:
          json['visual'] == null
              ? null
              : SceneVisual.fromJson(_map(json['visual'])),
    );
  }
}

class VisualScene {
  static const groups = [
    'First connections',
    'Food and shopping',
    'Finding your way',
    'At home',
    'Free time',
    'Everyday services',
  ];
  static const townCells = <String, (int, int)>{
    'hospital': (0, 0),
    'department-store': (1, 0),
    'shopping-mall': (2, 0),
    'restaurant': (0, 1),
    'bank': (1, 1),
    'convenience-store': (2, 1),
    'supermarket': (0, 2),
    'park': (1, 2),
  };
  final String id,
      title,
      description,
      image,
      imageDescription,
      group,
      visualKind,
      intro,
      tip;
  final int order;
  final double imageAspectRatio;
  final List<String> lessonIds;
  final List<VisualSceneItem> items;
  final List<ScenePrompt> warmup, sayIt, dialogue;
  const VisualScene({
    required this.id,
    required this.title,
    required this.description,
    required this.image,
    required this.imageDescription,
    required this.imageAspectRatio,
    required this.lessonIds,
    required this.items,
    required this.group,
    required this.order,
    required this.visualKind,
    required this.intro,
    required this.tip,
    required this.warmup,
    required this.sayIt,
    required this.dialogue,
  });
  bool get hasAtlas => visualKind == 'image' && items.first.tileIndex != null;
  int get atlasRows => (items.length / 4).ceil();
  bool matches(String query) {
    final needle = query.trim().toLowerCase();
    return needle.isEmpty ||
        [
          title,
          description,
          group,
          ...items.expand(
            (i) => [i.korean, i.english, i.phraseKorean, i.phraseEnglish],
          ),
        ].join(' ').toLowerCase().contains(needle);
  }

  List<ScenePrompt> prompts(String section) => switch (section) {
    'warmup' => warmup,
    'say-it' => sayIt,
    'dialogue' => dialogue,
    _ => const [],
  };
  factory VisualScene.fromJson(Map<String, dynamic> json) {
    final kind = _text(json, 'visualKind');
    if (!['image', 'tiles', 'map'].contains(kind)) {
      throw const FormatException('Unknown visual format.');
    }
    final image = json['image'] as String? ?? '';
    if (kind == 'image' &&
        !RegExp(r'^assets/scenes/[a-z0-9-]+\.png$').hasMatch(image)) {
      throw const FormatException('Invalid scene image path.');
    }
    final ratio = json['imageAspectRatio'] ?? 1.5;
    if (ratio is! num || !ratio.isFinite || ratio < .5 || ratio > 3) {
      throw const FormatException('Invalid scene image shape.');
    }
    final items =
        (json['items'] as List)
            .map((v) => VisualSceneItem.fromJson(_map(v)))
            .toList();
    if (items.isEmpty ||
        items.length > 12 ||
        items.map((i) => i.id).toSet().length != items.length) {
      throw const FormatException('Scene items must have unique identities.');
    }
    if (kind == 'tiles' && items.any((i) => i.visual == null) ||
        kind != 'tiles' && items.any((i) => i.visual != null)) {
      throw const FormatException('Picture types must match the unit.');
    }
    final tiles = items.where((i) => i.tileIndex != null).toList();
    if (tiles.isNotEmpty &&
        (kind != 'image' ||
            tiles.length != items.length ||
            !listEquals(
              tiles.map((i) => i.tileIndex).toList(),
              List.generate(items.length, (i) => i),
            ))) {
      throw const FormatException('Atlas tiles must be complete and ordered.');
    }
    if (tiles.isNotEmpty) {
      final rows = (items.length / 4).ceil();
      if (items.length % 4 != 0 ||
          json['tileColumns'] != 4 ||
          json['tileRows'] != rows) {
        throw const FormatException(
          'Atlas dimensions do not match its pictures.',
        );
      }
      for (final item in items) {
        final index = item.tileIndex!;
        if ((item.x - (index % 4 + .5) / 4).abs() > .001 ||
            (item.y - (index ~/ 4 + .5) / rows).abs() > .001) {
          throw const FormatException(
            'Atlas coordinates do not match its tiles.',
          );
        }
      }
    }
    if (kind == 'map') {
      if (items.length != townCells.length) {
        throw const FormatException('Town map needs every location.');
      }
      for (final item in items) {
        final cell = townCells[item.id];
        if (cell == null ||
            (item.x - (cell.$1 + .5) / 3).abs() > .001 ||
            (item.y - (cell.$2 + .5) / 3).abs() > .001) {
          throw const FormatException('Town coordinates do not match the map.');
        }
      }
    }
    final lessons = (json['lessonIds'] as List).cast<String>();
    if (lessons.any((l) => !RegExp(r'^life-\d{2}$').hasMatch(l))) {
      throw const FormatException('Invalid related lessons.');
    }
    final group = _text(json, 'group'), order = json['order'];
    if (!groups.contains(group) || order is! int || order < 1 || order > 30) {
      throw const FormatException('Invalid unit grouping.');
    }
    List<ScenePrompt> prompts(String key, int length) {
      final entries =
          (json[key] as List)
              .map((v) => ScenePrompt.fromJson(_map(v)))
              .toList();
      if (entries.length != length ||
          entries.map((p) => p.id).toSet().length != length) {
        throw FormatException('Incomplete $key practice.');
      }
      return List.unmodifiable(entries);
    }

    final dialogue = prompts('dialogue', 6);
    for (final (i, line) in dialogue.indexed) {
      if (line.role != (i.isEven ? 'partner' : 'learner') ||
          line.speaker.isEmpty) {
        throw const FormatException('Dialogue turns must alternate.');
      }
    }
    return VisualScene(
      id: _id(json, 'id'),
      title: _text(json, 'title'),
      description: _text(json, 'description'),
      image: image,
      imageDescription:
          json['imageDescription'] as String? ?? 'Numbered learning pictures.',
      imageAspectRatio: ratio.toDouble(),
      lessonIds: List.unmodifiable(lessons),
      items: List.unmodifiable(items),
      group: group,
      order: order,
      visualKind: kind,
      intro: _text(json, 'intro'),
      tip: _text(json, 'tip'),
      warmup: prompts('warmup', 2),
      sayIt: prompts('sayIt', 3),
      dialogue: dialogue,
    );
  }
  static List<VisualScene> parse(String source) {
    try {
      final json = _map(jsonDecode(source));
      if (json['schema'] != 1) {
        throw const FormatException('Unsupported visual vocabulary format.');
      }
      final scenes =
          (json['scenes'] as List)
              .map((v) => VisualScene.fromJson(_map(v)))
              .toList();
      if (scenes.isEmpty ||
          scenes.map((s) => s.id).toSet().length != scenes.length ||
          scenes.map((s) => s.order).toSet().length != scenes.length) {
        throw const FormatException(
          'Units need unique identities and positions.',
        );
      }
      scenes.sort((a, b) => a.order.compareTo(b.order));
      return List.unmodifiable(scenes);
    } on FormatException {
      rethrow;
    } catch (_) {
      throw const FormatException('Incomplete visual vocabulary content.');
    }
  }
}

class SceneRecallRecord {
  final SceneRecallRating rating;
  final int attempts, lastRatedMs;
  const SceneRecallRecord({
    required this.rating,
    required this.attempts,
    required this.lastRatedMs,
  });
  Map<String, dynamic> toJson() => {
    'rating': rating.name,
    'attempts': attempts,
    'lastRatedMs': lastRatedMs,
  };

  factory SceneRecallRecord.fromJson(Map<String, dynamic> json) {
    final rating =
        SceneRecallRating.values
            .where((r) => r.name == json['rating'])
            .firstOrNull;
    final attempts = json['attempts'], lastRatedMs = json['lastRatedMs'];
    if (rating == null ||
        attempts is! int ||
        attempts < 1 ||
        lastRatedMs is! int ||
        lastRatedMs < 0) {
      throw const FormatException('Invalid scene recall record.');
    }
    return SceneRecallRecord(
      rating: rating,
      attempts: attempts,
      lastRatedMs: lastRatedMs,
    );
  }
}

/// Scene recall is deliberately independent of audio completion and FSRS cards.
/// A failed write never changes the in-memory learning record.
class VisualSceneLibrary extends ChangeNotifier {
  /// Route changes must not create competing snapshots of the same history.
  /// This app-lifetime instance also keeps pending saves and initialization
  /// alive when the learner leaves and reopens the course.
  static final shared = VisualSceneLibrary();
  final LocalStore store;
  final Future<String> Function() source;
  VisualSceneLibrary({LocalStore? store, Future<String> Function()? source})
    : store = store ?? LocalStore(),
      source =
          source ??
          (() => rootBundle.loadString('assets/data/visual_scenes.json'));

  List<VisualScene> scenes = [];
  Map<String, SceneRecallRecord> _records = {};
  Map<String, SceneRecallRecord> get records => Map.unmodifiable(_records);
  bool loaded = false, _disposed = false, _progressReadable = true;
  String error = '', progressError = '';
  Future<void>? _loading;
  Future<void> _writes = Future<void>.value();

  Future<void> initialize() => _loading ??= _load();

  Future<void> _load() async {
    try {
      scenes = VisualScene.parse(await source());
      try {
        final saved = await store.read('visual-scene-progress');
        if (saved != null) {
          final json = _map(jsonDecode(saved));
          if (json['schema'] != 1) {
            throw const FormatException('Unsupported saved scene practice.');
          }
          final entries = _map(json['records']);
          _records = entries.map(
            (key, value) =>
                MapEntry(key, SceneRecallRecord.fromJson(_map(value))),
          );
        }
      } catch (_) {
        _progressReadable = false;
        progressError =
            'Saved scene practice could not be read. You can still explore; the saved file has been kept unchanged.';
      }
      loaded = true;
      error = '';
    } catch (_) {
      error = 'Couldn’t open the visual vocabulary. Try again.';
      _loading = null;
    }
    _notify();
  }

  static String progressKey(
    String sceneId,
    String itemId,
    SceneRecallMode mode,
  ) => '$sceneId:$itemId:${mode.name}';

  SceneRecallRecord? record(
    String sceneId,
    String itemId,
    SceneRecallMode mode,
  ) => _records[progressKey(sceneId, itemId, mode)];

  Future<void> rate(
    VisualScene scene,
    VisualSceneItem item,
    SceneRecallMode mode,
    SceneRecallRating rating, {
    DateTime? at,
  }) {
    if (mode == SceneRecallMode.learn ||
        !scenes.any(
          (s) => s.id == scene.id && s.items.any((i) => i.id == item.id),
        )) {
      return Future.error(
        ArgumentError('Choose a recall direction and a scene item.'),
      );
    }
    return _rateKey(progressKey(scene.id, item.id, mode), rating, at: at);
  }

  static String promptKey(String sceneId, String section, String promptId) =>
      '$sceneId:activity:$section:$promptId';

  SceneRecallRecord? promptRecord(
    String sceneId,
    String section,
    String promptId,
  ) => _records[promptKey(sceneId, section, promptId)];

  Future<void> ratePrompt(
    VisualScene scene,
    String section,
    ScenePrompt prompt,
    SceneRecallRating rating, {
    DateTime? at,
  }) {
    if (!scenes.any(
      (s) =>
          s.id == scene.id && s.prompts(section).any((p) => p.id == prompt.id),
    )) {
      return Future.error(ArgumentError('Choose a prompt in this unit.'));
    }
    return _rateKey(promptKey(scene.id, section, prompt.id), rating, at: at);
  }

  Future<void> _rateKey(String key, SceneRecallRating rating, {DateTime? at}) {
    final job = _writes.then((_) async {
      if (!_progressReadable) throw StateError(progressError);
      final next = Map<String, SceneRecallRecord>.from(_records);
      next[key] = SceneRecallRecord(
        rating: rating,
        attempts: (_records[key]?.attempts ?? 0) + 1,
        lastRatedMs: (at ?? DateTime.now()).millisecondsSinceEpoch,
      );
      await store.write(
        'visual-scene-progress',
        jsonEncode({
          'schema': 1,
          'records': next.map((k, v) => MapEntry(k, v.toJson())),
        }),
      );
      _records = next;
      progressError = '';
      _notify();
    });
    _writes = job.catchError((Object _) {});
    return job;
  }

  void _notify() {
    if (!_disposed) notifyListeners();
  }

  @override
  void dispose() {
    _disposed = true;
    super.dispose();
  }
}

Map<String, dynamic> _map(dynamic value) {
  if (value is! Map) throw const FormatException('Expected an object.');
  return Map<String, dynamic>.from(value);
}

String _text(Map<String, dynamic> json, String key) {
  final value = json[key];
  if (value is! String || value.trim().isEmpty) {
    throw FormatException('Missing $key.');
  }
  return value;
}

String _id(Map<String, dynamic> json, String key) {
  final value = _text(json, key);
  if (!RegExp(r'^[a-z0-9]+(?:-[a-z0-9]+)*$').hasMatch(value)) {
    throw FormatException('Invalid $key.');
  }
  return value;
}

String _audioAsset(Map<String, dynamic> json, String key) {
  final value = _text(json, key);
  if (!RegExp(r'^assets/scenes/audio/[a-z0-9-]+\.m4a$').hasMatch(value)) {
    throw FormatException('Invalid bundled recording $key.');
  }
  return value;
}
