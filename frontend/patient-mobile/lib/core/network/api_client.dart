import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';

import '../errors/api_exception.dart';
import '../storage/token_storage.dart';
import 'api_config.dart';

class ApiClient {
  final http.Client _client;
  
  void Function()? onSessionExpired;

  ApiClient({http.Client? client}) : _client = client ?? http.Client();

  Future<Map<String, dynamic>> get(String endpoint, {bool requiresAuth = true}) =>
      _json('GET', endpoint, requiresAuth: requiresAuth);

  Future<Map<String, dynamic>> post(
    String endpoint, {
    Map<String, dynamic>? body,
    Map<String, String>? extraHeaders,
    bool requiresAuth = true,
  }) =>
      _json('POST', endpoint,
          body: body ?? <String, dynamic>{},
          extraHeaders: extraHeaders,
          requiresAuth: requiresAuth);

  Future<Map<String, dynamic>> patch(
    String endpoint, {
    Map<String, dynamic>? body,
    Map<String, String>? extraHeaders,
    bool requiresAuth = true,
  }) =>
      _json('PATCH', endpoint,
          body: body ?? <String, dynamic>{},
          extraHeaders: extraHeaders,
          requiresAuth: requiresAuth);

  Future<Map<String, dynamic>> delete(String endpoint) =>
    _json('DELETE', endpoint, requiresAuth: true);

  Future<Map<String, dynamic>> upload(
    String endpoint, {
    required Map<String, String> fields,
    required String filePath,
    required String fileName,
    required String mediaType,
    Map<String, String>? extraHeaders,
  }) async {
    final request = http.MultipartRequest(
        'POST', Uri.parse('${ApiConfig.baseUrl}$endpoint'));
    request.fields.addAll(fields);
    request.files.add(await http.MultipartFile.fromPath(
      'file',
      filePath,
      filename: fileName,
      contentType: MediaType.parse(mediaType),
    ));
    request.headers.addAll(extraHeaders ?? const {});
    return _send(request, requiresAuth: true);
  }

  Future<Map<String, dynamic>> _json(
    String method,
    String endpoint, {
    Map<String, dynamic>? body,
    Map<String, String>? extraHeaders,
    required bool requiresAuth,
  }) {
    final request =
        http.Request(method, Uri.parse('${ApiConfig.baseUrl}$endpoint'));
    request.headers.addAll(extraHeaders ?? const {});
    if (body != null) {
      request.headers['Content-Type'] = 'application/json';
      request.body = jsonEncode(body);
    }
    return _send(request, requiresAuth: requiresAuth);
  }

  Future<Map<String, dynamic>> _send(
    http.BaseRequest request, {
    required bool requiresAuth,
  })
   async {
    request.headers['Accept'] = 'application/json';

    if (requiresAuth) {
      final token = await TokenStorage.getToken();
      if (token == null || token.isEmpty) {
        onSessionExpired?.call();
        throw const ApiException(
            message: 'Session expired.',
            code: 'invalid_session',
            statusCode: 401);
      }
      request.headers['Authorization'] = 'Bearer $token';
    }

    final http.Response response;
    try {
      final streamed = await _client.send(request).timeout(ApiConfig.timeout);
      response =
          await http.Response.fromStream(streamed).timeout(ApiConfig.timeout);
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

      final error = decoded is Map ? decoded['error'] : null;
      final code = error is Map ? error['code']?.toString() : null;
      final message = error is Map ? error['message']?.toString() : null;

      if (requiresAuth &&
          response.statusCode == 401 &&
          (code == 'invalid_session' || code == 'authentication_required')) {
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
    Future<http.Response> download(String endpoint) async {
    final token = await TokenStorage.getToken();
    final http.Response response;
    try {
      response = await _client.get(
        Uri.parse('${ApiConfig.baseUrl}$endpoint'),
        headers: {'Authorization': 'Bearer $token'},
      ).timeout(ApiConfig.timeout);
    } catch (_) {
      throw const ApiException(
          message: 'Unable to connect to the server.', code: 'network');
    }
    if (response.statusCode != 200) {
      throw ApiException(
          message: 'Download failed.', statusCode: response.statusCode);
    }
    return response;
  }
}
