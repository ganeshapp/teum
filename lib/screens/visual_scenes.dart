import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../core/audio.dart';
import '../core/visual_scenes.dart';
import '../ui/design.dart';
import '../ui/scene_illustrations.dart';

class VisualScenesScreen extends StatefulWidget {
  final OfflineAudio audio;
  final String? lessonId;
  final VisualSceneLibrary? library;
  const VisualScenesScreen({
    super.key,
    required this.audio,
    this.lessonId,
    this.library,
  });
  @override
  State<VisualScenesScreen> createState() => _VisualScenesScreenState();
}

class _VisualScenesScreenState extends State<VisualScenesScreen> {
  late final library = widget.library ?? VisualSceneLibrary.shared;
  String query = '', group = 'All topics';
  @override
  void initState() {
    super.initState();
    library.initialize();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Visual lessons')),
    body: ListenableBuilder(
      listenable: library,
      builder: (context, _) {
        if (!library.loaded) {
          return Center(
            child:
                library.error.isEmpty
                    ? const CircularProgressIndicator()
                    : TextButton(
                      onPressed: library.initialize,
                      child: Text(library.error),
                    ),
          );
        }
        final filtered =
            library.scenes
                .where(
                  (s) =>
                      (group == 'All topics' || s.group == group) &&
                      s.matches(query),
                )
                .toList();
        final related =
            widget.lessonId == null || query.isNotEmpty || group != 'All topics'
                ? <VisualScene>[]
                : filtered
                    .where((s) => s.lessonIds.contains(widget.lessonId))
                    .toList();
        return ListView(
          padding: const EdgeInsets.fromLTRB(20, 12, 20, 32),
          children: [
            const Eyebrow('LOOK · LISTEN · USE IT'),
            const SizedBox(height: 12),
            const Text(
              'Korean for the world\naround you.',
              style: TextStyle(
                fontSize: 30,
                fontWeight: FontWeight.w800,
                height: 1.2,
              ),
            ),
            const SizedBox(height: 12),
            Text(
              '${library.scenes.length} visual lessons. Start with familiar words, explore a picture, rehearse a conversation, then try it from memory.',
              style: const TextStyle(color: muted, height: 1.6),
            ),
            const SizedBox(height: 18),
            TextField(
              key: const ValueKey('visual-course-search'),
              onChanged: (value) => setState(() => query = value),
              decoration: const InputDecoration(
                prefixIcon: Icon(Icons.search),
                hintText: 'Find a topic, Korean or English word',
              ),
            ),
            const SizedBox(height: 14),
            Wrap(
              spacing: 8,
              runSpacing: 4,
              children: [
                for (final value in ['All topics', ...VisualScene.groups])
                  ChoiceChip(
                    label: Text(value),
                    selected: group == value,
                    onSelected: (_) => setState(() => group = value),
                  ),
              ],
            ),
            const SizedBox(height: 12),
            if (query.isNotEmpty)
              Text(
                '${filtered.length} matching lessons',
                style: const TextStyle(color: muted),
              ),
            if (related.isNotEmpty) ...[
              const SectionHeading('Alongside your audio lesson'),
              for (final scene in related) _unitCard(scene),
            ],
            for (final topic in VisualScene.groups)
              if (filtered.any(
                (s) => s.group == topic && !related.contains(s),
              )) ...[
                SectionHeading(topic),
                for (final scene in filtered.where(
                  (s) => s.group == topic && !related.contains(s),
                ))
                  _unitCard(scene),
              ],
            if (filtered.isEmpty)
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 30),
                child: Text(
                  'No lessons match yet. Try a shorter word or choose All topics.',
                ),
              ),
            const SizedBox(height: 20),
            const Text(
              'All pictures and recordings are included on this phone. Recall notes are separate from audio lesson progress.',
              style: TextStyle(fontSize: 12, color: muted, height: 1.5),
            ),
          ],
        );
      },
    ),
  );
  Widget _unitCard(VisualScene scene) => Padding(
    padding: const EdgeInsets.only(top: 10),
    child: Surface(
      padding: const EdgeInsets.all(16),
      onTap:
          () => Navigator.of(context).push(
            MaterialPageRoute(
              builder:
                  (_) => VisualSceneScreen(
                    audio: widget.audio,
                    library: library,
                    scene: scene,
                  ),
            ),
          ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 64,
            height: 64,
            child: ClipRRect(
              borderRadius: BorderRadius.circular(12),
              child:
                  scene.hasAtlas || scene.visualKind == 'tiles'
                      ? SceneItemPicture(
                        scene: scene,
                        item: scene.items.first,
                        height: 64,
                        cacheWidth: 384,
                      )
                      : SceneOverview(scene: scene, cacheWidth: 256),
            ),
          ),
          const SizedBox(width: 14),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'UNIT ${scene.order.toString().padLeft(2, '0')}',
                  style: const TextStyle(
                    fontSize: 10,
                    color: green,
                    fontWeight: FontWeight.w800,
                    letterSpacing: 1,
                  ),
                ),
                const SizedBox(height: 5),
                Text(
                  scene.title,
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w700,
                    height: 1.4,
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  '${scene.items.length} words · conversation · recall',
                  style: const TextStyle(
                    fontSize: 12,
                    color: muted,
                    height: 1.5,
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(width: 6),
          const Icon(Icons.chevron_right, color: green),
        ],
      ),
    ),
  );
}

