import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'packs.dart';
import 'life_modes.dart';

const lifeCatalogUrl =
    'https://raw.githubusercontent.com/ganeshapp/teum-assets/main/life-course-v3.json';
const lifeCatalogAsset = 'assets/data/life_course_v3.json';

enum LifeTrack {
  everyday('v3', 'V3', 'Everyday'),
  buildingBlocks('building-blocks', 'V2', 'Patterns'),
  bonus('bonus', 'V1', 'Original');

  const LifeTrack(this.id, this.version, this.title);
  final String id, version, title;
  String get label => '$version · $title';

  static LifeTrack forLessonId(String id) {
    if (id.startsWith('v3-')) return everyday;
    if (id.startsWith('bb-')) return buildingBlocks;
    return bonus;
  }
}

class LifeLesson {
  final Map<String, dynamic> json;
  LifeLesson(this.json);
  String get id => json['id'] as String;
  // Existing immutable life-* archives predate collection metadata. Their IDs
  // remain authoritative, including when an old cached catalogue is restored.
  LifeTrack get track => LifeTrack.forLessonId(id);
  String get replyPracticeTitle =>
      track == LifeTrack.bonus
          ? 'Understand the reply'
          : 'Follow the conversation';
  String get changePracticeTitle =>
      track == LifeTrack.bonus ? 'Change one thing' : 'Make it your own';
  int get number => json['number'] as int;
  List<int> get reviewLessons => [
    for (final n in (json['reviewLessons'] as List? ?? []))
      if (n is int && n > 0 && n < number) n,
  ];
  int? reviewSource(Map<String, dynamic> ref) {
    final n = ref['reviewLesson'];
    if (n is int && n > 0 && n < number) return n;
    // Only V1's second pilot used the original boolean marker.
    if (track == LifeTrack.bonus && number == 2 && ref['review'] == true) {
      return 1;
    }
    return null;
  }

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
  factory LifeProgress.fromJson(Map json) {
    int read(String field, [int fallback = 0]) {
      final value = json[field];
      return value is int && value >= 0 ? value : fallback;
    }

    final duration = read('durationMs');
    return LifeProgress(
      positionMs: read('positionMs').clamp(0, duration),
      durationMs: duration,
      revision: read('revision', 1),
      lastPlayed: read('lastPlayed'),
      completed: json['completed'] == true,
    );
  }
  int resumeAt(int currentRevision) =>
      completed || revision != currentRevision
          ? 0
          : (positionMs - 2000).clamp(0, durationMs);
}

class LifeLibrary extends ChangeNotifier {
  static const _channel = MethodChannel('app.teum/device');
  late final PackStore packs;
  final Future<String> Function() _source;
  LifeLibrary({PackStore? packs, Future<String> Function()? source})
    : _source =
          source ??
          (() => rootBundle.loadString(lifeCatalogAsset, cache: false)) {
    this.packs =
        packs ??
        PackStore(
          catalogUrl: lifeCatalogUrl,
          directoryName: 'life-packs',
          bundledCatalog: _readBundle,
        );
    this.packs.addListener(_packsChanged);
  }
  List<LifeLesson> _outline = [];
  List<AssetPack> _bundledPacks = [];
  List<LifeLesson>? _lessons;
  List<AssetPack>? _indexedCatalog;
  Map<String, AssetPack>? _packIndex;
  Map<String, LifeProgress> progress = {};
  bool loaded = false, _disposed = false;
  String error = '';
  Future<void>? _loading;
  void _changed() {
    if (!_disposed) notifyListeners();
  }

  void _packsChanged() {
    if (!identical(packs.catalog, _indexedCatalog)) {
      _invalidateCatalog();
    }
    _changed();
  }

  void _invalidateCatalog() {
    _indexedCatalog = packs.catalog;
    _lessons = null;
    _packIndex = null;
  }

  List<LifeLesson> get lessons =>
      _lessons ??= List.unmodifiable(_buildLessons());

  List<LifeLesson> _buildLessons() {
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

  Map<String, AssetPack> get _coursePacks => _packIndex ??= _indexPacks();

  Map<String, AssetPack> _indexPacks() {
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

  LifeLesson? get nextLesson =>
      nextLessonFor(LifeTrack.everyday) ??
      nextLessonFor(LifeTrack.buildingBlocks);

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
  // Share the validated pack objects with the download store. The catalogue
  // includes 90 complete timelines, so decoding multiple copies is expensive.
  Future<List<AssetPack>> _readBundle() async {
    if (_bundledPacks.isNotEmpty) return List.of(_bundledPacks);
    final json = jsonDecode(await _source()) as Map;
    _outline =
        (json['course'] as List)
            .map((v) => LifeLesson(Map<String, dynamic>.from(v)))
            .toList();
    _bundledPacks = parsePackCatalogMap(json);
    return List.of(_bundledPacks);
  }

  Future<void> _load() async {
    await _readBundle();
    await packs.initialize();
    await refreshProgress();
    loaded = true;
    error = '';
    _invalidateCatalog();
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
          if (e.value is Map) e.key: LifeProgress.fromJson(e.value as Map),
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
    _packsChanged();
  }

  @override
  void dispose() {
    _disposed = true;
    packs.removeListener(_packsChanged);
    packs.dispose();
    super.dispose();
  }
}
