import 'package:flutter/material.dart';

import '../../../../core/localization/account_strings.dart';

class FieldsDialog extends StatefulWidget {
  final String title;
  final String action;
  final List<String> labels;
  final bool obscure;

  const FieldsDialog({
    super.key,
    required this.title,
    required this.action,
    required this.labels,
    this.obscure = false,
  });

  @override
  State<FieldsDialog> createState() => _FieldsDialogState();
}

class _FieldsDialogState extends State<FieldsDialog> {
  late final List<TextEditingController> _controllers = [
    for (final _ in widget.labels) TextEditingController(),
  ];

  @override
  void dispose() {
    for (final c in _controllers) {
      c.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AccountStrings.of(context);
    return AlertDialog(
      title: Text(widget.title),
      content: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            for (var i = 0; i < widget.labels.length; i++)
              TextField(
                controller: _controllers[i],
                obscureText: widget.obscure,
                decoration: InputDecoration(labelText: widget.labels[i]),
              ),
          ],
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: Text(l10n.cancel),
        ),
        TextButton(
          onPressed: () => Navigator.pop(
              context, [for (final c in _controllers) c.text.trim()]),
          child: Text(widget.action),
        ),
      ],
    );
  }
}