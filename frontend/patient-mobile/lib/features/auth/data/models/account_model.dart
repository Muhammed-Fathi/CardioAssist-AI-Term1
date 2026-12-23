import '../../domain/entities/account.dart';

class AccountModel extends Account {
  const AccountModel({
    required super.userId,
    required super.role,
    super.status,
    super.profileId,
  });

  factory AccountModel.fromJson(Map<String, dynamic> json) => AccountModel(
        userId: json['user_id']?.toString() ?? '',
        role: json['role']?.toString() ?? '',
        status: json['status']?.toString(),
        profileId: json['profile_id']?.toString(),
      );
}
