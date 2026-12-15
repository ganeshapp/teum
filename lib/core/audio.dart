import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'sentences.dart';
import 'speech_worker.dart';
import 'packs.dart';
import 'life_course.dart';
import 'life_modes.dart';

class OfflineAudio extends ChangeNotifier {
  static const _channel = MethodChannel('app.teum/device');
  final PackStore packs;
  final LifeLibrary life;
  String courseId = '';
  LifeLessonMode courseMode = LifeLessonMode.guided;
  late final SpeechWorker _worker;
  OfflineAudio({PackStore? packs, LifeLibrary? life})
    : packs = packs ?? PackStore(),
      life = life ?? LifeLibrary() {
    _worker = SpeechWorker(packs: this.packs);
    this.packs.addListener(_notify);
  }
  int cacheSize = 0;
  bool managingStorage = false;
  bool get supported =>
      !kIsWeb && defaultTargetPlatform == TargetPlatform.android;
  bool ready = false,
      englishReady = false,
      playing = false,
      active = false,
      preparing = false,
      completed = false,
      extraTime = false,
      spokenGuidance = false;
  int index = 0, count = 0, positionMs = 0, durationMs = 0, remainingMs = 0;
  int speaker = 0;
  double rate = .9, preparation = 0;
  String title = '',
      phase = '',
      error = '',
      currentKorean = '',
      currentEnglish = '',
      preparationLabel = '';
  List<Map<String, dynamic>> timeline = [];
  List<String> lessonKeys = [];
  bool yourTurn = false, recall = false;
  Timer? _timer;
  int _generation = 0, _previewGeneration = 0;
  bool _disposed = false;
  Future<void>? _init;
  Future<void> initialize() => _init ??= _initialize();
  Future<void> _initialize() async {
    if (!supported) return;
    try {
      final prefs = await SharedPreferences.getInstance();
      speaker = prefs.getInt('teum.voice') ?? 0;
      rate = prefs.getDouble('teum.speed') ?? .9;
      extraTime = prefs.getBool('teum.extraTime') ?? false;
      spokenGuidance = prefs.getBool('teum.spokenGuidance') ?? false;
      await _worker.initialize();
      if (!packs.hasVoice) {
        speaker = 0;
        rate = .9;
      }
      ready = true;
      englishReady = true;
      await refresh();
      _timer = Timer.periodic(
        const Duration(milliseconds: 350),
        (_) => refresh(),
      );
    } catch (_) {
      error = 'Couldn’t open your audio library. Try restarting the app.';
    }
    _notify();
  }

  void _notify() {
    if (!_disposed) notifyListeners();
  }

  Future<void> refresh() async {
    if (!supported || _disposed) return;
    try {
      final r = await _channel.invokeMapMethod<String, dynamic>('status');
      if (r == null || _disposed) return;
      playing = r['playing'] == true;
      active = r['active'] == true;
      completed = r['completed'] == true;
      courseId = r['courseId'] as String? ?? '';
      courseMode = LifeLessonMode.fromName(r['courseMode'] as String?);
      index = r['index'] ?? 0;
      count = r['count'] ?? 0;
      positionMs = r['positionMs'] ?? 0;
      durationMs = r['durationMs'] ?? 0;
      title = r['title'] ?? '';
      phase = r['phase'] ?? '';
      currentKorean = r['korean'] ?? '';
      currentEnglish = r['english'] ?? '';
      remainingMs = r['remainingMs'] ?? 0;
      yourTurn = r['yourTurn'] == true;
      recall = r['recall'] == true;
      if ((r['error'] ?? '').isNotEmpty) {
        error = r['error'];
      } else if (active && !preparing) {
        error = '';
      }
      if ((active || completed) && timeline.isEmpty) {
        final details = await _channel.invokeMapMethod<String, dynamic>(
          'lessonDetails',
        );
        if (details != null) {
          timeline =
              (details['steps'] as List)
                  .map((s) => Map<String, dynamic>.from(s as Map))
                  .toList();
          lessonKeys =
              timeline.map((s) => s['lessonKey'] as String).toSet().toList();
        }
      }
      _notify();
    } on PlatformException catch (e) {
      error = e.message ?? 'Playback is unavailable.';
      _notify();
    }
  }

