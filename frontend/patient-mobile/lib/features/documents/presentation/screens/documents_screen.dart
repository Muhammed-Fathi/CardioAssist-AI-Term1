import 'package:flutter/material.dart';

import '../../../../core/di/app_dependencies.dart';
import '../../../../core/localization/documents_strings.dart';
import '../../domain/entities/medical_document.dart';
import 'document_review_screen.dart';

class DocumentsScreen extends StatefulWidget {
  final String? filePath;
  final String? fileName;

  const DocumentsScreen({super.key, this.filePath, this.fileName});

  @override
  State<DocumentsScreen> createState() => _DocumentsScreenState();
}

class _DocumentsScreenState extends State<DocumentsScreen> {
  List<MedicalDocument> _documents = [];
  bool _busy = true;
  Object? _error;

  DocumentsStrings get l10n => DocumentsStrings.of(context);

  @override
  void initState() {
    super.initState();
    _start();
  }

  Future<void> _start() async {
    final path = widget.filePath;
    if (path != null) {
      try {
        await AppDependencies.documents
            .upload(filePath: path, fileName: widget.fileName!);
      } catch (e) {
        _error = e;
      }
    }
    await _load();
  }

  Future<void> _load() async {
    try {
      final documents = await AppDependencies.documents.getDocuments();
      if (!mounted) return;
      setState(() => _documents = documents);
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _open(MedicalDocument document) async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final extraction =
          await AppDependencies.documents.getExtraction(document);
      if (!mounted) return;
      await Navigator.of(context).push(
        MaterialPageRoute(
          builder: (_) => DocumentReviewScreen(
              documentId: document.id, extraction: extraction),
        ),
      );
    } catch (e) {
      _error = e;
    }
    if (mounted) await _load();
  }

    Future<void> _view(String id) async {
    try {
      await AppDependencies.documents.open(id);
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(l10n.title)),
      body: _busy
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(20),
              children: [
                if (_error != null)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 16),
                    child: Text(
                      l10n.errorText(_error!),
                      style: TextStyle(
                          color: Theme.of(context).colorScheme.error),
                    ),
                  ),
                                Text(l10n.attachHint),
                if (_documents.isEmpty) Center(child: Text(l10n.empty)),
                for (final document in _documents)
                  Card(
                    child: ListTile(
                      leading: const Icon(Icons.description_outlined),
                      title: Text(document.kind.startsWith('UNRELATED')
                          ? l10n.labReport
                          : l10n.cardiacReport),
                      subtitle: Text(
                          '${document.status}\n${document.createdAt}'),
                                              trailing: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          IconButton(
                            icon: const Icon(Icons.visibility_outlined),
                            onPressed: () => _view(document.id),
                          ),
                          Checkbox(
                            value: AppDependencies.documents.attachments
                                .contains(document.id),
                            onChanged: (value) => setState(() {
                              final set =
                                  AppDependencies.documents.attachments;
                              value == true
                                  ? set.add(document.id)
                                  : set.remove(document.id);
                            }),
                          ),
                        ],
                      ),
                      onTap: () => _open(document),
                    ),
                  ),
              ],
            ),
    );
  }
}