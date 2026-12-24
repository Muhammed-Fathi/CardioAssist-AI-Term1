import '../../../../core/network/api_client.dart';
import '../models/account_model.dart';
import '../models/auth_session_model.dart';
import '../models/register_request_model.dart';
import '../../../../core/storage/token_storage.dart';

class AuthRemoteDataSource {
  final ApiClient apiClient;

  AuthRemoteDataSource(this.apiClient);

  Future<AuthSessionModel> login(String email, String password) async {
    final response = await apiClient.post(
      '/v1/auth/login',
      body: {'email': email.trim(), 'password': password},
      requiresAuth: false,
    );
    return AuthSessionModel.fromJson(response);
  }

  Future<AccountModel> currentAccount() async =>
      AccountModel.fromJson(await apiClient.get('/v1/auth/me'));

  Future<void> logout() async {
    await apiClient.post('/v1/auth/logout');
  }

  Future<String> register(
    RegisterRequestModel request,
    String idempotencyKey,
  ) async {
    final response = await apiClient.post(
      '/v1/patients/register',
      body: request.toJson(),
      extraHeaders: {'Idempotency-Key': idempotencyKey},
      requiresAuth: false,
    );
    return response['user_id']?.toString() ?? '';
  }

    Future<void> refresh() async {
    final response = await apiClient.post('/v1/auth/refresh');
    await TokenStorage.saveToken(
        response['session_token'].toString(), remember: true);
  }
}
