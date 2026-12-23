class DoctorMessage {
  final String body;
  final String createdAt;
  final String deliveryState;
  final String assessmentId;

  const DoctorMessage({
    required this.body,
    required this.createdAt,
    required this.deliveryState,
    required this.assessmentId,
  });
}
