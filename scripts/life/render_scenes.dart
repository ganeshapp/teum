import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';
import 'package:crypto/crypto.dart';
import 'package:teum/core/neural_voice.dart';

/// Build-time only. The phone plays the bundled AAC recordings without a model.
///
/// dart run scripts/life/render_scenes.dart MODEL_DIRECTORY DYLIB_DIRECTORY
///     --shard=0 --shards=4 --threads=1
/// Run shards 0–3 in separate processes. Text hashes choose the shard, so shared
/// Korean models have one owner and never race to write the same cached clip.
/// Existing WAV/AAC caches make interrupted runs resumable. After every shard:
/// dart run scripts/life/render_scenes.dart --verify-only
/// The verification pass decodes every referenced asset and writes one manifest.
class SceneClip {
  final String sceneId, kind, itemId, text, asset;
  SceneClip(this.sceneId, this.kind, this.itemId, this.text, this.asset);
  String get key => clipKey(text, 'ko', 0, .9);
  int shardFor(int shards) =>
      int.parse(key.substring(0, 8), radix: 16) % shards;
  Map<String, dynamic> get json => {
    'sceneId': sceneId,
    'kind': kind,
    'itemId': itemId,
    'asset': asset,
    'text': text,
    'clipKey': key,
  };
}

List<SceneClip> collectSceneClips(Map<String, dynamic> data) {
  final clips = <SceneClip>[];
  final assets = <String>{};
  void add(
    Map scene,
    String kind,
    Map item,
    String textField,
    String assetField,
  ) {
    final text = (item[textField] as String? ?? '').trim();
    final asset = item[assetField] as String? ?? '';
    if (text.isEmpty ||
        !RegExp(
          r'^assets/scenes/audio/[a-z0-9][a-z0-9_-]*\.m4a$',
        ).hasMatch(asset)) {
      throw FormatException(
        'Missing Korean or unsafe audio path: ${scene['id']}/$kind/${item['id']}',
      );
    }
    if (!assets.add(asset)) {
      throw FormatException('Duplicate scene audio path: $asset');
    }
    clips.add(
      SceneClip(scene['id'] as String, kind, item['id'] as String, text, asset),
    );
  }

  for (final scene in data['scenes'] as List) {
    for (final item in scene['items'] as List) {
      add(scene, 'word', item, 'ko', 'wordAudioAsset');
      add(scene, 'phrase', item, 'phraseKo', 'phraseAudioAsset');
    }
    for (final section in ['warmup', 'sayIt', 'dialogue']) {
      for (final item in (scene[section] as List?) ?? const []) {
        add(scene, section, item, 'ko', 'audioAsset');
      }
    }
  }
  return clips;
}

Map<String, dynamic> probeAudio(String path, {bool decode = false}) {
  final probe = Process.runSync('ffprobe', [
    '-v',
    'error',
    '-show_entries',
    'format=duration:stream=codec_name,sample_rate,channels',
    '-of',
    'json',
    path,
  ]);
  if (probe.exitCode != 0) {
    throw StateError('Could not inspect $path: ${probe.stderr}');
  }
  final json = jsonDecode(probe.stdout as String) as Map;
  final streams = json['streams'] as List;
  final duration =
      double.tryParse(json['format']['duration'] as String? ?? '') ?? 0;
  if (streams.length != 1 ||
      streams.first['codec_name'] != 'aac' ||
      streams.first['sample_rate'] != '$lessonSampleRate' ||
      streams.first['channels'] != 1 ||
      duration < .7 ||
      duration > 60) {
    throw StateError(
      'Unexpected scene audio format or duration: $path ($json)',
    );
  }
  if (decode) {
    final decoded = Process.runSync('ffmpeg', [
      '-hide_banner',
      '-loglevel',
      'error',
      '-threads',
      '1',
      '-i',
      path,
      '-f',
      'null',
      '-',
    ]);
    if (decoded.exitCode != 0 || (decoded.stderr as String).trim().isNotEmpty) {
      throw StateError('Could not fully decode $path: ${decoded.stderr}');
    }
  }
  return {
    'durationMs': (duration * 1000).round(),
    'bytes': File(path).lengthSync(),
    'sha256': sha256.convert(File(path).readAsBytesSync()).toString(),
  };
}

bool validWav(File file) {
  if (!file.existsSync() || file.lengthSync() <= 44) return false;
  final reader = file.openSync();
  try {
    final header = reader.readSync(44);
    return ascii.decode(header.sublist(0, 4), allowInvalid: true) == 'RIFF' &&
        ascii.decode(header.sublist(8, 12), allowInvalid: true) == 'WAVE' &&
        ByteData.sublistView(header).getUint32(24, Endian.little) ==
            lessonSampleRate;
  } finally {
    reader.closeSync();
  }
}

