import '../entities/doctor_message.dart';

abstract class DoctorMessageRepository {
  Future<List<DoctorMessage>> getMessages();
}
