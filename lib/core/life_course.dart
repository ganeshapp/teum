import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'packs.dart';
import 'life_modes.dart';

const lifeCatalogUrl =
    'https://raw.githubusercontent.com/ganeshapp/teum-assets/main/life-course-v2.json';
const lifeCatalogAsset = 'assets/data/life_course_v2.json';

enum LifeTrack {
  buildingBlocks('building-blocks', 'Main course'),
  bonus('bonus', 'Bonus material');

  const LifeTrack(this.id, this.label);
  final String id, label;

  static LifeTrack forLessonId(String id) =>
      id.startsWith('bb-') ? buildingBlocks : bonus;
}

class LifeLesson {
  final Map<String, dynamic> json;
  LifeLesson(this.json);
  String get id => json['id'] as String;
  // Existing immutable life-* archives predate collection metadata. Their IDs
  // remain authoritative, including when an old cached catalogue is restored.
  LifeTrack get track => LifeTrack.forLessonId(id);
  bool get isMainCourse => track == LifeTrack.buildingBlocks;
  String get replyPracticeTitle =>
      isMainCourse ? 'Follow the conversation' : 'Understand the reply';
  String get changePracticeTitle =>
      isMainCourse ? 'Make it your own' : 'Change one thing';
  int get number => json['number'] as int;
  String get title => json['title'] as String;
  String get outcome => json['outcome'] as String;
  String get patterns => json['patterns'] as String;
  int get durationMs => json['durationMs'] as int? ?? 1800000;
  List<Map<String, dynamic>> list(String key) =>
      ((json[key] as List?) ?? [])
          .map((v) => Map<String, dynamic>.from(v as Map))
          .toList();
  List<Map<String, dynamic>> get references => list('references');
  List<Map<String, dynamic>> get grammar => list('grammar');
  List<Map<String, dynamic>> get timeline => list('timeline');
  List<Map<String, dynamic>> get chapters => list('chapters');
  bool matches(String query) {
    final q = query.trim().toLowerCase();
    return q.isEmpty ||
        [
          title,
          outcome,
          patterns,
          ...references.expand((r) => [r['ko'], r['en'], r['note']]),
          ...grammar.expand(
            (g) => [g['title'], g['pattern'], g['explanation']],
          ),
        ].join(' ').toLowerCase().contains(q);
  }
}

class LifeProgress {
  final int positionMs, durationMs, revision, lastPlayed;
  final bool completed;
  const LifeProgress({
    this.positionMs = 0,
    this.durationMs = 0,
    this.revision = 1,
    this.lastPlayed = 0,
    this.completed = false,
  });
  factory LifeProgress.fromJson(Map json) => LifeProgress(
    positionMs: (json['positionMs'] as int? ?? 0).clamp(
      0,
      json['durationMs'] as int? ?? 0,
    ),
    durationMs: json['durationMs'] as int? ?? 0,
    revision: json['revision'] as int? ?? 1,
    lastPlayed: json['lastPlayed'] as int? ?? 0,
    completed: json['completed'] == true,
  );
  int resumeAt(int currentRevision) =>
      completed || revision != currentRevision
          ? 0
          : (positionMs - 2000).clamp(0, durationMs);
}

class LifeLibrary extends ChangeNotifier {
  static const _channel = MethodChannel('app.teum/device');
  final PackStore packs;
  final Future<String> Function() _source;
  LifeLibrary({PackStore? packs, Future<String> Function()? source})
    : _source = source ?? (() => rootBundle.loadString(lifeCatalogAsset)),
      packs =
          packs ??
          PackStore(
            catalogUrl: lifeCatalogUrl,
            directoryName: 'life-packs',
            catalogProvider: () => rootBundle.loadString(lifeCatalogAsset),
          ) {
    this.packs.addListener(_changed);
  }
  List<LifeLesson> _outline = [];
  List<AssetPack> _bundledPacks = [];
  Map<String, LifeProgress> progress = {};
  bool loaded = false, _disposed = false;
  String error = '';
  Future<void>? _loading;
  void _changed() {
    if (!_disposed) notifyListeners();
  }

