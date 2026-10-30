import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:crypto/crypto.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/packs.dart';

class TestResponse extends Stream<List<int>> implements HttpClientResponse {
  final List<int> bytes;
  @override
  final int statusCode;
  TestResponse(this.bytes, [this.statusCode = 200]);
  @override
  StreamSubscription<List<int>> listen(
    void Function(List<int>)? onData, {
    Function? onError,
    void Function()? onDone,
    bool? cancelOnError,
  }) => Stream<List<int>>.fromIterable([bytes]).listen(
    onData,
    onError: onError,
    onDone: onDone,
    cancelOnError: cancelOnError,
  );
  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class TestRequest implements HttpClientRequest {
  final TestResponse response;
  TestRequest(this.response);
  @override
  Future<HttpClientResponse> close() async => response;
  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class TestClient implements HttpClient {
  final TestResponse response;
  TestClient(this.response);
  @override
  set connectionTimeout(Duration? value) {}
  @override
  Future<HttpClientRequest> getUrl(Uri uri) async => TestRequest(response);
  @override
  void close({bool force = false}) {}
  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final actual =
      jsonDecode(File('assets/data/packs.json').readAsStringSync()) as Map;
  final bytes = utf8.encode('a complete test archive');
  final key = 'a' * 64;
  Map<String, dynamic> packJson({int revision = 1}) => {
    ...(actual['packs'] as List).first as Map<String, dynamic>,
    'revision': revision,
    'files': {'audio/$key.m4a': 4},
    'downloadBytes': bytes.length,
    'installedBytes': 4,
    'sha256': sha256.convert(bytes).toString(),
  };
  String catalog(Map<String, dynamic> pack) => jsonEncode({
    ...actual,
    'packs': [pack],
  });
  late Directory dir;
  setUp(() => dir = Directory.systemTemp.createTempSync('teum-packs-test-'));
  tearDown(() => dir.deleteSync(recursive: true));
  Future<void> extract(
    String archive,
    String destination,
    Map<String, int> files,
  ) async {
    for (final file in files.keys) {
      final target = File('$destination/$file');
      await target.parent.create(recursive: true);
      await target.writeAsBytes([1, 2, 3, 4]);
    }
  }

  PackStore store({
    List<int>? response,
    PackExtractor? extractor,
    int status = 200,
  }) => PackStore(
    directoryProvider: () async => dir,
    catalogProvider: () async => catalog(packJson()),
    clientFactory: () => TestClient(TestResponse(response ?? bytes, status)),
    extract: extractor ?? extract,
  );

  test(
    'Verified download survives offline restart; removal preserves progress',
    () async {
      final progress = File('${dir.path}/progress.json')
        ..writeAsStringSync('saved progress');
      final first = store();
      await first.initialize();
      expect(await first.download(first.catalog.first), true);
      expect(first.clipPath(key), isNotNull);
      expect(first.installedBytes, 4);
      first.dispose();
      final offline = store(status: 503);
      addTearDown(offline.dispose);
      await offline.initialize();
      expect(offline.isInstalled(offline.catalog.first), true);
      await offline.refreshCatalog();
      expect(offline.error, contains('still work offline'));
      expect(File(offline.clipPath(key)!).readAsBytesSync(), [1, 2, 3, 4]);
      await offline.remove(offline.catalog.first.id);
      expect(offline.clipPath(key), isNull);
      expect(progress.readAsStringSync(), 'saved progress');
    },
  );

  test(
    'Checksum failure cannot install or replace the existing pack',
    () async {
      final initial = store();
      await initial.initialize();
      await initial.download(initial.catalog.first);
      initial.dispose();
      var extracted = false;
      final failed = store(
        response: List.filled(bytes.length, 0),
        extractor: (a, b, c) async {
          extracted = true;
        },
      );
      addTearDown(failed.dispose);
      await failed.initialize();
      expect(
        await failed.download(AssetPack.fromJson(packJson(revision: 2))),
        false,
      );
      expect(extracted, false);
      expect(failed.installed.values.single.revision, 1);
      expect(File(failed.clipPath(key)!).readAsBytesSync(), [1, 2, 3, 4]);
      expect(
        Directory(failed.root).listSync().any(
          (f) => f.path.endsWith('.download') || f.path.endsWith('.unpacking'),
        ),
        false,
      );
    },
  );

  test(
    'Cancellation during unpack discards partial install and permits retry',
    () async {
      final entered = Completer<void>(), release = Completer<void>();
      final packs = store(
        extractor: (a, b, c) async {
          await extract(a, b, c);
          if (!entered.isCompleted) {
            entered.complete();
            await release.future;
          }
        },
      );
      addTearDown(packs.dispose);
      await packs.initialize();
      final downloading = packs.download(packs.catalog.first);
      await entered.future;
      packs.cancelDownload();
      release.complete();
      expect(await downloading, false);
      expect(packs.installed, isEmpty);
      expect(packs.error, isEmpty);
      expect(Directory(packs.root).listSync(), isEmpty);
      expect(await packs.download(packs.catalog.first), true);
    },
  );

  test(
    'Truncated downloads and incomplete extraction are never ready offline',
    () async {
      final short = store(response: bytes.take(5).toList());
      await short.initialize();
      expect(await short.download(short.catalog.first), false);
      short.dispose();
      final incomplete = store(extractor: (a, b, c) async {});
      addTearDown(incomplete.dispose);
      await incomplete.initialize();
      expect(await incomplete.download(incomplete.catalog.first), false);
      expect(incomplete.installed, isEmpty);
    },
  );

  test(
    'An old cached catalogue cannot hide packs bundled with an app update',
    () async {
      final root = Directory('${dir.path}/packs')..createSync();
      File('${root.path}/catalog.json').writeAsStringSync(catalog(packJson()));
      final packs = PackStore(
        directoryProvider: () async => dir,
        catalogProvider:
            () async => jsonEncode({
              ...actual,
              'schema': 2,
              'packs': [
                packJson(),
                {...packJson(), 'id': 'work-002'},
              ],
            }),
      );
      addTearDown(packs.dispose);
      await packs.initialize();
      expect(packs.catalog.map((p) => p.id), ['work-001', 'work-002']);
    },
  );

  test(
    'Catalogue rejects unsafe paths, wrong origin, and incompatible schema',
    () {
      expect(
        () => AssetPack.fromJson({
          ...packJson(),
          'files': {'../escape': 4},
        }),
        throwsFormatException,
      );
      expect(
        () => AssetPack.fromJson({
          ...packJson(),
          'url': 'https://example.com/data.zip',
        }),
        throwsFormatException,
      );
      expect(
        () => parsePackCatalog(jsonEncode({...actual, 'schema': 99})),
        throwsFormatException,
      );
    },
  );
}
