import 'package:flutter/foundation.dart';
import 'pack_manifest.dart';

class PackStore extends ChangeNotifier {
  PackStore({
    String? catalogUrl,
    String? directoryName,
    Future<String> Function()? catalogProvider,
    Future<List<AssetPack>> Function()? bundledCatalog,
  });
  String root = '';
  List<AssetPack> catalog = [];
  Map<String, AssetPack> installed = {};
  String busyId = '', stage = '', error = '';
  int received = 0, total = 0;
  bool refreshing = false;
  bool get busy => false;
  bool get hasVoice => false;
  int get installedBytes => 0;
  bool isInstalled(AssetPack pack) => false;
  Future<void> initialize() async {}
  Future<void> refreshCatalog() async {}
  Future<bool> download(AssetPack pack) async => false;
  void cancelDownload() {}
  Future<void> remove(String id) async {}
}
