import 'package:flutter/material.dart';
import '../core/app_model.dart';
import '../core/audio.dart';
import '../core/sentences.dart';
import '../core/packs.dart';
import 'downloads.dart';
import 'life_course.dart';
import 'sentence_reader.dart';
import '../ui/design.dart';

String audioTime(int ms) =>
    '${ms ~/ 60000}:${((ms ~/ 1000) % 60).toString().padLeft(2, '0')}';

void openGuided(
  BuildContext context,
  AppModel model,
  OfflineAudio audio,
  List<GuidedLesson> lessons,
) {
  Navigator.push(
    context,
    MaterialPageRoute(
      builder:
          (_) => GuidedPlaybackScreen(
            model: model,
            audio: audio,
            lessons: lessons,
          ),
    ),
  );
}

class ListenScreen extends StatelessWidget {
  final AppModel model;
  final OfflineAudio audio;
  const ListenScreen({super.key, required this.model, required this.audio});
  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: audio,
    builder:
        (context, _) => PageBody(
          children: [
            const PageHeading(
              'Make it yours.',
              'One sentence. Small pieces. Plenty of room to reply.',
            ),
            ActionRow(
              title: 'Life in Korea',
              subtitle:
                  'Everyday conversations · 30-minute lessons & reference packs',
              icon: Icons.explore_outlined,
              color: peach,
              onTap: () => openLifeCourse(context, audio),
            ),
            const SizedBox(height: 12),
            ActionRow(
              title: 'Your audio shelf',
              subtitle: '25 lessons at a time · download & make space',
              icon: Icons.download_for_offline_outlined,
              color: mint,
              onTap: () => openDownloads(context, audio, model: model),
            ),
            const SizedBox(height: 16),
            if (audio.courseId.isEmpty &&
                (audio.active || audio.preparing || audio.completed)) ...[
              PlayerPanel(model: model, audio: audio),
              const SizedBox(height: 20),
            ],
            Surface(
              color: navy,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Pill('LISTEN → REPEAT → REMEMBER', color: lilac),
                  const SizedBox(height: 16),
                  const Text(
                    'A conversation\nat your pace.',
                    style: TextStyle(
                      color: Colors.white,
                      fontSize: 27,
                      fontWeight: FontWeight.w800,
                      height: 1.2,
                    ),
                  ),
                  const SizedBox(height: 12),
                  const Text(
                    'Hear the whole thought, learn its pieces, then say it yourself. Your screen can take a break.',
                    style: TextStyle(
                      color: Color(0xFFCEDADC),
                      height: 1.7,
                      fontSize: 13,
                    ),
                  ),
                  const SizedBox(height: 18),
                  if (model.guidedLessons.isNotEmpty)
                    FilledButton.icon(
                      style: FilledButton.styleFrom(
                        backgroundColor: mint,
                        foregroundColor: ink,
                      ),
                      onPressed:
                          audio.preparing
                              ? null
                              : () => openGuided(
                                context,
                                model,
                                audio,
                                _readyLessons(model, audio)
                                        .where(
                                          (l) =>
                                              !model.practisedSentences
                                                  .contains(l.key),
                                        )
                                        .take(3)
                                        .isNotEmpty
                                    ? _readyLessons(model, audio)
                                        .where(
                                          (l) =>
                                              !model.practisedSentences
                                                  .contains(l.key),
                                        )
                                        .take(3)
                                        .toList()
                                    : _readyLessons(
                                      model,
                                      audio,
                                    ).take(3).toList(),
                              ),
                      icon: const Icon(Icons.headphones_rounded),
                      label: const Text('Take three sentences'),
                    ),
                ],
              ),
            ),
            const SizedBox(height: 12),
            ActionRow(
              title: 'Make room for your voice',
              subtitle:
                  audio.extraTime
                      ? 'Extra time to repeat · offline audio'
                      : 'Normal repeat pauses · offline audio',
              icon: Icons.tune_rounded,
              onTap: () => showVoiceOptions(context, audio),
            ),
            const SectionHeading('A few ready to practise'),
            ..._readyLessons(model, audio)
                .take(25)
                .map(
                  (lesson) => Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: ActionRow(
                      title: lesson.title,
                      subtitle: lesson.sentence.ko,
                      icon:
                          model.practisedSentences.contains(lesson.key)
                              ? Icons.check_circle_outline
                              : Icons.play_arrow_rounded,
                      color:
                          model.practisedSentences.contains(lesson.key)
                              ? mint
                              : lilac,
                      onTap: () => openGuided(context, model, audio, [lesson]),
                    ),
                  ),
                ),
            if (model.guidedLessons.length > 25) ...[
              const SizedBox(height: 12),
              OutlinedButton.icon(
                onPressed: () => openDownloads(context, audio, model: model),
                icon: const Icon(Icons.library_books_outlined),
                label: const Text('Browse all sentence packs'),
              ),
            ],
          ],
        ),
  );
}

