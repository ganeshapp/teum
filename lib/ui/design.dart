import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../core/audio.dart';
import '../core/packs.dart';
import '../screens/downloads.dart';

const paper = Color(0xFFF7F6F2);
const ink = Color(0xFF233D3A);
const muted = Color(0xFF6B7772);
const green = Color(0xFF356654);
const mint = Color(0xFFE3EEDC);
const peach = Color(0xFFF4DCCD);
const lilac = Color(0xFFE8E4F2);
const line = Color(0xFFE3E6DE);
const navy = Color(0xFF263D50);

ThemeData appTheme() {
  final theme = ThemeData(
    useMaterial3: true,
    brightness: Brightness.light,
    colorScheme: ColorScheme.fromSeed(seedColor: green, surface: paper),
    scaffoldBackgroundColor: paper,
    fontFamily: 'Manrope',
    fontFamilyFallback: const ['NotoSansKR'],
  );
  return theme.copyWith(
    textTheme: theme.textTheme.apply(bodyColor: ink, displayColor: ink),
    appBarTheme: const AppBarTheme(
      backgroundColor: paper,
      foregroundColor: ink,
      elevation: 0,
      scrolledUnderElevation: 0,
    ),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: paper,
      indicatorColor: mint,
      labelTextStyle: WidgetStateProperty.all(
        const TextStyle(fontSize: 11, fontWeight: FontWeight.w700, color: ink),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: green,
        foregroundColor: Colors.white,
        minimumSize: const Size(48, 54),
        textStyle: const TextStyle(
          fontFamily: 'Manrope',
          fontWeight: FontWeight.w700,
          fontSize: 15,
        ),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        minimumSize: const Size(48, 50),
        foregroundColor: ink,
        side: const BorderSide(color: line),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Colors.white,
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(18),
        borderSide: const BorderSide(color: line),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(18),
        borderSide: const BorderSide(color: line),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(18),
        borderSide: const BorderSide(color: green, width: 1.5),
      ),
    ),
    snackBarTheme: SnackBarThemeData(
      behavior: SnackBarBehavior.floating,
      backgroundColor: ink,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
    ),
    dividerTheme: const DividerThemeData(color: line),
  );
}

class PageBody extends StatelessWidget {
  final List<Widget> children;
  final ScrollController? controller;
  const PageBody({super.key, required this.children, this.controller});
  @override
  Widget build(BuildContext context) => ListView(
    controller: controller,
    padding: const EdgeInsets.fromLTRB(24, 18, 24, 32),
    children: children,
  );
}

class Eyebrow extends StatelessWidget {
  final String text;
  final Color color;
  const Eyebrow(this.text, {super.key, this.color = muted});
  @override
  Widget build(BuildContext context) => Text(
    text.toUpperCase(),
    style: TextStyle(
      color: color,
      fontSize: 10,
      fontWeight: FontWeight.w800,
      letterSpacing: 1.8,
    ),
  );
}

class PageHeading extends StatelessWidget {
  final String title, subtitle;
  final Widget? trailing;
  const PageHeading(this.title, this.subtitle, {super.key, this.trailing});
  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 26),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Expanded(
              child: Text(
                title,
                style: const TextStyle(
                  fontSize: 30,
                  fontWeight: FontWeight.w800,
                  letterSpacing: -1.1,
                ),
              ),
            ),
            if (trailing != null) trailing!,
          ],
        ),
        const SizedBox(height: 7),
        Text(
          subtitle,
          style: const TextStyle(color: muted, height: 1.5, fontSize: 13),
        ),
      ],
    ),
  );
}

class Surface extends StatelessWidget {
  final Widget child;
  final Color color;
  final EdgeInsets padding;
  final VoidCallback? onTap;
  const Surface({
    super.key,
    required this.child,
    this.color = Colors.white,
    this.padding = const EdgeInsets.all(20),
    this.onTap,
  });
  @override
  Widget build(BuildContext context) => Material(
    color: color,
    borderRadius: BorderRadius.circular(24),
    clipBehavior: Clip.antiAlias,
    child: InkWell(
      onTap: onTap,
      child: Padding(padding: padding, child: child),
    ),
  );
}

class SectionHeading extends StatelessWidget {
  final String title;
  final String? action;
  final VoidCallback? onTap;
  const SectionHeading(this.title, {super.key, this.action, this.onTap});
  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 26, bottom: 12),
    child: Row(
      children: [
        Expanded(
          child: Text(
            title,
            style: const TextStyle(
              fontSize: 17,
              fontWeight: FontWeight.w800,
              letterSpacing: -.4,
            ),
          ),
        ),
        if (action != null)
          TextButton(
            onPressed: onTap,
            child: Text(action!, style: const TextStyle(fontSize: 12)),
          ),
      ],
    ),
  );
}

