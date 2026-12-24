import 'package:flutter/material.dart';

import '../../../../core/di/app_dependencies.dart';
import '../../../../core/localization/documents_strings.dart';
import '../../domain/entities/medical_document.dart';

class DocumentReviewScreen extends StatefulWidget {
  final String documentId;
  final Extraction extraction;

  const DocumentReviewScreen({
    super.key,
    required this.documentId,
    required this.extraction,
  });

  @override
  State<DocumentReviewScreen> createState() => _DocumentReviewScreenState();
}

class _DocumentReviewScreenState extends State<DocumentReviewScreen> {
  late final Map<String, TextEditingController> _fields = {
    for (final e in widget.extraction.values.entries)
      e.key: TextEditingController(text: e.value),
  };

  bool _ack = false;
  bool _saving = false;

  DocumentsStrings get l10n => DocumentsStrings.of(context);

  bool get _editable =>
      !widget.extraction.confirmed &&
      widget.extraction.templateId == 'CAI-DEMO-RESTING-CARDIAC-REPORT-V1';

  @override
  void dispose() {
    for (final controller in _fields.values) {
      controller.dispose();
    }
    super.dispose();
  }

  Future<void> _confirm() async {
    setState(() => _saving = true);
    try {
      await AppDependencies.documents.confirm(
        widget.documentId,
        widget.extraction,
        {
          for (final e in _fields.entries)
            e.key: int.tryParse(e.value.text.trim()),
        },
      );
      if (mounted) Navigator.of(context).pop();
    } catch (e) {
      if (!mounted) return;
      setState(() => _saving = false);
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(l10n.errorText(e))));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(l10n.review)),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          for (final e in _fields.entries)
            Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: TextField(
                controller: e.value,
                enabled: _editable,
                keyboardType: TextInputType.number,
                decoration: InputDecoration(
                  labelText: l10n.field(e.key),
                  border: const OutlineInputBorder(),
                ),
              ),
            ),
          if (widget.extraction.confirmed) Text(l10n.confirmed),
          if (_editable) ...[
            CheckboxListTile(
              value: _ack,
              onChanged: (value) => setState(() => _ack = value ?? false),
              title: Text(l10n.demoAck),
            ),
            ElevatedButton(
              onPressed: _ack && !_saving ? _confirm : null,
              child: Text(l10n.confirm),
            ),
          ],
        ],
      ),
    );
  }
}