List<GuidedLesson> _readyLessons(AppModel model, OfflineAudio audio) {
  final downloaded =
      audio.packs.installed.values
          .where((p) => !p.isVoice)
          .expand((p) => p.lessons)
          .toList();
  return downloaded.isNotEmpty
      ? downloaded
      : model.guidedLessons.take(25).toList();
}

class PackLessonsScreen extends StatelessWidget {
  final AppModel model;
  final OfflineAudio audio;
  final AssetPack pack;
  const PackLessonsScreen({
    super.key,
    required this.model,
    required this.audio,
    required this.pack,
  });
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: Text(pack.title, style: const TextStyle(fontSize: 18)),
    ),
    body: SafeArea(
      child: ListenableBuilder(
        listenable: Listenable.merge([model, audio.packs]),
        builder:
            (context, _) => ListView.builder(
              padding: const EdgeInsets.fromLTRB(24, 18, 24, 32),
              itemCount: pack.lessons.length + 1,
              itemBuilder: (context, i) {
                if (i == 0) {
                  return Padding(
                    padding: const EdgeInsets.only(bottom: 20),
                    child: Surface(
                      color: mint,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            '${pack.lessons.length} small steps forward.',
                            style: const TextStyle(
                              fontSize: 25,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                          const SizedBox(height: 12),
                          Text(
                            pack.description,
                            style: const TextStyle(color: green, height: 1.6),
                          ),
                          const SizedBox(height: 12),
                          Text(
                            audio.packs.isInstalled(pack)
                                ? 'Ready offline · ${storageSize(pack.installedBytes)}'
                                : '${storageSize(pack.downloadBytes)} to take this pack offline',
                            style: const TextStyle(color: green),
                          ),
                          const SizedBox(height: 16),
                          FilledButton.icon(
                            onPressed:
                                () => openGuided(
                                  context,
                                  model,
                                  audio,
                                  pack.lessons
                                          .where(
                                            (l) =>
                                                !model.practisedSentences
                                                    .contains(l.key),
                                          )
                                          .take(3)
                                          .isNotEmpty
                                      ? pack.lessons
                                          .where(
                                            (l) =>
                                                !model.practisedSentences
                                                    .contains(l.key),
                                          )
                                          .take(3)
                                          .toList()
                                      : pack.lessons.take(3).toList(),
                                ),
                            icon: const Icon(Icons.headphones_rounded),
                            label: const Text('Take three sentences'),
                          ),
                          const SizedBox(height: 8),
                          TextButton.icon(
                            onPressed:
                                () => Navigator.push(
                                  context,
                                  MaterialPageRoute(
                                    builder:
                                        (_) => SentenceReadScreen(
                                          model: model,
                                          audio: audio,
                                          sentences:
                                              pack.lessons
                                                  .map((l) => l.sentence)
                                                  .toList(),
                                        ),
                                  ),
                                ),
                            icon: const Icon(Icons.menu_book_rounded),
                            label: const Text('Read this pack'),
                          ),
                        ],
                      ),
                    ),
                  );
                }
                final lesson = pack.lessons[i - 1];
                return Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: ActionRow(
                    title: lesson.title,
                    subtitle: lesson.sentence.ko,
                    color:
                        model.practisedSentences.contains(lesson.key)
                            ? mint
                            : Colors.white,
                    icon:
                        model.practisedSentences.contains(lesson.key)
                            ? Icons.check_circle_outline
                            : Icons.play_arrow_rounded,
                    onTap: () => openGuided(context, model, audio, [lesson]),
                  ),
                );
              },
            ),
      ),
    ),
  );
}