/// Each unit is a learning sequence. Answers are omitted entirely from the
/// widget and accessibility trees until the learner asks to uncover them.
class VisualSceneScreen extends StatefulWidget {
  final OfflineAudio audio;
  final VisualSceneLibrary library;
  final VisualScene scene;
  const VisualSceneScreen({
    super.key,
    required this.audio,
    required this.library,
    required this.scene,
  });
  @override
  State<VisualSceneScreen> createState() => _VisualSceneScreenState();
}

class _VisualSceneScreenState extends State<VisualSceneScreen> {
  String section = 'Start';
  SceneRecallMode mode = SceneRecallMode.learn;
  final revealed = <String>{}, promptRevealed = <String>{};
  final keys = <String, GlobalKey>{};
  String selectedId = '', playingId = '', savingId = '', message = '';
  bool retryOnly = false, promptRetryOnly = false;
  int dialogueTurns = 2;
  VisualScene get scene => widget.scene;
  @override
  void initState() {
    super.initState();
    for (final item in scene.items) {
      keys[item.id] = GlobalKey();
    }
  }

  bool isOpen(VisualSceneItem item) =>
      mode == SceneRecallMode.learn || revealed.contains(item.id);
  void changeMode(SceneRecallMode value) => setState(() {
    mode = value;
    revealed.clear();
    retryOnly = false;
    selectedId = '';
    message = '';
  });
  void chooseSection(String value) {
    FocusManager.instance.primaryFocus?.unfocus();
    ScaffoldMessenger.of(context).hideCurrentSnackBar();
    setState(() {
      section = value;
      promptRevealed.clear();
      message = '';
      promptRetryOnly = false;
      dialogueTurns = 2;
    });
  }