  List<LifeLesson> get lessons {
    final all = {for (final l in _outline) l.id: l};
    for (final pack in _coursePacks.values) {
      all[pack.id] = LifeLesson(Map<String, dynamic>.from(pack.json['course']));
    }
    return all.values.toList()..sort((a, b) {
      final collection = a.track.index.compareTo(b.track.index);
      if (collection != 0) return collection;
      final number = a.number.compareTo(b.number);
      return number == 0 ? a.id.compareTo(b.id) : number;
    });
  }

  Map<String, AssetPack> get _coursePacks {
    final all = <String, AssetPack>{};
    for (final pack in [..._bundledPacks, ...packs.catalog]) {
      if (pack.kind == 'course' &&
          (all[pack.id]?.revision ?? 0) <= pack.revision) {
        all[pack.id] = pack;
      }
    }
    return all;
  }

  AssetPack? packFor(String id) => _coursePacks[id];

  List<LifeLesson> lessonsFor(LifeTrack track) =>
      lessons.where((lesson) => lesson.track == track).toList();

  int completedFor(LifeTrack track) =>
      lessonsFor(track).where((lesson) => state(lesson.id).completed).length;

  int installedBytesFor(LifeTrack track) => packs.installed.values
      .where(
        (pack) =>
            pack.kind == 'course' && LifeTrack.forLessonId(pack.id) == track,
      )
      .fold(0, (total, pack) => total + pack.installedBytes);

  LifeLesson? get nextLesson => nextLessonFor(LifeTrack.buildingBlocks);

  LifeLesson? nextLessonFor(LifeTrack track) {
    final available =
        lessonsFor(track).where((l) => packFor(l.id) != null).toList();
    final started =
        available
            .where((l) => !state(l.id).completed && state(l.id).positionMs > 0)
            .toList()
          ..sort(
            (a, b) => state(b.id).lastPlayed.compareTo(state(a.id).lastPlayed),
          );
    if (started.isNotEmpty) return started.first;
    for (final l in available) {
      if (!state(l.id).completed) return l;
    }
    return available.isEmpty ? null : available.last;
  }

  LifeProgress state(
    String id, {
    LifeLessonMode mode = LifeLessonMode.guided,
  }) => progress[mode.progressKey(id)] ?? const LifeProgress();
  Future<void> initialize() =>
      _loading ??= _load().catchError((Object e) {
        error = 'Couldn’t open the course. Tap retry.';
        _loading = null;
        _changed();
      });
  Future<void> _load() async {
    final source = await _source();
    final json = jsonDecode(source) as Map;
    _bundledPacks = parsePackCatalog(source);
    _outline =
        (json['course'] as List)
            .map((v) => LifeLesson(Map<String, dynamic>.from(v)))
            .toList();
    await packs.initialize();
    await refreshProgress();
    loaded = true;
    error = '';
    _changed();
  }

  Future<void> refreshProgress() async {
    if (kIsWeb || defaultTargetPlatform != TargetPlatform.android) return;
    final values = await _channel.invokeMapMethod<String, dynamic>(
      'courseProgress',
    );
    if (values != null && !_disposed) {
      progress = {
        for (final e in values.entries)
          e.key: LifeProgress.fromJson(e.value as Map),
      };
      _changed();
    }
  }

  String? file(String id, String relative) {
    final pack = packs.installed[id];
    if (pack == null || !pack.files.containsKey(relative)) return null;
    return '${packs.root}/${pack.folder}/$relative';
  }

  Future<void> refreshCatalog() async {
    await initialize();
    await packs.refreshCatalog();
    _changed();
  }

  @override
  void dispose() {
    _disposed = true;
    packs.removeListener(_changed);
    packs.dispose();
    super.dispose();
  }
}
