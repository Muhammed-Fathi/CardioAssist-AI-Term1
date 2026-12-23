import '../../../profile/domain/entities/patient_details.dart';
import '../../../profile/domain/repositories/patient_details_repository.dart';
import '../entities/registration.dart';
import '../repositories/auth_repository.dart';

class RegisterUseCase {
  final AuthRepository auth;
  final PatientDetailsRepository details;

  RegisterUseCase(this.auth, this.details);

  Future<void> call(
    Registration registration, {
    required String fullName,
    required String phone,
    required String idempotencyKey,
  }) async {
    final userId =
        await auth.register(registration, idempotencyKey: idempotencyKey);
    if (userId.isEmpty) return;

    try {
      await details.save(
        userId,
        PatientDetails(
            fullName: fullName, phone: phone, email: registration.email),
      );
    } catch (_) {
      // The account already exists, so a local storage problem
      // must not be reported as a failed registration.
    }
  }
}
