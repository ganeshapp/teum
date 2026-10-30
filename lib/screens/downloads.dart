import 'package:flutter/material.dart';
import '../core/audio.dart';
import '../core/packs.dart';
import '../ui/design.dart';

Future<bool> openDownloads(
  BuildContext context,
  OfflineAudio audio, {
  String? requestedPack,
}) async =>
    await Navigator.push<bool>(
      context,
      MaterialPageRoute(
        builder:
            (_) => DownloadsScreen(audio: audio, requestedPack: requestedPack),
      ),
    ) ??
    false;

class DownloadsScreen extends StatefulWidget {
  final OfflineAudio audio;
  final String? requestedPack;
  const DownloadsScreen({super.key, required this.audio, this.requestedPack});
  @override
  State<DownloadsScreen> createState() => _DownloadsScreenState();
}

class _DownloadsScreenState extends State<DownloadsScreen> {
  bool loading = true;
  String loadError = '';
  @override
  void initState() {
    super.initState();
    load();
  }

  Future<void> load() async {
    try {
      await widget.audio.packs.initialize();
      await widget.audio.refreshStorage();
    } catch (_) {
      loadError = 'Couldn’t open your downloads. Please reopen the app.';
    }
    if (mounted) setState(() => loading = false);
  }

  Future<void> remove(AssetPack pack) async {
    final accepted = await showDialog<bool>(
      context: context,
      builder:
          (ctx) => AlertDialog(
            title: const Text('Make a little space?'),
            content: Text(
              'Remove “${pack.title}” and temporary playback files from this phone?\n\nYour progress, saved sentences, and reading stay. You can download the audio again anytime.${widget.audio.active ? '\n\nThis will stop the current lesson.' : ''}',
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(ctx, false),
                child: const Text('Keep it'),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(ctx, true),
                child: const Text('Remove audio'),
              ),
            ],
          ),
    );
    if (accepted != true) return;
    try {
      await widget.audio.removePack(pack.id);
    } catch (_) {
      if (mounted) {
        toast(context, 'Couldn’t remove this download. Please try again.');
      }
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text('Your audio shelf'),
      actions: [
        ListenableBuilder(
          listenable: widget.audio.packs,
          builder:
              (context, _) => IconButton(
                tooltip: 'Check for new packs',
                onPressed:
                    widget.audio.packs.refreshing || loading
                        ? null
                        : widget.audio.packs.refreshCatalog,
                icon: const Icon(Icons.refresh_rounded),
              ),
        ),
      ],
    ),
    body: SafeArea(
      child: ListenableBuilder(
        listenable: widget.audio,
        builder: (context, _) {
          final a = widget.audio, store = a.packs;
          final ordered = [...store.catalog]..sort((x, y) {
            if (x.id == widget.requestedPack) return -1;
            if (y.id == widget.requestedPack) return 1;
            return x.kind.compareTo(y.kind);
          });
          final locked = a.preparing || a.managingStorage;
          return PageBody(
            children: [
              const PageHeading(
                'Take a little Korean with you.',
                'Download once. Listen anywhere. Make space whenever you like.',
              ),
              Surface(
                color: mint,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Eyebrow('ON THIS PHONE'),
                    const SizedBox(height: 10),
                    Text(
                      storageSize(store.installedBytes + a.cacheSize),
                      style: const TextStyle(
                        fontSize: 36,
                        fontWeight: FontWeight.w800,
                        letterSpacing: -1,
                      ),
                    ),
                    Text(
                      '${storageSize(store.installedBytes)} downloaded · ${storageSize(a.cacheSize)} temporary audio',
                      style: const TextStyle(color: green, fontSize: 12),
                    ),
                    const SizedBox(height: 12),
                    const Text(
                      'Reading and your first guided lesson are always in the app. Removing downloads keeps your learning progress.',
                      style: TextStyle(color: green, height: 1.6),
                    ),
                  ],
                ),
              ),
              if (loading)
                const Padding(
                  padding: EdgeInsets.all(24),
                  child: Center(child: CircularProgressIndicator()),
                ),
              if (loadError.isNotEmpty) Text(loadError),
              if (store.error.isNotEmpty)
                Padding(
                  padding: const EdgeInsets.only(top: 16),
                  child: Surface(color: peach, child: Text(store.error)),
                ),
              if (store.refreshing)
                const Padding(
                  padding: EdgeInsets.only(top: 16),
                  child: LinearProgressIndicator(),
                ),
              if (locked)
                const Padding(
                  padding: EdgeInsets.only(top: 16),
                  child: Text(
                    'Finish or cancel audio preparation before changing downloads.',
                    style: TextStyle(color: muted),
                  ),
                ),
              const SectionHeading('Small packs. Plenty to practise.'),
              for (final pack in ordered)
                Padding(
                  padding: const EdgeInsets.only(bottom: 16),
                  child: _pack(pack, locked),
                ),
              if (!loading && a.cacheSize > 0) ...[
                const SectionHeading('A little housekeeping'),
                Surface(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'Temporary playback audio',
                        style: TextStyle(fontWeight: FontWeight.w700),
                      ),
                      const SizedBox(height: 8),
                      const Text(
                        'Teum prepares one continuous track so Bluetooth stays connected. Clear it when you’re done; your downloaded packs stay. This stops playback.',
                        style: TextStyle(color: muted, height: 1.6),
                      ),
                      const SizedBox(height: 12),
                      OutlinedButton.icon(
                        onPressed:
                            locked
                                ? null
                                : () async {
                                  try {
                                    await a.clearAudioCache();
                                  } catch (_) {
                                    if (context.mounted) {
                                      toast(
                                        context,
                                        'Couldn’t clear temporary files. Please try again.',
                                      );
                                    }
                                  }
                                },
                        icon: const Icon(Icons.cleaning_services_outlined),
                        label: Text('Clear ${storageSize(a.cacheSize)}'),
                      ),
                    ],
                  ),
                ),
              ],
              const SizedBox(height: 16),
              const Text(
                'Downloads come from teum-assets on GitHub. No account needed. Internet is used only when you download or check for new packs. Keep Teum open until a download finishes.',
                style: TextStyle(color: muted, fontSize: 11, height: 1.8),
              ),
              const SizedBox(height: 20),
            ],
          );
        },
      ),
    ),
  );

  Widget _pack(AssetPack pack, bool locked) {
    final store = widget.audio.packs;
    final installed = store.installed[pack.id],
        current = store.isInstalled(pack),
        downloading = store.busyId == pack.id;
    return Surface(
      color: pack.isVoice ? lilac : Colors.white,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(
                pack.isVoice
                    ? Icons.record_voice_over_outlined
                    : Icons.headphones_rounded,
                color: green,
              ),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  pack.isVoice
                      ? 'OPTIONAL VOICES'
                      : '${pack.lessons.length} GUIDED LESSONS · VOICE A',
                  style: const TextStyle(
                    fontSize: 10,
                    fontWeight: FontWeight.w800,
                    color: muted,
                    letterSpacing: .7,
                  ),
                ),
              ),
              if (current) const Icon(Icons.offline_pin_rounded, color: green),
            ],
          ),
          const SizedBox(height: 12),
          Text(
            pack.title,
            style: const TextStyle(fontSize: 21, fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 8),
          Text(
            pack.description,
            style: const TextStyle(color: muted, height: 1.6),
          ),
          if (pack.isVoice) ...[
            const SizedBox(height: 8),
            const Text(
              'Prepared lesson packs work without this. Add it for word pronunciation, pasted text, custom lessons, and both voices.',
              style: TextStyle(color: muted, fontSize: 12, height: 1.6),
            ),
          ],
          const SizedBox(height: 12),
          Text(
            current
                ? '${storageSize(pack.installedBytes)} on your phone · ready offline'
                : '${storageSize(pack.downloadBytes)} download · ${storageSize(pack.installedBytes)} on your phone',
            style: const TextStyle(
              fontSize: 12,
              color: green,
              fontWeight: FontWeight.w600,
            ),
          ),
          if (downloading) ...[
            const SizedBox(height: 16),
            LinearProgressIndicator(
              value:
                  store.stage == 'Downloading' && store.total > 0
                      ? store.received / store.total
                      : null,
              color: green,
              backgroundColor: mint,
            ),
            const SizedBox(height: 10),
            Text(
              '${store.stage} · ${storageSize(store.received)} of ${storageSize(store.total)}',
              style: const TextStyle(fontSize: 12),
            ),
            TextButton(
              onPressed:
                  store.stage == 'Cancelling' ? null : store.cancelDownload,
              child: const Text('Cancel download'),
            ),
          ] else ...[
            const SizedBox(height: 16),
            Wrap(
              spacing: 10,
              runSpacing: 8,
              children: [
                if (!current)
                  FilledButton.icon(
                    onPressed:
                        store.busy || locked
                            ? null
                            : () async {
                              final ok = await store.download(pack);
                              if (ok && mounted) {
                                toast(
                                  context,
                                  'Ready for a little Korean, even offline.',
                                );
                              }
                            },
                    icon: const Icon(Icons.download_rounded),
                    label: Text(
                      installed == null ? 'Download pack' : 'Update pack',
                    ),
                  ),
                if (current && widget.requestedPack == pack.id)
                  FilledButton.icon(
                    onPressed: () => Navigator.pop(context, true),
                    icon: const Icon(Icons.play_arrow_rounded),
                    label: const Text('Continue'),
                  ),
                if (installed != null)
                  TextButton.icon(
                    onPressed:
                        store.busy || locked ? null : () => remove(installed),
                    icon: const Icon(Icons.delete_outline_rounded, size: 19),
                    label: const Text('Remove download'),
                  ),
              ],
            ),
          ],
        ],
      ),
    );
  }
}
