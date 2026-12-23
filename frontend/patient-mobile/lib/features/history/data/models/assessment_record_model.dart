import '../../domain/entities/assessment_record.dart';

class AssessmentRecordModel extends AssessmentRecord {
  const AssessmentRecordModel({
    required super.id,
    super.status,
    super.reviewState,
    super.reasonCode,
    super.createdAt,
  });

  factory AssessmentRecordModel.fromJson(Map<String, dynamic> json) =>
      AssessmentRecordModel(
        id: json['assessment_id']?.toString() ?? '',
        status: json['status']?.toString(),
        reviewState: json['review_state']?.toString(),
        reasonCode: json['reason_code']?.toString(),
        createdAt: json['created_at']?.toString(),
      );
}
