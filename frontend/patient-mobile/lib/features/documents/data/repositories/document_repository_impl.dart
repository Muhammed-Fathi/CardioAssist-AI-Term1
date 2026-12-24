import '../../../../core/network/api_client.dart';
import '../../../../core/network/idempotency.dart';
import '../../../../core/network/json_list.dart';
import '../../domain/entities/medical_document.dart';
import '../../domain/repositories/document_repository.dart';
import '../models/document_models.dart';
import 'dart:io';

import 'package:open_filex/open_filex.dart';
import 'package:path_provider/path_provider.dart';

class DocumentRepositoryImpl implements DocumentRepository {
  final ApiClient apiClient;

  DocumentRepositoryImpl(this.apiClient);

   @override
  final Set<String> attachments = {};

  @override
  Future<void> open(String documentId) async {
    final response =
        await apiClient.download('/v1/me/documents/$documentId/content');
    final type = response.headers['content-type'] ?? '';
    final extension = type.contains('pdf')
        ? 'pdf'
        : type.contains('png')
            ? 'png'
            : 'jpg';
    final folder = await getTemporaryDirectory();
    final file = File('${folder.path}/document_$documentId.$extension');
    await file.writeAsBytes(response.bodyBytes);
    await OpenFilex.open(file.path);
  }

  @override
  Future<void> upload({
    required String filePath,
    required String fileName,
  }) async {
    final name = fileName.toLowerCase();
    // The demo server only accepts its own sample files (labs* / resting*).
    final labs = name.startsWith('labs');
    final mediaType = name.endsWith('.pdf')
        ? 'application/pdf'
        : name.endsWith('.png')
            ? 'image/png'
            : 'image/jpeg';

    await apiClient.upload(
      '/v1/me/documents',
      fields: {
        'contract_version': 'v1',
        'document_kind':
            labs ? 'UNRELATED_LAB_DEMO_REPORT' : 'RESTING_CARDIAC_DEMO_REPORT',
        'fixture_template_id': labs
            ? 'CAI-DEMO-UNRELATED-LABS-V1'
            : 'CAI-DEMO-RESTING-CARDIAC-REPORT-V1',
      },
      filePath: filePath,
      fileName: fileName,
      mediaType: mediaType,
      extraHeaders: idempotencyHeader('upload'),
    );
  }

  @override
  Future<List<MedicalDocument>> getDocuments() async {
    final response = await apiClient.get('/v1/me/documents');
    return jsonList(response['items'], documentFromJson);
  }

  @override
  Future<Extraction> getExtraction(MedicalDocument document) async {
    if (!document.hasExtraction) {
      await apiClient.post(
        '/v1/me/documents/${document.id}/extract',
        body: {'contract_version': 'v1'},
        extraHeaders: idempotencyHeader('extract'),
      );
    }
    return extractionFromJson(
        await apiClient.get('/v1/me/documents/${document.id}/extraction'));
  }

  @override
  Future<void> confirm(
    String documentId,
    Extraction extraction,
    Map<String, int?> values,
  ) async {
    await apiClient.post(
      '/v1/me/documents/$documentId/confirm',
      body: {
        'contract_version': 'v1',
        'extraction_id': extraction.id,
        'extraction_version': extraction.version,
        'confirmed_inputs': {
          for (final e in values.entries)
            if (e.value != null) e.key: e.value,
        },
        'units': {
          if (values['age'] != null) 'age': 'years',
          if (values['trestbps'] != null) 'trestbps': 'mmHg',
        },
        'missing_reasons': {
          for (final e in values.entries)
            if (e.value == null) e.key: 'not_provided',
        },
        'confirm_fabricated_demo_inputs': true,
      },
      extraHeaders: idempotencyHeader('confirm'),
    );
  }
}