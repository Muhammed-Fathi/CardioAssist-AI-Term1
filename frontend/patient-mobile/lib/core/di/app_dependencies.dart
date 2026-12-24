import '../../features/assessment/data/repositories/assessment_repository_impl.dart';
import '../../features/assessment/domain/repositories/assessment_repository.dart';
import '../../features/assessment/domain/usecases/submit_assessment_use_case.dart';
import '../../features/assignments/data/repositories/assignment_repository_impl.dart';
import '../../features/assignments/domain/repositories/assignment_repository.dart';
import '../../features/auth/data/datasources/auth_remote_data_source.dart';
import '../../features/auth/data/repositories/auth_repository_impl.dart';
import '../../features/auth/domain/repositories/auth_repository.dart';
import '../../features/auth/domain/usecases/login_use_case.dart';
import '../../features/auth/domain/usecases/register_use_case.dart';
import '../../features/auth/domain/usecases/restore_session_use_case.dart';
import '../../features/history/data/repositories/assessment_record_repository_impl.dart';
import '../../features/history/domain/repositories/assessment_record_repository.dart';
import '../../features/messages/data/repositories/doctor_message_repository_impl.dart';
import '../../features/messages/domain/repositories/doctor_message_repository.dart';
import '../../features/notifications/data/repositories/app_notification_repository_impl.dart';
import '../../features/notifications/domain/repositories/app_notification_repository.dart';
import '../../features/profile/data/repositories/patient_details_repository_impl.dart';
import '../../features/profile/domain/repositories/patient_details_repository.dart';
import '../network/api_client.dart';
import '../storage/local_json_store.dart';
import '../../features/documents/data/repositories/document_repository_impl.dart';
import '../../features/documents/domain/repositories/document_repository.dart';
import '../../features/account/data/repositories/account_repository_impl.dart';
import '../../features/account/domain/repositories/account_repository.dart';

/// One place that wires data sources, repositories and use cases.
class AppDependencies {
  AppDependencies._();

  static final ApiClient apiClient = ApiClient();
  static final LocalJsonStore localStore = LocalJsonStore();

  static final AuthRepository auth =
      AuthRepositoryImpl(AuthRemoteDataSource(apiClient));
  static final PatientDetailsRepository patientDetails =
      PatientDetailsRepositoryImpl(localStore);
  static final AssignmentRepository assignments =
      AssignmentRepositoryImpl(apiClient);
  static final AssessmentRepository assessments =
      AssessmentRepositoryImpl(apiClient, localStore);
  static final AssessmentRecordRepository history =
      AssessmentRecordRepositoryImpl(apiClient);
  static final DoctorMessageRepository messages =
      DoctorMessageRepositoryImpl(apiClient);
  static final AppNotificationRepository notifications =
      AppNotificationRepositoryImpl(apiClient);

  static final LoginUseCase login = LoginUseCase(auth, patientDetails);
  static final RegisterUseCase register = RegisterUseCase(auth, patientDetails);
  static final RestoreSessionUseCase restoreSession = RestoreSessionUseCase(auth);
   static final SubmitAssessmentUseCase submitAssessment =
      SubmitAssessmentUseCase(auth, assessments, assignments, documents);

  static final DocumentRepository documents =
      DocumentRepositoryImpl(apiClient);
  static final AccountRepository account = AccountRepositoryImpl(apiClient);
}
