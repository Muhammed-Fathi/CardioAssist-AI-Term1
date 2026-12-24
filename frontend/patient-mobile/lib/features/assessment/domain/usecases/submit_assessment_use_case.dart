import '../../../../core/errors/api_exception.dart';
import '../../../assignments/domain/repositories/assignment_repository.dart';
import '../../../auth/domain/repositories/auth_repository.dart';
import '../../../documents/domain/repositories/document_repository.dart';
import '../entities/health_entry.dart';
import '../repositories/assessment_repository.dart';

class SubmitAssessmentUseCase {
  final AuthRepository auth;
  final AssessmentRepository assessments;
  final AssignmentRepository assignments;
  final DocumentRepository documents;

  SubmitAssessmentUseCase(
      this.auth, this.assessments, this.assignments, this.documents);

  Future<void> call(HealthEntry entry) async {
    final account = await auth.currentAccount();
    await assessments.saveLocalEntry(account.userId, entry);

    final profileId = await assessments.saveHealthProfile(entry);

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

    // Keep only documents that belong to the signed-in patient.
    var documentIds = <String>[];
    if (documents.attachments.isNotEmpty) {
      documentIds = (await documents.getDocuments())
          .map((d) => d.id)
          .where(documents.attachments.contains)
          .take(5)
          .toList();
    }

    await assessments.submitAssessment(
      assignmentId: active.first.id,
      healthProfileId: profileId,
      entry: entry,
      documentIds: documentIds,
    );
    documents.attachments.clear();
  }
}