import '../repositories/auth_repository.dart';

/// True when a remembered session is still accepted by the server.
class RestoreSessionUseCase {
  final AuthRepository repository;

  RestoreSessionUseCase(this.repository);

  Future<bool> call() async {
    try {
      if (!await repository.hasSavedSession()) return false;
           if (!(await repository.currentAccount()).isPatient) return false;
      try {
        await repository.refresh();
      } catch (_) {
        // The current session is still usable.
      }
      return true;
    } catch (_) {
      return false;
    }
  }
}
