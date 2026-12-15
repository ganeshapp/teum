import 'package:flutter/material.dart';
import '../core/app_model.dart';
import '../core/audio.dart';
import '../core/models.dart';
import '../core/hangul.dart';
import '../ui/design.dart';
import 'study.dart';
import 'lesson.dart';
import 'sentence_reader.dart';
import 'listen.dart';
import 'life_course.dart';

class HomeScreen extends StatelessWidget {
  final AppModel model;
  final OfflineAudio audio;
  final ValueChanged<int> onTab;
  const HomeScreen({
    super.key,
    required this.model,
    required this.audio,
    required this.onTab,
  });
  @override
  Widget build(BuildContext context) {
    final first = model.lessons.length < hangulLessons.length;
    final next = List.generate(
      hangulLessons.length,
      (i) => i,
    ).firstWhere((i) => !model.lessons.contains(i), orElse: () => 0);
    final due = model.dueCount(Skill.reading);
    final complete = model.today >= model.target;
    final nextSentence =
        model.guidedLessons
            .where((l) => !model.practisedSentences.contains(l.key))
            .firstOrNull ??
        model.guidedLessons.firstOrNull;
    return PageBody(
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Row(
              children: [
                Container(
                  width: 34,
                  height: 34,
                  alignment: Alignment.center,
                  decoration: BoxDecoration(
                    color: ink,
                    borderRadius: BorderRadius.circular(11),
                  ),
                  child: const Text(
                    '틈',
                    style: TextStyle(
                      color: paper,
                      fontSize: 22,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
                const SizedBox(width: 9),
                const Text(
                  'teum',
                  style: TextStyle(
                    fontSize: 23,
                    fontWeight: FontWeight.w800,
                    letterSpacing: -1,
                  ),
                ),
              ],
            ),
            const Pill(
              'JUST FOR YOU',
              icon: Icons.lock_outline_rounded,
              color: Color(0xFFECEFE7),
            ),
          ],
        ),
        const SizedBox(height: 32),
        Eyebrow(
          DateTime.now().hour < 12
              ? 'A small start to your day'
              : DateTime.now().hour < 18
              ? 'A little breathing room'
              : 'A moment for yourself',
        ),
        const SizedBox(height: 10),
        Text(
          complete
              ? 'Look at you\nshowing up.'
              : 'A little Korean.\nA little closer.',
          style: const TextStyle(
            fontSize: 35,
            fontWeight: FontWeight.w800,
            letterSpacing: -1.6,
            height: 1.15,
          ),
        ),
        const SizedBox(height: 12),
        Text(
          complete
              ? 'You’ve done enough for today. Anything else is a bonus.'
              : 'Your work is already full of Korean.\nLet’s make a little more of it feel familiar.',
          style: const TextStyle(color: muted, fontSize: 13, height: 1.7),
        ),
        const SizedBox(height: 25),
        ActionRow(
          title: 'Life in Korea',
          subtitle: 'Build conversations, one useful pattern at a time',
          icon: Icons.explore_outlined,
          color: peach,
          onTap: () => openLifeCourse(context, audio),
        ),
        const SizedBox(height: 16),
        if (nextSentence != null)
          Surface(
            color: ink,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Pill('ONE SENTENCE AT A TIME', color: mint),
                const SizedBox(height: 20),
                Text(
                  nextSentence.title,
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 25,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 14),
                Text(
                  nextSentence.sentence.ko,
                  style: const TextStyle(
                    color: Colors.white,
                    fontFamily: 'NotoSansKR',
                    fontSize: 22,
                    height: 1.7,
                  ),
                ),
                const SizedBox(height: 10),
                Text(
                  nextSentence.sentence.en,
                  style: const TextStyle(
                    color: Color(0xFFCED9D2),
                    height: 1.7,
                    fontSize: 13,
                  ),
                ),
                const SizedBox(height: 22),
                Wrap(
                  spacing: 12,
                  runSpacing: 10,
                  children: [
                    FilledButton.icon(
                      style: FilledButton.styleFrom(
                        backgroundColor: mint,
                        foregroundColor: ink,
                      ),
                      onPressed:
                          () => openSentence(context, model, audio, [
                            nextSentence.sentence,
                          ]),
                      icon: const Icon(Icons.auto_stories_outlined),
                      label: const Text('Read first'),
                    ),
                    TextButton.icon(
                      onPressed:
                          () =>
                              openGuided(context, model, audio, [nextSentence]),
                      icon: const Icon(Icons.headphones_rounded, color: mint),
                      label: const Text(
                        'Listen & repeat',
                        style: TextStyle(color: mint),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        const SizedBox(height: 12),
        ActionRow(
          title: first ? 'Start with Hangul' : 'Keep your words familiar',
          subtitle:
              first
                  ? 'Learn the sounds, one friendly block at a time'
                  : '$due reading cards ready · swipe through five',
          icon: first ? Icons.grid_view_rounded : Icons.style_outlined,
          color: peach,
          onTap:
              () =>
                  first
                      ? Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder:
                              (_) => LessonScreen(
                                model: model,
                                audio: audio,
                                index: next,
                              ),
                        ),
                      )
                      : openStudy(context, model, audio, Skill.reading),
        ),
        const SizedBox(height: 14),
        Surface(
          padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 17),
          child: Row(
            children: [
              SizedBox(
                width: 40,
                height: 40,
                child: Stack(
                  alignment: Alignment.center,
                  children: [
                    CircularProgressIndicator(
                      value: (model.today / model.target).clamp(0, 1),
                      strokeWidth: 3,
                      backgroundColor: line,
                      color: green,
                    ),
                    Icon(
                      complete ? Icons.check_rounded : Icons.eco_outlined,
                      size: 20,
                      color: green,
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 15),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      complete
                          ? 'Your little daily win'
                          : 'A gentle daily goal',
                      style: const TextStyle(
                        fontWeight: FontWeight.w800,
                        fontSize: 13,
                      ),
                    ),
                    const SizedBox(height: 3),
                    Text(
                      '${model.today} of ${model.target} word reviews · every bit counts',
                      style: const TextStyle(color: muted, fontSize: 11),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
        const SectionHeading('Find your rhythm'),
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: _QuickCard(
                title: 'Read a little',
                detail: '5 words · 2 min',
                icon: Icons.style_outlined,
                color: peach,
                onTap: () => openStudy(context, model, audio, Skill.reading),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _QuickCard(
                title: 'Listen & repeat',
                detail: 'A sentence, in little pieces',
                icon: Icons.headphones_rounded,
                color: lilac,
                onTap: () => onTab(2),
              ),
            ),
          ],
        ),
        SectionHeading(
          'Your world, becoming clearer',
          action: 'Your progress',
          onTap: () => onTab(4),
        ),
        Surface(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                crossAxisAlignment: CrossAxisAlignment.end,
                children: [
                  Text(
                    '${(model.coverage(Skill.reading) * 100).toStringAsFixed(1)}%',
                    style: const TextStyle(
                      fontSize: 36,
                      fontWeight: FontWeight.w800,
                      letterSpacing: -1.5,
                    ),
                  ),
                  const SizedBox(width: 10),
                  const Padding(
                    padding: EdgeInsets.only(bottom: 8),
                    child: Text(
                      'of your work vocabulary',
                      style: TextStyle(fontSize: 11, color: muted),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 13),
              ClipRRect(
                borderRadius: BorderRadius.circular(9),
                child: LinearProgressIndicator(
                  value: model.coverage(Skill.reading),
                  minHeight: 7,
                  backgroundColor: line,
                  color: green,
                ),
              ),
              const SizedBox(height: 12),
              const Text(
                'Weighted by how often words appear in your work.\nThe words you see most come first.',
                style: TextStyle(fontSize: 11, height: 1.7, color: muted),
              ),
            ],
          ),
        ),
        const SizedBox(height: 24),
        const Center(
          child: Text(
            '틈  ·  a little space for something good',
            style: TextStyle(fontSize: 10, color: muted, letterSpacing: .4),
          ),
        ),
      ],
    );
  }
}

class _QuickCard extends StatelessWidget {
  final String title, detail;
  final IconData icon;
  final Color color;
  final VoidCallback onTap;
  const _QuickCard({
    required this.title,
    required this.detail,
    required this.icon,
    required this.color,
    required this.onTap,
  });
  @override
  Widget build(BuildContext context) => Surface(
    color: color,
    onTap: onTap,
    padding: const EdgeInsets.all(18),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(icon, size: 27, color: ink),
        const SizedBox(height: 22),
        Text(
          title,
          style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w800),
        ),
        const SizedBox(height: 5),
        Text(
          detail,
          style: const TextStyle(fontSize: 10, color: ink, height: 1.5),
        ),
        const SizedBox(height: 13),
        const Icon(Icons.arrow_forward_rounded, size: 18),
      ],
    ),
  );
}
