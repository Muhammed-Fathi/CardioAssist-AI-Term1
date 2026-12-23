import 'dart:convert';

import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Device-only storage for data the backend does not accept.
class LocalJsonStore {
  static const FlutterSecureStorage _storage = FlutterSecureStorage();

  Future<Map<String, dynamic>> read(String key) async {
    final raw = await _storage.read(key: key);
    if (raw == null) return {};
    try {
      return Map<String, dynamic>.from(jsonDecode(raw) as Map);
    } catch (_) {
      return {};
    }
  }

  Future<void> write(String key, Map<String, dynamic> value) =>
      _storage.write(key: key, value: jsonEncode(value));
}
