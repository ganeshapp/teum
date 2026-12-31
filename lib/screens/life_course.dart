import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../core/audio.dart';
import '../core/life_course.dart';
import '../core/life_modes.dart';
import '../core/pack_manifest.dart';
import '../ui/design.dart';
import 'life_practice.dart';
import 'visual_scenes.dart';

String lifeTime(int ms) =>
    '${ms ~/ 60000}:${((ms ~/ 1000) % 60).toString().padLeft(2, '0')}';
void openLifeCourse(
  BuildContext context,
  OfflineAudio audio, {
  LifeTrack track = LifeTrack.everyday,
}) => Navigator.of(context).push(
  MaterialPageRoute(
    builder: (_) => LifeCourseScreen(audio: audio, initialTrack: track),
  ),
);

Future<void> openActiveLifeCourse(
  BuildContext context,
  OfflineAudio audio,
) async {
  final id = audio.courseId;
  await audio.life.initialize();
  if (!context.mounted) return;
  final lesson =
      audio.life.lessons.where((lesson) => lesson.id == id).firstOrNull;
  if (lesson == null) {
    openLifeCourse(
      context,
      audio,
      track: id.isEmpty ? LifeTrack.everyday : LifeTrack.forLessonId(id),
    );
  } else {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => LifeLessonScreen(audio: audio, lesson: lesson),
      ),
    );
  }
}

class LifeCourseScreen extends StatefulWidget {
  final OfflineAudio audio;
  final LifeTrack initialTrack;
  const LifeCourseScreen({
    super.key,
    required this.audio,
    this.initialTrack = LifeTrack.everyday,
  });
  @override
  State<LifeCourseScreen> createState() => _LifeCourseScreenState();
}

