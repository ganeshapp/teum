import 'dart:io';
import 'package:teum/core/neural_voice.dart';

void main(List<String> args) {
  final voice = NeuralVoice(
    Directory('assets/voice').absolute.path,
    library: args.first,
  );
  Directory('artifacts/voice-samples').createSync(recursive: true);
  for (final sid in [0, 5]) {
    final watch = Stopwatch()..start();
    voice.render(
      '작업 완료되면 말씀드리겠습니다.',
      'ko',
      'artifacts/voice-samples/korean-$sid.wav',
      speaker: sid,
    );
    voice.render(
      'I will let you know once the work is done. Listen, then repeat after me.',
      'en',
      'artifacts/voice-samples/english-$sid.wav',
      speaker: sid,
      speed: 1,
    );
    stdout.writeln('Voice $sid: ${watch.elapsedMilliseconds} ms');
  }
  voice.dispose();
}
