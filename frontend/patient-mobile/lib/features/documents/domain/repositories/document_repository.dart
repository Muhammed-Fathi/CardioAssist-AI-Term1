import '../entities/medical_document.dart';

abstract class DocumentRepository {
  Future<void> upload({required String filePath, required String fileName});

  Future<List<MedicalDocument>> getDocuments();

  Future<Extraction> getExtraction(MedicalDocument document);

  Future<void> confirm(
    String documentId,
    Extraction extraction,
    Map<String, int?> values,
  );

    /// Documents chosen for the next assessment.
  Set<String> get attachments;

  Future<void> open(String documentId);
}