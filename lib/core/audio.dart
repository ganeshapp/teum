import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'sentences.dart';
import 'speech_worker.dart';

class OfflineAudio extends ChangeNotifier {
  static const _channel = MethodChannel('app.teum/device');
  final SpeechWorker _worker = SpeechWorker();
  bool get supported =>
      !kIsWeb && defaultTargetPlatform == TargetPlatform.android;
  bool ready = false,
      englishReady = false,
      playing = false,
      active = false,
      preparing = false,
      completed = false,
      extraTime = false;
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
      await _worker.initialize();
      ready = true;
      englishReady = true;
      await refresh();
      _timer = Timer.periodic(
        const Duration(milliseconds: 350),
        (_) => refresh(),
      );
    } catch (_) {
      error = 'Couldn’t open the bundled voice. Try restarting the app.';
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
    final generation = ++_previewGeneration;
    await _channel.invokeMethod('pause');
    final path = await _worker.clip(
      text,
      language,
      speaker: speaker,
      speed: speed ?? (language == 'en' ? 1 : rate),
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
      await _channel.invokeMethod('speak', {'path': previewPath});
    } finally {
      await _worker.releasePreview(previewPath);
    }
  }

  Future<void> startLessons(List<GuidedLesson> lessons) async {
    if (!supported) {
      throw StateError('Use the Android app for offline listening.');
    }
    if (lessons.isEmpty || preparing) return;
    preparing = true;
    final generation = ++_generation;
    ++_previewGeneration;
    preparation = 0;
    error = '';
    completed = false;
    preparationLabel = 'Preparing your lesson…';
    _notify();
    try {
      await initialize();
      if (generation != _generation || _disposed) return;
      await command('stop');
      final selectedSpeaker = speaker, selectedRate = rate;
      final steps = buildGuidedSteps(lessons, extraTime: extraTime);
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
            'Couldn’t prepare the lesson. Please try again with the app open.';
        rethrow;
      }
    } finally {
      if (generation == _generation) {
        preparing = false;
        _notify();
      }
    }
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

  Future<String?> sharedText() async =>
      supported ? _channel.invokeMethod<String>('sharedText') : null;
  @override
  void dispose() {
    _disposed = true;
    _generation++;
    _previewGeneration++;
    _timer?.cancel();
    _worker.dispose();
    super.dispose();
  }
}
