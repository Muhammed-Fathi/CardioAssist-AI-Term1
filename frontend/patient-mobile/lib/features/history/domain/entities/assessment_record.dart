class AssessmentRecord {
  final String id;
  final String? status;
  final String? reviewState;
  final String? reasonCode;
  final String? createdAt;

  const AssessmentRecord({
    required this.id,
    this.status,
    this.reviewState,
    this.reasonCode,
    this.createdAt,
  });
}
