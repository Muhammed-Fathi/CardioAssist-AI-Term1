import '../entities/app_notification.dart';

abstract class AppNotificationRepository {
  Future<List<AppNotification>> getNotifications();

  Future<void> markAsRead(String id, int version);
}
