import 'dart:math';
import 'package:flutter/material.dart';
import '../core/app_model.dart';
import '../core/audio.dart';
import '../core/models.dart';
import '../core/hangul.dart';
import '../ui/design.dart';
import 'lesson.dart';
import 'study.dart';

class LearnScreen extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  const LearnScreen({super.key, required this.model, required this.audio});
  @override
  State<LearnScreen> createState() => _LearnScreenState();
}

class _LearnScreenState extends State<LearnScreen> {
  int tab = 0;
  String query = '';
  String category = 'All';
  bool savedOnly = false;
  @override
  Widget build(BuildContext context) {
    final model = widget.model;
    final source =
        tab == 1
            ? model.dataset.terms
            : tab == 2
            ? model.dataset.phrases
            : model.dataset.grammar;
    final entries =
        source
            .where(
              (e) =>
                  (!savedOnly || model.saved.contains(e.key)) &&
                  (category == 'All' || e.category == category) &&
                  ('${e.korean} ${e.meaning} ${e.romanization}')
                      .toLowerCase()
                      .contains(query.toLowerCase()),
            )
            .toList();
    return PageBody(
      children: [
        const PageHeading(
          'Small steps. Big doors.',
          'From your first letter to the words in your work.',
        ),
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          child: Row(
            children: List.generate(
              4,
              (i) => Padding(
                padding: const EdgeInsets.only(right: 8),
                child: ChoiceChip(
                  label: Text(['Hangul', 'Words', 'Phrases', 'Patterns'][i]),
                  selected: tab == i,
                  onSelected:
                      (_) => setState(() {
                        tab = i;
                        category = 'All';
                        query = '';
                      }),
                  showCheckmark: false,
                  selectedColor: ink,
                  labelStyle: TextStyle(
                    color: tab == i ? Colors.white : ink,
                    fontSize: 12,
                    fontWeight: FontWeight.w700,
                  ),
                  side: BorderSide.none,
                  backgroundColor: Colors.white,
                ),
              ),
            ),
          ),
        ),
        const SizedBox(height: 24),
        if (tab == 0) ...[
          Surface(
            color: mint,
            child: Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Eyebrow('YOUR ALPHABET ADVENTURE'),
                      const SizedBox(height: 10),
                      const Text(
                        'Little blocks.\nA whole new world.',
                        style: TextStyle(
                          fontSize: 23,
                          fontWeight: FontWeight.w800,
                          height: 1.3,
                          letterSpacing: -.6,
                        ),
                      ),
                      const SizedBox(height: 12),
                      Text(
                        '${model.lessons.length} of ${hangulLessons.length} little lessons',
                        style: const TextStyle(color: green, fontSize: 12),
                      ),
                    ],
                  ),
                ),
                const TeumArt(size: 95),
              ],
            ),
          ),
          const SizedBox(height: 20),
          ...List.generate(hangulLessons.length, (i) {
            final done = model.lessons.contains(i);
            final next = i == 0 || model.lessons.contains(i - 1);
            return Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: ActionRow(
                title: hangulLessons[i].title,
                subtitle: hangulLessons[i].subtitle,
                icon:
                    done
                        ? Icons.check_rounded
                        : next
                        ? Icons.play_arrow_rounded
                        : Icons.grid_view_rounded,
                color:
                    done
                        ? mint
                        : next
                        ? peach
                        : const Color(0xFFEFEFE9),
                onTap:
                    () => Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder:
                            (_) => LessonScreen(
                              model: model,
                              audio: widget.audio,
                              index: i,
                            ),
                      ),
                    ),
                trailing: Text(
                  '${i + 1}'.padLeft(2, '0'),
                  style: const TextStyle(color: muted, fontSize: 12),
                ),
              ),
            );
          }),
          const SizedBox(height: 10),
          ActionRow(
            title: 'Decode the familiar',
            subtitle: '907 loanwords & names · sounds, not meanings',
            icon: Icons.extension_outlined,
            color: lilac,
            onTap:
                () => openStudy(context, model, widget.audio, Skill.decoding),
          ),
        ] else ...[
          TextField(
            key: ValueKey(tab),
            onChanged: (s) => setState(() => query = s),
            decoration: const InputDecoration(
              hintText: 'Korean, English, or a sound…',
              prefixIcon: Icon(Icons.search_rounded),
              contentPadding: EdgeInsets.all(15),
            ),
          ),
          const SizedBox(height: 12),
          Row(
            children: [
              FilterChip(
                label: const Text('Saved', style: TextStyle(fontSize: 11)),
                avatar: const Icon(Icons.bookmark_border, size: 15),
                selected: savedOnly,
                onSelected: (v) => setState(() => savedOnly = v),
              ),
              const SizedBox(width: 10),
              if (tab == 1)
                Expanded(
                  child: DropdownButtonFormField<String>(
                    value: category,
                    isExpanded: true,
                    decoration: const InputDecoration(
                      contentPadding: EdgeInsets.symmetric(
                        horizontal: 12,
                        vertical: 8,
                      ),
                    ),
                    style: const TextStyle(fontSize: 11, color: ink),
                    items:
                        [
                              'All',
                              ...model.dataset.terms
                                  .map((e) => e.category)
                                  .toSet()
                                  .toList()
                                ..sort(),
                            ]
                            .map(
                              (s) => DropdownMenuItem(
                                value: s,
                                child: Text(s.replaceAll('_', ' ')),
                              ),
                            )
                            .toList(),
                    onChanged: (v) => setState(() => category = v ?? 'All'),
                  ),
                ),
            ],
          ),
          const SizedBox(height: 15),
          Row(
            children: [
              Expanded(
                child: Text(
                  '${number(entries.length)} connections to make',
                  style: const TextStyle(fontSize: 11, color: muted),
                ),
              ),
              TextButton.icon(
                onPressed:
                    entries.where((e) => !e.decode).length < 4
                        ? null
                        : () => Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder:
                                (_) => QuizScreen(
                                  model: model,
                                  audio: widget.audio,
                                  pool:
                                      entries.where((e) => !e.decode).toList(),
                                ),
                          ),
                        ),
                icon: const Icon(Icons.bolt_outlined, size: 17),
                label: const Text('Quick quiz', style: TextStyle(fontSize: 12)),
              ),
            ],
          ),
          if (tab > 1 && entries.isNotEmpty) ...[
            FilledButton.icon(
              onPressed:
                  () => openStudy(
                    context,
                    model,
                    widget.audio,
                    Skill.reading,
                    pool: entries,
                  ),
              icon: const Icon(Icons.play_arrow_rounded),
              label: Text('Practise ${tab == 2 ? 'phrases' : 'patterns'}'),
            ),
            const SizedBox(height: 16),
          ],
          if (entries.isEmpty)
            const Padding(
              padding: EdgeInsets.all(30),
              child: Text(
                'No matches yet. Try another spelling or clear the filter.',
                textAlign: TextAlign.center,
                style: TextStyle(color: muted, height: 1.6),
              ),
            ),
          ...entries
              .take(100)
              .map(
                (e) => Padding(
                  padding: const EdgeInsets.only(bottom: 9),
                  child: Surface(
                    onTap: () => showEntry(context, model, widget.audio, e),
                    padding: const EdgeInsets.symmetric(
                      horizontal: 17,
                      vertical: 17,
                    ),
                    child: Row(
                      children: [
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                e.korean,
                                style: const TextStyle(
                                  fontSize: 21,
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                              const SizedBox(height: 5),
                              Text(
                                e.shortMeaning,
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
                                style: const TextStyle(
                                  color: muted,
                                  fontSize: 11,
                                  height: 1.5,
                                ),
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(width: 8),
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.end,
                          children: [
                            if (e.decode)
                              const Pill('DECODE', color: peach)
                            else if (model.readable(e))
                              const Icon(
                                Icons.check_circle_rounded,
                                color: green,
                                size: 19,
                              )
                            else
                              Text(
                                '#${e.rank}',
                                style: const TextStyle(
                                  color: muted,
                                  fontSize: 10,
                                ),
                              ),
                            if (model.saved.contains(e.key))
                              const Padding(
                                padding: EdgeInsets.only(top: 7),
                                child: Icon(
                                  Icons.bookmark_rounded,
                                  size: 16,
                                  color: green,
                                ),
                              ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ),
          if (entries.length > 100)
            const Padding(
              padding: EdgeInsets.all(16),
              child: Text(
                'Showing the first 100. Search or filter to find more.',
                textAlign: TextAlign.center,
                style: TextStyle(color: muted, fontSize: 11),
              ),
            ),
        ],
      ],
    );
  }
}

void showEntry(
  BuildContext context,
  AppModel model,
  OfflineAudio audio,
  Entry entry,
) {
  showModalBottomSheet(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    backgroundColor: paper,
    builder:
        (ctx) => DraggableScrollableSheet(
          initialChildSize: .78,
          maxChildSize: .94,
          minChildSize: .4,
          expand: false,
          builder:
              (ctx, controller) => ListenableBuilder(
                listenable: model,
                builder:
                    (ctx, _) => ListView(
                      controller: controller,
                      padding: const EdgeInsets.fromLTRB(24, 0, 24, 30),
                      children: [
                        Row(
                          children: [
                            Pill(
                              entry.decode
                                  ? 'HANGUL DECODING'
                                  : entry.category
                                      .replaceAll('_', ' ')
                                      .toUpperCase(),
                              color: entry.decode ? peach : mint,
                            ),
                            const Spacer(),
                            IconButton(
                              tooltip:
                                  model.saved.contains(entry.key)
                                      ? 'Remove from saved'
                                      : 'Save for later',
                              onPressed: () async {
                                try {
                                  await model.toggleSaved(entry);
                                } catch (_) {
                                  if (ctx.mounted) {
                                    toast(ctx, 'Couldn’t save. Try again.');
                                  }
                                }
                              },
                              icon: Icon(
                                model.saved.contains(entry.key)
                                    ? Icons.bookmark_rounded
                                    : Icons.bookmark_border_rounded,
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 20),
                        Text(
                          entry.korean,
                          style: const TextStyle(
                            fontSize: 35,
                            fontWeight: FontWeight.w600,
                            height: 1.5,
                          ),
                        ),
                        if (model.romanization && entry.romanization.isNotEmpty)
                          Text(
                            entry.romanization,
                            style: const TextStyle(color: muted, fontSize: 16),
                          ),
                        const SizedBox(height: 12),
                        Text(
                          entry.meaning,
                          style: const TextStyle(
                            fontSize: 21,
                            fontWeight: FontWeight.w700,
                            height: 1.5,
                          ),
                        ),
                        const SizedBox(height: 12),
                        Align(
                          alignment: Alignment.centerLeft,
                          child: OutlinedButton.icon(
                            onPressed: () => playWord(ctx, audio, entry.korean),
                            icon: const Icon(
                              Icons.volume_up_outlined,
                              size: 20,
                            ),
                            label: const Text('Hear the word'),
                          ),
                        ),
                        if (entry.pronunciation.isNotEmpty) ...[
                          const SizedBox(height: 10),
                          Text(
                            'Pronounced ${entry.pronunciation}',
                            style: const TextStyle(color: green),
                          ),
                        ],
                        const SizedBox(height: 14),
                        Text(
                          entry.note,
                          style: const TextStyle(
                            color: muted,
                            fontSize: 13,
                            height: 1.8,
                          ),
                        ),
                        const SizedBox(height: 18),
                        Text(
                          '${number(entry.frequency)} occurrences in your work',
                          style: const TextStyle(
                            color: green,
                            fontSize: 11,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        const SizedBox(height: 18),
                        ...entry.examples.map(
                          (e) => Padding(
                            padding: const EdgeInsets.only(bottom: 12),
                            child: ExampleCard(example: e, audio: audio),
                          ),
                        ),
                        FilledButton(
                          onPressed: () {
                            Navigator.pop(ctx);
                            openStudy(
                              context,
                              model,
                              audio,
                              entry.decode ? Skill.decoding : Skill.reading,
                              pool: [entry],
                            );
                          },
                          child: Text(
                            entry.decode
                                ? 'Practise reading the sounds'
                                : 'Practise this word',
                          ),
                        ),
                      ],
                    ),
              ),
        ),
  );
}

class QuizScreen extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  final List<Entry> pool;
  const QuizScreen({
    super.key,
    required this.model,
    required this.audio,
    required this.pool,
  });
  @override
  State<QuizScreen> createState() => _QuizScreenState();
}

class _QuizScreenState extends State<QuizScreen> {
  late List<Entry> questions;
  late List<Entry> options;
  final random = Random();
  int index = 0, score = 0;
  String? selected;
  bool get done => index >= questions.length;
  @override
  void initState() {
    super.initState();
    final familiar =
        widget.pool
            .where((e) => widget.model.introduced(e, Skill.reading))
            .toList();
    final source =
        familiar.length >= 5 ? familiar : widget.pool.take(30).toList();
    source.shuffle(random);
    questions = source.take(5).toList();
    prepare();
  }

  void prepare() {
    final q = questions[index];
    final distractors =
        widget.pool
            .where((e) => e.key != q.key && e.meaning != q.meaning)
            .toList()
          ..shuffle(random);
    options = [q, ...distractors.take(3)]..shuffle(random);
    selected = null;
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text(
        'A quick connection',
        style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
      ),
    ),
    body: SafeArea(
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 650),
          child: ListView(
            padding: const EdgeInsets.all(24),
            children: [
              if (done) ...[
                const Center(child: TeumArt(size: 155)),
                const SizedBox(height: 20),
                Text(
                  '$score of ${questions.length} connections made.',
                  style: const TextStyle(
                    fontSize: 28,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 12),
                const Text(
                  'A quiz is practice, not a verdict. Your spaced reviews stay separate, so guessing won’t inflate your progress.',
                  style: TextStyle(color: muted, height: 1.7),
                ),
                const SizedBox(height: 28),
                FilledButton(
                  onPressed: () => Navigator.pop(context),
                  child: const Text('A little better than before'),
                ),
              ] else ...[
                Eyebrow('QUICK QUIZ · ${index + 1} / ${questions.length}'),
                const SizedBox(height: 26),
                Surface(
                  color: lilac,
                  child: Column(
                    children: [
                      Text(
                        questions[index].korean,
                        textAlign: TextAlign.center,
                        style: const TextStyle(
                          fontSize: 35,
                          fontWeight: FontWeight.w600,
                          height: 1.5,
                        ),
                      ),
                      IconButton(
                        tooltip: 'Pronunciation',
                        onPressed:
                            () => playWord(
                              context,
                              widget.audio,
                              questions[index].korean,
                            ),
                        icon: const Icon(Icons.volume_up_outlined),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 24),
                const Text(
                  'Which meaning fits?',
                  style: TextStyle(fontSize: 17, fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 16),
                ...options.map((e) {
                  final correct = e.key == questions[index].key;
                  final chosen = selected == e.key;
                  return Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: OutlinedButton(
                      style: OutlinedButton.styleFrom(
                        backgroundColor:
                            selected != null && correct
                                ? mint
                                : chosen
                                ? peach
                                : Colors.white,
                        padding: const EdgeInsets.all(18),
                      ),
                      onPressed:
                          selected == null
                              ? () {
                                feedbackTap(widget.model.haptics);
                                setState(() {
                                  selected = e.key;
                                  if (correct) score++;
                                });
                              }
                              : null,
                      child: Row(
                        children: [
                          Expanded(
                            child: Text(
                              e.meaning,
                              style: const TextStyle(
                                color: ink,
                                fontSize: 14,
                                height: 1.5,
                              ),
                            ),
                          ),
                          if (selected != null && correct)
                            const Icon(Icons.check_rounded, color: green),
                        ],
                      ),
                    ),
                  );
                }),
                if (selected != null) ...[
                  const SizedBox(height: 12),
                  Text(
                    selected == questions[index].key
                        ? 'You made the connection.'
                        : 'A useful one to meet again.',
                    style: const TextStyle(color: green),
                  ),
                  const SizedBox(height: 20),
                  FilledButton(
                    onPressed:
                        () => setState(() {
                          index++;
                          if (!done) prepare();
                        }),
                    child: Text(
                      index + 1 == questions.length
                          ? 'See my little win'
                          : 'Next connection',
                    ),
                  ),
                ],
              ],
            ],
          ),
        ),
      ),
    ),
  );
}
