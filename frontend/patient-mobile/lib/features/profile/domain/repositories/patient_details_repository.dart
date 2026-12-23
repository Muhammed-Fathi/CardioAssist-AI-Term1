import '../entities/patient_details.dart';

abstract class PatientDetailsRepository {
  Future<PatientDetails> load(String userId);

  Future<void> save(String userId, PatientDetails details);

  Future<void> saveEmail(String userId, String email);
}
