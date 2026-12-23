class AppNotification {
  final String? id;
  final String? type;
  final String? deliveryState;
  final int? version;
  final String? createdAt;
  final String? readAt;

  const AppNotification({
    this.id,
    this.type,
    this.deliveryState,
    this.version,
    this.createdAt,
    this.readAt,
  });
}
