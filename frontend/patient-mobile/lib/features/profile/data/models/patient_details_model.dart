import '../../domain/entities/patient_details.dart';

class PatientDetailsModel extends PatientDetails {
  const PatientDetailsModel({super.fullName, super.phone, super.email});

  factory PatientDetailsModel.fromJson(Map<String, dynamic> json) =>
      PatientDetailsModel(
        fullName: json['full_name'] as String?,
        phone: json['phone'] as String?,
        email: json['email'] as String?,
      );

  Map<String, dynamic> toJson() =>
      {'full_name': fullName, 'phone': phone, 'email': email};
}
