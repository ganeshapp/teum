import 'dart:convert';
import 'dart:io';
import 'package:teum/core/neural_voice.dart';
import 'render.dart' show validFrames;

/// A disposable, single-thread comparison worker; never writes the clip cache.
void main(List<String> args) {
  if (args.length != 4) {
    throw ArgumentError(
      'Expected jobs.json, model directory, native library, output directory',
    );
  }
  final jobs = jsonDecode(File(args[0]).readAsStringSync()) as List;
  final output = Directory(args[3])..createSync(recursive: true);
  File('${output.path}/pid').writeAsStringSync('$pid');
  final timer = Stopwatch()..start();
  final voice = NeuralVoice(
    Directory(args[1]).absolute.path,
    library: Directory(args[2]).absolute.path,
    numThreads: 1,
  );
  final records = <Map<String, dynamic>>[];
  try {
    for (final value in jobs) {
      final job = Map<String, dynamic>.from(value as Map);
      final watch = Stopwatch()..start();
      final file = File('${output.path}/${job['clipKey']}.wav');
      voice.render(
        job['text'] as String,
        job['language'] as String,
        file.path,
        speaker: job['speaker'] as int,
        speed: (job['speed'] as num).toDouble(),
      );
      final frames = validFrames(file);
      if (frames == null) {
        throw StateError('Invalid benchmark output: ${job['clipKey']}');
      }
      records.add({
        'clipKey': job['clipKey'],
        'wallMs': watch.elapsedMilliseconds,
        'pcmFramesWithPads': frames,
      });
      file.deleteSync();
    }
  } finally {
    voice.dispose();
  }
  File('${output.path}/result.json').writeAsStringSync(
    const JsonEncoder.withIndent('  ').convert({
      'pid': pid,
      'wallMs': timer.elapsedMilliseconds,
      'threads': 1,
      'models': records,
    }),
  );
}
