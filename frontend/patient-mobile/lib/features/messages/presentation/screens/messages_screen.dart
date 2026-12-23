
import 'package:flutter/material.dart';
import '../../../../core/localization/messages_strings.dart';

import '../../../../core/di/app_dependencies.dart';
import '../../domain/entities/doctor_message.dart';

class MessagesScreen extends StatefulWidget {
  const MessagesScreen({super.key});

  @override
  State<MessagesScreen> createState() => _MessagesScreenState();
}

class _MessagesScreenState extends State<MessagesScreen> {
  bool _isLoading = true;
  String? _error;
  String? _doctorName;

  List<DoctorMessage> _messages = [];

  MessagesStrings get l10n => MessagesStrings.of(context);

  @override
  void initState() {
    super.initState();
    _loadMessages();
  }

  Future<void> _loadMessages() async {
    if (!mounted) return;

    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final messages = await AppDependencies.messages.getMessages();
      final active = (await AppDependencies.assignments.getAssignments())
          .where((item) => item.active)
          .toList();
      final label = active.length == 1 ? active.first.doctorLabel : null;
      final doctorName = label != null && label.isNotEmpty ? label : null;

      if (!mounted) return;

      setState(() {
        _messages = messages;
        _doctorName = doctorName;
        _isLoading = false;
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Directionality(
      textDirection: l10n.isArabic ? TextDirection.rtl : TextDirection.ltr,
      child: Scaffold(
        body: SafeArea(
          child: RefreshIndicator(
            onRefresh: _loadMessages,
            child: _buildBody(theme),
          ),
        ),
      ),
    );
  }

  Widget _buildBody(ThemeData theme) {
    if (_isLoading) {
      return const Center(
        child: CircularProgressIndicator(),
      );
    }

    if (_error != null) {
      return ListView(
        physics: const AlwaysScrollableScrollPhysics(),
        padding: const EdgeInsets.all(24),
        children: [
          const SizedBox(height: 100),
          Icon(
            Icons.cloud_off_outlined,
            size: 65,
            color: theme.colorScheme.error,
          ),
          const SizedBox(height: 20),
          Text(
            l10n.couldNotLoadMessages,
            textAlign: TextAlign.center,
            style: theme.textTheme.titleLarge,
          ),
          const SizedBox(height: 10),
          Text(
            l10n.checkYourConnectionAndTry,
            textAlign: TextAlign.center,
          ),
          const SizedBox(height: 20),
          Center(
            child: FilledButton.icon(
              onPressed: _loadMessages,
              icon: const Icon(Icons.refresh),
              label: Text(l10n.tryAgain),
            ),
          ),
        ],
      );
    }

    if (_messages.isEmpty) {
      return ListView(
        physics: const AlwaysScrollableScrollPhysics(),
        padding: const EdgeInsets.all(24),
        children: [
          const SizedBox(height: 100),
          Icon(
            Icons.mark_email_read_outlined,
            size: 75,
            color: theme.colorScheme.primary,
          ),
          const SizedBox(height: 20),
          Text(
            l10n.noMessagesYet,
            textAlign: TextAlign.center,
            style: theme.textTheme.titleLarge?.copyWith(
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 10),
          Text(
            l10n.messagesAndUpdatesFromYour,
            textAlign: TextAlign.center,
            style: theme.textTheme.bodyMedium?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
            ),
          ),
          if (_doctorName != null) ...[
            const SizedBox(height: 20),
            _doctorCard(theme),
          ],
        ],
      );
    }

    return ListView(
      physics: const AlwaysScrollableScrollPhysics(),
      padding: const EdgeInsets.all(20),
      children: [
        Text(
          l10n.messages,
          style: theme.textTheme.headlineSmall?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          l10n.readUpdatesAndAvailableMessages,
          style: theme.textTheme.bodyMedium?.copyWith(
            color: theme.colorScheme.onSurfaceVariant,
          ),
        ),
        const SizedBox(height: 20),
        if (_doctorName != null) ...[
          _doctorCard(theme),
          const SizedBox(height: 20),
        ],
        ..._messages.map(
          (message) => Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: _messageCard(theme, message),
          ),
        ),
        const SizedBox(height: 12),
        Text(
          l10n.readOnlyInboxRepliesAre,
          textAlign: TextAlign.center,
          style: theme.textTheme.bodySmall?.copyWith(
            color: theme.colorScheme.onSurfaceVariant,
          ),
        ),
      ],
    );
  }

  Widget _doctorCard(ThemeData theme) {
    return Card(
      elevation: 0,
      color: theme.colorScheme.primary.withValues(alpha: 0.08),
      child: ListTile(
        leading: CircleAvatar(
          backgroundColor:
              theme.colorScheme.primary.withValues(alpha: 0.12),
          child: Icon(
            Icons.medical_services_outlined,
            color: theme.colorScheme.primary,
          ),
        ),
        title: Text(
          l10n.assignedDoctor,
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
        subtitle: Text(_doctorName ?? ''),
      ),
    );
  }

  Widget _messageCard(
    ThemeData theme,
    DoctorMessage message,
  ) {
    final body = message.body;

    final createdAt = message.createdAt;

    final deliveryState = message.deliveryState;

    return Card(
      elevation: 0,
      color: theme.colorScheme.surfaceContainerHighest
          .withValues(alpha: 0.35),
      child: ListTile(
        contentPadding: const EdgeInsets.all(16),
        leading: CircleAvatar(
          backgroundColor:
              theme.colorScheme.primary.withValues(alpha: 0.10),
          child: Icon(
            Icons.mail_outline,
            color: theme.colorScheme.primary,
          ),
        ),
        title: Text(
          l10n.messageFromYourDoctor,
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
        subtitle: Padding(
          padding: const EdgeInsets.only(top: 8),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                body,
                maxLines: 3,
                overflow: TextOverflow.ellipsis,
              ),
              const SizedBox(height: 8),
              Text(
                _formatDate(createdAt),
                style: theme.textTheme.bodySmall?.copyWith(
                  color: theme.colorScheme.onSurfaceVariant,
                ),
              ),
              const SizedBox(height: 6),
              Text(
                deliveryState == 'READ'
                    ? (l10n.read)
                    : (l10n.delivered),
                style: theme.textTheme.labelSmall?.copyWith(
                  color: theme.colorScheme.primary,
                ),
              ),
            ],
          ),
        ),
        trailing: const Icon(Icons.arrow_forward_ios, size: 15),
        onTap: () {
          Navigator.push(
            context,
            MaterialPageRoute(
              builder: (_) => MessageDetailsScreen(
                message: message,
                doctorName: _doctorName,
              ),
            ),
          );
        },
      ),
    );
  }

