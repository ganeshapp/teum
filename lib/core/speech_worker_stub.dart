import 'packs.dart';

class SpeechWorker {
  SpeechWorker({required PackStore packs});
  Future<void> initialize() async =>
      throw UnsupportedError('Use the Android app for offline speech.');
  Future<String> clip(
    String text,
    String language, {
    int speaker = 0,
    double speed = .9,
  }) async => throw UnsupportedError('Offline speech requires the app.');
  Future<Map<String, dynamic>> assemble(
    List<Map<String, dynamic>> steps,
    String name,
  ) async => throw UnsupportedError('Offline speech requires the app.');
  Future<void> cleanupTracks(String keep) async {}
  Future<void> releasePreview(String path) async {}
  bool hasRecording(
    String text,
    String language, {
    int speaker = 0,
    double speed = .9,
  }) => false;
  void requireClips(List<Map<String, dynamic>> requests) {}
  Future<void> clearCache() async {}
  Future<int> cacheBytes() async => 0;
  Future<void> unloadVoice() async {}
  void beginPreparation() {}
  Future<void> endPreparation() async {}
  void dispose() {}
}
