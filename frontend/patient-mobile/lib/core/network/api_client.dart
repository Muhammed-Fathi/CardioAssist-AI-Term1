import 'dart:convert';

import 'package:http/http.dart' as http;

import '../errors/api_exception.dart';
import '../storage/token_storage.dart';
import 'api_config.dart';

class ApiClient {
  final http.Client _client;

  /// Called once the server rejects the current session.
  void Function()? onSessionExpired;

  ApiClient({http.Client? client}) : _client = client ?? http.Client();

  Future<Map<String, dynamic>> get(String endpoint, {bool requiresAuth = true}) =>
      _send('GET', endpoint, requiresAuth: requiresAuth);

  Future<Map<String, dynamic>> post(
    String endpoint, {
    Map<String, dynamic>? body,
    Map<String, String>? extraHeaders,
    bool requiresAuth = true,
  }) =>
      _send('POST', endpoint,
          body: body ?? <String, dynamic>{},
          extraHeaders: extraHeaders,
          requiresAuth: requiresAuth);

  Future<Map<String, dynamic>> patch(
    String endpoint, {
    Map<String, dynamic>? body,
    Map<String, String>? extraHeaders,
    bool requiresAuth = true,
  }) =>
      _send('PATCH', endpoint,
          body: body ?? <String, dynamic>{},
          extraHeaders: extraHeaders,
          requiresAuth: requiresAuth);

  Future<Map<String, dynamic>> _send(
    String method,
    String endpoint, {
    Map<String, dynamic>? body,
    Map<String, String>? extraHeaders,
    required bool requiresAuth,
  }) async {
    final request = http.Request(method, Uri.parse('${ApiConfig.baseUrl}$endpoint'));
    request.headers['Accept'] = 'application/json';
    request.headers.addAll(extraHeaders ?? const {});

    if (requiresAuth) {
      final token = await TokenStorage.getToken();
      if (token == null || token.isEmpty) {
        onSessionExpired?.call();
        throw const ApiException(
            message: 'Session expired.', code: 'invalid_session', statusCode: 401);
      }
      request.headers['Authorization'] = 'Bearer $token';
    }

    if (body != null) {
      request.headers['Content-Type'] = 'application/json';
      request.body = jsonEncode(body);
    }

    final http.Response response;
    try {
      final streamed = await _client.send(request).timeout(ApiConfig.timeout);
      response = await http.Response.fromStream(streamed).timeout(ApiConfig.timeout);
    } catch (_) {
      throw const ApiException(
          message: 'Unable to connect to the server.', code: 'network');
    }

    dynamic decoded;
    try {
      decoded = jsonDecode(utf8.decode(response.bodyBytes));
    } catch (_) {
      decoded = null;
    }

    if (response.statusCode < 200 || response.statusCode >= 300) {
      // Backend error shape: {"error": {"code": "...", "message": "..."}}
      final error = decoded is Map ? decoded['error'] : null;
      final code = error is Map ? error['code']?.toString() : null;
      final message = error is Map ? error['message']?.toString() : null;

      if (requiresAuth && response.statusCode == 401) {
        await TokenStorage.deleteToken();
        onSessionExpired?.call();
      }

      throw ApiException(
        message: message ?? 'Request failed. Please try again.',
        code: code,
        statusCode: response.statusCode,
      );
    }

    if (decoded is Map<String, dynamic>) return decoded;

    throw const ApiException(message: 'Unexpected server response format.');
  }
}
