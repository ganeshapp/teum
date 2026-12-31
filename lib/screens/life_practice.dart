import 'package:flutter/material.dart';
import '../core/audio.dart';
import '../core/life_course.dart';
import '../core/life_practice.dart';
import '../ui/design.dart';

class LifePracticeScreen extends StatefulWidget {
  final OfflineAudio audio;
  final LifeLesson lesson;
  final String? kind;
  final LifePracticeLibrary? library;
  const LifePracticeScreen({
    super.key,
    required this.audio,
    required this.lesson,
    this.kind,
    this.library,
  });
  @override
  State<LifePracticeScreen> createState() => _LifePracticeScreenState();
}

class _LifePracticeScreenState extends State<LifePracticeScreen> {
  late final library = widget.library ?? LifePracticeLibrary.shared;
  final scroll = ScrollController();
  int index = 0, hints = 0;
  bool revealed = false, sourceShown = false, saved = false, busy = false;
  bool playing = false, finished = false, heardSource = false;
  bool replyAudioFailed = false, textSupportSeen = false;
  String? choiceId;
  String audioError = '';
  String? pendingResult;
  LifeLesson get lesson =>
      widget.audio.life.lessons
          .where((l) => l.id == widget.lesson.id)
          .firstOrNull ??
      widget.lesson;
  List<LifeExercise> get exercises =>
      library.forLesson(lesson.id, kind: widget.kind);

  @override
  void initState() {
    super.initState();
    library.initialize();
    widget.audio.life.initialize();
    if (widget.audio.playing) {
      widget.audio.command('pause').catchError((Object _) {
        if (mounted) {
          setState(
            () =>
                audioError =
                    'Pause the lesson player before listening to an example.',
          );
        }
      });
    }
  }

  @override
  void dispose() {
    scroll.dispose();
    super.dispose();
  }

  Map<String, dynamic>? ref(String id) =>
      lesson.references.where((r) => r['id'] == id).firstOrNull;

  String? audioPath(String id) {
    if (!widget.audio.supported) return null;
    final reference = ref(id);
    return widget.audio.life.file(
      lesson.id,
      reference?['audio'] as String? ?? '',
    );
  }

  bool get textFallback =>
      exercises[index].kind == 'reply' &&
      (audioPath(exercises[index].sourceRefId) == null || replyAudioFailed);

  Future<void> hear(String id) async {
    if (playing) return;
    final path = audioPath(id);
    if (path == null) return;
    final exerciseId = exercises[index].id;
    final isSource =
        !revealed &&
        exercises[index].kind == 'reply' &&
        id == exercises[index].sourceRefId;
    setState(() {
      playing = true;
      audioError = '';
    });
    try {
      await widget.audio.playReference(path);
      if (mounted && exercises[index].id == exerciseId && isSource) {
        setState(() => heardSource = true);
      }
    } catch (_) {
      if (mounted && exercises[index].id == exerciseId) {
        setState(() {
          audioError =
              'Couldn’t play the example. You can use the Korean text instead.';
          if (isSource) replyAudioFailed = true;
        });
      }
    } finally {
      if (mounted) setState(() => playing = false);
    }
  }

  int get assistance =>
      hints + (sourceShown || textFallback || textSupportSeen ? 1 : 0);

  Future<void> save(String result) async {
    if (busy || saved) return;
    setState(() {
      busy = true;
      pendingResult = result;
    });
    final success = await library.record(
      exercises[index].id,
      result,
      hintsUsed: assistance,
    );
    if (mounted) {
      setState(() {
        busy = false;
        saved = success;
      });
    }
  }

  void resetExercise() {
    hints = 0;
    revealed = false;
    sourceShown = false;
    heardSource = false;
    replyAudioFailed = false;
    textSupportSeen = false;
    choiceId = null;
    saved = false;
    pendingResult = null;
    audioError = '';
  }

  void next() {
    setState(() {
      if (index + 1 >= exercises.length) {
        finished = true;
      } else {
        index++;
      }
      resetExercise();
    });
    if (scroll.hasClients) scroll.jumpTo(0);
  }

