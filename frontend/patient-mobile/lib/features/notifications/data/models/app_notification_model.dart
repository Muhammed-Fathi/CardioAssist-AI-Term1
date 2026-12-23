import '../../domain/entities/app_notification.dart';

class AppNotificationModel extends AppNotification {
  const AppNotificationModel({
    super.id,
    super.type,
    super.deliveryState,
    super.version,
    super.createdAt,
    super.readAt,
  });

  factory AppNotificationModel.fromJson(Map<String, dynamic> json) =>
      AppNotificationModel(
        id: json['notification_id']?.toString(),
        type: json['type']?.toString(),
        deliveryState: json['delivery_state']?.toString(),
        version: json['version'] is int ? json['version'] as int : null,
        createdAt: json['created_at']?.toString(),
        readAt: json['read_at']?.toString(),
      );
}
