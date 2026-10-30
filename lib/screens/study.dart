import 'package:flutter/material.dart';
import 'package:fsrs/fsrs.dart' as fsrs;
import '../core/app_model.dart';
import '../core/audio.dart';
import '../core/models.dart';
import '../ui/design.dart';

void openStudy(
  BuildContext context,
  AppModel model,
  OfflineAudio audio,
  Skill skill, {
  List<Entry>? pool,
}) {
  if (skill == Skill.listening && !audio.ready) {
    playWord(context, audio, '안녕하세요');
    return;
  }
  final entries = model.queue(skill, pool: pool);
  if (entries.isEmpty) {
    toast(
      context,
      'All caught up. Your next review will be ready when you need it.',
    );
    return;
  }
  audio.command('pause');
  Navigator.push(
    context,
    MaterialPageRoute(
      builder:
          (_) => StudyScreen(
            model: model,
            audio: audio,
            skill: skill,
            entries: entries,
          ),
    ),
  );
}

class StudyScreen extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  final Skill skill;
  final List<Entry> entries;
  const StudyScreen({
    super.key,
    required this.model,
    required this.audio,
    required this.skill,
    required this.entries,
  });
  @override
  State<StudyScreen> createState() => _StudyScreenState();
}

class _StudyScreenState extends State<StudyScreen> {
  final scroll = ScrollController();
  @override
  void dispose() {
    scroll.dispose();
    super.dispose();
  }

