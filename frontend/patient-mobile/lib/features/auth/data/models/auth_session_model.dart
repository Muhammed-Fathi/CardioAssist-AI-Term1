
import '../../domain/entities/auth_session.dart';

class AuthSessionModel extends AuthSession {
  const AuthSessionModel({
    required super.sessionToken,
    required super.userId,
    required super.role,
    super.profileId,
    super.expiresAt,
    required super.passwordChangeRequired,
  });

  factory AuthSessionModel.fromJson(
    Map<String, dynamic> json,
  ) {
    final token = json['session_token'];
    final userId = json['user_id'];
    final role = json['role'];

    if (token == null || userId == null || role == null) {
      throw const FormatException(
        'Login response is missing required fields.',
      );
    }

    return AuthSessionModel(
      sessionToken: token.toString(),
      userId: userId.toString(),
      role: role.toString(),
      profileId: json['profile_id']?.toString(),
      expiresAt: json['expires_at']?.toString(),
      passwordChangeRequired:
          json['password_change_required'] == true,
    );
  }
}
