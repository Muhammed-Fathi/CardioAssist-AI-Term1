import '../../../../core/network/api_client.dart';
import '../../../../core/network/json_list.dart';
import '../../domain/entities/doctor_message.dart';
import '../../domain/repositories/doctor_message_repository.dart';
import '../models/doctor_message_model.dart';

class DoctorMessageRepositoryImpl implements DoctorMessageRepository {
  final ApiClient apiClient;

  DoctorMessageRepositoryImpl(this.apiClient);

  @override
  Future<List<DoctorMessage>> getMessages() async {
    final response = await apiClient.get('/v1/me/messages');
    return jsonList(response['items'], DoctorMessageModel.fromJson);
  }
}
