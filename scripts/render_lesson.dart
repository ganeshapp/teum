import 'dart:convert';
import 'dart:io';
import 'package:teum/core/neural_voice.dart';
import 'package:teum/core/sentences.dart';

void main() {
  final lesson =
      GuidedLesson.parse(
        File('assets/data/guided_lessons.json').readAsStringSync(),
      )[1];
  final steps =
      buildGuidedSteps([lesson])
          .map(
            (s) => {
              ...s.toJson(),
              'path':
                  'assets/audio/${clipKey(s.text, s.language, 0, s.language == 'en' ? 1 : .9)}.wav',
            },
          )
          .toList();
  final track = assembleLessonTrack(
    steps,
    'artifacts/guided-lesson-preview.wav',
  );
  File(
    'artifacts/guided-lesson-preview.json',
  ).writeAsStringSync(const JsonEncoder.withIndent('  ').convert(track));
  stdout.writeln('${track['durationMs']} ms, ${steps.length} lesson parts');
}
