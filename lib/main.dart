import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'core/app_model.dart';
import 'core/audio.dart';
import 'ui/design.dart';
import 'screens/home.dart';
import 'screens/learn.dart';
import 'screens/listen.dart';
import 'screens/life_course.dart';
import 'screens/sentence_reader.dart';
import 'screens/profile.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  LicenseRegistry.addLicense(() async* {
    for (final font in ['Manrope', 'NotoSansKR']) {
      yield LicenseEntryWithLineBreaks([
        font,
      ], await rootBundle.loadString('assets/fonts/OFL-$font.txt'));
    }
    yield LicenseEntryWithLineBreaks([
      'Supertonic 3 voice model',
    ], await rootBundle.loadString('assets/voice/MODEL_LICENSE'));
  });
  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarColor: Colors.transparent,
      statusBarIconBrightness: Brightness.dark,
      systemNavigationBarColor: paper,
      systemNavigationBarIconBrightness: Brightness.dark,
    ),
  );
  runApp(const TeumApp());
}

class TeumApp extends StatefulWidget {
  const TeumApp({super.key});
  @override
  State<TeumApp> createState() => _TeumAppState();
}

class _TeumAppState extends State<TeumApp> {
  final model = AppModel();
  final audio = OfflineAudio();
  late Future<void> loading;
  Object? _lastCatalog;
  @override
  void initState() {
    super.initState();
    loading = model.load().then((_) => updateLessons());
    audio.packs.addListener(updateLessons);
    audio.initialize();
  }

  void updateLessons() {
    if (model.guidedLessons.isNotEmpty &&
        !identical(_lastCatalog, audio.packs.catalog)) {
      _lastCatalog = audio.packs.catalog;
      model.addPackLessons(audio.packs.catalog);
    }
  }

  @override
  void dispose() {
    audio.packs.removeListener(updateLessons);
    model.dispose();
    audio.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: '틈 · Teum',
    debugShowCheckedModeBanner: false,
    theme: appTheme(),
    home: FutureBuilder(
      future: loading,
      builder: (context, snapshot) {
        if (snapshot.hasError) {
          return Scaffold(
            body: SafeArea(
              child: Center(
                child: Padding(
                  padding: const EdgeInsets.all(28),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Icon(
                        Icons.folder_off_outlined,
                        size: 48,
                        color: green,
                      ),
                      const SizedBox(height: 20),
                      const Text(
                        'Your data is still here.',
                        style: TextStyle(
                          fontSize: 25,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      const SizedBox(height: 12),
                      const Text(
                        'Teum could not read its local files. Nothing has been reset. Try reopening the app.',
                        textAlign: TextAlign.center,
                      ),
                      const SizedBox(height: 16),
                      FilledButton(
                        onPressed: () => setState(() => loading = model.load()),
                        child: const Text('Try again'),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          );
        }
        if (snapshot.connectionState != ConnectionState.done) {
          return const Scaffold(
            body: Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  TeumArt(size: 110),
                  SizedBox(height: 16),
                  Text(
                    'Making a little space…',
                    style: TextStyle(color: muted),
                  ),
                ],
              ),
            ),
          );
        }
        return AppShell(model: model, audio: audio);
      },
    ),
  );
}

class AppShell extends StatefulWidget {
  final AppModel model;
  final OfflineAudio audio;
  const AppShell({super.key, required this.model, required this.audio});
  @override
  State<AppShell> createState() => _AppShellState();
}

class _AppShellState extends State<AppShell> with WidgetsBindingObserver {
  int selected = 0;
  int shareSequence = 0;
  String? shared;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    readShared();
  }

  Future<void> readShared() async {
    final text = await widget.audio.sharedText();
    if (mounted && text != null && text.isNotEmpty) {
      Navigator.of(context).popUntil((route) => route.isFirst);
      setState(() {
        shared = text;
        shareSequence++;
        selected = 3;
      });
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      readShared();
      widget.audio.refresh();
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: widget.model,
    builder:
        (context, _) => Scaffold(
          body: SafeArea(
            child: Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 700),
                child: IndexedStack(
                  index: selected,
                  children: [
                    HomeScreen(
                      model: widget.model,
                      audio: widget.audio,
                      onTab: (i) => setState(() => selected = i),
                    ),
                    LearnScreen(model: widget.model, audio: widget.audio),
                    ListenScreen(model: widget.model, audio: widget.audio),
                    SentenceLibraryScreen(
                      key: ValueKey(shareSequence),
                      model: widget.model,
                      audio: widget.audio,
                      shared: shared,
                    ),
                    ProfileScreen(model: widget.model, audio: widget.audio),
                  ],
                ),
              ),
            ),
          ),
          bottomNavigationBar: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              ListenableBuilder(
                listenable: widget.audio,
                builder:
                    (context, _) =>
                        widget.audio.active && selected != 2
                            ? Material(
                              color: navy,
                              child: InkWell(
                                onTap: () {
                                  if (widget.audio.courseId.isNotEmpty) {
                                    openActiveLifeCourse(context, widget.audio);
                                  } else {
                                    setState(() => selected = 2);
                                  }
                                },
                                child: Padding(
                                  padding: const EdgeInsets.only(
                                    left: 24,
                                    right: 10,
                                  ),
                                  child: Row(
                                    children: [
                                      const Icon(
                                        Icons.headphones_rounded,
                                        color: mint,
                                        size: 19,
                                      ),
                                      const SizedBox(width: 12),
                                      Expanded(
                                        child: Text(
                                          widget.audio.title.isEmpty
                                              ? 'Your Korean walk'
                                              : widget.audio.title,
                                          maxLines: 1,
                                          overflow: TextOverflow.ellipsis,
                                          style: const TextStyle(
                                            color: Colors.white,
                                            fontSize: 12,
                                          ),
                                        ),
                                      ),
                                      IconButton(
                                        tooltip:
                                            widget.audio.playing
                                                ? 'Pause'
                                                : 'Resume',
                                        onPressed:
                                            () => widget.audio.command(
                                              widget.audio.playing
                                                  ? 'pause'
                                                  : 'resume',
                                            ),
                                        icon: Icon(
                                          widget.audio.playing
                                              ? Icons.pause_rounded
                                              : Icons.play_arrow_rounded,
                                          color: Colors.white,
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              ),
                            )
                            : const SizedBox.shrink(),
              ),
              const Divider(height: 1),
              NavigationBar(
                selectedIndex: selected,
                height: 72,
                onDestinationSelected: (i) {
                  feedbackTap(widget.model.haptics);
                  setState(() => selected = i);
                },
                destinations: const [
                  NavigationDestination(
                    icon: Icon(Icons.wb_sunny_outlined),
                    selectedIcon: Icon(Icons.wb_sunny_rounded),
                    label: 'Today',
                  ),
                  NavigationDestination(
                    icon: Icon(Icons.auto_stories_outlined),
                    selectedIcon: Icon(Icons.auto_stories_rounded),
                    label: 'Learn',
                  ),
                  NavigationDestination(
                    icon: Icon(Icons.headphones_outlined),
                    selectedIcon: Icon(Icons.headphones_rounded),
                    label: 'Listen',
                  ),
                  NavigationDestination(
                    icon: Icon(Icons.article_outlined),
                    selectedIcon: Icon(Icons.article_rounded),
                    label: 'Reader',
                  ),
                  NavigationDestination(
                    icon: Icon(Icons.spa_outlined),
                    selectedIcon: Icon(Icons.spa_rounded),
                    label: 'You',
                  ),
                ],
              ),
            ],
          ),
        ),
  );
}
