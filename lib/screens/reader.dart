import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../core/app_model.dart';
import '../core/audio.dart';
import '../core/models.dart';
import '../ui/design.dart';
import 'learn.dart';
import 'study.dart';

class ReaderScreen extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  final String? shared;
  const ReaderScreen({
    super.key,
    required this.model,
    required this.audio,
    this.shared,
  });
  @override
  State<ReaderScreen> createState() => _ReaderScreenState();
}

class _ReaderScreenState extends State<ReaderScreen> {
  final controller = TextEditingController();
  String analyzed = '';
  List<ReadingMatch> matches = [];
  final recognizers = <TapGestureRecognizer>[];
  late Dataset lastDataset;
  @override
  void initState() {
    super.initState();
    lastDataset = widget.model.dataset;
    if (widget.shared != null) {
      controller.text = widget.shared!;
      analyze();
    }
  }

  @override
  void didUpdateWidget(ReaderScreen old) {
    super.didUpdateWidget(old);
    if (!identical(lastDataset, widget.model.dataset)) {
      lastDataset = widget.model.dataset;
      if (analyzed.isNotEmpty) {
        matches = matchText(analyzed, lastDataset.terms);
      }
    }
    if (widget.shared != null && widget.shared != old.shared) {
      controller.text = widget.shared!;
      analyze();
    }
  }

  @override
  void dispose() {
    controller.dispose();
    for (final r in recognizers) {
      r.dispose();
    }
    super.dispose();
  }

  void analyze() {
    final text = canonicalKorean(controller.text);
    setState(() {
      analyzed = text;
      matches = matchText(text, widget.model.dataset.terms);
    });
  }

  List<InlineSpan> spans() {
    for (final r in recognizers) {
      r.dispose();
    }
    recognizers.clear();
    final result = <InlineSpan>[];
    var offset = 0;
    for (final m in matches) {
      if (m.start > offset) {
        result.add(TextSpan(text: analyzed.substring(offset, m.start)));
      }
      final r =
          TapGestureRecognizer()
            ..onTap =
                () => showEntry(context, widget.model, widget.audio, m.entry);
      recognizers.add(r);
      result.add(
        TextSpan(
          text: analyzed.substring(m.start, m.end),
          recognizer: r,
          style: TextStyle(
            color: widget.model.readable(m.entry) ? green : ink,
            backgroundColor: widget.model.readable(m.entry) ? mint : peach,
            decoration: TextDecoration.underline,
            decorationColor:
                widget.model.readable(m.entry)
                    ? green
                    : const Color(0xFFC1977A),
            decorationStyle: TextDecorationStyle.dotted,
          ),
        ),
      );
      offset = m.end;
    }
    if (offset < analyzed.length) {
      result.add(TextSpan(text: analyzed.substring(offset)));
    }
    return result;
  }

  @override
  Widget build(BuildContext context) {
    final unique =
        {for (final m in matches) m.entry.key: m.entry}.values.toList();
    final known = matches.where((m) => widget.model.readable(m.entry)).length;
    return PageBody(
      children: [
        const PageHeading(
          'Make work readable.',
          'Bring a little Korean from your day. Find what’s familiar.',
        ),
        const Surface(
          color: mint,
          padding: EdgeInsets.all(16),
          child: Row(
            children: [
              Icon(Icons.lock_outline_rounded, color: green, size: 20),
              SizedBox(width: 12),
              Expanded(
                child: Text(
                  'Only on this device. Your pasted text is never uploaded or saved to your study history.',
                  style: TextStyle(color: green, fontSize: 11, height: 1.6),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 20),
        TextField(
          controller: controller,
          minLines: 5,
          maxLines: 9,
          maxLength: 12000,
          decoration: const InputDecoration(
            hintText:
                'A Slack message. A line from a deck.\nA sentence you keep seeing…',
            hintStyle: TextStyle(fontSize: 14, color: muted, height: 1.8),
            contentPadding: EdgeInsets.all(20),
          ),
        ),
        const SizedBox(height: 5),
        Row(
          children: [
            OutlinedButton.icon(
              onPressed: () async {
                final data = await Clipboard.getData(Clipboard.kTextPlain);
                if (mounted && data?.text != null) {
                  controller.text = data!.text!.substring(
                    0,
                    data.text!.length.clamp(0, 12000),
                  );
                  analyze();
                }
              },
              icon: const Icon(Icons.content_paste_rounded, size: 17),
              label: const Text('Paste'),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: FilledButton(
                onPressed: () {
                  if (controller.text.trim().isEmpty) {
                    toast(context, 'Add a little Korean first.');
                  } else {
                    FocusScope.of(context).unfocus();
                    analyze();
                  }
                },
                child: const Text('Find my words'),
              ),
            ),
          ],
        ),
        TextButton(
          onPressed: () {
            controller.text =
                widget.model.dataset.meanings
                    .firstWhere((e) => e.examples.isNotEmpty)
                    .examples
                    .first
                    .ko;
            analyze();
          },
          child: const Text(
            'Try a sentence from my work',
            style: TextStyle(fontSize: 12),
          ),
        ),
        if (analyzed.isNotEmpty) ...[
          const SectionHeading('A little more familiar'),
          Row(
            children: [
              Pill('$known / ${matches.length} matches retained', color: mint),
              const SizedBox(width: 10),
              const Pill('Tap a word', color: peach),
            ],
          ),
          const SizedBox(height: 15),
          Surface(
            child: Text.rich(
              TextSpan(
                style: const TextStyle(
                  fontSize: 19,
                  height: 2.1,
                  color: ink,
                  fontFamily: 'Manrope',
                ),
                children: spans(),
              ),
            ),
          ),
          const SizedBox(height: 12),
          const Text(
            'Green: retained · Peach: a word to explore\nExact dictionary matches, not a full translation. Inflections and unmatched words may be missed.',
            style: TextStyle(color: muted, fontSize: 10, height: 1.7),
          ),
          if (unique.isEmpty)
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 22),
              child: Text(
                'No dictionary matches in this passage yet. Your dataset may not include these words or their inflected forms.',
                style: TextStyle(color: muted, height: 1.6),
              ),
            ),
          if (unique.isNotEmpty) ...[
            SectionHeading('${unique.length} words to explore'),
            ...unique
                .take(30)
                .map(
                  (e) => Padding(
                    padding: const EdgeInsets.only(bottom: 9),
                    child: ActionRow(
                      title: e.korean,
                      subtitle: e.shortMeaning,
                      icon:
                          widget.model.readable(e)
                              ? Icons.check_rounded
                              : e.decode
                              ? Icons.extension_outlined
                              : Icons.add_rounded,
                      color: widget.model.readable(e) ? mint : peach,
                      onTap:
                          () =>
                              showEntry(context, widget.model, widget.audio, e),
                    ),
                  ),
                ),
            if (unique.any((e) => !e.decode))
              FilledButton(
                onPressed:
                    () => openStudy(
                      context,
                      widget.model,
                      widget.audio,
                      Skill.reading,
                      pool: unique,
                    ),
                child: const Text('Practise words from this passage'),
              ),
          ],
        ] else ...[
          const SizedBox(height: 30),
          const Center(
            child: Icon(Icons.auto_awesome_outlined, color: green, size: 27),
          ),
          const SizedBox(height: 14),
          const Text(
            'Small moments of “oh, I know that.”\nThat’s what we’re here for.',
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 13, color: muted, height: 1.8),
          ),
        ],
      ],
    );
  }
}