  Future<void> speak(
    String text, {
    String language = 'ko',
    double? speed,
  }) async {
    if (!supported) throw StateError('Use the Android app for audio.');
    await initialize();
    if (managingStorage || preparing) {
      throw StateError('Wait for the current audio preparation.');
    }
    final generation = ++_previewGeneration;
    await _channel.invokeMethod('pause');
    final requestedSpeed = speed ?? (language == 'en' ? 1.0 : rate);
    final recordedSpeed = language == 'en' ? 1.0 : .9;
    final useRecording =
        speaker == 0 &&
        _worker.hasRecording(text, language, speed: recordedSpeed);
    final path = await _worker.clip(
      text,
      language,
      speaker: speaker,
      speed: useRecording ? recordedSpeed : requestedSpeed,
    );
    if (generation != _previewGeneration || _disposed) {
      throw PlatformException(code: 'CANCELLED');
    }
    final preview = await _worker.assemble([
      {'path': path, 'pauseMs': 0},
    ], 'preview-${DateTime.now().microsecondsSinceEpoch}');
    final previewPath = preview['path'] as String;
    try {
      if (generation != _previewGeneration || _disposed) {
        throw PlatformException(code: 'CANCELLED');
      }
      await _channel.invokeMethod('speak', {
        'path': previewPath,
        'speed': useRecording ? requestedSpeed / recordedSpeed : 1.0,
      });
    } finally {
      await _worker.releasePreview(previewPath);
    }
  }

  Future<void> startLessons(List<GuidedLesson> lessons) async {
    if (!supported) {
      throw StateError('Use the Android app for offline listening.');
    }
    if (lessons.isEmpty || preparing || managingStorage) return;
    preparing = true;
    final generation = ++_generation;
    ++_previewGeneration;
    preparation = 0;
    error = '';
    completed = false;
    preparationLabel = 'Preparing your lesson…';
    _worker.beginPreparation();
    _notify();
    try {
      await initialize();
      if (generation != _generation || _disposed) return;
      await command('stop');
      final selectedSpeaker = speaker, selectedRate = rate;
      final steps = buildGuidedSteps(
        lessons,
        extraTime: extraTime,
        spokenGuidance: spokenGuidance,
      );
      _worker.requireClips([
        for (final step in steps)
          {
            'text': step.text,
            'language': step.language,
            'speaker': selectedSpeaker,
            'speed': step.language == 'en' ? 1.0 : selectedRate,
          },
      ]);
      final prepared = <Map<String, dynamic>>[];
      for (var i = 0; i < steps.length; i++) {
        if (generation != _generation || _disposed) return;
        final step = steps[i];
        final path = await _worker.clip(
          step.text,
          step.language,
          speaker: selectedSpeaker,
          speed: step.language == 'en' ? 1 : selectedRate,
        );
        if (generation != _generation || _disposed) return;
        prepared.add({...step.toJson(), 'path': path});
        preparation = (i + 1) / steps.length;
        preparationLabel = 'Preparing ${i + 1} of ${steps.length} parts';
        _notify();
      }
      final track = await _worker.assemble(
        prepared,
        'current-lesson-${DateTime.now().microsecondsSinceEpoch}',
      );
      if (generation != _generation || _disposed) return;
      timeline = (track['steps'] as List).cast<Map<String, dynamic>>();
      lessonKeys = lessons.map((l) => l.key).toList();
      await _channel.invokeMethod('start', {
        'path': track['path'],
        'steps': timeline,
        'title':
            lessons.length == 1
                ? lessons.first.title
                : '${lessons.length} little conversations',
      });
      await _worker.cleanupTracks(track['path'] as String);
      await refresh();
    } catch (e) {
      if (generation == _generation) {
        error =
            e is DownloadNeeded
                ? e.message
                : 'Couldn’t prepare the lesson. Please try again with the app open.';
        rethrow;
      }
    } finally {
      await _worker.endPreparation();
      if (generation == _generation) {
        preparing = false;
        _notify();
      }
    }
  }

  Future<void> startCourse(
    LifeLesson lesson, {
    int? fromMs,
    LifeLessonMode mode = LifeLessonMode.guided,
  }) async {
    if (!supported) {
      throw StateError('Use the Android app for offline listening.');
    }
    if (preparing || managingStorage) return;
    await initialize();
    await life.initialize();
    final pack = life.packs.installed[lesson.id];
    final path = life.file(lesson.id, 'lesson.m4a');
    if (pack == null || path == null) {
      throw StateError('Download this lesson first.');
    }
    final installedLesson = LifeLesson(
      Map<String, dynamic>.from(pack.json['course']),
    );
    final plan = LifePlaybackPlan.forLesson(installedLesson, mode);
    await command('stop');
    // Stopping checkpoints the live native position. Read it before choosing
    // the resume point, including when restarting the same lesson mode.
    await life.refreshProgress();
    ++_previewGeneration;
    timeline = plan.timeline;
    lessonKeys = [lesson.id];
    courseId = lesson.id;
    courseMode = mode;
    await _channel.invokeMethod('start', {
      'path': path,
      'steps': timeline,
      'title': '${lesson.title} · ${mode.label}',
      'courseId': lesson.id,
      'courseMode': mode.name,
      'progressKey': mode.progressKey(lesson.id),
      'revision': mode.progressRevision(pack.revision),
      'sourceStartMs': plan.sourceStartMs,
      'sourceEndMs': plan.sourceEndMs,
      'positionMs':
          fromMs ??
          life
              .state(lesson.id, mode: mode)
              .resumeAt(mode.progressRevision(pack.revision)),
    });
    await refresh();
  }

