import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'package:flutter/services.dart';
import 'package:path_provider/path_provider.dart';
import 'neural_voice.dart';
import 'packs.dart';

class SpeechWorker {
  final Future<Directory> Function() _directoryProvider;
  final PackStore packs;
  SpeechWorker({
    required this.packs,
    Future<Directory> Function()? directoryProvider,
  }) : _directoryProvider = directoryProvider ?? getApplicationSupportDirectory;
  String _root = '';
  Set<String> _bundled = {};
  Future<void>? _initializing;
  Future<void>? _booting;
  final ReceivePort _replies = ReceivePort();
  final Map<int, Completer<dynamic>> _pending = {};
  final Map<String, Future<String>> _clips = {};
  final Set<Future<Map<String, dynamic>>> _assemblies = {};
  int _holds = 0;
  bool _clearing = false;
  SendPort? _commands;
  Isolate? _isolate;
  int _id = 0;
  bool _disposed = false;
  Future<void> initialize() => _initializing ??= _initialize();
  Future<void> _initialize() async {
    final dir = await _directoryProvider();
    await packs.initialize();
    _root = '${dir.path}/speech-packs-v1';
    await Directory('$_root/clips').create(recursive: true);
    _bundled =
        (jsonDecode(await rootBundle.loadString('assets/starter/index.json'))
                as List)
            .cast<String>()
            .toSet();
    _replies.listen((message) {
      final m = message as Map;
      if (m['ready'] is SendPort) {
        _commands = m['ready'];
        _pending.remove(-1)?.complete();
        return;
      }
      final pending = _pending.remove(m['id']);
      if (m['error'] != null) {
        pending?.completeError(StateError(m['error']));
      } else {
        pending?.complete(m['result']);
      }
    });
  }

  Future<void> _boot() =>
      _booting ??= _startWorker().catchError((Object e) {
        _booting = null;
        throw e;
      });
  Future<void> _startWorker() async {
    await initialize();
    final model = packs.modelDirectory;
    if (model == null) {
      throw const DownloadNeeded(
        'Download “Speak any Korean” to hear any word, use Voice B, or create a custom lesson.',
        voicePackId,
      );
    }
    final ready = Completer<void>();
    _pending[-1] = ready;
    _isolate = await Isolate.spawn(_voiceWorker, {
      'reply': _replies.sendPort,
      'model': model,
    });
    await ready.future.timeout(const Duration(seconds: 90));
  }

  Future<dynamic> _request(Map<String, dynamic> request) async {
    await _boot();
    if (_disposed) throw StateError('Audio was closed.');
    final id = ++_id, done = Completer<dynamic>();
    _pending[id] = done;
    _commands!.send({...request, 'id': id});
    return done.future.timeout(
      const Duration(minutes: 3),
      onTimeout: () {
        _pending.remove(id);
        throw TimeoutException(
          'Speech preparation took too long. Please try again.',
        );
      },
    );
  }

  Future<String> clip(
    String text,
    String language, {
    int speaker = 0,
    double speed = .9,
  }) {
    final key = clipKey(text, language, speaker, speed);
    return _clips.putIfAbsent(
      key,
      () => _clip(text, language, speaker: speaker, speed: speed).whenComplete(
        () {
          _clips.remove(key);
        },
      ),
    );
  }

  Future<String> _clip(
    String text,
    String language, {
    int speaker = 0,
    double speed = .9,
  }) async {
    await initialize();
    final key = clipKey(text, language, speaker, speed),
        path = '$_root/clips/${clipKey(text, language, speaker, speed)}.wav';
    final file = File(path);
    if (await file.exists()) return path;
    String? recording = packs.clipPath(key);
    if (_bundled.contains(key)) {
      final bytes = await rootBundle.load('assets/starter/$key.m4a');
      final temp = File('$_root/$key.m4a');
      await temp.writeAsBytes(
        bytes.buffer.asUint8List(bytes.offsetInBytes, bytes.lengthInBytes),
        flush: true,
      );
      recording = temp.path;
    }
    if (recording != null) {
      try {
        await const MethodChannel(
          'app.teum/device',
        ).invokeMethod('decodeAudio', {'input': recording, 'output': path});
        return path;
      } finally {
        if (_bundled.contains(key)) await File(recording).delete();
      }
    }
    if (!packs.hasVoice) throw neededFor(key);
    return await _request({
          'type': 'clip',
          'text': text,
          'language': language,
          'speaker': speaker,
          'speed': speed,
          'path': path,
        })
        as String;
  }

  DownloadNeeded neededFor(String key) {
    final matching = packs.catalog.where((p) => p.containsClip(key));
    if (matching.isNotEmpty) {
      return DownloadNeeded(
        'Download “${matching.first.title}” once, then listen anywhere offline.',
        matching.first.id,
      );
    }
    return const DownloadNeeded(
      'Download “Speak any Korean” to hear any word, use Voice B, or create a custom lesson.',
      voicePackId,
    );
  }

