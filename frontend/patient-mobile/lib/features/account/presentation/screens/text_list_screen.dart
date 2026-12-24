import 'package:flutter/material.dart';

import '../../../../core/localization/account_strings.dart';

class TextListScreen extends StatefulWidget {
  final String title;
  final Future<List<String>> Function() load;

  const TextListScreen({super.key, required this.title, required this.load});

  @override
  State<TextListScreen> createState() => _TextListScreenState();
}

class _TextListScreenState extends State<TextListScreen> {
  late final Future<List<String>> _future = widget.load();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(widget.title)),
      body: FutureBuilder<List<String>>(
        future: _future,
        builder: (context, snapshot) {
          if (snapshot.hasError) {
            return Center(
              child: Text(
                  AccountStrings.of(context).errorText(snapshot.error!)),
            );
          }
          if (!snapshot.hasData) {
            return const Center(child: CircularProgressIndicator());
          }
          return ListView(
            padding: const EdgeInsets.all(20),
            children: [
              for (final line in snapshot.data!)
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Text(line),
                  ),
                ),
            ],
          );
        },
      ),
    );
  }
}