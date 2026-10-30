import 'dart:convert';
import 'dart:io';
import 'package:teum/core/neural_voice.dart';
import 'package:teum/core/sentences.dart';

void main() {
  final source =
      jsonDecode(File('assets/data/guided_lessons.json').readAsStringSync())
          as Map;
  final lessons = GuidedLesson.parse(jsonEncode(source));
  List<String> keys(List<GuidedLesson> group) =>
      buildGuidedSteps(group, spokenGuidance: true)
          .map(
            (s) => clipKey(s.text, s.language, 0, s.language == 'en' ? 1 : .9),
          )
          .toSet()
          .toList()
        ..sort();
  stdout.write(
    jsonEncode({
      'starter': keys(lessons.take(1).toList()),
      'packs': [
        for (var i = 0; i < lessons.length; i += 25)
          {
            'id': 'work-${(i ~/ 25 + 1).toString().padLeft(3, '0')}',
            'lessons': (source['lessons'] as List).skip(i).take(25).toList(),
            'keys': keys(lessons.skip(i).take(25).toList()),
          },
      ],
    }),
  );
}