  Widget korean(String text) => Text(
    text,
    locale: const Locale('ko'),
    style: const TextStyle(fontFamily: 'NotoSansKR', fontSize: 23, height: 1.6),
  );

  Widget phrase(Map<String, dynamic> r, {required String label}) {
    final canPlay = audioPath(r['id'] as String) != null;
    return Surface(
      color: mint,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Eyebrow(label),
          const SizedBox(height: 12),
          korean(r['ko'] as String),
          const SizedBox(height: 8),
          Text(r['en'] as String, style: const TextStyle(height: 1.5)),
          if (canPlay)
            TextButton.icon(
              onPressed: playing ? null : () => hear(r['id'] as String),
              icon: const Icon(Icons.volume_up_outlined),
              label: const Text('Hear the model'),
            ),
        ],
      ),
    );
  }

  Widget get fallbackNotice => Surface(
    color: lilac,
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'Reading practice · audio unavailable',
          style: TextStyle(fontWeight: FontWeight.w700),
        ),
        const SizedBox(height: 6),
        Text(
          replyAudioFailed
              ? 'The recording could not play. Read the Korean reply below.'
              : widget.audio.supported
              ? 'Read the Korean reply below. Download this lesson in Listen for listening practice.'
              : 'Read the Korean reply below. Listening practice is available in the Android app.',
          style: const TextStyle(height: 1.5),
        ),
        const SizedBox(height: 6),
        const Text(
          'This attempt will be saved as practice with text support.',
          style: TextStyle(height: 1.5),
        ),
      ],
    ),
  );

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: Text(
        widget.kind == 'reply'
            ? (lesson.track == LifeTrack.bonus
                ? 'Understand replies'
                : lesson.replyPracticeTitle)
            : widget.kind == 'change'
            ? lesson.changePracticeTitle
            : 'Practise the conversation',
      ),
    ),
    body: ListenableBuilder(
      listenable: Listenable.merge([library, widget.audio.life]),
      builder: (context, _) {
        if (!library.loaded) {
          return Center(
            child:
                library.error.isEmpty
                    ? const CircularProgressIndicator()
                    : Padding(
                      padding: const EdgeInsets.all(24),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Text(library.error),
                          TextButton(
                            onPressed: library.initialize,
                            child: const Text('Retry'),
                          ),
                        ],
                      ),
                    ),
          );
        }
        if (exercises.isEmpty) {
          return const Center(
            child: Text('No practice is available for this lesson yet.'),
          );
        }
        if (finished) {
          return ListView(
            padding: const EdgeInsets.all(24),
            children: [
              const Eyebrow('A useful little return'),
              const SizedBox(height: 16),
              const Text(
                'Keep the conversation going.',
                style: TextStyle(fontSize: 28, fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 16),
              Text(
                'You practised ${exercises.length} situations from ${lesson.title}. Your attempts are saved separately from listening progress.',
                style: const TextStyle(height: 1.6, color: muted),
              ),
              const SizedBox(height: 24),
              for (final e in exercises)
                Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: Surface(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          e.title,
                          style: const TextStyle(fontWeight: FontWeight.w700),
                        ),
                        const SizedBox(height: 6),
                        Text(switch (library.records[e.id]?.result) {
                          'independent' =>
                            e.kind == 'reply'
                                ? 'Understood without a hint'
                                : 'Recalled independently · self-reported',
                          'withHelp' => 'Practised with help',
                          _ => 'Worth another try',
                        }, style: const TextStyle(color: muted)),
                      ],
                    ),
                  ),
                ),
              const SizedBox(height: 12),
              FilledButton(
                onPressed: () => Navigator.pop(context),
                child: const Text('Back to the lesson'),
              ),
              TextButton(
                onPressed: () {
                  setState(() {
                    index = 0;
                    finished = false;
                    resetExercise();
                  });
                },
                child: const Text('Practise again'),
              ),
            ],
          );
        }
        final exercise = exercises[index];
        final source = ref(exercise.sourceRefId);
        final answer = ref(exercise.answerRefId);
        final base = ref(exercise.baseRefId);
        final newVerb = ref(exercise.verbRefId);
        if (source == null ||
            answer == null ||
            exercise.verbRefId.isNotEmpty && newVerb == null ||
            exercise.kind == 'change' && base == null) {
          return const Center(
            child: Padding(
              padding: EdgeInsets.all(24),
              child: Text(
                'This practice needs the current course references. Refresh Life in Korea and try again.',
              ),
            ),
          );
        }
        final selected =
            exercise.choices.where((c) => c.id == choiceId).firstOrNull;
        // Once text has been shown, a later download or playback retry must not
        // turn this attempt into evidence of unaided listening.
        if (textFallback && !revealed) textSupportSeen = true;
        final canAnswer = heardSource || sourceShown || textSupportSeen;
        return ListView(
          controller: scroll,
          padding: const EdgeInsets.fromLTRB(24, 12, 24, 32),
          children: [
            Eyebrow(
              'Lesson ${lesson.number} · ${index + 1} of ${exercises.length}',
            ),
            const SizedBox(height: 12),
            Semantics(
              header: true,
              child: Text(
                exercise.title,
                style: const TextStyle(
                  fontSize: 28,
                  fontWeight: FontWeight.w800,
                ),
              ),
            ),
            const SizedBox(height: 16),
            Text(
              exercise.prompt,
              style: const TextStyle(fontSize: 17, height: 1.6),
            ),
            const SizedBox(height: 20),
            if (exercise.kind == 'reply') ...[
              if (textFallback) ...[
                fallbackNotice,
                const SizedBox(height: 16),
              ] else ...[
                FilledButton.icon(
                  onPressed: playing ? null : () => hear(exercise.sourceRefId),
                  icon: Icon(
                    playing ? Icons.graphic_eq : Icons.hearing_outlined,
                  ),
                  label: Text(playing ? 'Listening…' : 'Listen to the reply'),
                ),
                if (!revealed)
                  TextButton(
                    onPressed:
                        (sourceShown || textSupportSeen)
                            ? null
                            : () => setState(() => sourceShown = true),
                    child: const Text('Need the Korean transcript?'),
                  ),
                if (!canAnswer)
                  const Padding(
                    padding: EdgeInsets.only(bottom: 12),
                    child: Text(
                      'Listen first, or reveal the Korean transcript, then choose the meaning.',
                      style: TextStyle(color: muted, height: 1.5),
                    ),
                  ),
              ],
              if ((sourceShown || textSupportSeen) && !revealed)
                Padding(
                  padding: const EdgeInsets.only(bottom: 16),
                  child: Semantics(
                    liveRegion: true,
                    child: korean(source['ko'] as String),
                  ),
                ),
              for (final choice in exercise.choices)
                Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Semantics(
                    selected: choiceId == choice.id,
                    child: OutlinedButton(
                      key: ValueKey('choice-${exercise.id}-${choice.id}'),
                      onPressed:
                          selected != null || busy || !canAnswer
                              ? null
                              : () {
                                setState(() {
                                  choiceId = choice.id;
                                  revealed = true;
                                });
                                save(choice.correct ? 'independent' : 'again');
                              },
                      style: OutlinedButton.styleFrom(
                        alignment: Alignment.centerLeft,
                        padding: const EdgeInsets.all(16),
                        backgroundColor:
                            choiceId == choice.id
                                ? (choice.correct ? mint : peach)
                                : null,
                      ),
                      child: Text(
                        choice.text,
                        style: const TextStyle(height: 1.5),
                      ),
                    ),
                  ),
                ),
            ] else if (base != null) ...[
              if (newVerb != null && audioPath(exercise.verbRefId) != null)
                Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: TextButton.icon(
                    // The supplied dictionary form is part of the task, not
                    // an answer hint or a pronunciation assessment.
                    onPressed: playing ? null : () => hear(exercise.verbRefId),
                    icon: const Icon(Icons.volume_up_outlined),
                    label: const Text('Hear the new verb'),
                  ),
                ),
              if (audioPath(exercise.baseRefId) == null)
                Padding(
                  padding: const EdgeInsets.only(bottom: 16),
                  child: Text(
                    widget.audio.supported
                        ? 'Text practice · download this lesson in Listen to hear the examples.'
                        : 'Text practice · example audio is available in the Android app.',
                    style: const TextStyle(color: muted, height: 1.5),
                  ),
                ),
              phrase(base, label: 'Start with this'),
              const SizedBox(height: 16),
              const Text(
                'Say the changed sentence before revealing the model.',
                style: TextStyle(color: muted, height: 1.5),
              ),
            ],
            if (audioError.isNotEmpty)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 12),
                child: Semantics(
                  liveRegion: true,
                  child: Text(
                    audioError,
                    style: const TextStyle(color: muted, height: 1.5),
                  ),
                ),
              ),
            if (!revealed) ...[
              const SizedBox(height: 12),
              for (final hint in exercise.hints.take(hints))
                Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: Surface(
                    color: lilac,
                    child: Semantics(
                      liveRegion: true,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Eyebrow(hint.label),
                          const SizedBox(height: 8),
                          Text(hint.text, style: const TextStyle(height: 1.6)),
                        ],
                      ),
                    ),
                  ),
                ),
              if (hints < exercise.hints.length)
                OutlinedButton.icon(
                  onPressed: () => setState(() => hints++),
                  icon: const Icon(Icons.lightbulb_outline),
                  label: Text(
                    hints == 0
                        ? 'Give me a small hint'
                        : 'Show the sentence pattern',
                  ),
                ),
              if (exercise.kind == 'change')
                Padding(
                  padding: const EdgeInsets.only(top: 12),
                  child: FilledButton(
                    onPressed: () => setState(() => revealed = true),
                    child: const Text('Reveal the model'),
                  ),
                ),
            ],
            if (revealed) ...[
              const SizedBox(height: 18),
              if (selected != null)
                Padding(
                  padding: const EdgeInsets.only(bottom: 14),
                  child: Semantics(
                    liveRegion: true,
                    child: Text(
                      selected.feedback,
                      style: const TextStyle(
                        fontWeight: FontWeight.w600,
                        height: 1.6,
                      ),
                    ),
                  ),
                ),
              phrase(
                answer,
                label:
                    exercise.kind == 'reply'
                        ? (textFallback ? 'The reply' : 'What you heard')
                        : 'One way to say it',
              ),
              const SizedBox(height: 14),
              Text(
                exercise.explanation,
                style: const TextStyle(color: muted, height: 1.6),
              ),
              if (exercise.kind == 'change' &&
                  !saved &&
                  pendingResult == null) ...[
                const SizedBox(height: 18),
                const Text(
                  'How did you do before the reveal?',
                  style: TextStyle(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    OutlinedButton(
                      onPressed: busy ? null : () => save('again'),
                      child: const Text('Needed the model'),
                    ),
                    OutlinedButton(
                      onPressed: busy ? null : () => save('withHelp'),
                      child: const Text('With some help'),
                    ),
                    FilledButton(
                      onPressed: busy ? null : () => save('independent'),
                      child: Text(
                        hints > 0
                            ? 'Said it with these hints'
                            : 'Said it myself',
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                const Text(
                  'Self-check only. Teum is not recording or grading your voice. A different sentence with the same meaning can be valid.',
                  style: TextStyle(fontSize: 12, color: muted),
                ),
              ],
              if (library.error.isNotEmpty &&
                  pendingResult != null &&
                  !saved) ...[
                const SizedBox(height: 12),
                Semantics(liveRegion: true, child: Text(library.error)),
                TextButton(
                  onPressed: busy ? null : () => save(pendingResult!),
                  child: const Text('Retry saving'),
                ),
              ],
              if (busy)
                const Padding(
                  padding: EdgeInsets.all(16),
                  child: LinearProgressIndicator(
                    semanticsLabel: 'Saving this attempt',
                  ),
                ),
              if (saved)
                Padding(
                  padding: const EdgeInsets.only(top: 20),
                  child: FilledButton.icon(
                    onPressed: playing ? null : next,
                    icon: const Icon(Icons.arrow_forward_rounded),
                    label: Text(
                      index + 1 == exercises.length
                          ? 'Finish practice'
                          : 'Next situation',
                    ),
                  ),
                ),
            ],
          ],
        );
      },
    ),
  );
}
