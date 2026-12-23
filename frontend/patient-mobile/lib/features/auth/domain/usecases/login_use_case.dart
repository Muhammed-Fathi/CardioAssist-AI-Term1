import '../../../../core/errors/api_exception.dart';
import '../../../profile/domain/repositories/patient_details_repository.dart';
import '../repositories/auth_repository.dart';

class LoginUseCase {
  final AuthRepository auth;
  final PatientDetailsRepository details;

  LoginUseCase(this.auth, this.details);

  Future<void> call({
    required String email,
    required String password,
    required bool remember,
  }) async {
    final session = await auth.login(email: email, password: password);

    if (session.role.toLowerCase() != 'patient') {
      throw const ApiException(
          message: 'This app is for patients only.', code: 'not_patient');
    }

    await auth.saveSession(session, remember: remember);
    try {
      await details.saveEmail(session.userId, email.trim());
    } catch (_) {
      // Only used to show the email on the profile.
    }
  }
}
