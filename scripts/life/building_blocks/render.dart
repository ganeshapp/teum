import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';
import 'package:crypto/crypto.dart';
import 'package:teum/core/neural_voice.dart';

/// Isolated, resumable model rendering. No assembly, app edits, or publishing.
/// Example: dart run scripts/life/building_blocks/render.dart --first=1 --last=1
///   --library=/path/to/sherpa_onnx_macos/macos --shard=0 --shards=4 --threads=1
void main(List<String> args) {
  final flags = <String, String>{};
  final reuse = <String>[];
  for (final arg in args) {
    final match = RegExp(r'^--([a-z-]+)(?:=(.*))?$').firstMatch(arg);
    if (match == null) {
      throw ArgumentError('Use named --option=value arguments');
    }
    final key = match[1]!, value = match[2] ?? 'true';
    if (key == 'reuse-cache') {
      reuse.add(value);
    } else {
      if (!{
            'plan',
            'model',
            'library',
            'first',
            'last',
            'shard',
            'shards',
            'threads',
            'partition',
            'assignment',
            'write-assignment',
            'dry-run',
          }.contains(key) ||
          flags.containsKey(key)) {
        throw ArgumentError('Unknown or repeated option: $arg');
      }
      flags[key] = value;
    }
  }
  final first = int.parse(flags['first'] ?? '1');
  final last = int.parse(flags['last'] ?? '30');
  final shard = int.parse(flags['shard'] ?? '0');
  final shards = int.parse(flags['shards'] ?? '1');
  final threads = int.parse(flags['threads'] ?? '1');
  var partition = flags['partition'] ?? 'hash';
  final dry = flags['dry-run'] == 'true';
  if (shards < 1 ||
      shards > 16 ||
      shard < 0 ||
      shard >= shards ||
      threads < 1 ||
      threads > 8 ||
      !{'hash', 'balanced'}.contains(partition) ||
      (flags.containsKey('assignment') &&
          flags.containsKey('write-assignment')) ||
      (flags.containsKey('write-assignment') && !dry) ||
      (!dry && flags['library'] == null)) {
    throw ArgumentError(
      'Use shard 0..shards-1, one or more threads, and an explicit --library directory',
    );
  }
  final planPath =
      flags['plan'] ?? 'assets/data/life_building_blocks_plan.json';
  // Packaging and rendering share one strict schema/language-routing validator.
  final validated = Process.runSync('python3', [
    'scripts/life/building_blocks/common.py',
    '--plan',
    planPath,
    '--first',
    '$first',
    '--last',
    '$last',
  ]);
  if (validated.exitCode != 0) {
    throw StateError('Plan validation failed: ${validated.stderr}');
  }
  stdout.write(validated.stdout);
  final plan = jsonDecode(File(planPath).readAsStringSync()) as Map;
  final jobs = <String, Map<String, dynamic>>{};
  void add(String text, String language, int speaker) {
    final speed = language == 'ko' ? .9 : 1.0;
    final key = clipKey(text, language, speaker, speed);
    jobs[key] = {
      'text': text.trim(),
      'language': language,
      'speaker': speaker,
      'speed': speed,
    };
  }

  for (final lesson in plan['lessons'] as List) {
    if (lesson['number'] < first || lesson['number'] > last) continue;
    for (final event in lesson['events'] as List) {
      add(
        event['text'] as String,
        event['language'] as String,
        event['speaker'] as int,
      );
    }
    for (final ref in lesson['references'] as List) {
      add(ref['ko'] as String, 'ko', 0);
    }
  }
  final planHash = sha256.convert(File(planPath).readAsBytesSync()).toString();
  Map<String, int> assignments;
  if (flags.containsKey('assignment')) {
    final frozen =
        jsonDecode(File(flags['assignment']!).readAsStringSync()) as Map;
    if (frozen['schema'] != 1 ||
        frozen['planSha256'] != planHash ||
        frozen['first'] != first ||
        frozen['last'] != last ||
        frozen['shards'] != shards ||
        !{'hash', 'balanced'}.contains(frozen['partition'])) {
      throw StateError('Frozen assignment does not match this plan and range');
    }
    assignments = Map<String, int>.from(frozen['owners'] as Map);
    partition = frozen['partition'] as String;
  } else {
    assignments = assignShards(jobs, shards, balanced: partition == 'balanced');
  }
  if (assignments.length != jobs.length ||
      !assignments.keys.toSet().containsAll(jobs.keys) ||
      assignments.values.any((owner) => owner < 0 || owner >= shards)) {
    throw StateError(
      'Shard ownership must cover every unique model exactly once',
    );
  }
  if (flags.containsKey('write-assignment')) {
    final target = File(flags['write-assignment']!);
    target.parent.createSync(recursive: true);
    File('${target.path}.pending').writeAsStringSync(
      const JsonEncoder.withIndent('  ').convert({
        'schema': 1,
        'planSha256': planHash,
        'first': first,
        'last': last,
        'shards': shards,
        'partition': partition,
        'owners': assignments,
      }),
    );
    File('${target.path}.pending').renameSync(target.path);
    for (var i = 0; i < shards; i++) {
      final owned = jobs.entries.where((entry) => assignments[entry.key] == i);
      stdout.writeln(
        'Frozen shard $i: ${owned.length} models; '
        'estimated work ${owned.fold<int>(0, (sum, entry) => sum + estimatedWork(entry.value))}',
      );
    }
    stdout.writeln(
      'Verified ${assignments.length} unique model assignments: ${target.path}',
    );
    return;
  }
  jobs.removeWhere((key, _) => assignments[key] != shard);
  final root = Directory('artifacts/building-blocks');
  final clips = Directory('${root.path}/clips');
  if (reuse.isEmpty) {
    reuse.addAll(['artifacts/scene-build/clips', 'artifacts/life-build/clips']);
  }
  stdout.writeln(
    'Shard $shard/$shards: ${jobs.length} models; $threads model thread(s); '
    '$partition partition; estimated work ${jobs.values.fold<int>(0, (sum, job) => sum + estimatedWork(job))}; pid $pid.',
  );
  if (dry) return;
  clips.createSync(recursive: true);
  NeuralVoice? voice;
  final all = Stopwatch()..start();
  final manifest = <Map<String, dynamic>>[];
  var rendered = 0, imported = 0, cached = 0;
  try {
    for (final entry in jobs.entries) {
      final elapsed = Stopwatch()..start();
      final target = File('${clips.path}/${entry.key}.wav');
      var source = 'cache';
      var frames = validFrames(target);
      if (frames == null) {
        for (final directory in reuse) {
          final candidate = File('$directory/${entry.key}.wav');
          frames = validFrames(candidate);
          if (frames != null) {
            final pending = File('${target.path}.importing');
            candidate.copySync(pending.path);
            pending.renameSync(target.path);
            source = 'imported';
            imported++;
            break;
          }
        }
        if (frames == null) {
          voice ??= NeuralVoice(
            Directory(
              flags['model'] ?? 'artifacts/scene-build/voice',
            ).absolute.path,
            library: Directory(flags['library']!).absolute.path,
            numThreads: threads,
          );
          final job = entry.value;
          voice.render(
            job['text'] as String,
            job['language'] as String,
            target.path,
            speaker: job['speaker'] as int,
            speed: job['speed'] as double,
          );
          frames = validFrames(target);
          if (frames == null) {
            throw StateError(
              'Renderer produced invalid/silent speech: ${entry.key}',
            );
          }
          source = 'rendered';
          rendered++;
        }
      } else {
        cached++;
      }
      manifest.add({
        ...entry.value,
        'clipKey': entry.key,
        'source': source,
        'pcmFramesWithPads': frames,
        'speechMs': ((frames - 32193) * 1000 / lessonSampleRate).round(),
        'wallMs': elapsed.elapsedMilliseconds,
      });
      stdout.writeln(
        '${manifest.length}/${jobs.length} $source ${entry.key} ${elapsed.elapsedMilliseconds}ms',
      );
    }
  } finally {
    voice?.dispose();
  }
  final report = {
    'first': first,
    'last': last,
    'shard': shard,
    'shards': shards,
    'partition': partition,
    'voiceRevision': voiceRevision,
    'rendered': rendered,
    'imported': imported,
    'cached': cached,
    'wallMs': all.elapsedMilliseconds,
    'models': manifest,
  };
  final output = File(
    '${root.path}/render-$first-$last-shard-$shard-of-$shards.json',
  );
  final pending = File('${output.path}.pending')
    ..writeAsStringSync(const JsonEncoder.withIndent('  ').convert(report));
  pending.renameSync(output.path);
  stdout.writeln(
    'Complete: $rendered new, $imported imported, $cached cached; ${all.elapsed.inSeconds}s.',
  );
}