class Pill extends StatelessWidget {
  final String label;
  final Color color;
  final IconData? icon;
  const Pill(this.label, {super.key, this.color = mint, this.icon});
  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
    decoration: BoxDecoration(
      color: color,
      borderRadius: BorderRadius.circular(30),
    ),
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        if (icon != null) ...[
          Icon(icon, size: 12, color: ink),
          const SizedBox(width: 5),
        ],
        Text(
          label,
          style: const TextStyle(
            color: ink,
            fontSize: 10,
            fontWeight: FontWeight.w700,
          ),
        ),
      ],
    ),
  );
}

class ActionRow extends StatelessWidget {
  final String title, subtitle;
  final IconData icon;
  final Color color;
  final VoidCallback onTap;
  final Widget? trailing;
  const ActionRow({
    super.key,
    required this.title,
    required this.subtitle,
    required this.icon,
    required this.onTap,
    this.color = mint,
    this.trailing,
  });
  @override
  Widget build(BuildContext context) => Surface(
    onTap: onTap,
    padding: const EdgeInsets.all(16),
    child: Row(
      children: [
        Container(
          width: 46,
          height: 46,
          decoration: BoxDecoration(
            color: color,
            borderRadius: BorderRadius.circular(15),
          ),
          child: Icon(icon, color: ink, size: 22),
        ),
        const SizedBox(width: 14),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: const TextStyle(
                  fontWeight: FontWeight.w800,
                  fontSize: 14,
                ),
              ),
              const SizedBox(height: 3),
              Text(
                subtitle,
                style: const TextStyle(fontSize: 11, color: muted, height: 1.5),
              ),
            ],
          ),
        ),
        const SizedBox(width: 8),
        trailing ??
            const Icon(Icons.arrow_forward_rounded, size: 18, color: muted),
      ],
    ),
  );
}

/// A small abstract companion, drawn locally. No image requests or remote assets.
class TeumArt extends StatelessWidget {
  final double size;
  final bool night;
  const TeumArt({super.key, this.size = 130, this.night = false});
  @override
  Widget build(BuildContext context) => Semantics(
    label: 'A playful Hangul block taking a small step',
    image: true,
    child: CustomPaint(size: Size.square(size), painter: _TeumPainter(night)),
  );
}

class _TeumPainter extends CustomPainter {
  final bool night;
  _TeumPainter(this.night);
  @override
  void paint(Canvas canvas, Size size) {
    canvas.scale(size.width / 160);
    final p = Paint();
    canvas.drawOval(
      const Rect.fromLTWH(19, 133, 125, 13),
      p..color = (night ? Colors.white : ink).withValues(alpha: .08),
    );
    canvas.save();
    canvas.translate(82, 82);
    canvas.rotate(-.12);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(-47, -49, 94, 104),
        const Radius.circular(28),
      ),
      p..color = (night ? const Color(0xFFDFE9B8) : const Color(0xFFD2DFAE)),
    );
    p
      ..color = ink
      ..strokeWidth = 5
      ..strokeCap = StrokeCap.round
      ..style = PaintingStyle.stroke;
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(-22, -21, 44, 29),
        const Radius.circular(5),
      ),
      p,
    );
    canvas.drawLine(const Offset(-25, 23), const Offset(25, 23), p);
    canvas.drawLine(const Offset(0, 23), const Offset(0, 39), p);
    canvas.restore();
    p.style = PaintingStyle.fill;
    canvas.drawCircle(
      const Offset(132, 25),
      11,
      p..color = const Color(0xFFE9B89B),
    );
    p
      ..color = (night ? const Color(0xFFD2DFAE) : green)
      ..strokeWidth = 2.5
      ..style = PaintingStyle.stroke;
    canvas.drawLine(const Offset(18, 47), const Offset(18, 59), p);
    canvas.drawLine(const Offset(12, 53), const Offset(24, 53), p);
    canvas.drawArc(
      const Rect.fromLTWH(119, 103, 24, 24),
      -math.pi / 2,
      math.pi / 1.3,
      false,
      p,
    );
  }

  @override
  bool shouldRepaint(_TeumPainter old) => old.night != night;
}

void toast(BuildContext context, String message) {
  ScaffoldMessenger.of(context).hideCurrentSnackBar();
  ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
}

Future<bool> playWord(
  BuildContext context,
  OfflineAudio audio,
  String text,
) async {
  try {
    await audio.speak(text);
    return true;
  } catch (error) {
    if (error is PlatformException && error.code == "CANCELLED") return false;
    if (error is DownloadNeeded && context.mounted) {
      if (await openDownloads(context, audio, requestedPack: error.packId) &&
          context.mounted) {
        return playWord(context, audio, text);
      }
      return false;
    }
    if (context.mounted) {
      toast(
        context,
        audio.supported
            ? 'Couldn’t play that audio. Please try again.'
            : 'Audio plays in the Android app.',
      );
    }
  }
  return false;
}

void feedbackTap(bool enabled) {
  if (enabled) HapticFeedback.selectionClick();
}

String number(int n) => n.toString().replaceAllMapped(
  RegExp(r'(\d)(?=(\d{3})+(?!\d))'),
  (m) => '${m[1]},',
);