  void toggle(VisualSceneItem item) => setState(() {
    selectedId = item.id;
    if (!revealed.add(item.id)) revealed.remove(item.id);
  });
  void pointTo(VisualSceneItem item) {
    setState(() {
      selectedId = item.id;
      retryOnly = false;
    });
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      final target = keys[item.id]?.currentContext;
      if (target != null) {
        Scrollable.ensureVisible(
          target,
          duration: const Duration(milliseconds: 220),
          alignment: .05,
        );
      }
    });
  }

  void report(String text) {
    if (!mounted) return;
    setState(() => message = text);
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(SnackBar(content: Text(text), showCloseIcon: true));
  }

  Future<void> save(String token, Future<void> Function() operation) async {
    if (savingId.isNotEmpty) return;
    setState(() {
      savingId = token;
      message = '';
    });
    try {
      await operation();
    } catch (_) {
      report(
        'Couldn’t save that recall note. Your previous notes are unchanged.',
      );
    } finally {
      if (mounted) setState(() => savingId = '');
    }
  }

  Future<void> play(String asset, String token) async {
    if (playingId.isNotEmpty) return;
    setState(() {
      playingId = token;
      message = '';
    });
    try {
      await widget.audio.playBundledReference(asset);
    } on PlatformException catch (e) {
      if (e.code != 'CANCELLED') {
        report('Couldn’t play that recording. Please try again.');
      }
    } catch (_) {
      report(
        widget.audio.supported
            ? 'Couldn’t play that recording. Please try again.'
            : 'Use the Android app for recorded pronunciation.',
      );
    } finally {
      if (mounted) setState(() => playingId = '');
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: Text(scene.title),
      bottom: PreferredSize(
        preferredSize: Size.fromHeight(
          48 + MediaQuery.textScalerOf(context).scale(14),
        ),
        child: SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          padding: const EdgeInsets.fromLTRB(16, 0, 16, 10),
          child: Row(
            children: [
              for (final value in ['Start', 'Words', 'Conversation', 'Recall'])
                Padding(
                  padding: const EdgeInsets.only(right: 8),
                  child: ChoiceChip(
                    label: Text(value),
                    selected: section == value,
                    onSelected: (_) => chooseSection(value),
                  ),
                ),
            ],
          ),
        ),
      ),
    ),
    body: ListenableBuilder(
      listenable: widget.library,
      builder: (context, _) => section == 'Words' ? _words() : _activities(),
    ),
  );
  Widget _notice() =>
      message.isEmpty && widget.library.progressError.isEmpty
          ? const SizedBox.shrink()
          : Padding(
            padding: const EdgeInsets.symmetric(vertical: 12),
            child: Text(
              message.isNotEmpty ? message : widget.library.progressError,
              style: const TextStyle(color: muted, height: 1.5),
            ),
          );
  Widget _activities() {
    final revisit =
        scene.sayIt
            .where(
              (p) =>
                  widget.library
                      .promptRecord(scene.id, 'say-it', p.id)
                      ?.rating ==
                  SceneRecallRating.again,
            )
            .toList();
    return ListView(
      key: ValueKey('unit-$section'),
      padding: const EdgeInsets.fromLTRB(20, 16, 20, 32),
      children: [
        if (section == 'Start') ...[
          Eyebrow('UNIT ${scene.order} · ${scene.group}'),
          const SizedBox(height: 12),
          Text(
            scene.intro,
            style: const TextStyle(
              fontSize: 22,
              fontWeight: FontWeight.w700,
              height: 1.4,
            ),
          ),
          const SizedBox(height: 12),
          const Text(
            'A flexible 10–15 minute lesson. Return to any part when you need it.',
            style: TextStyle(color: muted, height: 1.5),
          ),
          const SizedBox(height: 16),
          SizedBox(height: 170, child: SceneOverview(scene: scene)),
          const SizedBox(height: 18),
          Surface(
            color: mint,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Eyebrow('A useful detail'),
                const SizedBox(height: 8),
                Text(scene.tip, style: const TextStyle(height: 1.6)),
              ],
            ),
          ),
          const SectionHeading('Warm up'),
          const SizedBox(height: 8),
          const Text(
            'Try these aloud before looking. A pause to recall is part of the lesson.',
            style: TextStyle(color: muted, height: 1.5),
          ),
          const SizedBox(height: 14),
          for (final prompt in scene.warmup) _promptCard('warmup', prompt),
          _next('Explore the words', 'Words'),
        ],
        if (section == 'Conversation') ...[
          const Eyebrow('PUT THE WORDS TO WORK'),
          const SizedBox(height: 10),
          const Text(
            'Take your part.',
            style: TextStyle(fontSize: 28, fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 10),
          const Text(
            'Listen to the other person. Say your reply aloud, then uncover a possible answer if you need it. Continue when you are ready for the next exchange.',
            style: TextStyle(color: muted, height: 1.6),
          ),
          const SizedBox(height: 18),
          for (final prompt in scene.dialogue.take(dialogueTurns))
            _promptCard('dialogue', prompt, partner: prompt.role == 'partner'),
          if (dialogueTurns < scene.dialogue.length)
            OutlinedButton.icon(
              key: const ValueKey('continue-conversation'),
              onPressed: () => setState(() => dialogueTurns += 2),
              icon: const Icon(Icons.arrow_forward),
              label: const Text('Continue conversation'),
            )
          else
            _next('Try a short recall', 'Recall'),
        ],
        if (section == 'Recall') ...[
          const Eyebrow('A SHORT RETURN'),
          const SizedBox(height: 10),
          const Text(
            'Say it from memory.',
            style: TextStyle(fontSize: 28, fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 10),
          const Text(
            'Imagine the situation and answer aloud. Uncover the model only when you want to compare.',
            style: TextStyle(color: muted, height: 1.6),
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            runSpacing: 6,
            children: [
              TextButton.icon(
                onPressed: () => setState(promptRevealed.clear),
                icon: const Icon(Icons.layers_clear_outlined),
                label: const Text('Cover all again'),
              ),
              if (revisit.isNotEmpty || promptRetryOnly)
                FilterChip(
                  label: Text('To revisit (${revisit.length})'),
                  selected: promptRetryOnly,
                  onSelected: (v) => setState(() => promptRetryOnly = v),
                ),
            ],
          ),
          const SizedBox(height: 12),
          if (promptRetryOnly && revisit.isEmpty)
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 16),
              child: Text(
                'Nothing marked to revisit here. Turn off the filter to see every prompt.',
              ),
            ),
          for (final prompt in promptRetryOnly ? revisit : scene.sayIt)
            _promptCard('say-it', prompt),
          const Text(
            'These notes reflect your own recall, not a test score. You can change them whenever you practise again.',
            style: TextStyle(fontSize: 12, color: muted, height: 1.6),
          ),
          const SizedBox(height: 18),
          _next('Return to the words', 'Words'),
        ],
        _notice(),
      ],
    );
  }

  Widget _next(String label, String target) => Padding(
    padding: const EdgeInsets.only(top: 12),
    child: FilledButton.icon(
      onPressed: () => chooseSection(target),
      icon: const Icon(Icons.arrow_forward),
      label: Text(label),
    ),
  );
  Widget _promptCard(String kind, ScenePrompt prompt, {bool partner = false}) {
    final key = '$kind-${prompt.id}';
    final open = partner || promptRevealed.contains(key);
    final record = widget.library.promptRecord(scene.id, kind, prompt.id);
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Surface(
        color: partner ? mint : Colors.white,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (kind == 'dialogue') ...[
              Eyebrow(
                partner ? prompt.speaker : 'YOUR TURN · ${prompt.speaker}',
              ),
              const SizedBox(height: 10),
            ],
            if (!partner)
              Text(
                prompt.prompt,
                style: const TextStyle(
                  fontSize: 17,
                  fontWeight: FontWeight.w600,
                  height: 1.6,
                ),
              ),
            if (!open) ...[
              const SizedBox(height: 14),
              OutlinedButton.icon(
                key: ValueKey('prompt-reveal-$key'),
                onPressed: () => setState(() => promptRevealed.add(key)),
                icon: const Icon(Icons.visibility_outlined),
                label: Text(
                  kind == 'dialogue'
                      ? 'Show a possible reply'
                      : 'Uncover the model',
                ),
              ),
            ],
            if (open) ...[
              if (!partner) const SizedBox(height: 14),
              _korean(prompt.korean),
              const SizedBox(height: 8),
              Text(
                prompt.english,
                style: const TextStyle(color: muted, height: 1.6),
              ),
              _audioButton(
                prompt.audioAsset,
                'prompt-$key',
                partner ? 'Hear this turn' : 'Hear the model',
              ),
              if (!partner) ...[
                const SizedBox(height: 12),
                const Text(
                  'Could you say it before uncovering?',
                  style: TextStyle(fontSize: 12, color: muted, height: 1.5),
                ),
                const SizedBox(height: 8),
                _ratingButtons(
                  key,
                  record,
                  (rating) =>
                      widget.library.ratePrompt(scene, kind, prompt, rating),
                ),
                TextButton(
                  onPressed: () => setState(() => promptRevealed.remove(key)),
                  child: const Text('Cover this answer'),
                ),
              ],
            ],
          ],
        ),
      ),
    );
  }

  Widget _words() => LayoutBuilder(
    builder: (context, constraints) {
      final again =
          scene.items
              .where(
                (i) =>
                    widget.library.record(scene.id, i.id, mode)?.rating ==
                    SceneRecallRating.again,
              )
              .toList();
      final items = retryOnly ? again : scene.items;
      final pictureHeight = math.min(
        constraints.maxHeight * .25,
        math.min((constraints.maxWidth - 32) / scene.imageAspectRatio, 205.0),
      );
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 8, 20, 6),
            child: DropdownButtonFormField<SceneRecallMode>(
              value: mode,
              isExpanded: true,
              decoration: const InputDecoration(
                labelText: 'How would you like to practise?',
                contentPadding: EdgeInsets.symmetric(
                  horizontal: 14,
                  vertical: 10,
                ),
              ),
              items: [
                for (final value in SceneRecallMode.values)
                  DropdownMenuItem(value: value, child: Text(value.label)),
              ],
              onChanged: (value) {
                if (value != null) changeMode(value);
              },
            ),
          ),
          if (scene.visualKind != 'tiles')
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: Center(
                child: SizedBox(
                  height: pictureHeight,
                  width: pictureHeight * scene.imageAspectRatio,
                  child: ClipRRect(
                    borderRadius: BorderRadius.circular(16),
                    child: LayoutBuilder(
                      builder:
                          (context, box) => Stack(
                            children: [
                              Positioned.fill(
                                child: SceneOverview(
                                  scene: scene,
                                  highlight:
                                      selectedId.isEmpty ? null : selectedId,
                                ),
                              ),
                              if (!scene.hasAtlas &&
                                  scene.visualKind == 'image')
                                for (final (index, item) in scene.items.indexed)
                                  Positioned(
                                    left: (item.x * box.maxWidth - 24).clamp(
                                      0,
                                      math.max(0, box.maxWidth - 48),
                                    ),
                                    top: (item.y * box.maxHeight - 24).clamp(
                                      0,
                                      math.max(0, box.maxHeight - 48),
                                    ),
                                    width: 48,
                                    height: 48,
                                    child: Semantics(
                                      label: 'Find item ${index + 1} below',
                                      button: true,
                                      onTap: () => pointTo(item),
                                      child: ExcludeSemantics(
                                        child: IconButton(
                                          key: ValueKey(
                                            'scene-marker-${item.id}',
                                          ),
                                          tooltip: 'Item ${index + 1}',
                                          onPressed: () => pointTo(item),
                                          icon: Container(
                                            width: 28,
                                            height: 28,
                                            alignment: Alignment.center,
                                            decoration: BoxDecoration(
                                              color:
                                                  selectedId == item.id
                                                      ? green
                                                      : Colors.white,
                                              shape: BoxShape.circle,
                                              border: Border.all(
                                                color: green,
                                                width: 1.5,
                                              ),
                                            ),
                                            child: Text(
                                              '${index + 1}',
                                              textScaler: TextScaler.noScaling,
                                              style: TextStyle(
                                                fontSize: 13,
                                                color:
                                                    selectedId == item.id
                                                        ? Colors.white
                                                        : green,
                                                fontWeight: FontWeight.w800,
                                              ),
                                            ),
                                          ),
                                        ),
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
          Expanded(
            child: SingleChildScrollView(
              key: const ValueKey('scene-words-scroll'),
              padding: const EdgeInsets.fromLTRB(20, 12, 20, 28),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(
                    mode.instruction,
                    style: const TextStyle(color: muted, height: 1.5),
                  ),
                  if (scene.visualKind != 'tiles')
                    TextButton.icon(
                      onPressed: _wholePicture,
                      icon: const Icon(Icons.zoom_in),
                      label: const Text('View the whole picture'),
                    ),
                  if (mode != SceneRecallMode.learn)
                    Wrap(
                      spacing: 8,
                      runSpacing: 4,
                      children: [
                        TextButton.icon(
                          onPressed: () => setState(revealed.clear),
                          icon: const Icon(Icons.layers_clear_outlined),
                          label: const Text('Cover all again'),
                        ),
                        if (again.isNotEmpty || retryOnly)
                          FilterChip(
                            label: Text('To revisit (${again.length})'),
                            selected: retryOnly,
                            onSelected: (v) => setState(() => retryOnly = v),
                          ),
                      ],
                    ),
                  _notice(),
                  const SizedBox(height: 12),
                  if (items.isEmpty)
                    const Padding(
                      padding: EdgeInsets.symmetric(vertical: 16),
                      child: Text(
                        'Nothing marked to revisit in this direction. Turn off the filter to see every word.',
                      ),
                    ),
                  for (final item in items) _itemCard(item),
                  _next('Try the conversation', 'Conversation'),
                  const SizedBox(height: 16),
                  const Text(
                    'Pictures, words, and recorded examples stay available offline. Each recall direction keeps its own notes.',
                    style: TextStyle(fontSize: 12, color: muted, height: 1.5),
                  ),
                ],
              ),
            ),
          ),
        ],
      );
    },
  );
  void _wholePicture() => Navigator.of(context).push(
    MaterialPageRoute(
      builder:
          (_) => Scaffold(
            appBar: AppBar(title: Text(scene.title)),
            body: SafeArea(
              child: Column(
                children: [
                  const Padding(
                    padding: EdgeInsets.all(16),
                    child: Text('Pinch to zoom. Drag to look around.'),
                  ),
                  Expanded(
                    child: InteractiveViewer(
                      minScale: 1,
                      maxScale: 5,
                      child: Center(
                        child: AspectRatio(
                          aspectRatio:
                              scene.visualKind == 'map'
                                  ? 1.25
                                  : scene.imageAspectRatio,
                          child: SceneOverview(scene: scene, cacheWidth: 1536),
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
    ),
  );
  Widget _itemCard(VisualSceneItem item) {
    final open = isOpen(item),
        showKorean = open || mode == SceneRecallMode.english,
        showEnglish = open || mode == SceneRecallMode.korean;
    final record = widget.library.record(scene.id, item.id, mode);
    return Padding(
      key: keys[item.id],
      padding: const EdgeInsets.only(bottom: 14),
      child: Surface(
        color: selectedId == item.id ? const Color(0xFFF0F5EB) : Colors.white,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Eyebrow('ITEM ${scene.items.indexOf(item) + 1}'),
            const SizedBox(height: 10),
            if (scene.hasAtlas ||
                item.visual != null ||
                scene.visualKind == 'map') ...[
              SceneItemPicture(scene: scene, item: item),
              const SizedBox(height: 12),
            ],
            if (showKorean) _korean(item.korean, size: 25),
            if (showEnglish)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(
                  item.english,
                  style: const TextStyle(fontSize: 16, height: 1.5),
                ),
              ),
            if (!open)
              Padding(
                padding: const EdgeInsets.only(top: 12),
                child: SizedBox(
                  width: double.infinity,
                  child: OutlinedButton.icon(
                    key: ValueKey('reveal-${item.id}'),
                    onPressed: () => toggle(item),
                    icon: const Icon(Icons.visibility_outlined),
                    label: Text(
                      mode == SceneRecallMode.korean
                          ? 'Reveal Korean'
                          : mode == SceneRecallMode.english
                          ? 'Reveal meaning'
                          : 'Reveal this item',
                    ),
                  ),
                ),
              ),
            if (open) ...[
              if (item.note.isNotEmpty)
                Padding(
                  padding: const EdgeInsets.only(top: 10),
                  child: Text(
                    item.note,
                    style: const TextStyle(
                      fontSize: 12,
                      color: muted,
                      height: 1.6,
                    ),
                  ),
                ),
              _audioButton(
                item.wordAudioAsset,
                '${item.id}-word',
                'Hear the word',
              ),
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 12),
                child: Divider(height: 1),
              ),
              const Eyebrow('Put it to use'),
              const SizedBox(height: 8),
              _korean(item.phraseKorean, size: 19),
              const SizedBox(height: 4),
              Text(
                item.phraseEnglish,
                style: const TextStyle(color: muted, height: 1.5),
              ),
              _audioButton(
                item.phraseAudioAsset,
                '${item.id}-phrase',
                'Hear the sentence',
              ),
              if (mode != SceneRecallMode.learn) ...[
                const SizedBox(height: 14),
                const Text(
                  'Before uncovering, could you recall it?',
                  style: TextStyle(fontSize: 12, color: muted, height: 1.5),
                ),
                const SizedBox(height: 8),
                _ratingButtons(
                  item.id,
                  record,
                  (rating) => widget.library.rate(scene, item, mode, rating),
                ),
                TextButton(
                  onPressed: () => toggle(item),
                  child: const Text('Cover this item'),
                ),
              ],
            ],
          ],
        ),
      ),
    );
  }

  Widget _ratingButtons(
    String token,
    SceneRecallRecord? record,
    Future<void> Function(SceneRecallRating) rate,
  ) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Wrap(
        spacing: 8,
        runSpacing: 8,
        children: [
          OutlinedButton(
            key: ValueKey('revisit-$token'),
            onPressed:
                savingId.isNotEmpty
                    ? null
                    : () => save(token, () => rate(SceneRecallRating.again)),
            child: const Text('Revisit'),
          ),
          FilledButton(
            key: ValueKey('recalled-$token'),
            onPressed:
                savingId.isNotEmpty
                    ? null
                    : () => save(token, () => rate(SceneRecallRating.recalled)),
            child: const Text('Recalled'),
          ),
        ],
      ),
      if (record != null)
        Padding(
          padding: const EdgeInsets.only(top: 8),
          child: Text(
            record.rating == SceneRecallRating.recalled
                ? 'Saved: recalled.'
                : 'Saved: revisit.',
            style: const TextStyle(fontSize: 12, color: green),
          ),
        ),
    ],
  );
  Widget _audioButton(String asset, String token, String label) =>
      TextButton.icon(
        key: ValueKey('audio-$token'),
        onPressed: playingId.isNotEmpty ? null : () => play(asset, token),
        icon: Icon(
          playingId == token
              ? Icons.graphic_eq_rounded
              : Icons.volume_up_outlined,
        ),
        label: Text(playingId == token ? 'Playing…' : label),
      );
  Widget _korean(String text, {double size = 23}) => Text(
    text,
    locale: const Locale('ko'),
    style: TextStyle(
      fontFamily: 'NotoSansKR',
      fontSize: size,
      fontWeight: FontWeight.w600,
      height: 1.6,
    ),
  );
}
