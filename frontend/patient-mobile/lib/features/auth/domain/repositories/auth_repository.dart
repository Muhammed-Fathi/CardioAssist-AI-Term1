import '../entities/account.dart';
import '../entities/auth_session.dart';
import '../entities/registration.dart';

abstract class AuthRepository {
  Future<AuthSession> login({required String email, required String password});

  Future<void> saveSession(AuthSession session, {required bool remember});

  Future<bool> hasSavedSession();

  Future<Account> currentAccount();

  Future<void> logout();

  Future<void> refresh();

  /// Returns the new user id.
  Future<String> register(
    Registration registration, {
    required String idempotencyKey,
  });
}
