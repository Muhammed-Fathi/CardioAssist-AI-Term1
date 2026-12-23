import '../../domain/entities/assignment.dart';

class AssignmentModel extends Assignment {
  const AssignmentModel({required super.id, super.doctorLabel, required super.active});

  factory AssignmentModel.fromJson(Map<String, dynamic> json) => AssignmentModel(
        id: json['assignment_id']?.toString() ?? '',
        doctorLabel: json['doctor_label']?.toString(),
        active: json['active'] == true,
      );
}
