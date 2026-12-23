import '../../../../core/network/api_client.dart';
import '../../../../core/network/json_list.dart';
import '../../domain/entities/assessment_record.dart';
import '../../domain/repositories/assessment_record_repository.dart';
import '../models/assessment_record_model.dart';

class AssessmentRecordRepositoryImpl implements AssessmentRecordRepository {
  final ApiClient apiClient;

  AssessmentRecordRepositoryImpl(this.apiClient);

  @override
  Future<List<AssessmentRecord>> getHistory() async {
    final response = await apiClient.get('/v1/me/assessments');
    return jsonList(response['items'], AssessmentRecordModel.fromJson);
  }
}
