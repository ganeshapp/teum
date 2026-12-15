import 'dart:async';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/audio.dart';

class ReferenceAudio extends OfflineAudio {
  @override
  bool get supported => true;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  const channel = MethodChannel('app.teum/device');
  const asset = 'assets/scenes/audio/cafe-counter-coffee-word.m4a';
  final cancelled = throwsA(
    isA<PlatformException>().having((error) => error.code, 'code', 'CANCELLED'),
  );
  late ReferenceAudio audio;
  setUp(() => audio = ReferenceAudio());
  tearDown(() {
    audio.dispose();
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, null);
  });

  for (final bundled in [false, true]) {
    test(
      '${bundled ? 'bundled' : 'direct'} reference waiting to pause cannot replace a newer preview',
      () async {
        final firstPause = Completer<void>();
        final paused = Completer<void>();
        final spoken = <String>[];
        var pauses = 0, extractions = 0;
        TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
            .setMockMethodCallHandler(channel, (call) async {
              switch (call.method) {
                case 'pause':
                  if (++pauses == 1) {
                    paused.complete();
                    await firstPause.future;
                  }
                  return null;
                case 'bundledReference':
                  extractions++;
                  return '/cache/older.m4a';
                case 'speak':
                  spoken.add(call.arguments['path'] as String);
                  return null;
                case 'status':
                  return <String, dynamic>{};
              }
              throw StateError('Unexpected method ${call.method}');
            });
        final older =
            bundled
                ? audio.playBundledReference(asset)
                : audio.playReference('/files/older.m4a');
        final olderCancelled = expectLater(older, cancelled);
        await paused.future;
        await audio.playReference('/files/newer.m4a');
        firstPause.complete();
        await olderCancelled;
        expect(spoken, ['/files/newer.m4a']);
        expect(extractions, 0);
      },
    );
  }

  test(
    'an older asset extraction cannot interrupt a newer direct preview',
    () async {
      final extraction = Completer<String>();
      final extracting = Completer<void>();
      final spoken = <String>[];
      TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
          .setMockMethodCallHandler(channel, (call) async {
            switch (call.method) {
              case 'pause':
                return null;
              case 'bundledReference':
                extracting.complete();
                return extraction.future;
              case 'speak':
                spoken.add(call.arguments['path'] as String);
                return null;
              case 'status':
                return <String, dynamic>{};
            }
            throw StateError('Unexpected method ${call.method}');
          });
      final older = audio.playBundledReference(asset);
      final olderCancelled = expectLater(older, cancelled);
      await extracting.future;
      await audio.playReference('/files/newer.m4a');
      extraction.complete('/cache/older.m4a');
      await olderCancelled;
      expect(spoken, ['/files/newer.m4a']);
    },
  );
}