void main(List<String> args) {
  final positional = args.where((arg) => !arg.startsWith('--')).toList();
  final flags = <String, String>{};
  for (final arg in args.where((arg) => arg.startsWith('--'))) {
    final split = arg.indexOf('=');
    final name = split == -1 ? arg.substring(2) : arg.substring(2, split);
    if (!{
          'shard',
          'shards',
          'threads',
          'verify-only',
          'catalog',
        }.contains(name) ||
        flags.containsKey(name)) {
      throw ArgumentError('Unknown or repeated option: $arg');
    }
    flags[name] = split == -1 ? 'true' : arg.substring(split + 1);
  }
  final verifyOnly = flags['verify-only'] == 'true';
  final shard = int.parse(flags['shard'] ?? '0');
  final shards = int.parse(flags['shards'] ?? '1');
  final threads = int.parse(flags['threads'] ?? '1');
  if ((!verifyOnly && positional.length != 2) ||
      (verifyOnly && positional.isNotEmpty) ||
      shards < 1 ||
      shards > 16 ||
      shard < 0 ||
      shard >= shards ||
      threads < 1 ||
      threads > 8) {
    throw ArgumentError(
      'Pass MODEL_DIRECTORY DYLIB_DIRECTORY [--shard=0 --shards=4 --threads=1], or --verify-only.',
    );
  }
  final all = collectSceneClips(
    jsonDecode(
          File(
            flags['catalog'] ?? 'assets/data/visual_scenes.json',
          ).readAsStringSync(),
        )
        as Map<String, dynamic>,
  );
  final clips = all.where((clip) => clip.shardFor(shards) == shard).toList();
  final cache = Directory('artifacts/scene-build/clips')
    ..createSync(recursive: true);
  Directory('assets/scenes/audio').createSync(recursive: true);
  NeuralVoice? voice;
  final metadata = <String, Map<String, dynamic>>{};
  final manifest = <Map<String, dynamic>>[];
  stdout.writeln(
    '${verifyOnly ? 'Verifying' : 'Rendering'} ${clips.length}/${all.length} clips; shard $shard/$shards, $threads model thread(s).',
  );
  try {
    for (final clip in clips) {
      if (verifyOnly) {
        final details = probeAudio(clip.asset, decode: true);
        final expected = File('${cache.path}/${clip.key}.m4a');
        if (!expected.existsSync() ||
            sha256.convert(expected.readAsBytesSync()).toString() !=
                details['sha256']) {
          throw StateError(
            'Audio does not match the current Korean model: ${clip.asset}. Render this catalog first.',
          );
        }
        manifest.add({...clip.json, ...details});
      } else {
        final wav = File('${cache.path}/${clip.key}.wav');
        final encoded = File('${cache.path}/${clip.key}.m4a');
        if (!encoded.existsSync()) {
          if (!validWav(wav)) {
            voice ??= NeuralVoice(
              Directory(positional[0]).absolute.path,
              library: Directory(positional[1]).absolute.path,
              numThreads: threads,
            );
            voice.render(clip.text, 'ko', wav.path);
          }
          final pending = File('${cache.path}/${clip.key}.pending.m4a');
          final result = Process.runSync('ffmpeg', [
            '-hide_banner',
            '-loglevel',
            'error',
            '-y',
            '-i',
            wav.path,
            '-c:a',
            'aac',
            '-b:a',
            '64k',
            '-threads',
            '1',
            '-movflags',
            '+faststart',
            pending.path,
          ]);
          if (result.exitCode != 0) throw StateError('${result.stderr}');
          probeAudio(pending.path, decode: true);
          pending.renameSync(encoded.path);
        }
        final details = metadata.putIfAbsent(
          clip.key,
          () => probeAudio(encoded.path),
        );
        final pendingAsset = File('${clip.asset}.pending');
        encoded.copySync(pendingAsset.path);
        pendingAsset.renameSync(clip.asset);
        manifest.add({...clip.json, ...details});
      }
      stdout.writeln('${manifest.length}/${clips.length} ${clip.asset}');
    }
  } finally {
    voice?.dispose();
  }
  final suffix = shards == 1 ? '' : '-shard-$shard-of-$shards';
  File(
    'artifacts/scene-build/audio-manifest$suffix.json',
  ).writeAsStringSync(const JsonEncoder.withIndent('  ').convert(manifest));
  stdout.writeln(
    'Completed ${manifest.length} clips (${manifest.map((clip) => clip['clipKey']).toSet().length} unique spoken models).',
  );
}
