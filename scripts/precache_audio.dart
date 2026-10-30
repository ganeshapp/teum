import 'dart:convert';
import 'dart:io';
import 'package:teum/core/neural_voice.dart';
import 'package:teum/core/sentences.dart';

void main(List<String> args) {
  final lessons = GuidedLesson.parse(
    File('assets/data/guided_lessons.json').readAsStringSync(),
  );
  final jobs = <String, LessonStep>{};
  for (final s in buildGuidedSteps(lessons, spokenGuidance: true)) {
    jobs[clipKey(s.text, s.language, 0, s.language == 'en' ? 1 : .9)] = s;
  }
  Directory('assets/audio').createSync(recursive: true);
  final voice = NeuralVoice(
    Directory('assets/voice').absolute.path,
    library: args.first,
  );
  var i = 0;
  for (final job in jobs.entries) {
    final path = 'assets/audio/${job.key}.wav', s = job.value;
    if (!File(path).existsSync()) {
      voice.render(
        s.text,
        s.language,
        path,
        speed: s.language == 'en' ? 1 : .9,
      );
    }
    stdout.writeln('${++i}/${jobs.length} ${s.label}');
  }
  File(
    'assets/audio/index.json',
  ).writeAsStringSync(jsonEncode(jobs.keys.toList()));
  voice.dispose();
}
