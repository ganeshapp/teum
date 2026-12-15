import 'dart:io';
import 'dart:convert';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:teum/core/visual_scenes.dart';
import 'package:teum/ui/scene_illustrations.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final scenes = VisualScene.parse(
    File('assets/data/visual_scenes.json').readAsStringSync(),
  );
  final visuals = [
    for (final scene in scenes)
      for (final item in scene.items)
        if (item.visual != null) item.visual!,
  ];
  SceneVisual visual(String kind, String code) =>
      visuals.singleWhere((v) => v.kind == kind && v.code == code);

  test('clock hands advance between hour marks and point at exact minutes', () {
    final halfPast = clockHandEnds(3, 30);
    expect(halfPast.hour.dx, closeTo(.72216, .00001));
    expect(halfPast.hour.dy, closeTo(.55953, .00001));
    expect(halfPast.minute.dx, closeTo(.5, .000001));
    expect(halfPast.minute.dy, closeTo(.84, .000001));
    final tenPastSix = clockHandEnds(6, 10);
    expect(tenPastSix.hour.dx, lessThan(.5));
    expect(tenPastSix.hour.dy, greaterThan(.5));
    expect(tenPastSix.minute.dx, greaterThan(.5));
    expect(tenPastSix.minute.dy, lessThan(.5));
  });

  test(
    'every declared diagram code has authored content and paints; unknown codes fail',
    () {
      final recorder = ui.PictureRecorder();
      final canvas = Canvas(recorder);
      for (final kind in SceneVisual.codes.keys) {
        for (final code in SceneVisual.codes[kind]!) {
          final model = visual(kind, code);
          expect(
            () =>
                SceneDiagramPainter(model).paint(canvas, const Size(240, 170)),
            returnsNormally,
            reason: '$kind/$code',
          );
        }
      }
      expect(
        () => SceneDiagramPainter(
          const SceneVisual(kind: 'direction', code: 'mystery'),
        ).paint(canvas, const Size(240, 170)),
        throwsStateError,
      );
      recorder.endRecording().dispose();
    },
  );

  testWidgets('diagram semantics never announce the covered answer', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    await tester.pumpWidget(
      MaterialApp(
        home: SceneDiagram(visual: visual('family', 'older-brother-female')),
      ),
    );
    final label =
        tester
            .getSemantics(find.bySemanticsLabel('Recall picture'))
            .getSemanticsData()
            .label;
    expect(label, 'Recall picture');
    expect(label, isNot(contains('brother')));
    semantics.dispose();
  });

  testWidgets(
    'map and diagrams stay centered without stretching in tight viewports',
    (tester) async {
      final town = scenes.singleWhere((scene) => scene.visualKind == 'map');
      for (final viewport in [const Size(622, 170), const Size(200, 300)]) {
        for (final map in [true, false]) {
          await tester.pumpWidget(
            MaterialApp(
              home: Scaffold(
                body: Center(
                  child: SizedBox(
                    key: const ValueKey('viewport'),
                    width: viewport.width,
                    height: viewport.height,
                    child:
                        map
                            ? SceneOverview(scene: town)
                            : SceneDiagram(
                              visual: visual('clock', 'three-thirty'),
                              height: viewport.height,
                            ),
                  ),
                ),
              ),
            ),
          );
          final drawing = find.byWidgetPredicate(
            (widget) =>
                widget is CustomPaint &&
                (map
                    ? widget.painter is TownMapPainter
                    : widget.painter is SceneDiagramPainter),
          );
          final bounds = tester.getRect(drawing);
          expect(
            bounds.width / bounds.height,
            closeTo(map ? 1.25 : 240 / 170, .000001),
          );
          expect(bounds.width, lessThanOrEqualTo(viewport.width));
          expect(bounds.height, lessThanOrEqualTo(viewport.height));
          expect(
            bounds.center,
            tester.getRect(find.byKey(const ValueKey('viewport'))).center,
          );
          expect(tester.takeException(), isNull);
        }
      }
    },
  );

  testWidgets(
    'atlas cache is bounded and a missing final tile has a visible notice',
    (tester) async {
      final catalog =
          jsonDecode(File('assets/data/visual_scenes.json').readAsStringSync())
              as Map;
      final raw =
          (catalog['scenes'] as List).firstWhere(
                (scene) => scene['id'] == 'electronics',
              )
              as Map;
      final scene = VisualScene.fromJson({
        ...Map<String, dynamic>.from(raw),
        'image': 'assets/scenes/unavailable-test.png',
      });
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: Center(
              child: SceneItemPicture(
                scene: scene,
                item: scene.items.last,
                cacheWidth: 384,
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      final provider =
          tester.widget<Image>(find.byType(Image)).image as ResizeImage;
      expect(provider.width, 384);
      final notice = find.text(
        'Picture unavailable. Reopen this unit to try again.',
      );
      expect(notice, findsOneWidget);
      expect(
        tester
            .getRect(find.byType(ClipRRect))
            .contains(tester.getRect(notice).center),
        isTrue,
      );
      expect(tester.takeException(), isNull);
    },
  );

  test(
    'render representative diagrams for independent visual inspection',
    () async {
      for (final family in ['Manrope', 'NotoSansKR']) {
        final loader = FontLoader(family)
          ..addFont(rootBundle.load('assets/fonts/$family-400.ttf'));
        await loader.load();
      }
      final examples = <(String, CustomPainter)>[
        for (final code in [
          'older-brother-male',
          'older-brother-female',
          'older-sister-male',
          'older-sister-female',
        ])
          (code, SceneDiagramPainter(visual('family', code))),
        ('3:30', SceneDiagramPainter(visual('clock', 'three-thirty'))),
        ('above', SceneDiagramPainter(visual('position', 'above'))),
        ('below', SceneDiagramPainter(visual('position', 'below'))),
        (
          'in front · top view',
          SceneDiagramPainter(visual('position', 'in-front')),
        ),
        (
          'behind · top view',
          SceneDiagramPainter(visual('position', 'behind')),
        ),
        ('grandmother', SceneDiagramPainter(visual('family', 'grandmother'))),
        ('enter', SceneDiagramPainter(visual('direction', 'enter'))),
        ('exit', SceneDiagramPainter(visual('direction', 'exit'))),
        (
          'town map',
          TownMapPainter(
            scenes.singleWhere((s) => s.visualKind == 'map'),
            null,
          ),
        ),
        ('teeth', SceneDiagramPainter(visual('body', 'teeth'))),
        ('foggy', SceneDiagramPainter(visual('weather', 'foggy'))),
        ('10,000 won', SceneDiagramPainter(visual('money', 'won-10000'))),
      ];
      const cell = Size(270, 230);
      final rows = (examples.length / 4).ceil();
      final recorder = ui.PictureRecorder();
      final canvas = Canvas(recorder)..drawColor(Colors.white, BlendMode.src);
      for (final (i, example) in examples.indexed) {
        final origin = Offset((i % 4) * cell.width, (i ~/ 4) * cell.height);
        canvas.save();
        canvas.translate(origin.dx + 15, origin.dy + 30);
        example.$2.paint(
          canvas,
          Size(240, example.$2 is TownMapPainter ? 192 : 170),
        );
        canvas.restore();
        final title = TextPainter(
          text: TextSpan(
            text: example.$1,
            style: const TextStyle(
              fontFamily: 'Manrope',
              color: Colors.black,
              fontSize: 12,
            ),
          ),
          textDirection: TextDirection.ltr,
        )..layout(maxWidth: 250);
        title.paint(canvas, origin + const Offset(15, 8));
      }
      final picture = recorder.endRecording();
      final image = await picture.toImage(
        (cell.width * 4).round(),
        (cell.height * rows).round(),
      );
      final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
      final output = File('artifacts/scene-build/diagram-review.png')
        ..parent.createSync(recursive: true);
      output.writeAsBytesSync(bytes!.buffer.asUint8List());
      image.dispose();
      picture.dispose();
      expect(output.lengthSync(), greaterThan(10000));
    },
  );
}
