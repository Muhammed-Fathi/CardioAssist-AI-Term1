import '../entities/health_entry.dart';

abstract class AssessmentRepository {
  Future<HealthEntry> loadLocalEntry(String userId);

  Future<void> saveLocalEntry(String userId, HealthEntry entry);

  /// Returns the health profile id.
  Future<String> saveHealthProfile(HealthEntry entry);

  Future<void> submitAssessment({
    required String assignmentId,
    required String healthProfileId,
    required HealthEntry entry,
    required List<String> documentIds,
  });
}
