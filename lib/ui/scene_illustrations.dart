import 'dart:math' as math;
import 'package:flutter/material.dart';
import '../core/visual_scenes.dart';
import 'design.dart';

/// Paint with one scale factor even when an enclosing viewport is tightly sized.
/// The widget normally supplies this aspect ratio; the painter also preserves it
/// for direct rendering, thumbnails, and future layout changes.
void _fitDrawing(Canvas canvas, Size viewport, Size drawing) {
  final scale = math.min(
    viewport.width / drawing.width,
    viewport.height / drawing.height,
  );
  canvas.translate(
    (viewport.width - drawing.width * scale) / 2,
    (viewport.height - drawing.height * scale) / 2,
  );
  canvas.scale(scale);
}

/// Image descriptions deliberately describe the activity, not a covered answer.
class SceneItemPicture extends StatelessWidget {
  final VisualScene scene;
  final VisualSceneItem item;
  final double height;
  final int cacheWidth;
  const SceneItemPicture({
    super.key,
    required this.scene,
    required this.item,
    this.height = 170,
    this.cacheWidth = 1024,
  }) : assert(cacheWidth > 0 && cacheWidth <= 2048);
  @override
  Widget build(BuildContext context) {
    if (item.visual != null) {
      return SceneDiagram(visual: item.visual!, height: height);
    }
    if (scene.visualKind == 'map') {
      return SizedBox(
        height: height,
        child: TownMap(scene: scene, highlight: item.id),
      );
    }
    if (item.tileIndex == null) return const SizedBox.shrink();
    final rows = scene.atlasRows, index = item.tileIndex!;
    final ratio = scene.imageAspectRatio * rows / 4;
    return Semantics(
      image: true,
      label: 'Picture for this numbered item',
      child: ExcludeSemantics(
        child: Center(
          child: SizedBox(
            height: height,
            width: height * ratio,
            child: ClipRRect(
              borderRadius: BorderRadius.circular(14),
              child: LayoutBuilder(
                builder:
                    (context, box) => Stack(
                      children: [
                        Positioned(
                          left: -(index % 4) * box.maxWidth,
                          top: -(index ~/ 4) * box.maxHeight,
                          width: box.maxWidth * 4,
                          height: box.maxHeight * rows,
                          child: Image.asset(
                            scene.image,
                            fit: BoxFit.fill,
                            cacheWidth: cacheWidth,
                            errorBuilder:
                                (context, error, stack) => Stack(
                                  children: [
                                    Positioned(
                                      left: (index % 4) * box.maxWidth,
                                      top: (index ~/ 4) * box.maxHeight,
                                      width: box.maxWidth,
                                      height: box.maxHeight,
                                      child: const Center(
                                        child: Padding(
                                          padding: EdgeInsets.all(10),
                                          child: Text(
                                            'Picture unavailable. Reopen this unit to try again.',
                                            textAlign: TextAlign.center,
                                          ),
                                        ),
                                      ),
                                    ),
                                  ],
                                ),
                          ),
                        ),
                      ],
                    ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class SceneOverview extends StatelessWidget {
  final VisualScene scene;
  final String? highlight;
  final int cacheWidth;
  const SceneOverview({
    super.key,
    required this.scene,
    this.highlight,
    this.cacheWidth = 1024,
  }) : assert(cacheWidth > 0 && cacheWidth <= 2048);
  @override
  Widget build(BuildContext context) {
    if (scene.visualKind == 'map') {
      return TownMap(scene: scene, highlight: highlight);
    }
    if (scene.visualKind == 'tiles') {
      return Row(
        children: [
          for (final item in scene.items.take(3))
            Expanded(child: SceneDiagram(visual: item.visual!, height: 100)),
        ],
      );
    }
    return Semantics(
      image: true,
      label: scene.imageDescription,
      child: ExcludeSemantics(
        child: Image.asset(
          scene.image,
          fit: BoxFit.contain,
          cacheWidth: cacheWidth,
          errorBuilder:
              (c, e, s) => const Center(
                child: Text(
                  'The picture could not load. Reopen this unit to try again.',
                ),
              ),
        ),
      ),
    );
  }
}

class SceneDiagram extends StatelessWidget {
  final SceneVisual visual;
  final double height;
  const SceneDiagram({super.key, required this.visual, this.height = 170});
  @override
  Widget build(BuildContext context) => Semantics(
    image: true,
    label: 'Recall picture',
    child: ExcludeSemantics(
      child: SizedBox(
        height: height,
        child: Center(
          child: AspectRatio(
            aspectRatio: 240 / 170,
            child: CustomPaint(painter: SceneDiagramPainter(visual)),
          ),
        ),
      ),
    ),
  );
}

/// Normalized hand endpoints, also used by validation tests. Hour hands advance
/// between numerals as minutes pass; 3:30 is not drawn as exactly three o'clock.
({Offset hour, Offset minute}) clockHandEnds(int hour, int minute) {
  Offset end(double angle, double length) =>
      Offset(.5 + math.sin(angle) * length, .5 - math.cos(angle) * length);
  return (
    hour: end((hour % 12 + minute / 60) * math.pi / 6, .23),
    minute: end(minute * math.pi / 30, .34),
  );
}

class SceneDiagramPainter extends CustomPainter {
  final SceneVisual visual;
  SceneDiagramPainter(this.visual);
  late Canvas c;
  final p = Paint()..isAntiAlias = true;
  static const coral = Color(0xFFC65F45),
      blue = Color(0xFF48809A),
      gold = Color(0xFFE6B64C);
  void fill(Color color) {
    p
      ..color = color
      ..style = PaintingStyle.fill;
  }

  void line(Offset a, Offset b, {Color color = ink, double width = 2}) {
    p
      ..color = color
      ..style = PaintingStyle.stroke
      ..strokeWidth = width
      ..strokeCap = StrokeCap.round;
    c.drawLine(a, b, p);
  }

  void box(
    double x,
    double y,
    double w,
    double h, {
    Color color = mint,
    double radius = 5,
    bool outline = false,
  }) {
    p
      ..color = color
      ..style = outline ? PaintingStyle.stroke : PaintingStyle.fill
      ..strokeWidth = 2;
    c.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(x, y, w, h),
        Radius.circular(radius),
      ),
      p,
    );
  }

  void circle(
    double x,
    double y,
    double r, {
    Color color = green,
    bool outline = false,
  }) {
    p
      ..color = color
      ..style = outline ? PaintingStyle.stroke : PaintingStyle.fill
      ..strokeWidth = 2;
    c.drawCircle(Offset(x, y), r, p);
  }

  void text(
    String value,
    double x,
    double y, {
    double size = 11,
    Color color = ink,
    bool bold = false,
  }) {
    final t = TextPainter(
      text: TextSpan(
        text: value,
        style: TextStyle(
          fontFamily: 'Manrope',
          fontFamilyFallback: const ['NotoSansKR'],
          fontSize: size,
          color: color,
          fontWeight: bold ? FontWeight.w700 : FontWeight.w400,
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    t.paint(c, Offset(x - t.width / 2, y - t.height / 2));
  }

  void arrow(Offset from, Offset to, {Color color = coral, double width = 4}) {
    line(from, to, color: color, width: width);
    final a = math.atan2(to.dy - from.dy, to.dx - from.dx);
    for (final d in [-.55, .55]) {
      line(
        to,
        Offset(to.dx - 10 * math.cos(a + d), to.dy - 10 * math.sin(a + d)),
        color: color,
        width: width,
      );
    }
  }

  @override
  void paint(Canvas canvas, Size size) {
    if (!(SceneVisual.codes[visual.kind]?.contains(visual.code) ?? false)) {
      throw StateError(
        'Unvalidated scene diagram code: ${visual.kind}/${visual.code}.',
      );
    }
    c = canvas;
    c.save();
    _fitDrawing(c, size, const Size(240, 170));
    box(0, 0, 240, 170, color: const Color(0xFFF0F3EB), radius: 14);
    switch (visual.kind) {
      case 'count':
        _count();
      case 'clock':
        _clock();
      case 'calendar':
        _calendar();
      case 'direction':
        _direction();
      case 'position':
        _position();
      case 'family':
        _family();
      case 'colour':
        _colour();
      case 'size':
        _size();
      case 'weather':
        _weather();
      case 'body':
        _body();
      case 'money':
        _money();
      default:
        throw StateError('Unvalidated scene diagram.');
    }
    c.restore();
  }

  void _count() {
    final n = visual.count!;
    final columns = math.min(n, 5);
    final rows = (n / 5).ceil();
    for (var i = 0; i < n; i++) {
      final x = 120 + (i % 5 - (columns - 1) / 2) * 38;
      final y = 85 + (i ~/ 5 - (rows - 1) / 2) * 48;
      circle(x, y, 14, color: coral);
      line(Offset(x, y - 14), Offset(x + 3, y - 21), color: green, width: 3);
      c.save();
      c.translate(x + 7, y - 18);
      c.rotate(-.4);
      fill(green);
      c.drawOval(const Rect.fromLTWH(-5, -3, 10, 6), p);
      c.restore();
    }
  }

  void _clock() {
    circle(120, 85, 69, color: Colors.white);
    circle(120, 85, 69, color: ink, outline: true);
    for (var i = 0; i < 60; i++) {
      final a = i * math.pi / 30;
      final r = i % 5 == 0 ? 61.0 : 65.0;
      line(
        Offset(120 + math.sin(a) * r, 85 - math.cos(a) * r),
        Offset(120 + math.sin(a) * 67, 85 - math.cos(a) * 67),
        width: i % 5 == 0 ? 2 : 1,
        color: muted,
      );
    }
    for (var i = 1; i <= 12; i++) {
      final a = i * math.pi / 6;
      text(
        '$i',
        120 + math.sin(a) * 53,
        85 - math.cos(a) * 53,
        size: 11,
        bold: true,
      );
    }
    final ends = clockHandEnds(visual.hour!, visual.minute!);
    Offset actual(Offset o) =>
        Offset(120 + (o.dx - .5) * 170, 85 + (o.dy - .5) * 170);
    line(const Offset(120, 85), actual(ends.hour), width: 6);
    line(const Offset(120, 85), actual(ends.minute), width: 3, color: coral);
    circle(120, 85, 5, color: ink);
  }

  void _calendar() {
    box(19, 27, 202, 123, color: Colors.white);
    box(19, 27, 202, 24, color: green);
    for (var i = 0; i < 7; i++) {
      final x = 34 + i * 28.5;
      text(
        ['M', 'T', 'W', 'T', 'F', 'S', 'S'][i],
        x,
        39,
        color: Colors.white,
        size: 11,
        bold: true,
      );
      for (var row = 0; row < 3; row++) {
        if (visual.days.contains(i + 1)) {
          box(x - 11, 61 + row * 28, 22, 24, color: peach);
        }
        text('${i + 1 + row * 7}', x, 73 + row * 28, size: 12);
      }
    }
    line(const Offset(52, 18), const Offset(52, 34), width: 5);
    line(const Offset(188, 18), const Offset(188, 34), width: 5);
  }

  void _direction() {
    final code = visual.code;
    if (['enter', 'exit'].contains(code)) {
      // The same room and doorway show motion across a boundary in both
      // directions, instead of two arrows beside an ambiguous closed door.
      box(116, 30, 99, 116, color: Colors.white, radius: 0);
      line(const Offset(116, 30), const Offset(215, 30), width: 4);
      line(const Offset(215, 30), const Offset(215, 146), width: 4);
      line(const Offset(215, 146), const Offset(116, 146), width: 4);
      line(const Offset(116, 30), const Offset(116, 65), width: 4);
      line(const Offset(116, 115), const Offset(116, 146), width: 4);
      line(
        const Offset(116, 115),
        const Offset(146, 141),
        color: muted,
        width: 2,
      );
      arrow(
        Offset(code == 'enter' ? 53 : 175, 90),
        Offset(code == 'enter' ? 175 : 53, 90),
      );
      return;
    }
    if (code == 'cross') {
      box(12, 45, 216, 80, color: const Color(0xFFD4DBD6));
      for (var i = 0; i < 7; i++) {
        box(85, 50 + i * 11, 70, 6, color: Colors.white, radius: 0);
      }
      arrow(const Offset(120, 150), const Offset(120, 20));
      return;
    }
    if (code == 'stop') {
      final path = Path();
      for (var i = 0; i < 8; i++) {
        final a = (i * .25 + .125) * math.pi;
        final point = Offset(120 + 55 * math.cos(a), 85 + 55 * math.sin(a));
        if (i == 0) {
          path.moveTo(point.dx, point.dy);
        } else {
          path.lineTo(point.dx, point.dy);
        }
      }
      path.close();
      fill(coral);
      c.drawPath(path, p);
      line(
        const Offset(87, 85),
        const Offset(153, 85),
        color: Colors.white,
        width: 13,
      );
      return;
    }
    box(101, 22, 38, 128, color: Colors.white);
    if (code == 'straight') {
      arrow(const Offset(120, 139), const Offset(120, 34));
      return;
    }
    if (code == 'turn-around') {
      p
        ..color = coral
        ..style = PaintingStyle.stroke
        ..strokeWidth = 5;
      c.drawArc(
        const Rect.fromLTWH(82, 30, 76, 76),
        math.pi,
        math.pi,
        false,
        p,
      );
      line(const Offset(82, 68), const Offset(82, 140), color: coral, width: 5);
      arrow(const Offset(158, 68), const Offset(158, 130));
      return;
    }
    box(25, 55, 190, 38, color: Colors.white);
    line(const Offset(120, 140), const Offset(120, 74), color: coral, width: 5);
    arrow(const Offset(120, 74), Offset(code == 'left' ? 40 : 200, 74));
  }

  void _position() {
    final code = visual.code;
    if (['north', 'south', 'east', 'west'].contains(code)) {
      line(const Offset(120, 32), const Offset(120, 138), color: muted);
      line(const Offset(65, 85), const Offset(175, 85), color: muted);
      for (final e in [
        ('N', 120.0, 19.0),
        ('S', 120.0, 152.0),
        ('W', 50.0, 85.0),
        ('E', 190.0, 85.0),
      ]) {
        text(e.$1, e.$2, e.$3, bold: true);
      }
      final end = switch (code) {
        'north' => const Offset(120, 37),
        'south' => const Offset(120, 132),
        'east' => const Offset(170, 85),
        _ => const Offset(70, 85),
      };
      arrow(const Offset(120, 85), end);
      return;
    }
    if (code == 'between') {
      box(35, 62, 45, 50, color: blue);
      box(160, 62, 45, 50, color: blue);
      circle(120, 88, 13, color: coral);
      return;
    }
    if (['inside', 'outside'].contains(code)) {
      box(58, 38, 125, 97, color: blue, outline: true);
      circle(code == 'inside' ? 120 : 210, 85, 13, color: coral);
      return;
    }
    box(91, 63, 58, 48, color: blue);
    final position = switch (code) {
      'above' || 'behind' => const Offset(120, 35),
      'below' || 'in-front' => const Offset(120, 137),
      _ => const Offset(182, 87),
    };
    circle(position.dx, position.dy, 12, color: coral);
    if (code == 'in-front' || code == 'behind') {
      text('TOP VIEW', 48, 19, size: 9);
      arrow(
        const Offset(120, 81),
        const Offset(120, 104),
        color: Colors.white,
        width: 2,
      );
      text('facing', 178, 98, size: 9);
    } else if (code == 'above' || code == 'below') {
      text('SIDE VIEW', 48, 19, size: 9);
    }
  }

  void person(
    double x,
    double y, {
    bool female = false,
    Color color = muted,
    String label = '',
    double scale = 1,
  }) {
    c.save();
    c.translate(x, y);
    c.scale(scale);
    circle(0, -13, 9, color: color);
    box(-12, 0, 24, 25, color: color, radius: 9);
    if (female) {
      p
        ..color = color
        ..style = PaintingStyle.stroke
        ..strokeWidth = 4;
      c.drawArc(
        const Rect.fromLTWH(-12, -25, 24, 26),
        math.pi,
        math.pi,
        false,
        p,
      );
    }
    if (label.isNotEmpty) text(label, 0, 39, size: 9, bold: true);
    c.restore();
  }

  void _family() {
    final code = visual.code;
    final speaker = visual.speaker;
    final female =
        code.contains('mother') ||
        code.contains('sister') ||
        code == 'daughter';
    final label =
        speaker == 'any'
            ? 'YOU'
            : speaker == 'female'
            ? 'YOU · female'
            : 'YOU · male';
    if (code.contains('grand')) {
      line(const Offset(120, 41), const Offset(120, 65), color: muted);
      line(const Offset(120, 94), const Offset(120, 116), color: muted);
      person(120, 25, female: female, color: coral, scale: .65);
      person(120, 78, color: muted, scale: .65);
      person(
        120,
        131,
        female: speaker == 'female',
        label: label,
        color: green,
        scale: .65,
      );
      text('3 generations', 46, 88, size: 9);
      text(female ? 'female' : 'male', 175, 25, size: 12, color: coral);
      return;
    }
    if (code == 'father' || code == 'mother') {
      line(const Offset(74, 55), const Offset(166, 55), color: muted);
      line(const Offset(120, 55), const Offset(120, 113), color: muted);
      person(74, 33, color: code == 'father' ? coral : muted);
      person(166, 33, female: true, color: code == 'mother' ? coral : muted);
      person(120, 116, label: label, color: green);
      text('male', 74, 78, size: 12, color: code == 'father' ? coral : muted);
      text(
        'female',
        166,
        78,
        size: 12,
        color: code == 'mother' ? coral : muted,
      );
      return;
    }
    if (code == 'son' || code == 'daughter') {
      line(const Offset(120, 58), const Offset(120, 115), color: muted);
      person(120, 37, label: label, color: green);
      person(120, 124, female: female, color: coral, scale: .7);
      text(female ? 'female' : 'male', 175, 128, size: 12, color: coral);
      return;
    }
    line(const Offset(61, 45), const Offset(179, 45), color: muted);
    line(const Offset(61, 45), const Offset(61, 77), color: muted);
    line(const Offset(179, 45), const Offset(179, 77), color: muted);
    final older = code.startsWith('older');
    person(
      older ? 61 : 179,
      91,
      female: female,
      color: coral,
      scale: older ? 1.1 : .8,
    );
    person(
      older ? 179 : 61,
      91,
      female: speaker == 'female',
      color: green,
      label: label,
    );
    // Ages express the relationship without printing a covered English answer.
    text(
      '${female ? 'female' : 'male'} · ${older ? 35 : 18}',
      older ? 61 : 179,
      149,
      size: 12,
      color: coral,
    );
    text('24', older ? 179 : 61, 151, size: 12, color: green);
  }

  void _colour() {
    const colors = {
      'red': coral,
      'blue': blue,
      'yellow': gold,
      'green': green,
      'white': Colors.white,
      'black': ink,
    };
    box(53, 36, 134, 98, color: colors[visual.code]!, radius: 18);
    if (visual.code == 'white') {
      box(53, 36, 134, 98, color: muted, radius: 18, outline: true);
    }
  }

  void _size() {
    final code = visual.code;
    if (code == 'big' || code == 'small') {
      circle(
        76,
        89,
        40,
        color: code == 'big' ? coral : const Color(0xFFC5CECA),
      );
      circle(
        177,
        89,
        20,
        color: code == 'small' ? coral : const Color(0xFFC5CECA),
      );
      arrow(
        Offset(code == 'big' ? 76 : 177, 24),
        Offset(code == 'big' ? 76 : 177, code == 'big' ? 43 : 63),
        width: 2,
      );
    } else {
      box(
        35,
        49,
        169,
        18,
        color: code == 'long' ? coral : const Color(0xFFC5CECA),
      );
      box(
        35,
        105,
        75,
        18,
        color: code == 'short' ? coral : const Color(0xFFC5CECA),
      );
      arrow(
        Offset(code == 'long' ? 210 : 118, code == 'long' ? 58 : 114),
        Offset(code == 'long' ? 185 : 93, code == 'long' ? 58 : 114),
        width: 2,
      );
    }
  }

  void cloud(double x, double y, {Color color = const Color(0xFFABBBC0)}) {
    circle(x - 23, y, 20, color: color);
    circle(x, y - 12, 27, color: color);
    circle(x + 27, y, 22, color: color);
    box(x - 26, y, 57, 19, color: color);
  }

  void _weather() {
    final code = visual.code;
    if (code == 'sunny' || code == 'hot') {
      circle(
        code == 'hot' ? 70 : 120,
        code == 'hot' ? 58 : 83,
        27,
        color: gold,
      );
      for (var i = 0; i < 8; i++) {
        final a = i * math.pi / 4;
        final x = code == 'hot' ? 70.0 : 120.0, y = code == 'hot' ? 58.0 : 83.0;
        line(
          Offset(x + math.cos(a) * 34, y + math.sin(a) * 34),
          Offset(x + math.cos(a) * 44, y + math.sin(a) * 44),
          color: gold,
          width: 3,
        );
      }
    }
    if (['rainy', 'cloudy', 'snowy', 'foggy'].contains(code)) cloud(120, 67);
    if (code == 'rainy') {
      for (var i = 0; i < 4; i++) {
        line(
          Offset(82 + i * 24, 105),
          Offset(74 + i * 24, 129),
          color: blue,
          width: 3,
        );
      }
    }
    if (code == 'snowy') {
      for (var i = 0; i < 4; i++) {
        final x = 80 + i * 27.0;
        for (var j = 0; j < 3; j++) {
          final a = j * math.pi / 3;
          line(
            Offset(x - 6 * math.cos(a), 120 - 6 * math.sin(a)),
            Offset(x + 6 * math.cos(a), 120 + 6 * math.sin(a)),
            color: blue,
            width: 2,
          );
        }
      }
    }
    if (code == 'foggy') {
      for (var i = 0; i < 3; i++) {
        line(
          Offset(55 + i * 9, 112 + i * 12),
          Offset(184 - i * 9, 112 + i * 12),
          color: muted,
          width: 4,
        );
      }
    }
    if (code == 'windy') {
      for (var i = 0; i < 3; i++) {
        final y = 57 + i * 30.0;
        line(Offset(45 + i * 10, y), Offset(169, y), color: blue, width: 4);
        p
          ..color = blue
          ..style = PaintingStyle.stroke
          ..strokeWidth = 4;
        c.drawArc(
          Rect.fromLTWH(153, y - 18, 35, 35),
          math.pi / 2,
          -math.pi * 1.4,
          false,
          p,
        );
      }
    }
    if (code == 'hot' || code == 'cold') {
      final color = code == 'hot' ? coral : blue;
      box(143, 24, 25, 111, color: Colors.white, radius: 13);
      box(
        151,
        code == 'hot' ? 39 : 97,
        9,
        code == 'hot' ? 88 : 30,
        color: color,
      );
      circle(155, 132, 18, color: color);
      for (var i = 0; i < 5; i++) {
        line(
          Offset(172, 43 + i * 16),
          Offset(181, 43 + i * 16),
          color: muted,
          width: 1,
        );
      }
      text(code == 'hot' ? '35°C' : '−5°C', 71, 126, size: 18, bold: true);
    }
  }

  void _body() {
    final code = visual.code;
    if (code == 'hand') {
      box(92, 72, 54, 66, color: peach, radius: 20);
      for (var i = 0; i < 4; i++) {
        box(
          92 + i * 14,
          24 + (i == 0 || i == 3 ? 12 : 0),
          12,
          66,
          color: peach,
          radius: 6,
        );
      }
      c.save();
      c.translate(89, 91);
      c.rotate(-.6);
      box(-7, -14, 15, 55, color: peach, radius: 7);
      c.restore();
      circle(120, 103, 18, color: coral, outline: true);
      return;
    }
    if (code == 'foot') {
      box(108, 27, 38, 89, color: peach, radius: 12);
      box(69, 96, 91, 44, color: peach, radius: 21);
      for (var i = 0; i < 5; i++) {
        circle(72 + i * 12, 106 - (i == 0 ? 2 : 0), 7 - i * .5, color: peach);
      }
      circle(107, 118, 21, color: coral, outline: true);
      return;
    }
    c.save();
    c.translate(120, 78);
    fill(peach);
    c.drawOval(const Rect.fromLTWH(-48, -58, 96, 116), p);
    c.restore();
    circle(71, 83, 10, color: peach);
    circle(169, 83, 10, color: peach);
    circle(101, 69, 4, color: ink);
    circle(139, 69, 4, color: ink);
    line(const Offset(120, 76), const Offset(114, 94), color: ink);
    line(const Offset(114, 94), const Offset(125, 94), color: ink);
    box(103, 108, 34, 13, color: coral, radius: 6);
    if (code == 'teeth') {
      box(105, 108, 30, 7, color: Colors.white, radius: 2);
      for (var i = 1; i < 5; i++) {
        line(
          Offset(105 + i * 6, 108),
          Offset(105 + i * 6, 115),
          color: muted,
          width: .6,
        );
      }
    }
    final points = switch (code) {
      'eyes' => [const Offset(101, 69), const Offset(139, 69)],
      'ears' => [const Offset(71, 83), const Offset(169, 83)],
      'nose' => [const Offset(120, 89)],
      'mouth' || 'teeth' => [const Offset(120, 114)],
      _ => [const Offset(120, 78)],
    };
    for (final point in points) {
      circle(
        point.dx,
        point.dy,
        code == 'head'
            ? 61
            : code == 'mouth' || code == 'teeth'
            ? 23
            : 15,
        color: coral,
        outline: true,
      );
    }
  }

  void _money() {
    final value = visual.value!;
    if (value < 1000) {
      circle(
        120,
        84,
        57,
        color: value == 10 ? const Color(0xFFC68D60) : const Color(0xFFC4CBC5),
      );
      circle(120, 84, 50, color: muted, outline: true);
      text('₩', 120, 60, size: 18);
      text('$value', 120, 95, size: 30, bold: true);
    } else {
      final color = switch (value) {
        1000 => const Color(0xFFCADFE9),
        5000 => const Color(0xFFE7D4C1),
        10000 => const Color(0xFFCAE1CE),
        _ => const Color(0xFFF0E1B9),
      };
      box(20, 37, 200, 98, color: color, radius: 8);
      box(28, 45, 184, 82, color: muted, radius: 4, outline: true);
      circle(65, 84, 25, color: Colors.white.withValues(alpha: .6));
      text('₩', 65, 84, size: 27, bold: true);
      text(_groupNumber(value), 151, 86, size: 23, bold: true);
    }
  }

  @override
  bool shouldRepaint(covariant SceneDiagramPainter old) => old.visual != visual;
}

String _groupNumber(int n) => n.toString().replaceAllMapped(
  RegExp(r'(\d)(?=(\d{3})+$)'),
  (m) => '${m[1]},',
);

class TownMap extends StatelessWidget {
  final VisualScene scene;
  final String? highlight;
  const TownMap({super.key, required this.scene, this.highlight});
  @override
  Widget build(BuildContext context) => Semantics(
    image: true,
    label: 'Numbered town map. North is up. All building fronts face south.',
    child: ExcludeSemantics(
      child: Center(
        child: AspectRatio(
          aspectRatio: 1.25,
          child: CustomPaint(painter: TownMapPainter(scene, highlight)),
        ),
      ),
    ),
  );
}

class TownMapPainter extends CustomPainter {
  final VisualScene scene;
  final String? highlight;
  TownMapPainter(this.scene, this.highlight);
  @override
  void paint(Canvas canvas, Size size) {
    final d = SceneDiagramPainter(
      const SceneVisual(kind: 'count', code: 'one', count: 1),
    );
    d.c = canvas;
    canvas.save();
    _fitDrawing(canvas, size, const Size(300, 240));
    d.box(0, 0, 300, 240, color: const Color(0xFFEEF1E8));
    for (var i = 1; i < 3; i++) {
      d.box(i * 100 - 10, 0, 20, 210, color: Colors.white, radius: 0);
      d.box(0, i * 70 - 7, 300, 14, color: Colors.white, radius: 0);
    }
    for (final (i, item) in scene.items.indexed) {
      final cell = VisualScene.townCells[item.id]!;
      final x = cell.$1 * 100 + 50.0, y = cell.$2 * 70 + 34.0;
      final color =
          highlight == null || highlight == item.id
              ? green
              : const Color(0xFFACB9AE);
      if (item.id == 'park') {
        d.circle(x - 10, y - 5, 15, color: color);
        d.line(
          Offset(x - 10, y + 8),
          Offset(x - 10, y + 24),
          color: ink,
          width: 3,
        );
        d.box(x + 8, y + 9, 25, 5, color: const Color(0xFFAA7B50));
        d.line(Offset(x + 12, y + 14), Offset(x + 12, y + 22));
        d.line(Offset(x + 29, y + 14), Offset(x + 29, y + 22));
      } else {
        final tall = item.id == 'department-store';
        d.box(
          x - 32,
          y - (tall ? 26 : 17),
          64,
          tall ? 51 : 42,
          color: color,
          radius: 3,
        );
        if (item.id == 'hospital') {
          d.box(x - 4, y - 12, 8, 25, color: Colors.white, radius: 1);
          d.box(x - 13, y - 3, 26, 8, color: Colors.white, radius: 1);
        } else if (item.id == 'bank') {
          final roof =
              Path()
                ..moveTo(x - 32, y - 15)
                ..lineTo(x, y - 29)
                ..lineTo(x + 32, y - 15)
                ..close();
          d.fill(color);
          canvas.drawPath(roof, d.p);
          for (var n = 0; n < 4; n++) {
            d.box(
              x - 23 + n * 14,
              y - 10,
              5,
              23,
              color: Colors.white,
              radius: 0,
            );
          }
        } else if (item.id == 'restaurant') {
          d.circle(x + 9, y + 1, 10, color: Colors.white, outline: true);
          d.line(
            Offset(x - 15, y - 10),
            Offset(x - 15, y + 14),
            color: Colors.white,
            width: 2,
          );
          for (var n = 0; n < 3; n++) {
            d.line(
              Offset(x - 20 + n * 5, y - 12),
              Offset(x - 20 + n * 5, y - 3),
              color: Colors.white,
              width: 1.5,
            );
          }
        } else if (item.id == 'supermarket') {
          d.box(x - 18, y - 9, 35, 18, color: Colors.white, outline: true);
          d.line(
            Offset(x - 22, y - 14),
            Offset(x - 18, y + 9),
            color: Colors.white,
          );
          d.circle(x - 11, y + 15, 3, color: Colors.white);
          d.circle(x + 12, y + 15, 3, color: Colors.white);
        } else {
          final rows = tall ? 3 : 1, cols = item.id == 'shopping-mall' ? 3 : 2;
          for (var r = 0; r < rows; r++) {
            for (var n = 0; n < cols; n++) {
              d.box(
                x - 25 + n * (50 / cols),
                y - (tall ? 20 : 7) + r * 13,
                50 / cols - 5,
                9,
                color: Colors.white,
                radius: 1,
              );
            }
          }
          if (item.id == 'convenience-store') {
            for (var n = 0; n < 7; n++) {
              d.box(
                x - 34 + n * 10,
                y - 20,
                8,
                8,
                color: n.isEven ? peach : Colors.white,
                radius: 1,
              );
            }
          }
        }
        d.box(x - 5, y + 16, 10, 9, color: SceneDiagramPainter.gold, radius: 1);
      }
      d.circle(x - 35, y - 23, 10, color: Colors.white);
      d.text('${i + 1}', x - 35, y - 23, size: 10, bold: true);
    }
    d.arrow(
      const Offset(273, 198),
      const Offset(273, 175),
      color: ink,
      width: 2,
    );
    d.text('N', 273, 163, size: 11, bold: true);
    d.text('NORTH UP · FRONTS FACE SOUTH ↓', 142, 226, size: 10, bold: true);
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant TownMapPainter old) =>
      old.highlight != highlight || old.scene != scene;
}
