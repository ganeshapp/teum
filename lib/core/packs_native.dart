import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data' show BytesBuilder;
import 'package:crypto/crypto.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:path_provider/path_provider.dart';
import 'pack_manifest.dart';

typedef PackExtractor =
    Future<void> Function(
      String archive,
      String destination,
      Map<String, int> files,
    );

class PackStore extends ChangeNotifier {
  final Future<Directory> Function() _directoryProvider;
  final Future<List<AssetPack>> Function() _catalogProvider;
  final PackExtractor _extract;
  final HttpClient Function() _clientFactory;
  final String catalogUrl, directoryName;
  PackStore({
    this.catalogUrl = packCatalogUrl,
    this.directoryName = 'packs',
    Future<Directory> Function()? directoryProvider,
    Future<String> Function()? catalogProvider,
    Future<List<AssetPack>> Function()? bundledCatalog,
    PackExtractor? extract,
    HttpClient Function()? clientFactory,
  }) : _directoryProvider = directoryProvider ?? getApplicationSupportDirectory,
       _catalogProvider =
           bundledCatalog ??
           (() async => parsePackCatalog(
             await (catalogProvider?.call() ??
                 rootBundle.loadString('assets/data/packs.json')),
           )),
       _extract = extract ?? _nativeExtract,
       _clientFactory = clientFactory ?? HttpClient.new;
  static Future<void> _nativeExtract(
    String archive,
    String destination,
    Map<String, int> files,
  ) async {
    await const MethodChannel('app.teum/device').invokeMethod('unpack', {
      'archive': archive,
      'destination': destination,
      'files': files,
    });
  }

  List<AssetPack> catalog = [];
  final Map<String, AssetPack> installed = {};
  String root = '', busyId = '', stage = '', error = '';
  int received = 0, total = 0;
  bool refreshing = false, _cancelled = false, _disposed = false;
  HttpClient? _downloadClient;
  Future<void>? _initializing;
  bool get busy => busyId.isNotEmpty;
  bool get hasVoice => installed.containsKey(voicePackId);
  int get installedBytes =>
      installed.values.fold(0, (n, p) => n + p.installedBytes);
  String? get modelDirectory =>
      hasVoice ? '$root/${installed[voicePackId]!.folder}' : null;
  bool isInstalled(AssetPack p) => installed[p.id]?.revision == p.revision;
  void _notify() {
    if (!_disposed) notifyListeners();
  }

  Future<void> initialize() =>
      _initializing ??= _initialize().catchError((Object e) {
        _initializing = null;
        throw e;
      });
  Future<void> _initialize() async {
    final support = await _directoryProvider();
    root = '${support.path}/$directoryName';
    await Directory(root).create(recursive: true);
    catalog = await _catalogProvider();
    final cached = File('$root/catalog.json');
    if (await cached.exists()) {
      try {
        final newer = parsePackCatalog(await cached.readAsString());
        final merged = {for (final p in catalog) p.id: p};
        for (final p in newer) {
          // An old same-revision course cache can predate the complete notes
          // bundled with an app update. Only newer recordings supersede them.
          final revision = merged[p.id]?.revision ?? 0;
          if (p.revision > revision ||
              (p.kind != 'course' && p.revision == revision)) {
            merged[p.id] = p;
          }
        }
        catalog = merged.values.toList();
      } catch (_) {
        /* Bundled catalogue remains usable. */
      }
    }
    await for (final entry in Directory(root).list(followLinks: false)) {
      if (entry.path.endsWith('.download') ||
          entry.path.endsWith('.unpacking')) {
        await entry.delete(recursive: true);
      } else if (entry is Directory) {
        final marker = File('${entry.path}/pack.json');
        if (!await marker.exists()) continue;
        try {
          final pack = AssetPack.fromJson(
            jsonDecode(await marker.readAsString()),
          );
          if (entry.path != '$root/${pack.folder}') continue;
          var valid = true;
          for (final f in pack.files.entries) {
            final file = File('${entry.path}/${f.key}');
            if (!await file.exists() || await file.length() != f.value) {
              valid = false;
              break;
            }
          }
          if (valid && (installed[pack.id]?.revision ?? 0) < pack.revision) {
            installed[pack.id] = pack;
          }
        } catch (_) {
          /* Incomplete or incompatible installs are not offered offline. */
        }
      }
    }
    // Reuse the model already extracted by 1.1; don't download it twice.
    final legacy = Directory('${support.path}/speech-supertonic3-v1');
    final voices = catalog.where((p) => p.id == voicePackId);
    if (!hasVoice &&
        voices.isNotEmpty &&
        await Directory('${legacy.path}/model').exists()) {
      final pack = voices.first;
      var complete = true;
      for (final f in pack.files.entries.where(
        (e) => !e.key.contains('LICENSE'),
      )) {
        final file = File('${legacy.path}/model/${f.key}');
        if (!await file.exists() || await file.length() != f.value) {
          complete = false;
          break;
        }
      }
      if (complete) {
        final target = '$root/${pack.folder}';
        if (await Directory(target).exists()) {
          await Directory(target).delete(recursive: true);
        }
        await Directory('${legacy.path}/model').rename(target);
        for (final name in ['LICENSE', 'MODEL_LICENSE']) {
          await File(
            '$target/$name',
          ).writeAsString(await rootBundle.loadString('assets/voice/$name'));
        }
        await File(
          '$target/pack.json',
        ).writeAsString(jsonEncode(pack.json), flush: true);
        installed[pack.id] = pack;
      }
    }
    if (directoryName == 'packs' && await legacy.exists()) {
      await legacy.delete(recursive: true);
    }
    _mergeInstalled();
    _notify();
  }