class _LifeCourseScreenState extends State<LifeCourseScreen>
    with WidgetsBindingObserver {
  String query = '';
  bool onPhone = false;
  late LifeTrack track = widget.initialTrack;
  final search = TextEditingController();
  final scroll = ScrollController();

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    search.dispose();
    scroll.dispose();
    super.dispose();
  }

  void chooseTrack(LifeTrack value) {
    if (track == value) return;
    FocusManager.instance.primaryFocus?.unfocus();
    search.clear();
    setState(() {
      track = value;
      query = '';
      onPhone = false;
    });
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted && scroll.hasClients) scroll.jumpTo(0);
    });
  }

  LifeLibrary get library => widget.audio.life;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    if (library.loaded) {
      library.refreshProgress();
    } else {
      library.initialize();
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed &&
        library.loaded &&
        ModalRoute.of(context)?.isCurrent == true) {
      library.refreshProgress();
    }
  }

  void open(LifeLesson lesson) async {
    await Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => LifeLessonScreen(audio: widget.audio, lesson: lesson),
      ),
    );
    await library.refreshProgress();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text('Life in Korea'),
      actions: [
        ListenableBuilder(
          listenable: library.packs,
          builder:
              (context, _) => IconButton(
                tooltip: 'Check for new lessons',
                onPressed:
                    library.packs.refreshing
                        ? null
                        : () => library.refreshCatalog(),
                icon: const Icon(Icons.refresh_rounded),
              ),
        ),
      ],
    ),
    body: ListenableBuilder(
      listenable: library,
      builder: (context, _) {
        if (!library.loaded) {
          return Center(
            child:
                library.error.isEmpty
                    ? const CircularProgressIndicator()
                    : TextButton(
                      onPressed: library.initialize,
                      child: Text(library.error),
                    ),
          );
        }
        final collection = library.lessonsFor(track);
        final next = library.nextLessonFor(track);
        final filtered =
            collection
                .where(
                  (l) =>
                      l.matches(query) &&
                      (!onPhone || library.packs.installed.containsKey(l.id)),
                )
                .toList();
        return ListView(
          key: ValueKey('life-collection-${track.id}'),
          controller: scroll,
          padding: const EdgeInsets.fromLTRB(24, 12, 24, 32),
          children: [
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                for (final value in LifeTrack.values)
                  ChoiceChip(
                    label: Text(value.label),
                    selected: track == value,
                    onSelected: (_) => chooseTrack(value),
                  ),
              ],
            ),
            const SizedBox(height: 16),
            Surface(
              color: navy,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    switch (track) {
                      LifeTrack.everyday => 'V3 · EVERYDAY KOREAN',
                      LifeTrack.buildingBlocks => 'V2 · CONVERSATION PATTERNS',
                      LifeTrack.bonus => 'V1 · ORIGINAL LESSONS',
                    },
                    style: TextStyle(
                      color: mint,
                      fontSize: 11,
                      letterSpacing: 1.4,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  const SizedBox(height: 14),
                  Text(
                    switch (track) {
                      LifeTrack.everyday => 'What would you say?',
                      LifeTrack.buildingBlocks => 'Build a conversation.',
                      LifeTrack.bonus => 'A little more practice.',
                    },
                    style: TextStyle(
                      color: Colors.white,
                      fontSize: 32,
                      height: 1.15,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 14),
                  Text(switch (track) {
                    LifeTrack.everyday =>
                      'Ask for directions, make weekend plans or explain what hurts. Phrases you’ve learned come back in new situations.',
                    LifeTrack.buildingBlocks =>
                      'Learn a useful pattern, then adapt it in conversations with friends and colleagues.',
                    LifeTrack.bonus =>
                      'Revisit the original 30 lessons. Your downloads, notes and saved places are still here.',
                  }, style: TextStyle(color: Color(0xFFCEDADC), height: 1.6)),
                  const SizedBox(height: 18),
                  if (next != null)
                    FilledButton.icon(
                      style: FilledButton.styleFrom(
                        backgroundColor: mint,
                        foregroundColor: ink,
                      ),
                      onPressed: () => open(next),
                      icon: const Icon(Icons.play_arrow_rounded),
                      label: Text(
                        library.state(next.id).positionMs > 0 &&
                                !library.state(next.id).completed
                            ? 'Continue lesson ${next.number}'
                            : 'Open lesson ${next.number}',
                      ),
                    ),
                ],
              ),
            ),
            const SizedBox(height: 20),
            Surface(
              color: mint,
              onTap:
                  () => Navigator.of(context).push(
                    MaterialPageRoute(
                      builder: (_) => VisualScenesScreen(audio: widget.audio),
                    ),
                  ),
              child: const Row(
                children: [
                  Icon(Icons.touch_app_outlined, color: green),
                  SizedBox(width: 14),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Visual lessons',
                          style: TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        SizedBox(height: 5),
                        Text(
                          'Everyday Korean through pictures, conversations, and recall.',
                          style: TextStyle(color: muted, height: 1.5),
                        ),
                      ],
                    ),
                  ),
                  Icon(Icons.chevron_right_rounded, color: green),
                ],
              ),
            ),
            const SizedBox(height: 20),
            Text(
              '${library.completedFor(track)} completed · ${collection.length} lessons',
              style: const TextStyle(color: muted),
            ),
            const SizedBox(height: 6),
            Text(
              '${storageSize(library.installedBytesFor(track))} in this collection on your phone · Reference notes stay when audio goes.',
              style: const TextStyle(fontSize: 12, color: muted),
            ),
            const SizedBox(height: 18),
            TextField(
              controller: search,
              onChanged: (s) => setState(() => query = s),
              decoration: const InputDecoration(
                prefixIcon: Icon(Icons.search_rounded),
                hintText: 'Find a sentence, word, or pattern',
              ),
            ),
            const SizedBox(height: 10),
            Wrap(
              spacing: 8,
              children: [
                ChoiceChip(
                  label: const Text('All lessons'),
                  selected: !onPhone,
                  onSelected: (_) => setState(() => onPhone = false),
                ),
                ChoiceChip(
                  label: const Text('On this phone'),
                  selected: onPhone,
                  onSelected: (_) => setState(() => onPhone = true),
                ),
              ],
            ),
            if (library.packs.error.isNotEmpty)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 12),
                child: Text(
                  library.packs.error,
                  style: const TextStyle(color: muted),
                ),
              ),
            const SizedBox(height: 12),
            if (filtered.isEmpty)
              const Padding(
                padding: EdgeInsets.all(24),
                child: Text(
                  'No lessons here yet. Try another word or show all lessons.',
                ),
              ),
            for (final lesson in filtered)
              Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: Surface(
                  onTap: () => open(lesson),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Text(
                            lesson.number.toString().padLeft(2, '0'),
                            style: const TextStyle(
                              color: green,
                              fontWeight: FontWeight.w800,
                              fontSize: 22,
                            ),
                          ),
                          const SizedBox(width: 12),
                          Expanded(
                            child: Text(
                              lesson.title,
                              style: const TextStyle(
                                fontSize: 18,
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                          ),
                          Icon(
                            library.state(lesson.id).completed
                                ? Icons.check_circle_rounded
                                : library.packs.installed.containsKey(lesson.id)
                                ? Icons.offline_pin_outlined
                                : Icons.chevron_right_rounded,
                            color: green,
                          ),
                        ],
                      ),
                      const SizedBox(height: 10),
                      Text(
                        lesson.outcome,
                        style: const TextStyle(color: muted, height: 1.5),
                      ),
                      const SizedBox(height: 12),
                      Text(
                        library.packFor(lesson.id) == null
                            ? 'Planned · audio coming later'
                            : library.state(lesson.id).completed
                            ? 'Completed · revisit anytime'
                            : library.state(lesson.id).positionMs > 0
                            ? 'Resume at ${lifeTime(library.state(lesson.id).positionMs)} · ${lifeTime(lesson.durationMs)} total'
                            : '${lifeTime(lesson.durationMs)} · sentences, words & patterns',
                        style: const TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.w600,
                          color: green,
                        ),
                      ),
                      if (library.state(lesson.id).positionMs > 0) ...[
                        const SizedBox(height: 10),
                        ClipRRect(
                          borderRadius: BorderRadius.circular(8),
                          child: LinearProgressIndicator(
                            value: (library.state(lesson.id).positionMs /
                                    lesson.durationMs)
                                .clamp(0, 1),
                            minHeight: 5,
                            color: green,
                            backgroundColor: mint,
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
              ),
          ],
        );
      },
    ),
  );
}