  bool hasRecording(
    String text,
    String language, {
    int speaker = 0,
    double speed = .9,
  }) {
    final key = clipKey(text, language, speaker, speed);
    return _bundled.contains(key) || packs.clipPath(key) != null;
  }

  void requireClips(List<Map<String, dynamic>> requests) {
    if (packs.hasVoice) return;
    for (final r in requests) {
      final key = clipKey(r['text'], r['language'], r['speaker'], r['speed']);
      if (!_bundled.contains(key) && packs.clipPath(key) == null) {
        throw neededFor(key);
      }
    }
  }

  Future<Map<String, dynamic>> assemble(
    List<Map<String, dynamic>> steps,
    String name,
  ) async {
    await initialize();
    // Assembly needs no neural model and can run on its own lightweight isolate.
    final output = '$_root/$name.wav';
    final job = Isolate.run(() => assembleLessonTrack(steps, output));
    _assemblies.add(job);
    try {
      return await job;
    } finally {
      _assemblies.remove(job);
    }
  }

  Future<void> releasePreview(String path) async {
    if (!path.startsWith('$_root/preview-')) return;
    try {
      await File(path).delete();
    } on FileSystemException {
      /* Already removed. */
    }
    await trimCache();
  }

  Future<void> cleanupTracks(String keep) async {
    await for (final file in Directory(_root).list()) {
      if (file is File &&
          file.path.split('/').last.startsWith('current-lesson') &&
          file.path.endsWith('.wav') &&
          file.path != keep) {
        try {
          await file.delete();
        } on FileSystemException {
          /* A later session retries cleanup. */
        }
      }
    }
    await trimCache();
  }

  Future<int> cacheBytes() async {
    await initialize();
    var bytes = 0;
    await for (final file in Directory(_root).list(recursive: true)) {
      if (file is File) bytes += await file.length();
    }
    return bytes;
  }

  Future<void> trimCache() async {
    if (_root.isEmpty ||
        _clips.isNotEmpty ||
        _assemblies.isNotEmpty ||
        _holds > 0 ||
        _clearing) {
      return;
    }
    final files =
        await Directory(
          '$_root/clips',
        ).list().where((f) => f is File).cast<File>().toList();
    final stats = <File, FileStat>{for (final f in files) f: await f.stat()};
    files.sort((a, b) => stats[a]!.modified.compareTo(stats[b]!.modified));
    var bytes = stats.values.fold<int>(0, (n, s) => n + s.size);
    for (final f in files) {
      if (bytes <= 12000000) break;
      if (_clips.containsKey(f.uri.pathSegments.last.split('.').first)) {
        continue;
      }
      await f.delete();
      bytes -= stats[f]!.size;
    }
  }

  Future<void> clearCache() async {
    await initialize();
    _clearing = true;
    try {
      // Wait for a cancelled preparation's current clip before deleting its files.
      await Future.wait(
        _clips.values.map((f) => f.then<void>((_) {}, onError: (_) {})),
      );
      await Future.wait(_assemblies.toList());
      await Directory(_root).delete(recursive: true);
      await Directory('$_root/clips').create(recursive: true);
    } finally {
      _clearing = false;
    }
  }

  void beginPreparation() {
    _holds++;
  }

  Future<void> endPreparation() async {
    _holds--;
    await trimCache();
  }

  Future<void> unloadVoice() async {
    if (_commands != null) {
      final id = ++_id, done = Completer<dynamic>();
      _pending[id] = done;
      _commands!.send({'type': 'dispose', 'id': id});
      try {
        await done.future.timeout(const Duration(seconds: 10));
      } finally {
        _pending.remove(id);
      }
    }
    _isolate?.kill(priority: Isolate.beforeNextEvent);
    _isolate = null;
    _commands = null;
    _booting = null;
  }

  void dispose() {
    _disposed = true;
    _commands?.send({'type': 'dispose'});
    _isolate?.kill(priority: Isolate.beforeNextEvent);
    _replies.close();
    for (final c in _pending.values) {
      if (!c.isCompleted) c.completeError(StateError('Audio closed.'));
    }
    _pending.clear();
  }
}

void _voiceWorker(Map<String, dynamic> config) {
  final reply = config['reply'] as SendPort, inbox = ReceivePort();
  NeuralVoice? voice;
  // Engine is initialized lazily so file assembly and cached clips are instant.
  reply.send({'ready': inbox.sendPort});
  inbox.listen((message) {
    final m = message as Map;
    if (m['type'] == 'dispose') {
      voice?.dispose();
      reply.send({'id': m['id'], 'result': null});
      inbox.close();
      return;
    }
    try {
      voice ??= NeuralVoice(config['model']);
      voice!.render(
        m['text'],
        m['language'],
        m['path'],
        speaker: m['speaker'],
        speed: m['speed'],
      );
      reply.send({'id': m['id'], 'result': m['path']});
    } catch (e) {
      reply.send({
        'id': m['id'],
        'error': 'Unable to prepare this audio clip: $e',
      });
    }
  });
}
