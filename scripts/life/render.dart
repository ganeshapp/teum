import 'dart:convert';
import 'dart:io';
import 'package:teum/core/neural_voice.dart';

// Two independent shards, restarting from complete WAVs when interrupted.
void main(List<String> args) {
  final shard = int.parse(args[0]), shards = int.parse(args[1]);
  final plan = jsonDecode(
    File('assets/data/life_course_plan.json').readAsStringSync(),
  );
  final jobs = <String, Map<String, dynamic>>{};
  void add(String text, String lang, int speaker) {
    final speed = lang == 'ko' ? .9 : 1.0;
    jobs[clipKey(text, lang, speaker, speed)] = {
      'text': text,
      'lang': lang,
      'speaker': speaker,
      'speed': speed,
    };
  }

  for (final lesson in plan['lessons']) {
    for (final event in lesson['events']) {
      add(event['text'], event['language'], event['speaker']);
    }
    for (final ref in lesson['references']) {
      add(ref['ko'], 'ko', 0);
    }
  }
  final dir = Directory('artifacts/life-build/clips')
    ..createSync(recursive: true);
  final voice = NeuralVoice(
    Directory('assets/voice').absolute.path,
    library:
        '/Users/gapp/.pub-cache/hosted/pub.dev/sherpa_onnx_macos-2.0.1/macos',
    numThreads: 1,
  );
  var i = 0, done = 0;
  try {
    for (final entry in jobs.entries) {
      if (i++ % shards != shard) continue;
      final path = '${dir.path}/${entry.key}.wav';
      if (!File(path).existsSync()) {
        final j = entry.value;
        voice.render(
          j['text'],
          j['lang'],
          path,
          speaker: j['speaker'],
          speed: j['speed'],
        );
      }
      stdout.writeln(
        'shard $shard: ${++done}/${(jobs.length / shards).ceil()}',
      );
    }
  } finally {
    voice.dispose();
  }
}
