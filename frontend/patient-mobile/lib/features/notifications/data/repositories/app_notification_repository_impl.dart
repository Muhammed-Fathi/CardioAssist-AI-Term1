import '../../../../core/network/api_client.dart';
import '../../../../core/network/json_list.dart';
import '../../../../core/network/idempotency.dart';
import '../../domain/entities/app_notification.dart';
import '../../domain/repositories/app_notification_repository.dart';
import '../models/app_notification_model.dart';

class AppNotificationRepositoryImpl implements AppNotificationRepository {
  final ApiClient apiClient;

  AppNotificationRepositoryImpl(this.apiClient);

  @override
  Future<List<AppNotification>> getNotifications() async {
    final response = await apiClient.get('/v1/me/notifications');
    return jsonList(response['items'], AppNotificationModel.fromJson);
  }

  @override
  Future<void> markAsRead(String id, int version) async {
    await apiClient.post(
      '/v1/me/notifications/$id/read',
      body: {'contract_version': 'v1', 'expected_version': version},
      extraHeaders: idempotencyHeader('notification-read-$id'),
    );
  }
}
