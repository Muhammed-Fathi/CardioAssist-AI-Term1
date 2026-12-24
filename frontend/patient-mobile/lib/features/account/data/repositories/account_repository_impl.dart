import '../../../../core/network/api_client.dart';
import '../../../../core/network/idempotency.dart';
import '../../../../core/network/json_list.dart';
import '../../domain/repositories/account_repository.dart';

class AccountRepositoryImpl implements AccountRepository {
  final ApiClient api;

  AccountRepositoryImpl(this.api);

  static const _reason = {
    'contract_version': 'v1',
    'reason_code': 'PATIENT_REQUEST',
  };

  @override
  Future<void> changePassword(String current, String next) async {
    await api.post('/v1/me/password',
        body: {'current_password': current, 'new_password': next});
  }

  @override
  Future<List<UserSession>> sessions() async {
    final response = await api.get('/v1/me/sessions');
    final active = (response['sessions'] as List? ?? const [])
        .where((s) => s is Map && s['active'] == true)
        .toList();
    return jsonList(
      active,
      (j) => UserSession(j['session_id'].toString(),
          j['created_at'].toString(), j['current'] == true),
    );
  }

  @override
  Future<void> revokeSession(String id) async {
    await api.delete('/v1/me/sessions/$id');
  }

  @override
  Future<void> linkDoctor(String accessCode, String identifier) async {
    await api.post(
      '/v1/patients/link',
      body: {
        'contract_version': 'v1',
        'access_code': accessCode,
        'identifier': identifier,
        'accept_linking': true,
      },
      extraHeaders: idempotencyHeader('link'),
    );
  }

  @override
  Future<void> revokeDoctor(String assignmentId) async {
    await api.post(
      '/v1/me/assignments/$assignmentId/revoke',
      body: _reason,
      extraHeaders: idempotencyHeader('revoke'),
    );
  }

  @override
  Future<void> revokeConsent() async {
    await api.post(
      '/v1/me/consent/synthetic-demo/revoke',
      body: _reason,
      extraHeaders: idempotencyHeader('consent'),
    );
  }

  @override
  Future<List<TimelineEntry>> timeline() async {
    final response = await api.get('/v1/me/history');
    return jsonList(
      response['items'],
      (j) => TimelineEntry(j['kind']?.toString() ?? '',
          j['created_at']?.toString() ?? '', j['status']?.toString() ?? ''),
    );
  }

  @override
  Future<List<String>> reading(String assessmentId, String language) async {
    final r = await api.get(
        '/v1/me/assessments/$assessmentId/scientific-read?language=$language');
    final status = r['status'];
    final assessment = r['assessment'];
    final review = assessment is Map ? assessment['review'] : null;
    final source = r['source'];
    return [
      if (status is Map) status['text'],
      if (status is Map) status['inference_text'],
      if (review is Map) review['text'],
      if (source is Map) source['text'],
      ...(r['notices'] as List? ?? const []),
    ].whereType<String>().toSet().toList();
  }
}