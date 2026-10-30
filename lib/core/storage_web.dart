import 'package:shared_preferences/shared_preferences.dart';

// Local browser preview only. The Android build uses atomic private files.
class LocalStore {
  Future<String?> read(String name) async =>
      (await SharedPreferences.getInstance()).getString('teum.$name');
  Future<void> write(String name, String data) async {
    final ok = await (await SharedPreferences.getInstance()).setString(
      'teum.$name',
      data,
    );
    if (!ok) throw StateError('Could not save locally.');
  }
}
