import 'dart:convert';
import 'dart:io';
import 'package:teum/core/neural_voice.dart';

String spoken(String text) =>
    text
        .replaceAllMapped(
          RegExp(r'&#(\d+);'),
          (m) => String.fromCharCode(int.parse(m[1]!)),
        )
        .replaceAll('&nbsp;', ' ')
        .replaceAll('&amp;', ' and ')
        .replaceAll('&lt;', ' ')
        .replaceAll('&gt;', ' ')
        .replaceAll('&quot;', ' ')
        .replaceAll(RegExp(r'https?://\S+'), ' ')
        .replaceAll(RegExp(r'[|_#•·]'), ', ')
        .replaceAll(RegExp(r'\s+'), ' ')
        .trim();

void main(List<String> args) {
  final shard = int.parse(args[0]), workers = int.parse(args[1]);
  final root = Directory('artifacts/sentence-library');
  final jobs =
      (jsonDecode(File('${root.path}/plan.json').readAsStringSync())
              as Map)['jobs']
          as Map;
  final encoded = Directory('${root.path}/encoded')
    ..createSync(recursive: true);
  final scratch = Directory('${root.path}/scratch-$shard')
    ..createSync(recursive: true);
  final voice = NeuralVoice(
    Directory('assets/voice').absolute.path,
    library: args[2],
    numThreads: 1,
  );
  var index = 0, done = 0, failed = 0;
  final watch = Stopwatch()..start();
  try {
    for (final e in jobs.entries) {
      final j = e.value as Map;
      if (j.containsKey('parts')) continue;
      if (index++ % workers != shard) continue;
      final target = File('${encoded.path}/${e.key}.m4a');
      if (target.existsSync() && target.lengthSync() > 256) {
        done++;
        continue;
      }
      final old = File('artifacts/asset-packs/encoded/${e.key}.m4a');
      if (old.existsSync()) {
        old.copySync(target.path);
        done++;
        continue;
      }
      final wav = File('${scratch.path}/${e.key}.wav');
      try {
        final text = spoken(j['text']);
        final hangul = RegExp(r'[가-힣]').allMatches(text).length;
        final latin = RegExp(r'[a-zA-Z]').allMatches(text).length;
        final language =
            j['language'] == 'ko' && latin > hangul * 4 ? 'en' : j['language'];
        voice.render(
          text,
          language,
          wav.path,
          speed: (j['speed'] as num).toDouble(),
        );
        final result = Process.runSync('/opt/homebrew/bin/ffmpeg', [
          '-nostdin',
          '-v',
          'error',
          '-y',
          '-i',
          wav.path,
          '-map_metadata',
          '-1',
          '-c:a',
          'aac',
          '-b:a',
          '64k',
          '-ar',
          '44100',
          '-ac',
          '1',
          '-threads',
          '1',
          '-movflags',
          '+faststart',
          '-f',
          'ipod',
          '${target.path}.pending',
        ]);
        if (result.exitCode != 0) {
          throw StateError('AAC encoding failed: ${result.stderr}');
        }
        File('${target.path}.pending').renameSync(target.path);
        done++;
      } catch (e2) {
        failed++;
        File('${root.path}/failures-$shard.jsonl').writeAsStringSync(
          '${jsonEncode({'key': e.key, 'error': e2.toString()})}\n',
          mode: FileMode.append,
        );
      } finally {
        if (wav.existsSync()) wav.deleteSync();
      }
      if ((done + failed) % 25 == 0) {
        File('${root.path}/progress-$shard.json').writeAsStringSync(
          jsonEncode({
            'done': done,
            'failed': failed,
            'seconds': watch.elapsed.inSeconds,
            'complete': false,
          }),
        );
        stdout.writeln(
          'worker $shard: $done generated, $failed failed, ${watch.elapsed.inSeconds}s',
        );
      }
    }
  } finally {
    voice.dispose();
  }
  File('${root.path}/progress-$shard.json').writeAsStringSync(
    jsonEncode({
      'done': done,
      'failed': failed,
      'seconds': watch.elapsed.inSeconds,
      'complete': true,
    }),
  );
  if (failed > 0) exitCode = 1;
}