class LifeLessonScreen extends StatefulWidget {
  final OfflineAudio audio;
  final LifeLesson lesson;
  final bool openSentences;
  const LifeLessonScreen({
    super.key,
    required this.audio,
    required this.lesson,
    this.openSentences = false,
  });
  @override
  State<LifeLessonScreen> createState() => _LifeLessonScreenState();
}

class _LifeLessonScreenState extends State<LifeLessonScreen>
    with WidgetsBindingObserver {
  LifeLibrary get library => widget.audio.life;
  OfflineAudio get audio => widget.audio;
  LifeLesson get lesson =>
      library.lessons.where((l) => l.id == widget.lesson.id).firstOrNull ??
      widget.lesson;
  late int tab = widget.openSentences ? 1 : 0;
  LifeLessonMode mode = LifeLessonMode.guided;
  LifeLesson? _plannedLesson;
  late Map<LifeLessonMode, LifePlaybackPlan> _plans;
  final _earlier = <LifeLesson>[];
  final _scroll = ScrollController();
  String query = '', previewId = '', actionError = '';
  bool acting = false;
  Timer? _timer;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    if (audio.courseId == widget.lesson.id) mode = audio.courseMode;
    library.initialize();
    _timer = Timer.periodic(
      const Duration(seconds: 3),
      (_) => library.refreshProgress(),
    );
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) library.refreshProgress();
  }

  @override
  void dispose() {
    _timer?.cancel();
    _scroll.dispose();
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  Future<void> run(Future<void> Function() work) async {
    if (acting) return;
    setState(() {
      acting = true;
      actionError = '';
    });
    try {
      await work();
    } catch (_) {
      if (mounted) {
        setState(
          () =>
              actionError =
                  'Couldn’t finish that audio action. Please try again.',
        );
      }
    } finally {
      if (mounted) setState(() => acting = false);
    }
  }

  Future<void> play({int? fromMs}) => run(() async {
    final pack = library.packFor(lesson.id);
    if (pack == null) return;
    if (!library.packs.isInstalled(pack)) {
      final success = await library.packs.download(pack);
      if (!success || !mounted) return;
    }
    await audio.startCourse(lesson, mode: mode, fromMs: fromMs);
  });
  Future<void> selectMode(LifeLessonMode next) => run(() async {
    if (mode == next) return;
    if (audio.courseId == lesson.id && audio.playing) {
      await audio.command('pause');
    }
    await library.refreshProgress();
    if (mounted) setState(() => mode = next);
  });

  void selectTab(int next) {
    FocusManager.instance.primaryFocus?.unfocus();
    setState(() {
      tab = next;
      query = '';
    });
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted && _scroll.hasClients) _scroll.jumpTo(0);
    });
  }

  Widget practiceCard(
    String title,
    String description,
    IconData icon,
    VoidCallback open,
  ) => Padding(
    padding: const EdgeInsets.only(bottom: 12),
    child: Surface(
      onTap: open,
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, color: green),
          const SizedBox(width: 14),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  description,
                  style: const TextStyle(color: muted, height: 1.5),
                ),
              ],
            ),
          ),
          const Icon(Icons.chevron_right_rounded, color: green),
        ],
      ),
    ),
  );
  Future<void> preview(Map<String, dynamic> ref) async {
    final path = library.file(lesson.id, ref['audio'] as String? ?? '');
    if (path == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text(
            'Download the lesson audio to hear individual examples.',
          ),
        ),
      );
      return;
    }
    if (previewId.isNotEmpty) return;
    setState(() => previewId = ref['id']);
    try {
      await audio.playReference(path);
    } on PlatformException catch (e) {
      if (e.code != 'CANCELLED' && mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Couldn’t play this example. Try again.'),
          ),
        );
      }
    } finally {
      if (mounted) setState(() => previewId = '');
    }
  }

  Widget referenceCard(Map<String, dynamic> ref) => Padding(
    padding: const EdgeInsets.only(bottom: 10),
    child: Surface(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: SelectableText(
                  ref['ko'] as String,
                  style: const TextStyle(
                    fontFamily: 'NotoSansKR',
                    fontSize: 22,
                    fontWeight: FontWeight.w600,
                    height: 1.6,
                  ),
                ),
              ),
              IconButton(
                tooltip: 'Hear ${ref['en']}',
                onPressed: previewId.isNotEmpty ? null : () => preview(ref),
                icon: Icon(
                  previewId == ref['id']
                      ? Icons.graphic_eq_rounded
                      : Icons.volume_up_outlined,
                  color: green,
                ),
              ),
            ],
          ),
          Text(
            ref['en'] as String,
            style: const TextStyle(fontSize: 15, height: 1.5),
          ),
          if ((ref['stem'] as String? ?? '').isNotEmpty) ...[
            const SizedBox(height: 8),
            SelectableText(
              'Stem · ${ref['stem']}',
              style: const TextStyle(
                fontFamily: 'NotoSansKR',
                color: green,
                fontSize: 15,
                height: 1.5,
              ),
            ),
          ],
          if ((ref['note'] as String? ?? '').isNotEmpty) ...[
            const SizedBox(height: 10),
            Text(
              ref['note'],
              style: const TextStyle(color: muted, fontSize: 13, height: 1.6),
            ),
          ],
          if (lesson.reviewSource(ref) case final n?) ...[
            const SizedBox(height: 8),
            Text(
              ref['id'] == 'bridge' || ref['id'] == 'bridge-word'
                  ? 'BUILDS ON LESSON $n'
                  : 'FROM LESSON $n',
              style: const TextStyle(
                fontSize: 10,
                color: green,
                letterSpacing: 1,
              ),
            ),
          ],
        ],
      ),
    ),
  );
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: Text('${lesson.track.version} · Lesson ${lesson.number}'),
      bottom:
          lesson.references.isEmpty
              ? null
              : PreferredSize(
                preferredSize: const Size.fromHeight(64),
                child: SingleChildScrollView(
                  scrollDirection: Axis.horizontal,
                  padding: const EdgeInsets.fromLTRB(18, 0, 18, 12),
                  child: Row(
                    children: [
                      for (final (i, label)
                          in [
                            'Listen',
                            'Sentences',
                            'Words',
                            'Patterns',
                            'Practise',
                          ].indexed)
                        Padding(
                          padding: const EdgeInsets.only(right: 8),
                          child: ChoiceChip(
                            label: Text(label),
                            selected: tab == i,
                            onSelected: (_) => selectTab(i),
                          ),
                        ),
                    ],
                  ),
                ),
              ),
      actions: [
        ListenableBuilder(
          listenable: library.packs,
          builder:
              (context, _) =>
                  !library.packs.installed.containsKey(lesson.id)
                      ? const SizedBox.shrink()
                      : PopupMenuButton<String>(
                        enabled: !acting && !library.packs.busy,
                        tooltip: 'Lesson options',
                        onSelected:
                            (choice) => run(() async {
                              if (choice == 'delete') {
                                if (audio.courseId == lesson.id) {
                                  await audio.command('stop');
                                }
                                await library.packs.remove(lesson.id);
                                await library.refreshProgress();
                              }
                              if (choice == 'restart') {
                                await audio.startCourse(
                                  lesson,
                                  mode: mode,
                                  fromMs: 0,
                                );
                              }
                            }),
                        itemBuilder:
                            (_) => [
                              const PopupMenuItem(
                                value: 'restart',
                                child: Text('Play from the beginning'),
                              ),
                              const PopupMenuItem(
                                value: 'delete',
                                child: Text('Delete audio · keep progress'),
                              ),
                            ],
                      ),
        ),
      ],
    ),
    body: ListenableBuilder(
      listenable: Listenable.merge([library, audio]),
      builder: (context, _) {
        final lesson = this.lesson;
        // A playback tick changes the position, not the chapter windows.
        if (_plannedLesson != lesson) {
          _plans = LifePlaybackPlan.availablePlans(lesson);
          _plannedLesson = lesson;
          _earlier.clear();
          if (lesson.track == LifeTrack.everyday) {
            final numbers = lesson.reviewLessons;
            _earlier.addAll(
              library
                  .lessonsFor(lesson.track)
                  .where(
                    (l) =>
                        numbers.contains(l.number) && l.references.isNotEmpty,
                  ),
            );
          }
        }
        final plan = _plans[mode];
        final current =
            audio.courseId == lesson.id &&
            audio.courseMode == mode &&
            (audio.active || audio.completed);
        final state = library.state(lesson.id, mode: mode);
        final duration = plan?.durationMs ?? lesson.durationMs;
        final position = current ? audio.positionMs : state.positionMs;
        final pack = library.packFor(lesson.id);
        final installed = library.packs.installed.containsKey(lesson.id);
        final downloading = library.packs.busyId == lesson.id;
        final refs =
            lesson.references
                .where(
                  (r) =>
                      (tab == 1
                          ? r['kind'] == 'sentence'
                          : r['kind'] == 'word') &&
                      '${r['ko']} ${r['en']} ${r['note']}'
                          .toLowerCase()
                          .contains(query.toLowerCase()),
                )
                .toList();
        final grammar =
            lesson.grammar
                .where(
                  (g) => '${g['title']} ${g['pattern']} ${g['explanation']}'
                      .toLowerCase()
                      .contains(query.toLowerCase()),
                )
                .toList();
        return ListView(
          key: ValueKey('life-lesson-tab-$tab'),
          controller: _scroll,
          padding: const EdgeInsets.fromLTRB(24, 10, 24, 32),
          children: [
            Text(
              lesson.title,
              style: const TextStyle(
                fontSize: 30,
                fontWeight: FontWeight.w800,
                height: 1.2,
              ),
            ),
            const SizedBox(height: 10),
            Text(
              lesson.outcome,
              style: const TextStyle(color: muted, height: 1.5),
            ),
            const SizedBox(height: 20),
            if (pack != null && tab == 0) ...[
              const Eyebrow('CHOOSE YOUR SESSION'),
              const SizedBox(height: 10),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (final option in _plans.keys)
                    ChoiceChip(
                      label: Text(option.label),
                      selected: mode == option,
                      onSelected: acting ? null : (_) => selectMode(option),
                    ),
                ],
              ),
              const SizedBox(height: 10),
              Text(
                mode.description,
                style: const TextStyle(color: muted, height: 1.5),
              ),
              const SizedBox(height: 16),
            ],
            if (pack != null && tab > 0)
              TextButton.icon(
                onPressed: () => selectTab(0),
                icon: const Icon(Icons.headphones_outlined),
                label: Text(
                  installed
                      ? 'Your place: ${lifeTime(position)} · Open player'
                      : 'Download audio in Listen',
                ),
              ),
            if (pack != null && tab == 0)
              Surface(
                color: mint,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            current && audio.playing
                                ? 'A little space to listen'
                                : state.completed
                                ? 'Completed · make it familiar'
                                : 'Ready when you are',
                            style: const TextStyle(fontWeight: FontWeight.w700),
                          ),
                        ),
                        Text(
                          lifeTime(duration),
                          style: const TextStyle(color: muted),
                        ),
                      ],
                    ),
                    const SizedBox(height: 14),
                    if (current) ...[
                      Text(
                        audio.yourTurn
                            ? 'Your turn · ${((audio.remainingMs + 999) / 1000).floor()}s'
                            : audio.phase,
                        style: const TextStyle(
                          fontSize: 17,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      const SizedBox(height: 12),
                    ],
                    ClipRRect(
                      borderRadius: BorderRadius.circular(8),
                      child: LinearProgressIndicator(
                        value: (position / duration).clamp(0, 1),
                        backgroundColor: Colors.white,
                        color: green,
                        minHeight: 6,
                      ),
                    ),
                    const SizedBox(height: 10),
                    Text(
                      '${lifeTime(position)} / ${lifeTime(duration)}',
                      style: const TextStyle(color: muted, fontSize: 12),
                    ),
                    const SizedBox(height: 14),
                    if (downloading) ...[
                      LinearProgressIndicator(
                        value:
                            library.packs.total == 0
                                ? null
                                : library.packs.received / library.packs.total,
                      ),
                      const SizedBox(height: 8),
                      Text(
                        '${library.packs.stage} · ${storageSize(library.packs.received)} / ${storageSize(library.packs.total)}',
                      ),
                      TextButton(
                        onPressed: library.packs.cancelDownload,
                        child: const Text('Cancel download'),
                      ),
                    ] else if (current && audio.active)
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                        children: [
                          _jump('Back 5s', Icons.replay_5_rounded, 'back5'),
                          IconButton.filled(
                            iconSize: 38,
                            padding: const EdgeInsets.all(16),
                            tooltip:
                                audio.playing
                                    ? 'Pause lesson'
                                    : 'Resume lesson',
                            onPressed:
                                () => run(
                                  () => audio.command(
                                    audio.playing ? 'pause' : 'resume',
                                  ),
                                ),
                            icon: Icon(
                              audio.playing
                                  ? Icons.pause_rounded
                                  : Icons.play_arrow_rounded,
                            ),
                          ),
                          _jump(
                            'Forward 5s',
                            Icons.forward_5_rounded,
                            'forward5',
                          ),
                        ],
                      )
                    else
                      SizedBox(
                        width: double.infinity,
                        child: FilledButton.icon(
                          onPressed:
                              acting || library.packs.busy || audio.preparing
                                  ? null
                                  : () => play(),
                          icon: const Icon(Icons.headphones_rounded),
                          label: Text(
                            installed
                                ? (state.positionMs > 0 && !state.completed
                                    ? 'Resume at ${lifeTime(state.positionMs)}'
                                    : 'Play ${mode == LifeLessonMode.guided
                                        ? 'lesson'
                                        : mode == LifeLessonMode.rehearsal
                                        ? 'rehearsal'
                                        : 'review'}')
                                : 'Download & listen · ${storageSize(pack.downloadBytes)}',
                          ),
                        ),
                      ),
                    const SizedBox(height: 10),
                    const Text(
                      'Each session keeps its own place. Hearing a word or phrase won’t move your lesson bookmark.',
                      style: TextStyle(color: muted, fontSize: 12, height: 1.5),
                    ),
                  ],
                ),
              )
            else if (pack == null)
              Surface(
                color: lilac,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'Coming later',
                      style: TextStyle(fontWeight: FontWeight.w700),
                    ),
                    const SizedBox(height: 8),
                    const Text(
                      'This lesson’s audio is being prepared. Its place in the course is saved here.',
                    ),
                    const SizedBox(height: 12),
                    Text(lesson.patterns, style: const TextStyle(height: 1.6)),
                  ],
                ),
              ),
            if (actionError.isNotEmpty || library.packs.error.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 12),
                child: Text(
                  actionError.isNotEmpty ? actionError : library.packs.error,
                  style: const TextStyle(color: muted),
                ),
              ),
            const SizedBox(height: 20),
            if (pack != null) ...[
              if (tab > 0 && tab < 4) ...[
                TextField(
                  key: ValueKey(tab),
                  onChanged: (s) => setState(() => query = s),
                  decoration: InputDecoration(
                    prefixIcon: const Icon(Icons.search_rounded),
                    hintText:
                        tab == 3
                            ? 'Find a pattern or explanation'
                            : 'Search Korean or English',
                  ),
                ),
                const SizedBox(height: 16),
                if (tab < 3 && refs.isEmpty || tab == 3 && grammar.isEmpty)
                  const Padding(
                    padding: EdgeInsets.all(20),
                    child: Text('No matches. Try a different word.'),
                  ),
              ],
              if (tab == 0) ...[
                practiceCard(
                  'Put it into practice',
                  'Understand a reply, change one thing, and try with fewer hints.',
                  Icons.forum_outlined,
                  () => selectTab(4),
                ),
                if (current && audio.currentKorean.isNotEmpty && !audio.recall)
                  Surface(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          audio.currentKorean,
                          style: const TextStyle(
                            fontFamily: 'NotoSansKR',
                            fontSize: 24,
                            height: 1.6,
                          ),
                        ),
                        const SizedBox(height: 8),
                        Text(audio.currentEnglish),
                      ],
                    ),
                  ),
                const SizedBox(height: 14),
                const Text(
                  'CHAPTERS',
                  style: TextStyle(
                    fontSize: 11,
                    letterSpacing: 1.3,
                    color: muted,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 8),
                for (final chapter in plan?.chapters ?? lesson.chapters)
                  ListTile(
                    contentPadding: EdgeInsets.zero,
                    title: Text(chapter['title']),
                    trailing: Text(
                      lifeTime(chapter['startMs']),
                      style: const TextStyle(color: muted),
                    ),
                    onTap:
                        acting
                            ? null
                            : () =>
                                current && audio.active
                                    ? run(
                                      () => audio.seekTo(chapter['startMs']),
                                    )
                                    : play(fromMs: chapter['startMs']),
                  ),
                if (_earlier.isNotEmpty) ...[
                  const SizedBox(height: 18),
                  const Eyebrow('FROM EARLIER LESSONS'),
                  const SizedBox(height: 8),
                  const Text(
                    'Revisit the sentences and patterns used here.',
                    style: TextStyle(color: muted, height: 1.5),
                  ),
                  for (final previous in _earlier)
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      title: Text('${previous.number} · ${previous.title}'),
                      trailing: const Icon(
                        Icons.menu_book_outlined,
                        color: green,
                      ),
                      onTap:
                          () => Navigator.of(context).push(
                            MaterialPageRoute(
                              builder:
                                  (_) => LifeLessonScreen(
                                    audio: audio,
                                    lesson: previous,
                                    openSentences: true,
                                  ),
                            ),
                          ),
                    ),
                ],
              ],
              if (tab == 4) ...[
                const Text(
                  'Try it before you uncover it. Ask for a small hint, then a sentence pattern when you need more help.',
                  style: TextStyle(color: muted, height: 1.6),
                ),
                const SizedBox(height: 20),
                practiceCard(
                  lesson.replyPracticeTitle,
                  lesson.track == LifeTrack.buildingBlocks
                      ? 'Follow what a friend or colleague says. Notice how the pattern carries the meaning.'
                      : 'Hear what the other person says. Decide what it means before seeing the Korean.',
                  Icons.hearing_outlined,
                  () => Navigator.of(context).push(
                    MaterialPageRoute(
                      builder:
                          (_) => LifePracticeScreen(
                            audio: audio,
                            lesson: lesson,
                            kind: 'reply',
                          ),
                    ),
                  ),
                ),
                practiceCard(
                  lesson.changePracticeTitle,
                  lesson.track == LifeTrack.buildingBlocks
                      ? 'Use the pattern with a different verb or situation. Say your version, then compare it.'
                      : 'Use a familiar sentence for a different need. Say your version, then compare it.',
                  Icons.swap_horiz_rounded,
                  () => Navigator.of(context).push(
                    MaterialPageRoute(
                      builder:
                          (_) => LifePracticeScreen(
                            audio: audio,
                            lesson: lesson,
                            kind: 'change',
                          ),
                    ),
                  ),
                ),
                practiceCard(
                  'Visual lessons',
                  'Explore themed lessons. Name what you see, build a sentence, and take part in a conversation.',
                  Icons.touch_app_outlined,
                  () => Navigator.of(context).push(
                    MaterialPageRoute(
                      builder:
                          (_) => VisualScenesScreen(
                            audio: audio,
                            lessonId: lesson.id,
                          ),
                    ),
                  ),
                ),
              ],
              if (tab == 1 || tab == 2) ...refs.map(referenceCard),
              if (tab == 3)
                for (final g in grammar)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 12),
                    child: Surface(
                      color: lilac,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            g['title'],
                            style: const TextStyle(
                              fontSize: 19,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                          const SizedBox(height: 10),
                          Text(
                            g['pattern'],
                            style: const TextStyle(
                              fontFamily: 'NotoSansKR',
                              fontSize: 20,
                              height: 1.5,
                            ),
                          ),
                          const SizedBox(height: 12),
                          Text(
                            g['explanation'],
                            style: const TextStyle(height: 1.7),
                          ),
                          const SizedBox(height: 14),
                          for (final id in g['examples'])
                            ...lesson.references
                                .where((r) => r['id'] == id)
                                .map(referenceCard),
                        ],
                      ),
                    ),
                  ),
            ],
          ],
        );
      },
    ),
  );
  Widget _jump(String label, IconData icon, String command) => Column(
    children: [
      IconButton(
        tooltip: label,
        onPressed: () => run(() => audio.command(command)),
        icon: Icon(icon),
        iconSize: 32,
      ),
      Text(label, style: const TextStyle(fontSize: 11)),
    ],
  );
}
