/// Kept on the device: the backend does not store or return these.
class PatientDetails {
  final String? fullName;
  final String? phone;
  final String? email;

  const PatientDetails({this.fullName, this.phone, this.email});
}