  String _formatDate(String value) {
    final date = DateTime.tryParse(value);

    if (date == null) return value;

    final localDate = date.toLocal();

    final day = localDate.day.toString().padLeft(2, '0');
    final month = localDate.month.toString().padLeft(2, '0');
    final year = localDate.year;

    return '$day/$month/$year';
  }
}

// ==================================================
// MESSAGE DETAILS
// ==================================================

class MessageDetailsScreen extends StatelessWidget {
  final DoctorMessage message;
  final String? doctorName;

  const MessageDetailsScreen({
    super.key,
    required this.message,
    this.doctorName,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final l10n = MessagesStrings.of(context);

    final body = message.body;
    final createdAt = message.createdAt;
    final assessmentId = message.assessmentId;

    return Directionality(
      textDirection: l10n.isArabic ? TextDirection.rtl : TextDirection.ltr,
      child: Scaffold(
        appBar: AppBar(
          title: Text(
            l10n.messageDetails,
          ),
        ),
        body: ListView(
          padding: const EdgeInsets.all(20),
          children: [
            Icon(
              Icons.mail_outline,
              size: 65,
              color: theme.colorScheme.primary,
            ),
            const SizedBox(height: 20),
            Text(
              l10n.messageFromYourDoctor,
              textAlign: TextAlign.center,
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              createdAt,
              textAlign: TextAlign.center,
              style: theme.textTheme.bodySmall,
            ),
            const SizedBox(height: 24),
            Card(
              elevation: 0,
              color: theme.colorScheme.surfaceContainerHighest
                  .withValues(alpha: 0.4),
              child: Padding(
                padding: const EdgeInsets.all(18),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      l10n.messageContent,
                      style: theme.textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 14),
                    Text(
                      body,
                      style: theme.textTheme.bodyLarge,
                    ),
                  ],
                ),
              ),
            ),
            if (doctorName != null) ...[
              const SizedBox(height: 16),
              ListTile(
                leading: const Icon(Icons.medical_services_outlined),
                title: Text(
                  l10n.assignedDoctor2,
                ),
                subtitle: Text(doctorName!),
              ),
            ],
            if (assessmentId.isNotEmpty) ...[
              const SizedBox(height: 12),
              ListTile(
                leading: const Icon(Icons.assignment_outlined),
                title: Text(
                  l10n.assessmentId,
                ),
                subtitle: SelectableText(assessmentId),
              ),
            ],
            const SizedBox(height: 20),
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: theme.colorScheme.primary.withValues(alpha: 0.08),
                borderRadius: BorderRadius.circular(14),
              ),
              child: Text(
                l10n.thisMessageIsReadOnly,
                textAlign: TextAlign.center,
                style: theme.textTheme.bodyMedium,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
