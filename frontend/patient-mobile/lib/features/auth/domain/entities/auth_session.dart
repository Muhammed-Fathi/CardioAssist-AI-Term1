
class AuthSession {
  final String sessionToken;
  final String userId;
  final String role;
  final String? profileId;
  final String? expiresAt;
  final bool passwordChangeRequired;

  const AuthSession({
    required this.sessionToken,
    required this.userId,
    required this.role,
    this.profileId,
    this.expiresAt,
    required this.passwordChangeRequired,
  });
}