  void _mergeInstalled() {
    for (final p in installed.values) {
      if (!catalog.any((c) => c.id == p.id)) catalog.add(p);
    }
  }

  String? clipPath(String key) {
    for (final p in installed.values) {
      if (p.containsClip(key)) return '$root/${p.folder}/audio/$key.m4a';
    }
    return null;
  }

  Future<void> refreshCatalog() async {
    if (refreshing) return;
    refreshing = true;
    error = '';
    _notify();
    final client =
        _clientFactory()..connectionTimeout = const Duration(seconds: 20);
    try {
      await initialize();
      final response = await (await client.getUrl(
        Uri.parse(catalogUrl),
      )).close().timeout(const Duration(seconds: 30));
      if (response.statusCode != 200) {
        throw const HttpException('Catalogue unavailable');
      }
      // Keep large course catalogues as bytes, not boxed integers.
      final bytes = BytesBuilder(copy: false);
      await for (final chunk in response.timeout(const Duration(seconds: 30))) {
        bytes.add(chunk);
        if (bytes.length > 32000000) {
          throw const FormatException('Catalogue too large');
        }
      }
      final text = utf8.decode(bytes.takeBytes());
      final next = parsePackCatalog(text);
      final pending = File('$root/catalog.pending');
      await pending.writeAsString(text, flush: true);
      await pending.rename('$root/catalog.json');
      catalog = next;
      _mergeInstalled();
    } catch (_) {
      error =
          'Couldn’t check for new packs. Your downloaded lessons still work offline. Try again when connected.';
    } finally {
      client.close(force: true);
      refreshing = false;
      _notify();
    }
  }

  Future<bool> download(AssetPack pack) async {
    if (busy) return false;
    busyId = pack.id;
    stage = 'Downloading';
    error = '';
    received = 0;
    total = pack.downloadBytes;
    _cancelled = false;
    _notify();
    final client =
        _clientFactory()..connectionTimeout = const Duration(seconds: 20);
    _downloadClient = client;
    File? archive;
    Directory? staging;
    try {
      await initialize();
      archive = File('$root/${pack.folder}.download');
      staging = Directory('$root/${pack.folder}.unpacking');
      final response = await (await client.getUrl(
        Uri.parse(pack.url),
      )).close().timeout(const Duration(seconds: 30));
      if (response.statusCode != 200) {
        throw const HttpException('Download unavailable');
      }
      final sink = archive.openWrite();
      // Observe disk failures even while the network stream is still active.
      Object? writeError;
      final drained = sink.done.catchError((Object e) {
        writeError = e;
        return archive!;
      });
      try {
        await for (final chunk in response.timeout(
          const Duration(seconds: 30),
        )) {
          if (_cancelled) throw const HttpException('Cancelled');
          if (writeError != null) throw writeError!;
          received += chunk.length;
          if (received > total) {
            throw const FormatException('Unexpected download size');
          }
          sink.add(chunk);
          await sink.flush();
          _notify();
        }
      } finally {
        await sink.close();
        await drained;
      }
      if (writeError != null) throw writeError!;
      if (_cancelled) return false;
      stage = 'Checking download';
      _notify();
      if (received != total ||
          (await sha256.bind(archive.openRead()).first).toString() !=
              pack.sha256) {
        throw const FormatException('The download was incomplete');
      }
      if (_cancelled) return false;
      stage = 'Unpacking';
      _notify();
      await staging.create(recursive: true);
      await _extract(archive.path, staging.path, pack.files);
      if (_cancelled) return false;
      for (final f in pack.files.entries) {
        final file = File('${staging.path}/${f.key}');
        if (!await file.exists() || await file.length() != f.value) {
          throw const FormatException('Incomplete pack');
        }
      }
      await File(
        '${staging.path}/pack.json',
      ).writeAsString(jsonEncode(pack.json), flush: true);
      final old = installed[pack.id],
          destination = Directory('$root/${pack.folder}');
      if (await destination.exists()) await destination.delete(recursive: true);
      await staging.rename(destination.path);
      installed[pack.id] = pack;
      if (old != null && old.folder != pack.folder) {
        try {
          await Directory('$root/${old.folder}').delete(recursive: true);
        } on FileSystemException {
          /* Retry next cleanup. */
        }
      }
      return true;
    } catch (e) {
      if (!_cancelled) {
        debugPrint('Audio pack ${pack.id} failed during $stage: $e');
        error =
            'Download didn’t finish. Check your connection and free space, then try again. Your existing packs are safe.';
      }
      return false;
    } finally {
      client.close(force: true);
      _downloadClient = null;
      try {
        if (archive != null && await archive.exists()) await archive.delete();
      } on FileSystemException {
        /* Cleaned next launch. */
      }
      try {
        if (staging != null && await staging.exists()) {
          await staging.delete(recursive: true);
        }
      } on FileSystemException {
        /* Cleaned next launch. */
      }
      busyId = '';
      stage = '';
      _notify();
    }
  }

  void cancelDownload() {
    _cancelled = true;
    _downloadClient?.close(force: true);
    stage = 'Cancelling';
    _notify();
  }

  Future<void> remove(String id) async {
    if (busy) throw StateError('Wait for the current download to finish.');
    final pack = installed[id];
    if (pack == null) return;
    final directory = Directory('$root/${pack.folder}');
    if (await directory.exists()) await directory.delete(recursive: true);
    installed.remove(id);
    _notify();
  }

  @override
  void dispose() {
    _disposed = true;
    _cancelled = true;
    _downloadClient?.close(force: true);
    super.dispose();
  }
}
