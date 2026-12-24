import '../../../../core/storage/token_storage.dart';
import '../../domain/entities/account.dart';
import '../../domain/entities/auth_session.dart';
import '../../domain/entities/registration.dart';
import '../../domain/repositories/auth_repository.dart';
import '../datasources/auth_remote_data_source.dart';
import '../models/register_request_model.dart';

class AuthRepositoryImpl implements AuthRepository {
  final AuthRemoteDataSource remote;

  AuthRepositoryImpl(this.remote);

  @override
  Future<void> refresh() => remote.refresh();

  @override
  Future<AuthSession> login({required String email, required String password}) =>
      remote.login(email, password);

  @override
  Future<void> saveSession(AuthSession session, {required bool remember}) =>
      TokenStorage.saveToken(session.sessionToken, remember: remember);

  @override
  Future<bool> hasSavedSession() async =>
      (await TokenStorage.getToken())?.isNotEmpty ?? false;

  @override
  Future<Account> currentAccount() => remote.currentAccount();

  @override
  Future<void> logout() async {
    try {
      await remote.logout();
    } finally {
      await TokenStorage.deleteToken();
    }
  }

  @override
  Future<String> register(
    Registration registration, {
    required String idempotencyKey,
  }) =>
      remote.register(RegisterRequestModel(registration), idempotencyKey);
}
