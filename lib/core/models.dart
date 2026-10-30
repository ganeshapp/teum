import 'dart:convert';
import 'sentences.dart';

/// Stable identities deliberately do not use export IDs. Compose modern Hangul
/// jamo so decomposed and precomposed spellings survive subsequent imports.
String canonicalKorean(String text) {
  final input = text.trim().replaceAll(RegExp(r'\s+'), ' ').runes.toList();
  final out = <int>[];
  for (var i = 0; i < input.length; i++) {
    var c = input[i];
    if (c >= 0x1100 &&
        c <= 0x1112 &&
        i + 1 < input.length &&
        input[i + 1] >= 0x1161 &&
        input[i + 1] <= 0x1175) {
      c = 0xac00 + (c - 0x1100) * 588 + (input[++i] - 0x1161) * 28;
    }
    if (c >= 0xac00 &&
        c <= 0xd7a3 &&
        (c - 0xac00) % 28 == 0 &&
        i + 1 < input.length &&
        input[i + 1] >= 0x11a8 &&
        input[i + 1] <= 0x11c2) {
      c += input[++i] - 0x11a7;
    }
    out.add(c);
  }
  return String.fromCharCodes(out);
}

enum Skill { reading, listening, decoding }

class Example {
  final String ko, en, source;
  final List<int>? highlight;
  const Example(this.ko, this.en, this.source, [this.highlight]);
}

class Entry {
  final String id,
      korean,
      meaning,
      romanization,
      pronunciation,
      note,
      category,
      kind;
  final int rank, frequency, order;
  final bool decode;
  final List<Example> examples;
  const Entry({
    required this.id,
    required this.korean,
    required this.meaning,
    this.romanization = '',
    this.pronunciation = '',
    this.note = '',
    this.category = '',
    this.kind = 'term',
    this.rank = 0,
    this.frequency = 0,
    this.order = 0,
    this.decode = false,
    this.examples = const [],
  });
  String get key => '$kind:${canonicalKorean(korean)}';
  String cardKey(Skill skill) => '${skill.name}|$key';
  String get shortMeaning => meaning.split(';').first;
}

class Dataset {
  final List<Entry> terms, phrases, grammar;
  final List<Map<String, dynamic>> roots;
  final String generated;
  final int sentenceCount;
  final List<WorkSentence> sentences;
  Dataset(
    this.terms,
    this.phrases,
    this.grammar,
    this.roots,
    this.generated,
    this.sentenceCount, [
    this.sentences = const [],
  ]);
  List<Entry> get all => [...terms, ...phrases, ...grammar];
  List<Entry> get meanings =>
      terms.where((t) => !t.decode).toList()
        ..sort((a, b) => a.order.compareTo(b.order));
  List<Entry> get decodes =>
      terms.where((t) => t.decode).toList()
        ..sort((a, b) => a.order.compareTo(b.order));

  factory Dataset.parse(String source) {
    final raw = jsonDecode(source);
    if (raw is! Map<String, dynamic> ||
        raw['terms'] is! List ||
        raw['sentences'] is! List) {
      throw const FormatException(
        'Choose a Korean dataset with terms and sentences.',
      );
    }
    final sentences = <String, Map<String, dynamic>>{};
    for (final s in raw['sentences'] as List) {
      if (s is! Map<String, dynamic> ||
          s['id'] is! String ||
          s['ko'] is! String ||
          s['en'] is! String) {
        throw const FormatException(
          'A sentence is missing its Korean or English text.',
        );
      }
      sentences[s['id']] = s;
    }
    List<Entry> parseEntries(String list, String field, String kind) {
      final entries = <Entry>[];
      final seen = <String>{};
      if (raw[list] != null && raw[list] is! List) {
        throw FormatException('Invalid $list list.');
      }
      for (final item in (raw[list] as List? ?? [])) {
        if (item is! Map<String, dynamic> ||
            item[field] is! String ||
            (item[field] as String).trim().isEmpty ||
            item['meaning'] is! String) {
          throw FormatException(
            'A $kind is missing its Korean text or meaning.',
          );
        }
        final korean = canonicalKorean(item[field]);
        if (!seen.add(korean)) {
          throw FormatException('Duplicate $kind: $korean. Import cancelled.');
        }
        if (kind == 'term' &&
            !['meaning', 'decode'].contains(item['study_mode'])) {
          throw const FormatException(
            'Every term needs a meaning or decode study mode.',
          );
        }
        final freq = item['freq'] ?? 0;
        if (freq is! int || freq < 0) {
          throw const FormatException('Invalid frequency count.');
        }
        final examples = <Example>[];
        for (final ref in (item['examples'] as List? ?? [])) {
          final s = sentences[ref['sid']];
          if (s == null) {
            throw const FormatException(
              'An example refers to a missing sentence.',
            );
          }
          final hl = ref['hl'];
          final offsets =
              hl is List && hl.length == 2 && hl.every((n) => n is int)
                  ? hl.cast<int>()
                  : null;
          examples.add(Example(s['ko'], s['en'], s['source'] ?? '', offsets));
        }
        entries.add(
          Entry(
            id: item['id'] ?? '',
            korean: korean,
            meaning: item['meaning'],
            romanization: item['romanization'] ?? '',
            pronunciation: item['pron'] ?? '',
            note: item['note'] ?? item['explanation'] ?? '',
            category: item['category'] ?? item['level'] ?? '',
            kind: kind,
            rank: item['rank'] ?? 0,
            frequency: freq,
            order:
                item['learn_order'] ??
                item['decode_order'] ??
                item['rank'] ??
                999999,
            decode: item['study_mode'] == 'decode',
            examples: examples,
          ),
        );
      }
      return entries;
    }

    final terms = parseEntries('terms', 'term', 'term');
    if (terms.isEmpty) throw const FormatException('The dataset has no terms.');
    return Dataset(
      terms,
      parseEntries('phrases', 'phrase', 'phrase'),
      parseEntries('grammar', 'pattern', 'grammar'),
      (raw['roots'] as List? ?? [])
          .map((e) => Map<String, dynamic>.from(e))
          .toList(),
      raw['generated']?.toString() ?? '',
      sentences.length,
      sentences.values.map(WorkSentence.fromJson).toList(),
    );
  }
}

class ReadingMatch {
  final int start, end;
  final Entry entry;
  const ReadingMatch(this.start, this.end, this.entry);
}

/// Longest match wins, so 지급수수료 does not double-count 지급 and 수수료.
/// These are dictionary matches, not a morphological parser.
List<ReadingMatch> matchText(String text, Iterable<Entry> entries) {
  final byFirst = <String, List<Entry>>{};
  for (final e in entries) {
    if (e.korean.isNotEmpty) (byFirst[e.korean[0]] ??= []).add(e);
  }
  for (final group in byFirst.values) {
    group.sort((a, b) => b.korean.length.compareTo(a.korean.length));
  }
  final matches = <ReadingMatch>[];
  for (var i = 0; i < text.length;) {
    Entry? found;
    for (final e in byFirst[text[i]] ?? <Entry>[]) {
      if (text.startsWith(e.korean, i)) {
        found = e;
        break;
      }
    }
    if (found == null) {
      i++;
    } else {
      matches.add(ReadingMatch(i, i + found.korean.length, found));
      i += found.korean.length;
    }
  }
  return matches;
}
