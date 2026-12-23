import '../../domain/entities/registration.dart';

/// Only the fields the backend accepts. Name and phone stay on the device.
class RegisterRequestModel {
  final Registration registration;

  const RegisterRequestModel(this.registration);

  Map<String, dynamic> toJson() => {
        'access_code': registration.accessCode,
        'identifier': registration.identifier,
        'email': registration.email,
        'password': registration.password,
        'consent_ack': registration.consentAck,
      };
}
