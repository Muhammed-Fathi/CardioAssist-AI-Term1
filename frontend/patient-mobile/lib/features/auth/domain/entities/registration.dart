class Registration {
  final String accessCode;
  final String identifier;
  final String email;
  final String password;
  final bool consentAck;

  const Registration({
    required this.accessCode,
    required this.identifier,
    required this.email,
    required this.password,
    required this.consentAck,
  });
}
