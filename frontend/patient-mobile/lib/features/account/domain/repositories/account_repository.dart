class UserSession {
  final String id;
  final String createdAt;
  final bool current;

  const UserSession(this.id, this.createdAt, this.current);
}

class TimelineEntry {
  final String kind;
  final String createdAt;
  final String status;

  const TimelineEntry(this.kind, this.createdAt, this.status);
}

abstract class AccountRepository {
  Future<void> changePassword(String current, String next);
  Future<List<UserSession>> sessions();
  Future<void> revokeSession(String id);
  Future<void> linkDoctor(String accessCode, String identifier);
  Future<void> revokeDoctor(String assignmentId);
  Future<void> revokeConsent();
  Future<List<TimelineEntry>> timeline();
  Future<List<String>> reading(String assessmentId, String language);
}