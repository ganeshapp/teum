import 'dart:convert';
import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'listen.dart';
import 'downloads.dart';
import '../core/app_model.dart';
import '../core/audio.dart';
import '../core/models.dart';
import '../core/hangul.dart';
import '../ui/design.dart';

class ProfileScreen extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  const ProfileScreen({super.key, required this.model, required this.audio});
  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  bool importing = false;
  Future<void> import() async {
    setState(() => importing = true);
    try {
      final result = await FilePicker.platform.pickFiles(
        type: FileType.custom,
        allowedExtensions: ['json'],
        withData: true,
      );
      if (result == null) return;
      final bytes = result.files.single.bytes;
      if (bytes == null || bytes.length > 30 * 1024 * 1024) {
        throw const FormatException(
          'Choose a JSON dataset smaller than 30 MB.',
        );
      }
      final text = utf8.decode(bytes);
      final next = Dataset.parse(text);
      if (!mounted) return;
      final accepted = await showDialog<bool>(
        context: context,
        builder:
            (ctx) => AlertDialog(
              title: const Text('Refresh your work vocabulary?'),
              content: Text(
                '${number(next.terms.length)} terms · ${number(next.sentenceCount)} sentences\n\nYour learning stays with the Korean text, even when export IDs change. Progress for retired words is kept too.',
              ),
              actions: [
                TextButton(
                  onPressed: () => Navigator.pop(ctx, false),
                  child: const Text('Keep current'),
                ),
                FilledButton(
                  onPressed: () => Navigator.pop(ctx, true),
                  child: const Text('Import dataset'),
                ),
              ],
            ),
      );
      if (accepted != true) return;
      final retained = await widget.model.importDataset(text);
      if (mounted) {
        toast(
          context,
          'Fresh vocabulary. Progress preserved for $retained matching items.',
        );
      }
    } catch (e) {
      if (mounted) {
        toast(
          context,
          e is FormatException
              ? e.message
              : 'Couldn’t import this file. Your current data is unchanged.',
        );
      }
    } finally {
      if (mounted) setState(() => importing = false);
    }
  }

  Future<void> setting(VoidCallback change, VoidCallback rollback) async {
    change();
    try {
      await widget.model.persist();
    } catch (_) {
      rollback();
      if (mounted) toast(context, 'Couldn’t save this setting. Try again.');
    }
    if (mounted) setState(() {});
  }

  @override
  Widget build(BuildContext context) {
    final m = widget.model;
    return PageBody(
      children: [
        const PageHeading(
          'Look how far you’re going.',
          'Your pace. Your progress. No catching up required.',
        ),
        Surface(
          color: mint,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Eyebrow('YOUR WORK, BECOMING FAMILIAR'),
              const SizedBox(height: 14),
              Text(
                '${(m.coverage(Skill.reading) * 100).toStringAsFixed(1)}%',
                style: const TextStyle(
                  fontSize: 54,
                  fontWeight: FontWeight.w800,
                  letterSpacing: -2,
                ),
              ),
              const Text(
                'of your work vocabulary, readable',
                style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 18),
              ClipRRect(
                borderRadius: BorderRadius.circular(8),
                child: LinearProgressIndicator(
                  value: m.coverage(Skill.reading),
                  backgroundColor: Colors.white,
                  color: green,
                  minHeight: 8,
                ),
              ),
              const SizedBox(height: 16),
              Text(
                '${m.learnedCount(Skill.reading)} of ${number(m.dataset.terms.length)} terms retained',
                style: const TextStyle(fontSize: 11, color: green),
              ),
              const SizedBox(height: 12),
              const Text(
                'Weighted by occurrence counts in your dataset. A word counts after 3 successful recalls, at least 7 days of stability, and estimated recall of 80% or more. Decode words count through reading their sounds.',
                style: TextStyle(fontSize: 10, color: green, height: 1.7),
              ),
            ],
          ),
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: _Stat(
                '${m.lessons.length}/${hangulLessons.length}',
                'Hangul lessons',
                Icons.grid_view_rounded,
                peach,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _Stat(
                '${(m.coverage(Skill.listening) * 100).toStringAsFixed(1)}%',
                'Listening coverage',
                Icons.hearing_outlined,
                lilac,
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        Text(
          'Listening coverage uses meaning terms only. Reading and listening are trained and measured separately.',
          style: const TextStyle(fontSize: 10, color: muted, height: 1.6),
        ),
        const SectionHeading('Little moments add up'),
        Surface(
          child: Column(
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceAround,
                children: [
                  _Metric('${m.totalReviews}', 'word reviews'),
                  _Metric('${m.activeDays}', 'days with a little Korean'),
                ],
              ),
              const SizedBox(height: 25),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: List.generate(7, (i) {
                  final day = DateTime.now().subtract(Duration(days: 6 - i));
                  final count = m.activity[m.dayKey(day)] ?? 0;
                  return Column(
                    children: [
                      Container(
                        width: 30,
                        height: 30,
                        decoration: BoxDecoration(
                          color: count > 0 ? green : const Color(0xFFEDF0E8),
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child:
                            count > 0
                                ? const Icon(
                                  Icons.check_rounded,
                                  color: Colors.white,
                                  size: 17,
                                )
                                : null,
                      ),
                      const SizedBox(height: 7),
                      Text(
                        ['M', 'T', 'W', 'T', 'F', 'S', 'S'][day.weekday - 1],
                        style: const TextStyle(fontSize: 10, color: muted),
                      ),
                    ],
                  );
                }),
              ),
              const SizedBox(height: 15),
              const Text(
                'A quiet day is just a quiet day. Start again anytime.',
                style: TextStyle(color: muted, fontSize: 10),
              ),
            ],
          ),
        ),
        const SectionHeading('Make yourself at home'),
        Surface(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Your gentle daily goal',
                style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 10),
              Wrap(
                spacing: 8,
                children:
                    [3, 5, 10]
                        .map(
                          (n) => ChoiceChip(
                            label: Text('$n words'),
                            selected: m.target == n,
                            showCheckmark: false,
                            selectedColor: mint,
                            onSelected: (_) {
                              final old = m.target;
                              setting(() => m.target = n, () => m.target = old);
                            },
                          ),
                        )
                        .toList(),
              ),
              const Divider(height: 28),
              SwitchListTile.adaptive(
                contentPadding: EdgeInsets.zero,
                title: const Text(
                  'Sound hints',
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
                ),
                subtitle: const Text(
                  'Show romanization after revealing a card',
                  style: TextStyle(fontSize: 10, color: muted),
                ),
                value: m.romanization,
                onChanged: (v) {
                  final old = m.romanization;
                  setting(() => m.romanization = v, () => m.romanization = old);
                },
              ),
              SwitchListTile.adaptive(
                contentPadding: EdgeInsets.zero,
                title: const Text(
                  'A little tap of encouragement',
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
                ),
                subtitle: const Text(
                  'Gentle haptic feedback',
                  style: TextStyle(fontSize: 10, color: muted),
                ),
                value: m.haptics,
                onChanged: (v) {
                  final old = m.haptics;
                  setting(() => m.haptics = v, () => m.haptics = old);
                },
              ),
            ],
          ),
        ),
        const SectionHeading('Your words, kept close'),
        ActionRow(
          title:
              importing
                  ? 'Refreshing your vocabulary…'
                  : 'Import a fresh dataset',
          subtitle:
              'Current: ${m.dataset.generated} · ${number(m.dataset.terms.length)} terms',
          icon: Icons.file_download_outlined,
          color: peach,
          onTap: importing ? () {} : import,
        ),
        const SizedBox(height: 10),
        ActionRow(
          title: 'Your audio shelf',
          subtitle: 'Download lessons · manage space on this phone',
          icon: Icons.download_for_offline_outlined,
          color: mint,
          onTap:
              () => openDownloads(context, widget.audio, model: widget.model),
        ),
        const SizedBox(height: 10),
        ActionRow(
          title: 'Your voices & pace',
          subtitle: 'Voice A · Voice B · time to repeat',
          icon: Icons.record_voice_over_outlined,
          color: lilac,
          onTap: () => showVoiceOptions(context, widget.audio),
        ),
        const SizedBox(height: 24),
        const Surface(
          color: Color(0xFFECEFE7),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(Icons.lock_outline_rounded, size: 18, color: green),
                  SizedBox(width: 8),
                  Text(
                    'Private by design',
                    style: TextStyle(fontWeight: FontWeight.w700, fontSize: 13),
                  ),
                ],
              ),
              SizedBox(height: 10),
              Text(
                'No account. No analytics. No cloud backup. Internet is used only for audio downloads and checking for new packs. Your progress and pasted text stay on this phone. Uninstalling the app removes that local progress.',
                style: TextStyle(color: muted, fontSize: 11, height: 1.8),
              ),
            ],
          ),
        ),
        const SizedBox(height: 18),
        TextButton(
          onPressed:
              () => showLicensePage(
                context: context,
                applicationName: 'Teum',
                applicationVersion: '1.3.0',
              ),
          child: const Text(
            'Open-source licenses',
            style: TextStyle(fontSize: 11),
          ),
        ),
        const SizedBox(height: 28),
        const Center(
          child: Text(
            '틈 · TEUM\nA little space for workplace Korean.\nVersion 1.3.0',
            textAlign: TextAlign.center,
            style: TextStyle(
              color: muted,
              fontSize: 10,
              height: 1.9,
              letterSpacing: .3,
            ),
          ),
        ),
        const SizedBox(height: 8),
        Center(
          child: TextButton(
            onPressed: () async {
              try {
                await widget.audio.openWebsite();
              } catch (_) {
                if (context.mounted) toast(context, 'www.gapp.in');
              }
            },
            child: const Text(
              'Made by gapp · www.gapp.in',
              style: TextStyle(
                color: green,
                fontSize: 12,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
        ),
      ],
    );
  }
}

class _Stat extends StatelessWidget {
  final String value, label;
  final IconData icon;
  final Color color;
  const _Stat(this.value, this.label, this.icon, this.color);
  @override
  Widget build(BuildContext context) => Surface(
    color: color,
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(icon, size: 22),
        const SizedBox(height: 16),
        Text(
          value,
          style: const TextStyle(
            fontSize: 27,
            fontWeight: FontWeight.w800,
            letterSpacing: -.8,
          ),
        ),
        const SizedBox(height: 4),
        Text(label, style: const TextStyle(fontSize: 10, color: ink)),
      ],
    ),
  );
}

class _Metric extends StatelessWidget {
  final String value, label;
  const _Metric(this.value, this.label);
  @override
  Widget build(BuildContext context) => Column(
    children: [
      Text(
        value,
        style: const TextStyle(fontSize: 27, fontWeight: FontWeight.w800),
      ),
      const SizedBox(height: 6),
      Text(label, style: const TextStyle(fontSize: 9, color: muted)),
    ],
  );
}
