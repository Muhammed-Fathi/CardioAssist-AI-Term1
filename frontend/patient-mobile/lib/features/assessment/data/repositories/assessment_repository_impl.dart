import '../../../../core/errors/api_exception.dart';
import '../../../../core/network/api_client.dart';
import '../../../../core/network/idempotency.dart';
import '../../../../core/storage/local_json_store.dart';
import '../../domain/entities/health_entry.dart';
import '../../domain/repositories/assessment_repository.dart';
import '../models/health_entry_model.dart';

class AssessmentRepositoryImpl implements AssessmentRepository {
  static const _panel = {
    'contract_version': 'v1',
    'panel_id': 'da_a2_resting_v1',
    'panel_version': '1.0.0',
  };

  final ApiClient apiClient;
  final LocalJsonStore store;

  AssessmentRepositoryImpl(this.apiClient, this.store);

  String _key(String userId) => 'health_entry_$userId';

  @override
  Future<HealthEntry> loadLocalEntry(String userId) async {
    final saved = await store.read(_key(userId));
    try {
      final server = await apiClient.get('/v1/me/health-profile');
      final inputs = server['inputs'];
      if (inputs is Map) {
        for (final field in ['age', 'sex', 'cp', 'trestbps', 'restecg']) {
          if (inputs[field] != null) saved[field] = inputs[field];
        }
      }
    } on ApiException {
      // No profile yet, or offline: keep the local copy.
    }
    return HealthEntryModel.fromLocalJson(saved);
  }

  @override
  Future<void> saveLocalEntry(String userId, HealthEntry entry) =>
      store.write(_key(userId), HealthEntryModel.toLocalJson(entry));

  @override
  Future<String> saveHealthProfile(HealthEntry entry) async {
    final response = await apiClient.patch(
      '/v1/me/health-profile',
      body: {..._panel, ...HealthEntryModel.toPanel(entry)},
      extraHeaders: idempotencyHeader('profile'),
    );
    final id = response['health_profile_id']?.toString();
    if (id == null) {
      throw const ApiException(message: 'Health profile ID was not returned.');
    }
    return id;
  }

  @override
  Future<void> submitAssessment({
    required String assignmentId,
    required String healthProfileId,
    required HealthEntry entry,
    required List<String> documentIds,
  }) async {
    await apiClient.post(
      '/v1/assessments',
      body: {
        ..._panel,
        'assignment_id': assignmentId,
        'health_profile_id': healthProfileId,
        'input_mode': 'manual',
                'attached_document_ids': documentIds,
                'panel_input': {
          ...HealthEntryModel.toPanel(entry),
          'missing_reasons': {
            if (entry.bloodPressure == null) 'trestbps': 'not_provided',
            if (entry.restingEcg == null) 'restecg': 'not_provided',
          },
        },
      },
      extraHeaders: idempotencyHeader('assessment'),
    );
  }
}
