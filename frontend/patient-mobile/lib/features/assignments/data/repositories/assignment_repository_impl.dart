import '../../../../core/network/api_client.dart';
import '../../../../core/network/json_list.dart';
import '../../domain/entities/assignment.dart';
import '../../domain/repositories/assignment_repository.dart';
import '../models/assignment_model.dart';

class AssignmentRepositoryImpl implements AssignmentRepository {
  final ApiClient apiClient;

  AssignmentRepositoryImpl(this.apiClient);

  @override
  Future<List<Assignment>> getAssignments() async {
    final response = await apiClient.get('/v1/me/assignments');
    return jsonList(response['assignments'], AssignmentModel.fromJson);
  }
}
