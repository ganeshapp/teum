import 'life_course.dart';

/// Three views of the same reviewed recording. Short modes preserve complete
/// chapters, including spoken instructions, response gaps, and model answers.
enum LifeLessonMode {
  guided('Guided learning', 'Learn the conversation with explanations.'),
  rehearsal(
    'Conversation rehearsal',
    'Practise replies in short conversations.',
  ),
  review('Short review', 'Recall useful language without the full lesson.');

  const LifeLessonMode(this.label, this.description);
  final String label;
  final String description;

  static LifeLessonMode fromName(String? name) =>
      values.where((mode) => mode.name == name).firstOrNull ?? guided;

  String progressKey(String lessonId) =>
      this == guided ? lessonId : '$lessonId::$name';

  /// The original guided recording keeps its existing revision/position.
  /// Bump the final digit if the authored short-mode chapter selection changes.
  int progressRevision(int audioRevision) =>
      this == guided ? audioRevision : audioRevision * 1000 + 1;
}

/// A continuous source window with a zero-based player timeline. There is no
/// decoding, synthesis, extraction, or extra media download on the phone.
class LifePlaybackPlan {
  final LifeLessonMode mode;
  final int sourceStartMs, sourceEndMs;
  final List<Map<String, dynamic>> timeline, chapters;

  const LifePlaybackPlan._({
    required this.mode,
    required this.sourceStartMs,
    required this.sourceEndMs,
    required this.timeline,
    required this.chapters,
  });

  int get durationMs => sourceEndMs - sourceStartMs;

  static List<LifeLessonMode> availableModes(LifeLesson lesson) =>
      availablePlans(lesson).keys.toList();

  static Map<LifeLessonMode, LifePlaybackPlan> availablePlans(
    LifeLesson lesson,
  ) {
    final plans = <LifeLessonMode, LifePlaybackPlan>{};
    for (final mode in LifeLessonMode.values) {
      try {
        plans[mode] = LifePlaybackPlan.forLesson(lesson, mode);
      } on FormatException {
        // Older recordings may lack complete short-mode chapters.
      }
    }
    return plans;
  }

  factory LifePlaybackPlan.forLesson(LifeLesson lesson, LifeLessonMode mode) {
    final timeline = lesson.timeline;
    if (lesson.durationMs <= 0 || timeline.isEmpty) {
      throw const FormatException('This lesson has no playback timeline.');
    }
    var start = 0, end = lesson.durationMs;
    if (mode != LifeLessonMode.guided) {
      final starts = {
        for (final chapter in lesson.chapters)
          chapter['id'] as String: chapter['startMs'] as int,
      };
      // The first two pilots use listening, and lesson 2 calls its final
      // independent recall chapter transfer. Lessons 3–30 use listen/recall.
      final recall = starts['recall'] ?? starts['transfer'];
      final listening = starts['listening'] ?? starts['listen'];
      final closing = starts['closing'];
      if (recall == null ||
          listening == null ||
          closing == null ||
          !(listening < recall && recall < closing)) {
        throw const FormatException('Short-mode chapters are unavailable.');
      }
      start = mode == LifeLessonMode.rehearsal ? listening : recall;
      end = mode == LifeLessonMode.rehearsal ? recall : closing;
    }
    if (start < 0 || end > lesson.durationMs || start >= end) {
      throw const FormatException('Invalid lesson playback window.');
    }
    final steps = <Map<String, dynamic>>[];
    for (final step in timeline) {
      final from = step['startMs'] as int;
      final until = step['endMs'] as int;
      if (until <= start || from >= end) continue;
      final speechEnd = step['speechEndMs'] as int;
      if (from < start ||
          until > end ||
          speechEnd < from ||
          speechEnd > until) {
        throw const FormatException('A mode must preserve a complete step.');
      }
      steps.add({
        ...step,
        'startMs': from - start,
        'speechEndMs': speechEnd - start,
        'endMs': until - start,
      });
    }
    if (steps.isEmpty) {
      throw const FormatException('The selected mode has no complete steps.');
    }
    return LifePlaybackPlan._(
      mode: mode,
      sourceStartMs: start,
      sourceEndMs: end,
      timeline: steps,
      chapters: [
        for (final chapter in lesson.chapters)
          if ((chapter['startMs'] as int) >= start &&
              (chapter['startMs'] as int) < end)
            {...chapter, 'startMs': (chapter['startMs'] as int) - start},
      ],
    );
  }
}