/// Partition only immutable plan text, never mutable cache state. Every worker
/// reading the same frozen plan therefore chooses exactly the same ownership.
Map<String, int> assignShards(
  Map<String, Map<String, dynamic>> jobs,
  int shards, {
  bool balanced = false,
}) {
  if (shards < 1) throw ArgumentError.value(shards, 'shards');
  if (!balanced) {
    return {
      for (final key in jobs.keys)
        key: int.parse(key.substring(0, 8), radix: 16) % shards,
    };
  }
  final ordered =
      jobs.entries.toList()..sort((a, b) {
        final cost = estimatedWork(b.value).compareTo(estimatedWork(a.value));
        return cost == 0 ? a.key.compareTo(b.key) : cost;
      });
  final costs = List<int>.filled(shards, 0);
  final owners = <String, int>{};
  for (final entry in ordered) {
    var owner = 0;
    for (var i = 1; i < shards; i++) {
      if (costs[i] < costs[owner]) owner = i;
    }
    owners[entry.key] = owner;
    costs[owner] += estimatedWork(entry.value);
  }
  return owners;
}

int estimatedWork(Map<String, dynamic> job) =>
    700 +
    (job['text'] as String).runes.length * (job['language'] == 'ko' ? 100 : 40);

int? validFrames(File file) {
  if (!file.existsSync() || file.lengthSync() <= 64430) return null;
  final bytes = file.readAsBytesSync();
  final data = ByteData.sublistView(bytes);
  if (ascii.decode(bytes.sublist(0, 4), allowInvalid: true) != 'RIFF' ||
      ascii.decode(bytes.sublist(8, 12), allowInvalid: true) != 'WAVE' ||
      data.getUint32(24, Endian.little) != lessonSampleRate ||
      data.getUint16(22, Endian.little) != 1 ||
      data.getUint16(34, Endian.little) != 16 ||
      data.getUint32(40, Endian.little) != bytes.length - 44 ||
      (bytes.length - 44).isOdd) {
    return null;
  }
  for (var i = 44; i < bytes.length; i += 2) {
    if (data.getInt16(i, Endian.little).abs() > 100) {
      return (bytes.length - 44) ~/ 2;
    }
  }
  return null;
}
