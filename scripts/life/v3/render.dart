import 'dart:convert';
import 'dart:io';
import 'package:teum/core/neural_voice.dart';

void main(List<String> args) {
  final root = Directory('artifacts/v3');
  final jobs = jsonDecode(File(args.first).readAsStringSync()) as List;
  final model = NeuralVoice(
    Directory('artifacts/scene-build/voice').absolute.path,
    library:
        '${Platform.environment['HOME']}/.pub-cache/hosted/pub.dev/sherpa_onnx_macos-2.0.1/macos',
    numThreads: 1,
  );
  try {
    for (final job in jobs) {
      final file = File('${root.path}/clips/${job['key']}.wav');
      if (file.existsSync()) continue;
      model.render(
        job['text'],
        job['lang'],
        file.path,
        speaker: job['voice'],
        speed: (job['speed'] as num).toDouble(),
      );
      stdout.writeln(job['key']);
    }
  } finally {
    model.dispose();
  }
}
