import 'dart:convert';
import 'sentences.dart';

const packCatalogUrl =
    'https://raw.githubusercontent.com/ganeshapp/teum-assets/main/catalog.json';
const voicePackId = 'voice-supertonic3';

String storageSize(int bytes) =>
    bytes < 1000000
        ? '${(bytes / 1000).ceil()} KB'
        : '${(bytes / 1000000).toStringAsFixed(1)} MB';

class DownloadNeeded implements Exception {
  final String message;
  final String? packId;
  const DownloadNeeded(this.message, [this.packId]);
  @override
  String toString() => message;
}

class AssetPack {
  final Map<String, dynamic> json;
  final String id, title, description, kind, url, sha256;
  final int revision, downloadBytes, installedBytes;
  final Map<String, int> files;
  final List<GuidedLesson> lessons;
  AssetPack.fromJson(this.json)
    : id = json['id'],
      title = json['title'],
      description = json['description'],
      kind = json['kind'],
      url = json['url'],
      sha256 = json['sha256'],
      revision = json['revision'],
      downloadBytes = json['downloadBytes'],
      installedBytes = json['installedBytes'],
      files = Map<String, int>.from(json['files']),
      lessons =
          (json['lessons'] as List)
              .map((j) => GuidedLesson.fromJson(Map<String, dynamic>.from(j)))
              .toList() {
    final uri = Uri.parse(url);
    if (!RegExp(r'^[a-z0-9-]+$').hasMatch(id) ||
        revision < 1 ||
        !['lessons', 'voice', 'course'].contains(kind) ||
        uri.scheme != 'https' ||
        uri.host != 'github.com' ||
        !uri.path.startsWith('/ganeshapp/teum-assets/releases/download/') ||
        !RegExp(r'^[a-f0-9]{64}$').hasMatch(sha256) ||
        downloadBytes <= 0 ||
        downloadBytes > 300000000 ||
        installedBytes <= 0 ||
        installedBytes > 500000000 ||
        files.isEmpty ||
        (kind == 'course' &&
            (!files.containsKey('lesson.m4a') ||
                json['course'] is! Map ||
                json['course']['id'] != id ||
                files.keys.any(
                  (f) =>
                      f != 'lesson.m4a' &&
                      f != 'reference.json' &&
                      !RegExp(r'^reference/[a-z0-9-]+\.m4a$').hasMatch(f),
                ))) ||
        files.length > 5000 ||
        files.entries.any(
          (e) =>
              e.value <= 0 ||
              e.key.startsWith('/') ||
              e.key.contains('\\') ||
              e.key.split('/').any((s) => s == '..' || s == '.' || s.isEmpty),
        ) ||
        files.values.fold<int>(0, (a, b) => a + b) != installedBytes ||
        (kind == 'lessons' &&
            (lessons.isEmpty ||
                lessons.length > 25 ||
                files.keys.any(
                  (f) => !RegExp(r'^audio/[a-f0-9]{64}\.m4a$').hasMatch(f),
                )))) {
      throw const FormatException(
        'This pack needs a newer app or has an invalid catalogue.',
      );
    }
  }
  String get folder => '$id-v$revision';
  bool get isVoice => kind == 'voice';
  bool containsClip(String key) => files.containsKey('audio/$key.m4a');
}

List<AssetPack> parsePackCatalog(String text) =>
    parsePackCatalogMap(jsonDecode(text) as Map);

List<AssetPack> parsePackCatalogMap(Map json) {
  if (![1, 2].contains(json['schema']) ||
      json['voiceRevision'] != 'supertonic3-v1') {
    throw const FormatException('Update Teum to use this catalogue.');
  }
  final packs =
      (json['packs'] as List)
          .map((p) => AssetPack.fromJson(Map<String, dynamic>.from(p)))
          .toList();
  if (packs.map((p) => p.id).toSet().length != packs.length) {
    throw const FormatException('Duplicate audio packs.');
  }
  return packs;
}