class GuidedPlaybackScreen extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  final List<GuidedLesson> lessons;
  const GuidedPlaybackScreen({
    super.key,
    required this.model,
    required this.audio,
    required this.lessons,
  });
  @override
  State<GuidedPlaybackScreen> createState() => _GuidedPlaybackScreenState();
}

class _GuidedPlaybackScreenState extends State<GuidedPlaybackScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) start();
    });
  }

  Future<void> start() async {
    try {
      await widget.audio.startLessons(widget.lessons);
    } on DownloadNeeded catch (e) {
      if (mounted &&
          await openDownloads(context, widget.audio, requestedPack: e.packId) &&
          mounted) {
        await start();
      }
    } catch (_) {
      if (mounted) {
        toast(
          context,
          widget.audio.supported
              ? 'Couldn’t prepare the lesson. Please try again.'
              : 'Listening is available in the Android app.',
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text('Listen & repeat', style: TextStyle(fontSize: 18)),
    ),
    body: SafeArea(
      child: ListenableBuilder(
        listenable: widget.audio,
        builder:
            (context, _) => PageBody(
              children: [
                Text(
                  widget.lessons.first.title,
                  style: const TextStyle(
                    fontSize: 28,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 8),
                const Text(
                  'You don’t need to get it all on the first try.',
                  style: TextStyle(color: muted),
                ),
                const SizedBox(height: 24),
                PlayerPanel(model: widget.model, audio: widget.audio),
                if (!widget.audio.active && !widget.audio.preparing) ...[
                  const SizedBox(height: 20),
                  FilledButton.icon(
                    onPressed: start,
                    icon: const Icon(Icons.replay_rounded),
                    label: Text(
                      widget.audio.completed ? 'Try it again' : 'Start lesson',
                    ),
                  ),
                ],
                const SizedBox(height: 20),
                const Text(
                  'Back 5s catches a missed moment. Repeat part starts this prompt again. Pauses are yours to speak into.',
                  style: TextStyle(color: muted, height: 1.7),
                ),
              ],
            ),
      ),
    ),
  );
}

class PlayerPanel extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  const PlayerPanel({super.key, required this.model, required this.audio});
  @override
  State<PlayerPanel> createState() => _PlayerPanelState();
}

class _PlayerPanelState extends State<PlayerPanel> {
  bool transcript = true, reveal = false, saving = false;
  int previousIndex = -1;
  Future<void> command(String command) async {
    try {
      await widget.audio.command(command);
    } catch (_) {
      if (mounted) {
        toast(context, 'Couldn’t change playback. Please try again.');
      }
    }
  }

  Future<void> remember() async {
    setState(() => saving = true);
    try {
      await widget.model.markPractised(widget.audio.lessonKeys);
    } catch (_) {
      if (mounted) {
        toast(context, 'Couldn’t save this practice. Please try again.');
      }
    } finally {
      if (mounted) setState(() => saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final a = widget.audio;
    if (previousIndex != a.index) {
      previousIndex = a.index;
      reveal = false;
    }
    if (a.preparing) {
      return Surface(
        color: lilac,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Icon(Icons.auto_awesome_outlined, size: 32),
            const SizedBox(height: 14),
            const Text(
              'Making space to speak.',
              style: TextStyle(fontSize: 22, fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 10),
            const Text(
              'Everything stays on your phone. New voice settings may take a moment the first time.',
              style: TextStyle(color: muted, height: 1.6),
            ),
            const SizedBox(height: 20),
            LinearProgressIndicator(
              value: a.preparation,
              backgroundColor: Colors.white,
            ),
            const SizedBox(height: 10),
            Text(
              a.preparationLabel,
              style: const TextStyle(fontSize: 12, color: muted),
            ),
            TextButton(
              onPressed: a.cancelPreparation,
              child: const Text('Cancel'),
            ),
          ],
        ),
      );
    }
    if (a.completed) {
      return Surface(
        color: mint,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Icon(Icons.spa_outlined, size: 34),
            const SizedBox(height: 14),
            const Text(
              'A little more familiar.',
              style: TextStyle(fontSize: 23, fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 10),
            const Text(
              'Finished speaking along? Save the practice when you’re ready.',
              style: TextStyle(color: muted, height: 1.6),
            ),
            const SizedBox(height: 14),
            FilledButton(
              onPressed:
                  saving ||
                          a.lessonKeys.isEmpty ||
                          a.lessonKeys.every(
                            widget.model.practisedSentences.contains,
                          )
                      ? null
                      : remember,
              child: Text(
                a.lessonKeys.isNotEmpty &&
                        a.lessonKeys.every(
                          widget.model.practisedSentences.contains,
                        )
                    ? 'Practice saved'
                    : 'Save this practice',
              ),
            ),
          ],
        ),
      );
    }
    if (!a.active) {
      return Surface(
        color: mint,
        child: Text(
          a.error.isNotEmpty
              ? a.error
              : 'A whole thought, taught one small piece at a time.',
          style: const TextStyle(height: 1.6),
        ),
      );
    }
    return Surface(
      color: navy,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  a.title,
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ),
              IconButton(
                tooltip: 'Finish lesson',
                onPressed: () => command('stop'),
                icon: const Icon(Icons.close_rounded, color: Colors.white70),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Row(
            children: [
              Pill(
                a.yourTurn ? 'YOUR TURN' : a.phase.toUpperCase(),
                color: a.yourTurn ? mint : lilac,
              ),
              const Spacer(),
              if (a.yourTurn)
                Text(
                  '${(a.remainingMs / 1000).ceil()}s',
                  style: const TextStyle(
                    color: mint,
                    fontSize: 23,
                    fontWeight: FontWeight.w800,
                  ),
                ),
            ],
          ),
          const SizedBox(height: 22),
          if (transcript) ...[
            if (a.recall && !reveal) ...[
              const Text(
                'Can you say it in Korean?',
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 24,
                  height: 1.5,
                ),
              ),
              TextButton(
                onPressed: () => setState(() => reveal = true),
                child: const Text(
                  'Give me a hint',
                  style: TextStyle(color: mint),
                ),
              ),
            ] else if (a.currentKorean.isNotEmpty)
              Text(
                a.currentKorean,
                style: const TextStyle(
                  color: Colors.white,
                  fontFamily: 'NotoSansKR',
                  fontSize: 25,
                  height: 1.7,
                ),
              ),
            if (a.recall && reveal)
              Text(
                widget.audio.timeline
                        .where(
                          (s) =>
                              s['lessonKey'] ==
                                  (a.index < a.timeline.length
                                      ? a.timeline[a.index]['lessonKey']
                                      : '') &&
                              (s['korean'] as String? ?? '').isNotEmpty,
                        )
                        .map((s) => s['korean'] as String)
                        .firstOrNull ??
                    '',
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 23,
                  height: 1.7,
                ),
              ),
            if (a.currentEnglish.isNotEmpty) ...[
              const SizedBox(height: 10),
              Text(
                a.currentEnglish,
                style: const TextStyle(color: Color(0xFFDAE2E4), height: 1.7),
              ),
            ],
          ] else
            const Center(child: TeumArt(size: 100, night: true)),
          const SizedBox(height: 22),
          LinearProgressIndicator(
            value:
                a.durationMs == 0
                    ? 0
                    : (a.positionMs / a.durationMs).clamp(0, 1),
            color: mint,
            backgroundColor: Colors.white12,
            minHeight: 4,
            borderRadius: BorderRadius.circular(8),
          ),
          const SizedBox(height: 8),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                audioTime(a.positionMs),
                style: const TextStyle(color: Colors.white60, fontSize: 12),
              ),
              Text(
                audioTime(a.durationMs),
                style: const TextStyle(color: Colors.white60, fontSize: 12),
              ),
            ],
          ),
          const SizedBox(height: 18),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceEvenly,
            children: [
              _SeekButton(back: true, onTap: () => command('back5')),
              IconButton.filled(
                tooltip: a.playing ? 'Pause' : 'Resume',
                style: IconButton.styleFrom(
                  backgroundColor: mint,
                  foregroundColor: ink,
                  minimumSize: const Size(70, 70),
                ),
                onPressed: () => command(a.playing ? 'pause' : 'resume'),
                icon: Icon(
                  a.playing ? Icons.pause_rounded : Icons.play_arrow_rounded,
                  size: 38,
                ),
              ),
              _SeekButton(back: false, onTap: () => command('forward5')),
            ],
          ),
          const SizedBox(height: 12),
          Center(
            child: TextButton.icon(
              onPressed: () => command('repeatPart'),
              icon: const Icon(Icons.repeat_one_rounded, color: mint),
              label: const Text(
                'Repeat this part',
                style: TextStyle(color: mint),
              ),
            ),
          ),
          if (a.error.isNotEmpty)
            Text(a.error, style: const TextStyle(color: peach)),
          const Divider(color: Colors.white12),
          Row(
            children: [
              Expanded(
                child: TextButton(
                  onPressed: () => setState(() => transcript = !transcript),
                  child: Text(
                    transcript ? 'Hide words' : 'Show words',
                    style: const TextStyle(color: Colors.white70),
                  ),
                ),
              ),
              Expanded(
                child: TextButton(
                  onPressed: () => showParts(context, a),
                  child: const Text(
                    'Lesson parts',
                    style: TextStyle(color: Colors.white70),
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _SeekButton extends StatelessWidget {
  final bool back;
  final VoidCallback onTap;
  const _SeekButton({required this.back, required this.onTap});
  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    label: back ? 'Back 5 seconds' : 'Forward 5 seconds',
    child: InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(18),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          children: [
            Icon(
              back ? Icons.replay_5_rounded : Icons.forward_5_rounded,
              color: Colors.white,
              size: 34,
            ),
            const SizedBox(height: 6),
            Text(
              back ? 'Back 5s' : 'Forward 5s',
              style: const TextStyle(color: Colors.white70, fontSize: 12),
            ),
          ],
        ),
      ),
    ),
  );
}

void showParts(BuildContext context, OfflineAudio audio) {
  showModalBottomSheet(
    context: context,
    showDragHandle: true,
    isScrollControlled: true,
    builder:
        (ctx) => SafeArea(
          child: SizedBox(
            height: MediaQuery.sizeOf(ctx).height * .65,
            child: ListView.builder(
              itemCount: audio.timeline.length,
              itemBuilder: (_, i) {
                final s = audio.timeline[i];
                return ListTile(
                  selected: audio.index == i,
                  leading: Text(audioTime(s['startMs'])),
                  title: Text(s['label']),
                  subtitle: Text(
                    s['text'],
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                  onTap: () async {
                    Navigator.pop(ctx);
                    try {
                      await audio.seekStep(i);
                    } catch (_) {
                      if (context.mounted) {
                        toast(context, 'Couldn’t jump to that part.');
                      }
                    }
                  },
                );
              },
            ),
          ),
        ),
  );
}

void showVoiceOptions(BuildContext context, OfflineAudio audio) {
  showModalBottomSheet(
    context: context,
    showDragHandle: true,
    isScrollControlled: true,
    builder:
        (ctx) => SafeArea(
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(24, 0, 24, 24),
            child: ListenableBuilder(
              listenable: audio,
              builder:
                  (context, _) => Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Text(
                        'Room to repeat.',
                        style: TextStyle(
                          fontSize: 26,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      const SizedBox(height: 10),
                      const Text(
                        'Changes apply to your next lesson. Downloaded lessons use Voice A. “Speak any Korean” adds both voices and custom speech, offline.',
                        style: TextStyle(color: muted, height: 1.6),
                      ),
                      const SizedBox(height: 18),
                      Wrap(
                        spacing: 10,
                        children: [
                          for (final sid in [0, 5])
                            ChoiceChip(
                              label: Text(sid == 0 ? 'Voice A' : 'Voice B'),
                              selected: audio.speaker == sid,
                              onSelected: (_) async {
                                if (sid != 0 && !audio.packs.hasVoice) {
                                  if (await openDownloads(
                                        ctx,
                                        audio,
                                        requestedPack: voicePackId,
                                      ) &&
                                      ctx.mounted) {
                                    await audio.setSpeaker(sid);
                                  }
                                  return;
                                }
                                try {
                                  await audio.setSpeaker(sid);
                                } catch (_) {
                                  if (ctx.mounted) {
                                    toast(ctx, 'Couldn’t save that setting.');
                                  }
                                }
                              },
                            ),
                        ],
                      ),
                      TextButton.icon(
                        onPressed: () async {
                          try {
                            await audio.speak('작업 완료되면 말씀드리겠습니다.');
                            await audio.speak(
                              'I will let you know once the work is done.',
                              language: 'en',
                            );
                          } on DownloadNeeded catch (e) {
                            if (ctx.mounted) {
                              await openDownloads(
                                ctx,
                                audio,
                                requestedPack: e.packId,
                              );
                            }
                          } catch (_) {
                            if (ctx.mounted) {
                              toast(ctx, 'Couldn’t play the preview.');
                            }
                          }
                        },
                        icon: const Icon(Icons.volume_up_outlined),
                        label: const Text('Hear this voice'),
                      ),
                      const SizedBox(height: 10),
                      const Eyebrow('KOREAN PACE'),
                      Wrap(
                        spacing: 10,
                        children: [
                          for (final speed in [.9, 1.0])
                            ChoiceChip(
                              label: Text(speed == .9 ? 'Gentle' : 'Natural'),
                              selected: audio.rate == speed,
                              onSelected: (_) async {
                                if (speed != .9 && !audio.packs.hasVoice) {
                                  if (await openDownloads(
                                        ctx,
                                        audio,
                                        requestedPack: voicePackId,
                                      ) &&
                                      ctx.mounted) {
                                    await audio.setRate(speed);
                                  }
                                  return;
                                }
                                try {
                                  await audio.setRate(speed);
                                } catch (_) {
                                  if (ctx.mounted) {
                                    toast(ctx, 'Couldn’t save that setting.');
                                  }
                                }
                              },
                            ),
                        ],
                      ),
                      SwitchListTile(
                        contentPadding: EdgeInsets.zero,
                        title: const Text('Spoken coaching'),
                        subtitle: const Text(
                          'Extra spoken instructions. Off keeps the pauses and on-screen cues.',
                        ),
                        value: audio.spokenGuidance,
                        onChanged: (v) async {
                          try {
                            await audio.setSpokenGuidance(v);
                          } catch (_) {
                            if (ctx.mounted) {
                              toast(ctx, 'Couldn’t save that setting.');
                            }
                          }
                        },
                      ),
                      SwitchListTile(
                        contentPadding: EdgeInsets.zero,
                        title: const Text('Extra thinking time'),
                        subtitle: const Text(
                          'Longer pauses after every repeat prompt',
                        ),
                        value: audio.extraTime,
                        onChanged: (v) async {
                          try {
                            await audio.setExtraTime(v);
                          } catch (_) {
                            if (ctx.mounted) {
                              toast(ctx, 'Couldn’t save that setting.');
                            }
                          }
                        },
                      ),
                    ],
                  ),
            ),
          ),
        ),
  );
}
