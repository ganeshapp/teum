// Android regression harness for real recorded lesson modes.
// Build: flutter build apk --debug --target scripts/life/check_modes_device.dart
// Install the APK on a disposable emulator, then launch app.teum.teum/.MainActivity.
// Supply the selected verified archive as app files/pilot.zip within
// 120 seconds. Inspect app files/life-mode-device-result.json (via adb run-as).
// On stage await-restart, force-stop and relaunch the same harness. Stage passed
// confirms both runs. To repeat from scratch, clear app data first. This harness
// uses only the supplied archive and bundled scene clips; no network is used.
// Select a main-course recording with --dart-define=TEUM_TEST_LESSON=bb-01.
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:path_provider/path_provider.dart';
import 'package:teum/core/audio.dart';
import 'package:teum/core/life_modes.dart';

const channel = MethodChannel('app.teum/device');
const testLessonId = String.fromEnvironment(
  'TEUM_TEST_LESSON',
  defaultValue: 'life-01',
);
void require(bool value, String label) {
  if (!value) throw StateError(label);
}

Future<void> waitFor(OfflineAudio audio, bool Function() condition) async {
  for (var i = 0; i < 50; i++) {
    await audio.refresh();
    if (condition()) return;
    await Future<void>.delayed(const Duration(milliseconds: 150));
  }
  throw StateError(
    'Playback timed out: ${audio.error}; ${audio.courseMode.name}; '
    '${audio.positionMs}/${audio.durationMs}; playing=${audio.playing}',
  );
}

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(
    const MaterialApp(
      home: Scaffold(
        body: Center(child: Text('Teum lesson modes · device verification')),
      ),
    ),
  );
  final directory = await getApplicationSupportDirectory();
  final result = File('${directory.path}/life-mode-device-result.json');
  final stage = File('${directory.path}/life-mode-device-stage.json');
  final audio = OfflineAudio();
  final checks = <String>[];
  Future<void> checked(String label) async {
    checks.add(label);
    await result.writeAsString(
      jsonEncode({'stage': 'running', 'checks': checks}),
    );
  }

  try {
    final archive = File('${directory.path}/pilot.zip');
    for (var i = 0; i < 120 && !await archive.exists(); i++) {
      await Future<void>.delayed(const Duration(seconds: 1));
    }
    require(
      await archive.exists(),
      'Supply $testLessonId pilot.zip in app files',
    );
    await audio.initialize();
    await audio.life.initialize();
    final library = audio.life;
    final pack = library.packFor(testLessonId)!;
    final lesson = library.lessons.firstWhere((l) => l.id == testLessonId);
    Future<void> install() async {
      final destination = Directory('${library.packs.root}/${pack.folder}');
      await destination.create(recursive: true);
      await channel.invokeMethod('unpack', {
        'archive': archive.path,
        'destination': destination.path,
        'files': pack.files,
      });
      await File(
        '${destination.path}/pack.json',
      ).writeAsString(jsonEncode(pack.json));
      library.packs.installed[pack.id] = pack;
    }

    Future<void> start(LifeLessonMode mode, {int? at}) async {
      await audio.startCourse(lesson, mode: mode, fromMs: at);
      final plan = LifePlaybackPlan.forLesson(lesson, mode);
      await waitFor(
        audio,
        () =>
            audio.playing &&
            audio.courseMode == mode &&
            (audio.durationMs - plan.durationMs).abs() < 100,
      );
    }

    Future<void> checkPhysicalClock(LifeLessonMode mode) async {
      final plan = LifePlaybackPlan.forLesson(lesson, mode);
      for (var i = 0; i < 50; i++) {
        final status = await channel.invokeMapMethod<String, dynamic>('status');
        require(
          status!['sourceStartMs'] == plan.sourceStartMs,
          'Native source start',
        );
        final physical = status['sourcePositionMs'] as int;
        if (physical >= plan.sourceStartMs &&
            (physical - plan.sourceStartMs - (status['positionMs'] as int))
                    .abs() <
                100) {
          return;
        }
        await Future<void>.delayed(const Duration(milliseconds: 100));
      }
      throw StateError(
        'Native asynchronous seek did not reach the selected source chapter',
      );
    }

    if (!await stage.exists()) {
      await install();
      await checked(
        'Existing lesson archive installs through native allowlist',
      );
      await start(LifeLessonMode.guided, at: 60000);
      await audio.command('pause');
      await library.refreshProgress();
      final guided = library.state(lesson.id).positionMs;
      require(guided >= 59500 && guided < 62000, 'Guided baseline bookmark');
      for (final mode in [LifeLessonMode.rehearsal, LifeLessonMode.review]) {
        final plan = LifePlaybackPlan.forLesson(lesson, mode);
        await start(mode, at: 5000);
        await checkPhysicalClock(mode);
        await audio.command('pause');
        await audio.seekTo(15000);
        await waitFor(
          audio,
          () => !audio.playing && (audio.positionMs - 15000).abs() < 100,
        );
        await checkPhysicalClock(mode);
        await audio.command('back5');
        await waitFor(audio, () => (audio.positionMs - 10000).abs() < 100);
        await audio.command('forward5');
        await waitFor(audio, () => (audio.positionMs - 15000).abs() < 100);
        for (final target in [22000, 24000, 15000]) {
          await channel.invokeMethod('seekTo', {'positionMs': target});
        }
        await waitFor(audio, () => (audio.positionMs - 15000).abs() < 100);
        await checkPhysicalClock(mode);
        final repeatStart = plan.timeline[audio.index]['startMs'] as int;
        await audio.command('repeatPart');
        await waitFor(
          audio,
          () => (audio.positionMs - repeatStart).abs() < 100,
        );
        await checkPhysicalClock(mode);
        await audio.seekStep(0);
        await waitFor(audio, () => audio.positionMs < 100);
        await checkPhysicalClock(mode);
        await checked(
          '${mode.label}: native offsets, pause, queued seeks, ±5s, repeat, chapter start',
        );
        await audio.command('resume');
        await audio.seekTo(plan.durationMs - 350);
        await waitFor(audio, () => audio.completed && !audio.active);
        await library.refreshProgress();
        require(
          library.state(lesson.id, mode: mode).completed,
          '${mode.label} completion persisted',
        );
        require(
          library.state(lesson.id).positionMs == guided &&
              !library.state(lesson.id).completed,
          'Short mode leaves guided history intact',
        );
        await checked(
          '${mode.label}: stops at source window and saves only its own completion',
        );
      }
      await start(LifeLessonMode.review, at: 30000);
      await audio.command('pause');
      await library.refreshProgress();
      final review =
          library.state(lesson.id, mode: LifeLessonMode.review).positionMs;
      await audio.playBundledReference(
        'assets/scenes/audio/cafe-counter-coffee-word.m4a',
      );
      await library.refreshProgress();
      require(
        library.state(lesson.id, mode: LifeLessonMode.review).positionMs ==
            review,
        'Bundled reference preserves short-mode bookmark',
      );
      await checked(
        'Bundled scene recording plays offline and preserves short-mode bookmark',
      );
      await start(LifeLessonMode.rehearsal, at: 65000);
      // The service ticks every five seconds from creation, independently of
      // the seek. A tick just after starting can leave the next one after 7s.
      final timer = Stopwatch()..start();
      while (true) {
        await library.refreshProgress();
        if (library
                .state(lesson.id, mode: LifeLessonMode.rehearsal)
                .positionMs >
            68000) {
          break;
        }
        require(
          timer.elapsed < const Duration(seconds: 12),
          'Background native periodic checkpoint',
        );
        await Future<void>.delayed(const Duration(milliseconds: 400));
      }
      await audio.command('pause');
      await library.refreshProgress();
      await checked('Native periodic checkpoint uses mode-specific key');
      await stage.writeAsString(
        jsonEncode({
          'guided': guided,
          'rehearsal':
              library
                  .state(lesson.id, mode: LifeLessonMode.rehearsal)
                  .positionMs,
          'review': review,
          'checks': checks,
        }),
      );
      await result.writeAsString(
        jsonEncode({'stage': 'await-restart', 'checks': checks}),
      );
    } else {
      final previous = jsonDecode(await stage.readAsString()) as Map;
      checks.addAll((previous['checks'] as List).cast<String>());
      await library.refreshProgress();
      for (final mode in LifeLessonMode.values) {
        require(
          library.state(lesson.id, mode: mode).positionMs ==
              previous[mode.name],
          '${mode.label} bookmark survived process death',
        );
      }
      final saved = previous['rehearsal'] as int;
      await start(LifeLessonMode.rehearsal);
      require(
        audio.positionMs >= saved - 2200 && audio.positionMs < saved + 1000,
        'Rehearsal resumes with context',
      );
      await checkPhysicalClock(LifeLessonMode.rehearsal);
      await checked(
        'All three bookmarks survive process death; rehearsal resumes correctly',
      );
      await audio.command('pause');
      await library.refreshProgress();
      final before =
          library.state(lesson.id, mode: LifeLessonMode.rehearsal).positionMs;
      await audio.command('stop');
      await library.packs.remove(lesson.id);
      await library.refreshProgress();
      require(
        library.state(lesson.id, mode: LifeLessonMode.rehearsal).positionMs ==
            before,
        'Removing audio preserves rehearsal bookmark',
      );
      require(
        library.state(lesson.id).positionMs == previous['guided'],
        'Removing audio preserves guided bookmark',
      );
      await install();
      await start(LifeLessonMode.rehearsal);
      require(
        audio.positionMs >= before - 2200 && audio.positionMs < before + 1000,
        'Reinstalled audio resumes rehearsal',
      );
      await audio.command('pause');
      await checked(
        'Delete/reinstall preserves and resumes independent mode history',
      );
      await result.writeAsString(
        jsonEncode({'stage': 'passed', 'checks': checks}),
      );
    }
  } catch (error, stack) {
    await result.writeAsString(
      jsonEncode({
        'stage': 'failed',
        'error': '$error',
        'stack': '$stack',
        'checks': checks,
      }),
    );
  }
}
