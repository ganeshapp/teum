import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'package:flutter/services.dart';
import 'package:flutter/foundation.dart';
import 'package:path_provider/path_provider.dart';
import 'neural_voice.dart';

class SpeechWorker {
  final Future<Directory> Function() _directoryProvider;
  SpeechWorker({Future<Directory> Function()? directoryProvider})
    : _directoryProvider = directoryProvider ?? getApplicationSupportDirectory;
  String _root = '';
  Set<String> _bundled = {};
  Future<void>? _initializing;
  Future<void>? _booting;
  final ReceivePort _replies = ReceivePort();
  final Map<int, Completer<dynamic>> _pending = {};
  final Map<String, Future<String>> _clips = {};
  SendPort? _commands;
  Isolate? _isolate;
  int _id = 0;
  bool _disposed = false;
  Future<void> initialize() => _initializing ??= _initialize();
  Future<void> _initialize() async {
    final dir = await _directoryProvider();
    _root = '${dir.path}/speech-$voiceRevision';
    await Directory('$_root/clips').create(recursive: true);
    try {
      _bundled =
          (jsonDecode(await rootBundle.loadString('assets/audio/index.json'))
                  as List)
              .cast<String>()
              .toSet();
    } on FlutterError {
      _bundled = {};
    }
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
    final model = Directory('$_root/model');
    await model.create(recursive: true);
    for (final name in voiceFiles) {
      final file = File('${model.path}/$name');
      if (!await file.exists()) {
        final data = await rootBundle.load('assets/voice/$name');
        final pending = File('${file.path}.pending');
        await pending.writeAsBytes(
          data.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes),
          flush: true,
        );
        await pending.rename(file.path);
      }
    }
    final ready = Completer<void>();
    _pending[-1] = ready;
    _isolate = await Isolate.spawn(_voiceWorker, {
      'reply': _replies.sendPort,
      'model': model.path,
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
    if (_bundled.contains(key)) {
      final bytes = await rootBundle.load('assets/audio/$key.wav');
      final temp = File('$path.asset');
      await temp.writeAsBytes(
        bytes.buffer.asUint8List(bytes.offsetInBytes, bytes.lengthInBytes),
        flush: true,
      );
      await temp.rename(path);
      return path;
    }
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

  Future<Map<String, dynamic>> assemble(
    List<Map<String, dynamic>> steps,
    String name,
  ) async {
    await initialize();
    // Assembly needs no neural model and can run on its own lightweight isolate.
    final output = '$_root/$name.wav';
    final result = await Isolate.run(() => assembleLessonTrack(steps, output));
    return result;
  }

  Future<void> releasePreview(String path) async {
    if (!path.startsWith('$_root/preview-')) return;
    try {
      await File(path).delete();
    } on FileSystemException {
      /* Already removed. */
    }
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
