import 'package:flutter/material.dart';
import '../core/app_model.dart';
import '../core/audio.dart';
import '../core/packs.dart';
import 'downloads.dart';
import '../core/sentences.dart';
import '../ui/design.dart';
import 'listen.dart';
import 'reader.dart';

class SentenceLibraryScreen extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  final String? shared;
  const SentenceLibraryScreen({
    super.key,
    required this.model,
    required this.audio,
    this.shared,
  });
  @override
  State<SentenceLibraryScreen> createState() => _SentenceLibraryScreenState();
}

class _SentenceLibraryScreenState extends State<SentenceLibraryScreen> {
  int section = 0;
  bool short = true, paste = false;
  String query = '';
  @override
  void initState() {
    super.initState();
    paste = widget.shared != null;
  }

  @override
  Widget build(BuildContext context) {
    if (paste) {
      return Column(
        children: [
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 18),
            child: Row(
              children: [
                TextButton.icon(
                  onPressed: () => setState(() => paste = false),
                  icon: const Icon(Icons.arrow_back),
                  label: const Text('Sentence library'),
                ),
              ],
            ),
          ),
          Expanded(
            child: ReaderScreen(
              model: widget.model,
              audio: widget.audio,
              shared: widget.shared,
            ),
          ),
        ],
      );
    }
    final m = widget.model;
    final all = <String, WorkSentence>{
      for (final s in m.dataset.sentences) s.key: s,
      for (final l in m.guidedLessons) l.key: l.sentence,
    };
    final pool =
        section == 0
            ? m.guidedLessons.where((l) => l.curated).map((l) => l.sentence)
            : section == 2
            ? all.values.where((s) => m.saved.contains(s.key))
            : m.dataset.sentences.where((s) => !short || s.short);
    final q = query.trim().toLowerCase();
    final filtered =
        pool
            .where(
              (s) =>
                  q.isEmpty ||
                  s.ko.toLowerCase().contains(q) ||
                  s.en.toLowerCase().contains(q),
            )
            .toList();
    return CustomScrollView(
      slivers: [
        SliverPadding(
          padding: const EdgeInsets.fromLTRB(24, 18, 24, 0),
          sliver: SliverToBoxAdapter(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                PageHeading(
                  'Read a real thought.',
                  'Tap any word for help. Swipe to keep going.',
                  trailing: IconButton(
                    tooltip: 'Paste your own text',
                    onPressed: () => setState(() => paste = true),
                    icon: const Icon(Icons.content_paste_rounded),
                  ),
                ),
                TextField(
                  onChanged: (v) => setState(() => query = v),
                  decoration: const InputDecoration(
                    hintText: 'Find a word or sentence',
                    prefixIcon: Icon(Icons.search_rounded),
                  ),
                ),
                const SizedBox(height: 14),
                Wrap(
                  spacing: 8,
                  children: [
                    for (var i = 0; i < 3; i++)
                      ChoiceChip(
                        label: Text(['Start here', 'All work', 'Saved'][i]),
                        selected: section == i,
                        onSelected: (_) => setState(() => section = i),
                      ),
                  ],
                ),
                if (section == 1)
                  SwitchListTile(
                    contentPadding: EdgeInsets.zero,
                    title: const Text(
                      'Short sentences first',
                      style: TextStyle(fontSize: 14),
                    ),
                    subtitle: const Text(
                      'Up to eight words',
                      style: TextStyle(fontSize: 12),
                    ),
                    value: short,
                    onChanged: (v) => setState(() => short = v),
                  ),
                const SizedBox(height: 12),
                Text(
                  section == 0
                      ? '${m.guidedLessons.where((l) => l.curated).length} gentle starting points · with guided audio'
                      : '${number(filtered.length)} sentences',
                  style: const TextStyle(color: muted, fontSize: 12),
                ),
                const SizedBox(height: 16),
                if (filtered.isEmpty)
                  const Padding(
                    padding: EdgeInsets.symmetric(vertical: 32),
                    child: Text(
                      'Nothing here yet. Save a sentence with the bookmark, or try another search.',
                      style: TextStyle(color: muted, height: 1.7),
                    ),
                  ),
              ],
            ),
          ),
        ),
        SliverPadding(
          padding: const EdgeInsets.fromLTRB(24, 0, 24, 32),
          sliver: SliverList.builder(
            itemCount: filtered.length,
            itemBuilder: (context, i) {
              final s = filtered[i], lesson = m.lessonFor(s);
              return Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: Surface(
                  onTap:
                      () => openSentence(context, m, widget.audio, filtered, i),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Expanded(
                            child: Eyebrow(
                              lesson?.title ??
                                  (s.source.startsWith('slack')
                                      ? 'From Slack'
                                      : 'From your work'),
                            ),
                          ),
                          if (m.saved.contains(s.key))
                            const Icon(
                              Icons.bookmark_rounded,
                              size: 18,
                              color: green,
                            ),
                          const Icon(
                            Icons.arrow_forward_rounded,
                            size: 18,
                            color: muted,
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      Text(
                        s.ko,
                        style: const TextStyle(
                          fontFamily: 'NotoSansKR',
                          fontSize: 20,
                          height: 1.7,
                        ),
                      ),
                      const SizedBox(height: 10),
                      Text(
                        s.en,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          color: muted,
                          fontSize: 12,
                          height: 1.6,
                        ),
                      ),
                      if (s.source == 'practice') ...[
                        const SizedBox(height: 10),
                        const Pill('PRACTICE SENTENCE', color: peach),
                      ],
                    ],
                  ),
                ),
              );
            },
          ),
        ),
      ],
    );
  }
}