  int index = 0;
  bool revealed = false, busy = false, heard = false;
  int recalled = 0;
  Entry get entry => widget.entries[index];
  bool get finished => index >= widget.entries.length;
  Map<String, dynamic>? undoCard;
  String? undoKey, undoDay;
  int? undoSuccess, undoCount;
  bool undoRecalled = false;
  double drag = 0;
  Future<void> undo() async {
    if (busy || undoKey == null) return;
    setState(() => busy = true);
    try {
      await widget.model.undoReview(
        undoKey!,
        undoCard,
        undoSuccess,
        undoDay!,
        undoCount,
      );
      if (mounted) {
        setState(() {
          index--;
          if (undoRecalled) recalled--;
          revealed = true;
          heard = true;
          undoKey = null;
          busy = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() => busy = false);
        toast(context, 'Couldn’t undo that review.');
      }
    }
  }

  Future<void> rate(fsrs.Rating rating) async {
    if (busy) return;
    setState(() => busy = true);
    final key = entry.cardKey(widget.skill),
        day = widget.model.dayKey(DateTime.now());
    final priorCard = widget.model.cards[key]?.toMap(),
        priorSuccess = widget.model.successes[key],
        priorCount = widget.model.activity[day];
    try {
      await widget.model.review(entry, widget.skill, rating);
      undoCard = priorCard;
      undoKey = key;
      undoDay = day;
      undoSuccess = priorSuccess;
      undoCount = priorCount;
      undoRecalled = rating != fsrs.Rating.again;
      feedbackTap(widget.model.haptics);
      if (mounted) {
        setState(() {
          if (rating != fsrs.Rating.again) recalled++;
          index++;
          revealed = false;
          heard = false;
          busy = false;
        });
        if (scroll.hasClients) scroll.jumpTo(0);
      }
    } catch (_) {
      if (mounted) {
        setState(() => busy = false);
        toast(context, 'Couldn’t save this review. Please try again.');
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    if (finished) {
      return Scaffold(
        body: SafeArea(
          child: Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(32),
              child: Column(
                children: [
                  const TeumArt(size: 180),
                  const SizedBox(height: 25),
                  const Eyebrow('THAT’S A LITTLE WIN'),
                  const SizedBox(height: 12),
                  const Text(
                    'A little more familiar.',
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      fontSize: 30,
                      fontWeight: FontWeight.w800,
                      letterSpacing: -1,
                    ),
                  ),
                  const SizedBox(height: 12),
                  Text(
                    '${widget.entries.length} words practised. $recalled came back to you.\nThe tricky ones will return sooner.',
                    textAlign: TextAlign.center,
                    style: const TextStyle(color: muted, height: 1.7),
                  ),
                  const SizedBox(height: 28),
                  const Surface(
                    color: mint,
                    child: Row(
                      children: [
                        Icon(Icons.spa_outlined, color: green),
                        SizedBox(width: 12),
                        Expanded(
                          child: Text(
                            'Stopping here is a good choice.\nTiny sessions add up.',
                            style: TextStyle(fontSize: 13, height: 1.6),
                          ),
                        ),
                      ],
                    ),
                  ),
                  if (undoKey != null)
                    TextButton.icon(
                      onPressed: busy ? null : undo,
                      icon: const Icon(Icons.undo_rounded),
                      label: const Text('Undo last card'),
                    ),
                  const SizedBox(height: 32),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton(
                      onPressed: () => Navigator.pop(context),
                      child: const Text('Lovely. I’m done.'),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      );
    }
    final listening = widget.skill == Skill.listening,
        decode = widget.skill == Skill.decoding;
    return Scaffold(
      appBar: AppBar(
        leading: IconButton(
          tooltip: 'Finish later',
          icon: const Icon(Icons.close_rounded),
          onPressed: () => Navigator.pop(context),
        ),
        title: Text(
          decode
              ? 'Read the familiar'
              : listening
              ? 'Listen & recognize'
              : 'A little reading',
          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
        ),
        actions: [
          if (undoKey != null)
            IconButton(
              tooltip: 'Undo last card',
              onPressed: busy ? null : undo,
              icon: const Icon(Icons.undo_rounded),
            ),
          Padding(
            padding: const EdgeInsets.only(right: 24),
            child: Center(
              child: Text(
                '${index + 1} / ${widget.entries.length}',
                style: const TextStyle(color: muted, fontSize: 12),
              ),
            ),
          ),
        ],
      ),
      body: GestureDetector(
        behavior: HitTestBehavior.translucent,
        onTap:
            listening && !heard
                ? null
                : () => setState(() => revealed = !revealed),
        onHorizontalDragStart: (_) => drag = 0,
        onHorizontalDragUpdate: (d) => drag += d.delta.dx,
        onHorizontalDragEnd: (_) {
          if (busy || (listening && !heard)) return;
          if (drag.abs() > 65) {
            rate(drag > 0 ? fsrs.Rating.good : fsrs.Rating.again);
          }
        },
        child: SafeArea(
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 650),
              child: ListView(
                controller: scroll,
                padding: const EdgeInsets.fromLTRB(24, 8, 24, 30),
                children: [
                  ClipRRect(
                    borderRadius: BorderRadius.circular(6),
                    child: LinearProgressIndicator(
                      value: index / widget.entries.length,
                      minHeight: 5,
                      backgroundColor: line,
                      color: green,
                    ),
                  ),
                  const SizedBox(height: 28),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Pill(
                        widget.model.introduced(entry, widget.skill)
                            ? 'A FAMILIAR FACE'
                            : 'A NEW CONNECTION',
                        color: decode ? peach : mint,
                      ),
                      Text(
                        '#${entry.rank} in your work',
                        style: const TextStyle(fontSize: 10, color: muted),
                      ),
                    ],
                  ),
                  const SizedBox(height: 18),
                  AnimatedSwitcher(
                    duration: const Duration(milliseconds: 240),
                    child: Surface(
                      key: ValueKey('$index-$revealed'),
                      padding: const EdgeInsets.symmetric(
                        horizontal: 24,
                        vertical: 36,
                      ),
                      child: Column(
                        children: [
                          Eyebrow(
                            listening
                                ? 'What did you hear?'
                                : decode
                                ? 'You know the word. Read its sounds.'
                                : 'What does this bring to mind?',
                          ),
                          const SizedBox(height: 35),
                          if (!listening || revealed)
                            Text(
                              entry.korean,
                              textAlign: TextAlign.center,
                              style: TextStyle(
                                fontFamily: null,
                                fontSize: entry.korean.length > 10 ? 29 : 46,
                                fontWeight: FontWeight.w600,
                                letterSpacing: 1.5,
                                height: 1.4,
                              ),
                            ),
                          if (listening && !revealed)
                            GestureDetector(
                              onTap: () async {
                                final played = await playWord(
                                  context,
                                  widget.audio,
                                  entry.korean,
                                );
                                if (mounted && played) {
                                  setState(() => heard = true);
                                }
                              },
                              child: Semantics(
                                button: true,
                                label: 'Play Korean word',
                                child: Container(
                                  width: 112,
                                  height: 112,
                                  decoration: const BoxDecoration(
                                    color: lilac,
                                    shape: BoxShape.circle,
                                  ),
                                  child: const Icon(
                                    Icons.volume_up_rounded,
                                    size: 43,
                                    color: navy,
                                  ),
                                ),
                              ),
                            ),
                          if (!listening || revealed) ...[
                            const SizedBox(height: 12),
                            IconButton.filledTonal(
                              tooltip: 'Hear Korean pronunciation',
                              onPressed:
                                  () => playWord(
                                    context,
                                    widget.audio,
                                    entry.korean,
                                  ),
                              icon: const Icon(Icons.volume_up_outlined),
                            ),
                          ],
                          if (listening && !revealed) ...[
                            const SizedBox(height: 18),
                            Text(
                              heard
                                  ? 'Listen again whenever you like'
                                  : 'Tap to hear · Korean stays hidden',
                              style: const TextStyle(
                                color: muted,
                                fontSize: 12,
                              ),
                            ),
                          ],
                          if (revealed) ...[
                            if (widget.model.romanization &&
                                entry.romanization.isNotEmpty) ...[
                              const SizedBox(height: 12),
                              Text(
                                entry.romanization,
                                style: const TextStyle(
                                  fontSize: 16,
                                  color: muted,
                                ),
                              ),
                            ],
                            if (entry.pronunciation.isNotEmpty) ...[
                              const SizedBox(height: 8),
                              Text(
                                'Sounds like ${entry.pronunciation}',
                                style: const TextStyle(
                                  fontSize: 12,
                                  color: green,
                                ),
                              ),
                            ],
                            const SizedBox(height: 20),
                            Text(
                              entry.meaning,
                              textAlign: TextAlign.center,
                              style: const TextStyle(
                                fontSize: 21,
                                fontWeight: FontWeight.w700,
                                height: 1.4,
                              ),
                            ),
                            if (decode) ...[
                              const SizedBox(height: 14),
                              Wrap(
                                spacing: 8,
                                runSpacing: 8,
                                alignment: WrapAlignment.center,
                                children:
                                    entry.korean.runes
                                        .where(
                                          (c) => c >= 0xac00 && c <= 0xd7a3,
                                        )
                                        .map((c) {
                                          final s = c - 0xac00;
                                          const initials = [
                                            'ㄱ',
                                            'ㄲ',
                                            'ㄴ',
                                            'ㄷ',
                                            'ㄸ',
                                            'ㄹ',
                                            'ㅁ',
                                            'ㅂ',
                                            'ㅃ',
                                            'ㅅ',
                                            'ㅆ',
                                            'ㅇ',
                                            'ㅈ',
                                            'ㅉ',
                                            'ㅊ',
                                            'ㅋ',
                                            'ㅌ',
                                            'ㅍ',
                                            'ㅎ',
                                          ];
                                          const vowels = [
                                            'ㅏ',
                                            'ㅐ',
                                            'ㅑ',
                                            'ㅒ',
                                            'ㅓ',
                                            'ㅔ',
                                            'ㅕ',
                                            'ㅖ',
                                            'ㅗ',
                                            'ㅘ',
                                            'ㅙ',
                                            'ㅚ',
                                            'ㅛ',
                                            'ㅜ',
                                            'ㅝ',
                                            'ㅞ',
                                            'ㅟ',
                                            'ㅠ',
                                            'ㅡ',
                                            'ㅢ',
                                            'ㅣ',
                                          ];
                                          const finals = [
                                            '',
                                            'ㄱ',
                                            'ㄲ',
                                            'ㄳ',
                                            'ㄴ',
                                            'ㄵ',
                                            'ㄶ',
                                            'ㄷ',
                                            'ㄹ',
                                            'ㄺ',
                                            'ㄻ',
                                            'ㄼ',
                                            'ㄽ',
                                            'ㄾ',
                                            'ㄿ',
                                            'ㅀ',
                                            'ㅁ',
                                            'ㅂ',
                                            'ㅄ',
                                            'ㅅ',
                                            'ㅆ',
                                            'ㅇ',
                                            'ㅈ',
                                            'ㅊ',
                                            'ㅋ',
                                            'ㅌ',
                                            'ㅍ',
                                            'ㅎ',
                                          ];
                                          return Pill(
                                            '${String.fromCharCode(c)} = ${initials[s ~/ 588]}${vowels[(s % 588) ~/ 28]}${finals[s % 28]}',
                                            color: peach,
                                          );
                                        })
                                        .toList(),
                              ),
                            ],
                          ],
                        ],
                      ),
                    ),
                  ),
                  if (revealed) ...[
                    if (entry.examples.isNotEmpty) ...[
                      const SizedBox(height: 16),
                      ExampleCard(
                        key: ValueKey(entry.key),
                        example: entry.examples.first,
                        audio: widget.audio,
                      ),
                    ],
                    if (entry.note.isNotEmpty) ...[
                      const SizedBox(height: 14),
                      Text(
                        entry.note,
                        style: const TextStyle(
                          color: muted,
                          fontSize: 12,
                          height: 1.7,
                        ),
                      ),
                    ],
                  ],
                ],
              ),
            ),
          ),
        ),
      ),
      bottomNavigationBar: SafeArea(
        child: Container(
          padding: const EdgeInsets.fromLTRB(24, 14, 24, 20),
          decoration: const BoxDecoration(
            color: paper,
            border: Border(top: BorderSide(color: line)),
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              if (revealed) ...[
                Text(
                  decode
                      ? 'How easily could you read it?'
                      : 'How well did you remember?',
                  textAlign: TextAlign.center,
                  style: const TextStyle(
                    fontSize: 13,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 4),
                const Text(
                  'Swipe left: again · swipe right: remembered',
                  textAlign: TextAlign.center,
                  style: TextStyle(fontSize: 10, color: muted),
                ),
                const SizedBox(height: 15),
                Row(
                  children:
                      fsrs.Rating.values
                          .map(
                            (r) => Expanded(
                              child: Padding(
                                padding: EdgeInsets.only(
                                  right: r == fsrs.Rating.easy ? 0 : 7,
                                ),
                                child: OutlinedButton(
                                  style: OutlinedButton.styleFrom(
                                    padding: const EdgeInsets.symmetric(
                                      vertical: 12,
                                      horizontal: 0,
                                    ),
                                    backgroundColor:
                                        r == fsrs.Rating.good
                                            ? mint
                                            : Colors.white,
                                  ),
                                  onPressed: busy ? null : () => rate(r),
                                  child: Column(
                                    children: [
                                      Text(
                                        ['Again', 'Hard', 'Good', 'Easy'][r
                                            .index],
                                        style: const TextStyle(
                                          fontWeight: FontWeight.w700,
                                          fontSize: 12,
                                        ),
                                      ),
                                      const SizedBox(height: 4),
                                      Text(
                                        widget.model.interval(
                                          entry,
                                          widget.skill,
                                          r,
                                        ),
                                        style: const TextStyle(
                                          color: muted,
                                          fontSize: 10,
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              ),
                            ),
                          )
                          .toList(),
                ),
              ] else ...[
                const SizedBox(height: 24),
                FilledButton(
                  onPressed:
                      listening && !heard
                          ? null
                          : () {
                            feedbackTap(widget.model.haptics);
                            setState(() => revealed = true);
                          },
                  child: Text(
                    decode ? 'Show me the sounds' : 'Reveal the meaning',
                  ),
                ),
                const SizedBox(height: 12),
                const Text(
                  'Tap card to peek · swipe left: again · right: remembered',
                  textAlign: TextAlign.center,
                  style: TextStyle(color: muted, fontSize: 12),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}

class ExampleCard extends StatefulWidget {
  final Example example;
  final OfflineAudio audio;
  const ExampleCard({super.key, required this.example, required this.audio});
  @override
  State<ExampleCard> createState() => _ExampleCardState();
}

class _ExampleCardState extends State<ExampleCard> {
  bool translated = false;
  @override
  Widget build(BuildContext context) => Surface(
    color: const Color(0xFFEDF0E8),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Expanded(
              child: Eyebrow(
                'FROM YOUR ${widget.example.source.startsWith('slack')
                    ? 'SLACK'
                    : widget.example.source == 'gmail'
                    ? 'EMAIL'
                    : 'DOCUMENTS'}',
              ),
            ),
            IconButton(
              tooltip: 'Listen to example',
              onPressed:
                  () => playWord(context, widget.audio, widget.example.ko),
              icon: const Icon(Icons.volume_up_outlined, size: 19),
            ),
          ],
        ),
        Text(
          widget.example.ko,
          style: const TextStyle(fontSize: 16, height: 1.8),
        ),
        const SizedBox(height: 10),
        if (translated)
          Text(
            widget.example.en,
            style: const TextStyle(color: muted, fontSize: 12, height: 1.7),
          )
        else
          TextButton(
            style: TextButton.styleFrom(
              padding: EdgeInsets.zero,
              minimumSize: const Size(48, 44),
              alignment: Alignment.centerLeft,
            ),
            onPressed: () => setState(() => translated = true),
            child: const Text(
              'Peek at the translation',
              style: TextStyle(fontSize: 12),
            ),
          ),
      ],
    ),
  );
}
