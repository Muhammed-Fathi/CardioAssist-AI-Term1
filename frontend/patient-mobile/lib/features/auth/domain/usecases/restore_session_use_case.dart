import '../repositories/auth_repository.dart';

/// True when a remembered session is still accepted by the server.
class RestoreSessionUseCase {
  final AuthRepository repository;

  RestoreSessionUseCase(this.repository);

  Future<bool> call() async {
    try {
      if (!await repository.hasSavedSession()) return false;
      return (await repository.currentAccount()).isPatient;
    } catch (_) {
      return false;
    }
  }
}