void openSentence(
  BuildContext context,
  AppModel model,
  OfflineAudio audio,
  List<WorkSentence> sentences, [
  int index = 0,
]) {
  Navigator.push(
    context,
    MaterialPageRoute(
      builder:
          (_) => SentenceReadScreen(
            model: model,
            audio: audio,
            sentences: sentences,
            index: index,
          ),
    ),
  );
}

class SentenceReadScreen extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  final List<WorkSentence> sentences;
  final int index;
  const SentenceReadScreen({
    super.key,
    required this.model,
    required this.audio,
    required this.sentences,
    this.index = 0,
  });
  @override
  State<SentenceReadScreen> createState() => _SentenceReadScreenState();
}

class _SentenceReadScreenState extends State<SentenceReadScreen> {
  late final controller = PageController(initialPage: widget.index);
  late int index = widget.index;
  @override
  void dispose() {
    controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text(
        'One thought at a time',
        style: TextStyle(fontSize: 17),
      ),
      actions: [
        Center(
          child: Text(
            '${index + 1} / ${widget.sentences.length}',
            style: const TextStyle(color: muted, fontSize: 12),
          ),
        ),
        const SizedBox(width: 20),
      ],
    ),
    body: SafeArea(
      child: PageView.builder(
        controller: controller,
        itemCount: widget.sentences.length,
        onPageChanged: (i) => setState(() => index = i),
        itemBuilder:
            (context, i) => SentencePage(
              key: ValueKey(widget.sentences[i].key),
              model: widget.model,
              audio: widget.audio,
              sentence: widget.sentences[i],
            ),
      ),
    ),
    bottomNavigationBar: SafeArea(
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
        child: Row(
          children: [
            IconButton(
              tooltip: 'Previous sentence',
              onPressed:
                  index > 0
                      ? () => controller.previousPage(
                        duration: const Duration(milliseconds: 230),
                        curve: Curves.easeOut,
                      )
                      : null,
              icon: const Icon(Icons.arrow_back_rounded),
            ),
            const Expanded(
              child: Text(
                'Swipe for another sentence',
                textAlign: TextAlign.center,
                style: TextStyle(color: muted, fontSize: 12),
              ),
            ),
            IconButton(
              tooltip: 'Next sentence',
              onPressed:
                  index + 1 < widget.sentences.length
                      ? () => controller.nextPage(
                        duration: const Duration(milliseconds: 230),
                        curve: Curves.easeOut,
                      )
                      : null,
              icon: const Icon(Icons.arrow_forward_rounded),
            ),
          ],
        ),
      ),
    ),
  );
}

