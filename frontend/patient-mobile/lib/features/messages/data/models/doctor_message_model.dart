import '../../domain/entities/doctor_message.dart';

class DoctorMessageModel extends DoctorMessage {
  const DoctorMessageModel({
    required super.body,
    required super.createdAt,
    required super.deliveryState,
    required super.assessmentId,
  });

  factory DoctorMessageModel.fromJson(Map<String, dynamic> json) =>
      DoctorMessageModel(
        body: json['body']?.toString() ?? '',
        createdAt: json['created_at']?.toString() ?? '',
        deliveryState: json['delivery_state']?.toString() ?? '',
        assessmentId: json['assessment_id']?.toString() ?? '',
      );
}
