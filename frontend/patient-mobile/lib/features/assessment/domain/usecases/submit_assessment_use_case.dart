import '../../../../core/errors/api_exception.dart';
import '../../../assignments/domain/repositories/assignment_repository.dart';
import '../../../auth/domain/repositories/auth_repository.dart';
import '../entities/health_entry.dart';
import '../repositories/assessment_repository.dart';

enum SubmissionResult { draft, submitted }

class SubmitAssessmentUseCase {
  final AuthRepository auth;
  final AssessmentRepository assessments;
  final AssignmentRepository assignments;

  SubmitAssessmentUseCase(this.auth, this.assessments, this.assignments);

  Future<SubmissionResult> call(HealthEntry entry) async {
    // Save on the device first so nothing is lost if the server fails.
    final account = await auth.currentAccount();
    await assessments.saveLocalEntry(account.userId, entry);

    final profileId = await assessments.saveHealthProfile(entry);

    if (entry.bloodPressure == null || entry.restingEcg == null) {
      return SubmissionResult.draft;
    }

    final active =
        (await assignments.getAssignments()).where((a) => a.active).toList();

    if (active.isEmpty) {
      throw const ApiException(
          message: 'No active doctor assignment was found.',
          code: 'no_active_doctor');
    }
    if (active.length > 1) {
      throw const ApiException(
          message: 'More than one active doctor was found.',
          code: 'multiple_doctors');
    }

    await assessments.submitAssessment(
      assignmentId: active.first.id,
      healthProfileId: profileId,
      entry: entry,
    );
    return SubmissionResult.submitted;
  }
}