  Future<void> playReference(String path) async {
    if (!supported) throw StateError('Use the Android app for audio.');
    final generation = await _beginReference();
    await _playReference(path, generation);
  }

  Future<int> _beginReference() async {
    // Claim the request before any await. A later preview or playback command
    // must win even when this pause or an asset read has not finished yet.
    final generation = ++_previewGeneration;
    await _channel.invokeMethod('pause');
    _checkReference(generation);
    await refresh();
    _checkReference(generation);
    return generation;
  }

  void _checkReference(int generation) {
    if (generation != _previewGeneration || _disposed) {
      throw PlatformException(code: 'CANCELLED');
    }
  }

  Future<void> _playReference(String path, int generation) async {
    _checkReference(generation);
    await _channel.invokeMethod('speak', {'path': path, 'speed': 1.0});
    await refresh();
  }

  /// Play a reviewed clip shipped with a visual scene. The native cache is
  /// content-addressed so updated assets cannot reuse stale recorded bytes.
  Future<void> playBundledReference(String assetPath) async {
    if (!supported) throw StateError('Use the Android app for audio.');
    if (!RegExp(
      r'^assets/scenes/audio/[a-z0-9][a-z0-9_-]*\.m4a$',
    ).hasMatch(assetPath)) {
      throw ArgumentError.value(assetPath, 'assetPath', 'Unknown scene clip');
    }
    final generation = await _beginReference();
    final path = await _channel.invokeMethod<String>('bundledReference', {
      'asset': assetPath,
    });
    _checkReference(generation);
    if (path == null) throw StateError('Could not open the scene clip.');
    await _playReference(path, generation);
  }

  Future<void> seekTo(int milliseconds) async {
    if (!supported) return;
    await _channel.invokeMethod('seekTo', {'positionMs': milliseconds});
    await refresh();
  }

  void cancelPreparation() {
    _generation++;
    preparing = false;
    preparation = 0;
    _notify();
  }

  Future<void> command(String name) async {
    if (name == 'pause' || name == 'stop' || name == 'resume') {
      _previewGeneration++;
    }
    if (supported) {
      await _channel.invokeMethod(name);
      await refresh();
    }
  }

  Future<void> seekStep(int step) async {
    if (supported) {
      await _channel.invokeMethod('seekStep', {'index': step});
      await refresh();
    }
  }

  Future<void> setRate(double value) async {
    rate = value;
    await (await SharedPreferences.getInstance()).setDouble(
      'teum.speed',
      value,
    );
    _notify();
  }

  Future<void> setSpeaker(int value) async {
    speaker = value;
    await (await SharedPreferences.getInstance()).setInt('teum.voice', value);
    _notify();
  }

  Future<void> setExtraTime(bool value) async {
    extraTime = value;
    await (await SharedPreferences.getInstance()).setBool(
      'teum.extraTime',
      value,
    );
    _notify();
  }

  Future<void> setSpokenGuidance(bool value) async {
    spokenGuidance = value;
    await (await SharedPreferences.getInstance()).setBool(
      'teum.spokenGuidance',
      value,
    );
    _notify();
  }

  Future<String?> sharedText() async =>
      supported ? _channel.invokeMethod<String>('sharedText') : null;

  Future<void> refreshStorage() async {
    if (!supported) return;
    await initialize();
    cacheSize = await _worker.cacheBytes();
    _notify();
  }

  Future<void> clearAudioCache() async {
    if (preparing || managingStorage) return;
    managingStorage = true;
    _notify();
    try {
      await command('stop');
      await _worker.clearCache();
      cacheSize = 0;
    } finally {
      managingStorage = false;
      _notify();
    }
  }

  Future<void> removePack(String id) async {
    if (preparing || managingStorage || packs.busy) return;
    managingStorage = true;
    _notify();
    try {
      await command('stop');
      await _worker.clearCache();
      if (id == voicePackId) {
        await _worker.unloadVoice();
        await setSpeaker(0);
        await setRate(.9);
      }
      await packs.remove(id);
      cacheSize = 0;
    } finally {
      managingStorage = false;
      _notify();
    }
  }

  Future<void> openWebsite() => _channel.invokeMethod('openWebsite');
  @override
  void dispose() {
    _disposed = true;
    _generation++;
    _previewGeneration++;
    _timer?.cancel();
    _worker.dispose();
    packs.removeListener(_notify);
    packs.dispose();
    life.dispose();
    super.dispose();
  }
}
