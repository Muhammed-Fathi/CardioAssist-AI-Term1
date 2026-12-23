import '../entities/assessment_record.dart';

abstract class AssessmentRecordRepository {
  Future<List<AssessmentRecord>> getHistory();
}
