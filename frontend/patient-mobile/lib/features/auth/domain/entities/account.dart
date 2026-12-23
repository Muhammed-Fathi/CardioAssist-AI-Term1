class Account {
  final String userId;
  final String role;
  final String? status;
  final String? profileId;

  const Account({
    required this.userId,
    required this.role,
    this.status,
    this.profileId,
  });

  bool get isPatient => role.toLowerCase() == 'patient';
}
