import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// "Remember me" on: the token is written to secure storage.
/// Off: it lives in memory only and is gone when the app is closed.
class TokenStorage {
  static const FlutterSecureStorage _storage = FlutterSecureStorage();
  static const String _tokenKey = 'cardioassist_session_token';

  static String? _memoryToken;

  static Future<void> saveToken(String token, {required bool remember}) async {
    _memoryToken = token;
    if (remember) {
      await _storage.write(key: _tokenKey, value: token);
    } else {
      await _storage.delete(key: _tokenKey);
    }
  }

  static Future<String?> getToken() async =>
      _memoryToken ?? await _storage.read(key: _tokenKey);

  static Future<void> deleteToken() async {
    _memoryToken = null;
    await _storage.delete(key: _tokenKey);
  }
}
