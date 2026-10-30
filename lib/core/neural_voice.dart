import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';
import 'package:crypto/crypto.dart';
import 'package:sherpa_onnx/sherpa_onnx.dart' as sherpa;

const lessonSampleRate = 44100;
const voiceRevision = 'supertonic3-v1';
const voiceFiles = [
  'duration_predictor.int8.onnx',
  'text_encoder.int8.onnx',
  'vector_estimator.int8.onnx',
  'vocoder.int8.onnx',
  'tts.json',
  'unicode_indexer.bin',
  'voice.bin',
];
String clipKey(String text, String language, int speaker, double speed) =>
    sha256
        .convert(
          utf8.encode(
            '$voiceRevision|$speaker|${speed.toStringAsFixed(2)}|$language|${text.trim()}',
          ),
        )
        .toString();

/// Own this object in a worker isolate. No system speech engine or network calls.
class NeuralVoice {
  final sherpa.OfflineTts tts;
  NeuralVoice(String directory, {String? library, int numThreads = 2})
    : tts = _load(directory, library, numThreads);
  static sherpa.OfflineTts _load(String d, String? library, int numThreads) {
    sherpa.initBindings(library);
    return sherpa.OfflineTts(
      sherpa.OfflineTtsConfig(
        model: sherpa.OfflineTtsModelConfig(
          supertonic: sherpa.OfflineTtsSupertonicModelConfig(
            durationPredictor: '$d/duration_predictor.int8.onnx',
            textEncoder: '$d/text_encoder.int8.onnx',
            vectorEstimator: '$d/vector_estimator.int8.onnx',
            vocoder: '$d/vocoder.int8.onnx',
            ttsJson: '$d/tts.json',
            unicodeIndexer: '$d/unicode_indexer.bin',
            voiceStyle: '$d/voice.bin',
          ),
          numThreads: numThreads,
          debug: false,
          provider: 'cpu',
        ),
      ),
    );
  }

  void render(
    String text,
    String language,
    String path, {
    int speaker = 0,
    double speed = .9,
  }) {
    final audio = tts.generateWithConfig(
      text: text.trim(),
      config: sherpa.OfflineTtsGenerationConfig(
        sid: speaker,
        speed: speed,
        numSteps: 8,
        extra: {'lang': language},
      ),
    );
    if (audio.samples.isEmpty || audio.sampleRate != lessonSampleRate) {
      throw StateError('The voice could not produce this clip.');
    }
    final pad = (audio.sampleRate * .55).round(),
        tail = (audio.sampleRate * .18).round();
    final pcm = ByteData((audio.samples.length + pad + tail) * 2);
    for (var i = 0; i < audio.samples.length; i++) {
      pcm.setInt16(
        (i + pad) * 2,
        (audio.samples[i].clamp(-.98, .98) * 32767).round(),
        Endian.little,
      );
    }
    final file = File('$path.pending');
    final sink = file.openSync(mode: FileMode.write);
    try {
      sink.writeFromSync(waveHeader(pcm.lengthInBytes));
      sink.writeFromSync(pcm.buffer.asUint8List());
      sink.flushSync();
    } finally {
      sink.closeSync();
    }
    file.renameSync(path);
  }

  void dispose() => tts.free();
}

Uint8List waveHeader(int bytes, {int sampleRate = lessonSampleRate}) {
  final b = ByteData(44);
  void tag(int pos, String s) {
    for (var i = 0; i < s.length; i++) {
      b.setUint8(pos + i, s.codeUnitAt(i));
    }
  }

  tag(0, 'RIFF');
  b.setUint32(4, bytes + 36, Endian.little);
  tag(8, 'WAVE');
  tag(12, 'fmt ');
  b.setUint32(16, 16, Endian.little);
  b.setUint16(20, 1, Endian.little);
  b.setUint16(22, 1, Endian.little);
  b.setUint32(24, sampleRate, Endian.little);
  b.setUint32(28, sampleRate * 2, Endian.little);
  b.setUint16(32, 2, Endian.little);
  b.setUint16(34, 16, Endian.little);
  tag(36, 'data');
  b.setUint32(40, bytes, Endian.little);
  return b.buffer.asUint8List();
}

/// Continuous PCM, including response pauses: Bluetooth keeps receiving a stream.
Map<String, dynamic> assembleLessonTrack(
  List<Map<String, dynamic>> steps,
  String output,
) {
  final pending = File('$output.pending');
  final file = pending.openSync(mode: FileMode.write);
  final timeline = <Map<String, dynamic>>[];
  var frames = 0;
  void silence(int milliseconds) {
    final n = (milliseconds * lessonSampleRate / 1000).round();
    file.writeFromSync(Uint8List(n * 2));
    frames += n;
  }

  try {
    file.writeFromSync(waveHeader(0));
    silence(900);
    for (final step in steps) {
      final clip = File(step['path'] as String).readAsBytesSync();
      if (clip.length < 44 ||
          ascii.decode(clip.sublist(0, 4)) != 'RIFF' ||
          ByteData.sublistView(clip).getUint32(24, Endian.little) !=
              lessonSampleRate) {
        throw const FormatException('Invalid lesson audio.');
      }
      final begin = (frames * 1000 / lessonSampleRate).round();
      file.writeFromSync(clip, 44);
      frames += (clip.length - 44) ~/ 2;
      final spoken = (frames * 1000 / lessonSampleRate).round();
      silence(step['pauseMs'] as int? ?? 700);
      timeline.add(
        {
          ...step,
          'startMs': begin,
          'speechEndMs': spoken,
          'endMs': (frames * 1000 / lessonSampleRate).round(),
        }..remove('path'),
      );
    }
    file.setPositionSync(0);
    file.writeFromSync(waveHeader(frames * 2));
    file.flushSync();
  } finally {
    file.closeSync();
  }
  pending.renameSync(output);
  return {
    'path': output,
    'durationMs': (frames * 1000 / lessonSampleRate).round(),
    'steps': timeline,
  };
}
