import '../../../../core/storage/local_json_store.dart';
import '../../domain/entities/patient_details.dart';
import '../../domain/repositories/patient_details_repository.dart';
import '../models/patient_details_model.dart';

class PatientDetailsRepositoryImpl implements PatientDetailsRepository {
  final LocalJsonStore store;

  PatientDetailsRepositoryImpl(this.store);

  String _key(String userId) => 'patient_details_$userId';

  @override
  Future<PatientDetails> load(String userId) async =>
      PatientDetailsModel.fromJson(await store.read(_key(userId)));

  @override
  Future<void> save(String userId, PatientDetails details) => store.write(
        _key(userId),
        PatientDetailsModel(
          fullName: details.fullName,
          phone: details.phone,
          email: details.email,
        ).toJson(),
      );

  @override
  Future<void> saveEmail(String userId, String email) async {
    final old = await load(userId);
    await save(
      userId,
      PatientDetails(fullName: old.fullName, phone: old.phone, email: email),
    );
  }
}
