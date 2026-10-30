import 'package:flutter/material.dart';
import '../core/app_model.dart';
import '../core/audio.dart';
import '../core/hangul.dart';
import '../ui/design.dart';

class LessonScreen extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  final int index;
  const LessonScreen({
    super.key,
    required this.model,
    required this.audio,
    required this.index,
  });
  @override
  State<LessonScreen> createState() => _LessonScreenState();
}

class _LessonScreenState extends State<LessonScreen> {
  int step = -1;
  int? choice;
  bool saving = false, done = false;
  HangulLesson get lesson => hangulLessons[widget.index];
  Future<void> finish() async {
    setState(() => saving = true);
    try {
      await widget.model.completeLesson(widget.index);
      feedbackTap(widget.model.haptics);
      if (mounted) setState(() => done = true);
    } catch (_) {
      if (mounted) {
        toast(context, 'Couldn’t save the lesson. Please try again.');
      }
    }
    if (mounted) setState(() => saving = false);
  }

  @override
  Widget build(BuildContext context) {
    final quiz = step >= lesson.tiles.length;
    return Scaffold(
      appBar: AppBar(
        leading: IconButton(
          tooltip: 'Back to your day',
          icon: const Icon(Icons.close_rounded),
          onPressed: () => Navigator.pop(context),
        ),
        title: Text(
          'Hangul · ${widget.index + 1} of ${hangulLessons.length}',
          style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w700),
        ),
      ),
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 650),
            child: ListView(
              padding: const EdgeInsets.fromLTRB(24, 12, 24, 32),
              children: [
                ClipRRect(
                  borderRadius: BorderRadius.circular(8),
                  child: LinearProgressIndicator(
                    value: done ? 1 : (step + 1) / (lesson.tiles.length + 2),
                    backgroundColor: line,
                    color: green,
                    minHeight: 5,
                  ),
                ),
                const SizedBox(height: 30),
                if (done) ...[
                  const Center(child: TeumArt(size: 170)),
                  const SizedBox(height: 25),
                  const Eyebrow('ONE SMALL DOOR OPENED'),
                  const SizedBox(height: 12),
                  const Text(
                    'You can read\na little more now.',
                    style: TextStyle(
                      fontSize: 32,
                      fontWeight: FontWeight.w800,
                      letterSpacing: -1,
                      height: 1.2,
                    ),
                  ),
                  const SizedBox(height: 16),
                  const Text(
                    'That’s enough for one moment.\nCome back when you find another little gap.',
                    style: TextStyle(color: muted, height: 1.7),
                  ),
                  const SizedBox(height: 32),
                  FilledButton(
                    onPressed: () => Navigator.pop(context),
                    child: const Text('Keep this little win'),
                  ),
                  if (widget.index + 1 < hangulLessons.length)
                    TextButton(
                      onPressed:
                          () => Navigator.pushReplacement(
                            context,
                            MaterialPageRoute(
                              builder:
                                  (_) => LessonScreen(
                                    model: widget.model,
                                    audio: widget.audio,
                                    index: widget.index + 1,
                                  ),
                            ),
                          ),
                      child: const Text('I have room for one more'),
                    ),
                ] else if (step < 0) ...[
                  const Eyebrow('LET’S MAKE THIS SIMPLE'),
                  const SizedBox(height: 12),
                  Text(
                    lesson.title,
                    style: const TextStyle(
                      fontSize: 31,
                      fontWeight: FontWeight.w800,
                      letterSpacing: -1,
                      height: 1.2,
                    ),
                  ),
                  const SizedBox(height: 26),
                  const Center(child: TeumArt(size: 155)),
                  const SizedBox(height: 24),
                  Text(
                    lesson.intro,
                    style: const TextStyle(fontSize: 17, height: 1.8),
                  ),
                  const SizedBox(height: 28),
                  Surface(
                    color: mint,
                    child: Text(
                      lesson.subtitle,
                      style: const TextStyle(
                        fontSize: 15,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                  const SizedBox(height: 30),
                  FilledButton(
                    onPressed: () => setState(() => step = 0),
                    child: const Text('Show me'),
                  ),
                ] else if (!quiz) ...[
                  Eyebrow(
                    'BUILDING BLOCK ${step + 1} / ${lesson.tiles.length}',
                  ),
                  const SizedBox(height: 20),
                  AnimatedSwitcher(
                    duration: const Duration(milliseconds: 240),
                    child: Surface(
                      key: ValueKey(step),
                      color: step.isEven ? mint : peach,
                      padding: const EdgeInsets.symmetric(
                        horizontal: 18,
                        vertical: 45,
                      ),
                      child: Column(
                        children: [
                          Text(
                            lesson.tiles[step].glyph,
                            textAlign: TextAlign.center,
                            style: const TextStyle(
                              fontSize: 43,
                              fontWeight: FontWeight.w600,
                              height: 1.5,
                            ),
                          ),
                          const SizedBox(height: 15),
                          Text(
                            lesson.tiles[step].sound,
                            style: const TextStyle(
                              fontSize: 20,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                          const SizedBox(height: 16),
                          OutlinedButton.icon(
                            onPressed:
                                () => playWord(
                                  context,
                                  widget.audio,
                                  lesson.tiles[step].example,
                                ),
                            icon: const Icon(Icons.volume_up_outlined),
                            label: const Text('Hear it'),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 25),
                  Text(
                    lesson.tiles[step].explanation,
                    style: const TextStyle(fontSize: 17, height: 1.8),
                  ),
                  const SizedBox(height: 30),
                  FilledButton(
                    onPressed: () {
                      feedbackTap(widget.model.haptics);
                      setState(() => step++);
                    },
                    child: Text(
                      step + 1 == lesson.tiles.length
                          ? 'Try a tiny check'
                          : 'Got it. Next block.',
                    ),
                  ),
                  TextButton(
                    onPressed: () => setState(() => step--),
                    child: const Text('One step back'),
                  ),
                ] else ...[
                  const Eyebrow('A TINY CHECK'),
                  const SizedBox(height: 15),
                  Text(
                    lesson.question,
                    style: const TextStyle(
                      fontSize: 28,
                      fontWeight: FontWeight.w800,
                      letterSpacing: -.8,
                    ),
                  ),
                  const SizedBox(height: 30),
                  ...List.generate(
                    lesson.choices.length,
                    (i) => Padding(
                      padding: const EdgeInsets.only(bottom: 12),
                      child: OutlinedButton(
                        style: OutlinedButton.styleFrom(
                          padding: const EdgeInsets.all(20),
                          backgroundColor:
                              choice == i
                                  ? (i == lesson.answer ? mint : peach)
                                  : Colors.white,
                        ),
                        onPressed:
                            choice == lesson.answer
                                ? null
                                : () {
                                  feedbackTap(widget.model.haptics);
                                  setState(() => choice = i);
                                },
                        child: Row(
                          children: [
                            Expanded(
                              child: Text(
                                lesson.choices[i],
                                style: const TextStyle(
                                  fontSize: 20,
                                  color: ink,
                                ),
                              ),
                            ),
                            if (choice == i)
                              Icon(
                                i == lesson.answer
                                    ? Icons.check_circle_outline
                                    : Icons.refresh_rounded,
                                color: green,
                              ),
                          ],
                        ),
                      ),
                    ),
                  ),
                  if (choice != null) ...[
                    const SizedBox(height: 10),
                    Text(
                      choice == lesson.answer
                          ? 'That’s it. A new connection made.'
                          : 'Almost. Take another look—you’re still learning.',
                      style: const TextStyle(color: green, height: 1.6),
                    ),
                    const SizedBox(height: 20),
                  ],
                  if (choice == lesson.answer)
                    FilledButton(
                      onPressed: saving ? null : finish,
                      child: const Text('Save my little win'),
                    ),
                  TextButton(
                    onPressed:
                        () => setState(() {
                          step = 0;
                          choice = null;
                        }),
                    child: const Text('Look at the blocks again'),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}
