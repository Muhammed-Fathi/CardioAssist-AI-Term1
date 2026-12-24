class MedicalDocument {
  final String id;
  final String status;
  final String kind;
  final String createdAt;
  final bool hasExtraction;

  const MedicalDocument({
    required this.id,
    required this.status,
    required this.kind,
    required this.createdAt,
    required this.hasExtraction,
  });
}

class Extraction {
  final String id;
  final int version;
  final String templateId;
  final bool confirmed;
  final Map<String, String> values;

  const Extraction({
    required this.id,
    required this.version,
    required this.templateId,
    required this.confirmed,
    required this.values,
  });
}