class SentencePage extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  final WorkSentence sentence;
  const SentencePage({
    super.key,
    required this.model,
    required this.audio,
    required this.sentence,
  });
  @override
  State<SentencePage> createState() => _SentencePageState();
}

class _SentencePageState extends State<SentencePage> {
  bool meaning = false, busy = false;
  Future<void> speak({bool slow = false}) async {
    if (busy) return;
    setState(() => busy = true);
    try {
      await widget.audio.speak(widget.sentence.ko, speed: slow ? .75 : null);
    } on DownloadNeeded catch (e) {
      if (mounted &&
          await openDownloads(context, widget.audio, requestedPack: e.packId) &&
          mounted) {
        setState(() => busy = false);
        await speak(slow: slow);
      }
    } catch (_) {
      if (mounted) {
        toast(context, 'Couldn’t play this sentence. Please try again.');
      }
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final s = widget.sentence, m = widget.model, lesson = m.lessonFor(s);
    return ListenableBuilder(
      listenable: m,
      builder:
          (context, _) => PageBody(
            children: [
              Row(
                children: [
                  Expanded(child: Eyebrow(lesson?.title ?? 'From your work')),
                  IconButton(
                    tooltip:
                        m.saved.contains(s.key)
                            ? 'Unsave sentence'
                            : 'Save sentence',
                    onPressed: () async {
                      try {
                        await m.toggleSentence(s);
                      } catch (_) {
                        if (context.mounted) {
                          toast(context, 'Couldn’t save this sentence.');
                        }
                      }
                    },
                    icon: Icon(
                      m.saved.contains(s.key)
                          ? Icons.bookmark_rounded
                          : Icons.bookmark_border_rounded,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 20),
              Surface(
                color: mint,
                padding: const EdgeInsets.all(20),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Wrap(
                      spacing: 7,
                      runSpacing: 6,
                      children:
                          s.ko.split(RegExp(r'\s+')).map((token) {
                            final help = explainWord(
                              token,
                              m.dataset,
                              lesson: lesson,
                            );
                            return Tooltip(
                              message: help.meaning,
                              child: InkWell(
                                borderRadius: BorderRadius.circular(8),
                                onTap:
                                    () => showWordHelp(
                                      context,
                                      m,
                                      widget.audio,
                                      help,
                                    ),
                                child: Padding(
                                  padding: const EdgeInsets.symmetric(
                                    vertical: 7,
                                    horizontal: 2,
                                  ),
                                  child: Text(
                                    token,
                                    style: const TextStyle(
                                      fontFamily: 'NotoSansKR',
                                      fontSize: 27,
                                      height: 1.65,
                                      decoration: TextDecoration.underline,
                                      decorationStyle:
                                          TextDecorationStyle.dotted,
                                      decorationColor: Color(0xFFACBDA5),
                                    ),
                                  ),
                                ),
                              ),
                            );
                          }).toList(),
                    ),
                    const SizedBox(height: 16),
                    const Text(
                      'Every word is tappable.',
                      style: TextStyle(color: muted, fontSize: 11),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 12),
              Wrap(
                spacing: 10,
                children: [
                  TextButton.icon(
                    onPressed: busy ? null : () => speak(),
                    icon: Icon(
                      busy
                          ? Icons.hourglass_top_rounded
                          : Icons.volume_up_outlined,
                    ),
                    label: Text(busy ? 'Preparing / playing…' : 'Hear it'),
                  ),
                  TextButton.icon(
                    onPressed: busy ? null : () => speak(slow: true),
                    icon: const Icon(Icons.slow_motion_video_rounded),
                    label: const Text('Slower'),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Surface(
                onTap: () => setState(() => meaning = !meaning),
                color: Colors.white,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        const Expanded(child: Eyebrow('THE MEANING')),
                        Icon(
                          meaning
                              ? Icons.visibility_off_outlined
                              : Icons.visibility_outlined,
                          size: 19,
                          color: muted,
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    Text(
                      meaning ? s.en : 'Tap when you want a little help.',
                      style: TextStyle(
                        fontSize: meaning ? 17 : 13,
                        color: meaning ? ink : muted,
                        height: 1.7,
                      ),
                    ),
                  ],
                ),
              ),
              if (lesson != null) ...[
                const SectionHeading('Take it in pieces'),
                ...lesson.chunks.map(
                  (c) => Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: Surface(
                      padding: const EdgeInsets.all(16),
                      child: Row(
                        children: [
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  c.ko,
                                  style: const TextStyle(
                                    fontFamily: 'NotoSansKR',
                                    fontSize: 18,
                                    height: 1.6,
                                  ),
                                ),
                                const SizedBox(height: 4),
                                Text(
                                  c.en,
                                  style: const TextStyle(
                                    color: muted,
                                    fontSize: 12,
                                    height: 1.6,
                                  ),
                                ),
                              ],
                            ),
                          ),
                          IconButton(
                            tooltip: 'Hear this part',
                            onPressed:
                                () => playWord(context, widget.audio, c.ko),
                            icon: const Icon(
                              Icons.volume_up_outlined,
                              size: 21,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ],
              const SizedBox(height: 18),
              if (lesson != null || s.short)
                FilledButton.icon(
                  onPressed:
                      () => openGuided(context, m, widget.audio, [
                        lesson ?? GuidedLesson.practice(s, m.dataset),
                      ]),
                  icon: const Icon(Icons.headphones_rounded),
                  label: Text(
                    lesson != null
                        ? 'Listen & build this sentence'
                        : 'Practise saying this sentence',
                  ),
                ),
              if (lesson == null && s.short)
                const Padding(
                  padding: EdgeInsets.only(top: 10),
                  child: Text(
                    'A simple repeat exercise. Explained phrase lessons are in Start here.',
                    style: TextStyle(color: muted, fontSize: 11, height: 1.6),
                  ),
                ),
              const SizedBox(height: 18),
              Text(
                s.source == 'practice'
                    ? 'A practice example written for this lesson.'
                    : 'From your ${s.source.startsWith('slack')
                        ? 'Slack messages'
                        : s.source == 'gmail'
                        ? 'email'
                        : 'work documents'}.',
                style: const TextStyle(color: muted, fontSize: 11),
              ),
            ],
          ),
    );
  }
}

void showWordHelp(
  BuildContext context,
  AppModel model,
  OfflineAudio audio,
  WordHelp help,
) {
  showModalBottomSheet(
    context: context,
    showDragHandle: true,
    isScrollControlled: true,
    builder:
        (ctx) => SafeArea(
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(24, 0, 24, 28),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  help.surface,
                  style: const TextStyle(
                    fontFamily: 'NotoSansKR',
                    fontSize: 30,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 12),
                Text(
                  help.meaning,
                  style: const TextStyle(fontSize: 18, height: 1.6),
                ),
                if (help.note.isNotEmpty) ...[
                  const SizedBox(height: 12),
                  Text(
                    help.note,
                    style: const TextStyle(
                      color: muted,
                      fontSize: 13,
                      height: 1.7,
                    ),
                  ),
                ],
                const SizedBox(height: 18),
                Wrap(
                  spacing: 12,
                  children: [
                    FilledButton.icon(
                      onPressed: () => playWord(ctx, audio, help.surface),
                      icon: const Icon(Icons.volume_up_outlined),
                      label: const Text('Hear this word'),
                    ),
                    if (help.entry != null)
                      ListenableBuilder(
                        listenable: model,
                        builder:
                            (context, _) => OutlinedButton.icon(
                              onPressed: () async {
                                try {
                                  await model.toggleSaved(help.entry!);
                                } catch (_) {
                                  if (ctx.mounted) {
                                    toast(ctx, 'Couldn’t save this word.');
                                  }
                                }
                              },
                              icon: Icon(
                                model.saved.contains(help.entry!.key)
                                    ? Icons.bookmark
                                    : Icons.bookmark_border,
                              ),
                              label: Text(
                                model.saved.contains(help.entry!.key)
                                    ? 'Saved'
                                    : 'Save word',
                              ),
                            ),
                      ),
                  ],
                ),
              ],
            ),
          ),
        ),
  );
}
