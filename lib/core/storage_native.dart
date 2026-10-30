import 'dart:io';
import 'package:path_provider/path_provider.dart';

class LocalStore {
  Future<void> _writes = Future<void>.value();
  Future<File> _file(String name) async {
    final dir = await getApplicationSupportDirectory();
    await dir.create(recursive: true);
    return File('${dir.path}/$name.json');
  }

  Future<String?> read(String name) async {
    final file = await _file(name);
    return await file.exists() ? file.readAsString() : null;
  }

  Future<void> write(String name, String data) {
    final job = _writes.then((_) => _writeAtomic(name, data));
    _writes = job.catchError((Object _) {});
    return job;
  }

  Future<void> _writeAtomic(String name, String data) async {
    final file = await _file(name);
    final pending = File('${file.path}.pending');
    await pending.writeAsString(data, flush: true);
    await pending.rename(file.path);
  }
}
