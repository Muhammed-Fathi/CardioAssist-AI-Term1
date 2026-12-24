import '../../domain/entities/medical_document.dart';

MedicalDocument documentFromJson(Map<String, dynamic> json) => MedicalDocument(
      id: json['document_id']?.toString() ?? '',
      status: json['status']?.toString() ?? '',
      kind: json['document_kind']?.toString() ?? '',
      createdAt: json['created_at']?.toString() ?? '',
      hasExtraction: json['latest_extraction_id'] != null,
    );

Extraction extractionFromJson(Map<String, dynamic> json) {
  final values = <String, String>{};
  for (final field in (json['fields'] as List? ?? const [])) {
    if (field is! Map) continue;
    final value =
        field['confirmed_value_json'] ?? field['typed_value_json'];
    values[field['field_name'].toString()] = value?.toString() ?? '';
  }
  return Extraction(
    id: json['extraction_id'].toString(),
    version: json['extraction_version'] as int,
    templateId: json['template_id']?.toString() ?? '',
    confirmed: json['is_confirmed'] == true,
    values: values,
  );
}