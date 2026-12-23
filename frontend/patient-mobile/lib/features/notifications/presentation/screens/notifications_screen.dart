
import 'package:flutter/material.dart';
import '../../../../core/localization/notifications_strings.dart';
import '../../../../core/di/app_dependencies.dart';
import '../../domain/entities/app_notification.dart';

class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key});

  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  bool _isLoading = true;
  String? _error;
  List<AppNotification> _notifications = [];

  NotificationsStrings get l10n => NotificationsStrings.of(context);

  @override
  void initState() {
    super.initState();
    _loadNotifications();
  }

  Future<void> _loadNotifications() async {
    if (mounted) {
      setState(() {
        _isLoading = true;
        _error = null;
      });
    }

    try {
      final notifications =
          await AppDependencies.notifications.getNotifications();

      if (!mounted) return;

      setState(() {
        _notifications = notifications;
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

  Future<void> _markAsRead(AppNotification notification) async {
    final notificationId = notification.id;
    final version = notification.version;

    if (notificationId == null || version == null) {
      _showMessage(
        l10n.notificationDataIsIncomplete,
      );
      return;
    }

    try {
      await AppDependencies.notifications
          .markAsRead(notificationId, version);

      await _loadNotifications();

      if (!mounted) return;

      _showMessage(
        l10n.notificationMarkedAsRead,
      );
    } catch (e) {
      if (!mounted) return;

      _showMessage(
        l10n.couldNotUpdateNotificationPlease,
      );
    }
  }

  void _showMessage(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }

  String _notificationTitle(String? type) {
    switch (type) {
      case 'DOCTOR_MESSAGE':
        return l10n.newDoctorMessage;
      case 'REVIEW_COMPLETED':
        return l10n.assessmentReviewCompleted;
      default:
        return l10n.newNotification;
    }
  }

  String _deliveryLabel(String? state) {
    switch (state) {
      case 'DELIVERED':
        return l10n.delivered;
      case 'PENDING':
        return l10n.pending;
      case 'FAILED':
        return l10n.failed;
      default:
        return state ?? (l10n.unknown);
    }
  }

  String _formatDate(dynamic value) {
    if (value is! String) return '';

    final date = DateTime.tryParse(value);
    if (date == null) return value;

    final localDate = date.toLocal();

    return '${localDate.year}/'
        '${localDate.month.toString().padLeft(2, '0')}/'
        '${localDate.day.toString().padLeft(2, '0')}  '
        '${localDate.hour.toString().padLeft(2, '0')}:'
        '${localDate.minute.toString().padLeft(2, '0')}';
  }

  bool _isRead(AppNotification notification) {
    return notification.readAt != null;
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Scaffold(
      appBar: AppBar(
        title: Text(
          l10n.notifications,
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
        actions: [
          IconButton(
            onPressed: _loadNotifications,
            tooltip: l10n.refresh,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: _buildBody(theme, colors),
    );
  }

  Widget _buildBody(ThemeData theme, ColorScheme colors) {
    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_error != null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(
                Icons.notifications_off_outlined,
                size: 58,
              ),
              const SizedBox(height: 16),
              Text(
                l10n.couldNotLoadNotifications,
                style: theme.textTheme.titleMedium,
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 8),
              Text(
                l10n.checkYourServerConnectionAnd,
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 16),
              OutlinedButton.icon(
                onPressed: _loadNotifications,
                icon: const Icon(Icons.refresh),
                label: Text(l10n.tryAgain),
              ),
            ],
          ),
        ),
      );
    }

    if (_notifications.isEmpty) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(
                Icons.notifications_none_rounded,
                size: 72,
                color: colors.primary,
              ),
              const SizedBox(height: 16),
              Text(
                l10n.noNotificationsYet,
                style: theme.textTheme.titleLarge,
              ),
              const SizedBox(height: 8),
              Text(
                l10n.newNotificationsWillAppearHere,
                textAlign: TextAlign.center,
                style: theme.textTheme.bodyMedium,
              ),
            ],
          ),
        ),
      );
    }

    return RefreshIndicator(
      onRefresh: _loadNotifications,
      child: ListView.separated(
        padding: const EdgeInsets.all(16),
        itemCount: _notifications.length,
        separatorBuilder: (_, _) => const SizedBox(height: 12),
        itemBuilder: (context, index) {
          final notification = _notifications[index];
          final isRead = _isRead(notification);
          final type = notification.type;
          final state = notification.deliveryState;

          return Card(
            elevation: 0,
            color: isRead
                ? colors.surfaceContainerLow
                : colors.primaryContainer.withValues(alpha: 0.45),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(16),
              side: BorderSide(
                color: isRead
                    ? colors.outlineVariant
                    : colors.primary.withValues(alpha: 0.35),
              ),
            ),
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      CircleAvatar(
                        backgroundColor: colors.primary.withValues(alpha: 0.12),
                        child: Icon(
                          type == 'DOCTOR_MESSAGE'
                              ? Icons.mail_outline
                              : Icons.notifications_active_outlined,
                          color: colors.primary,
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              _notificationTitle(type),
                              style: theme.textTheme.titleSmall?.copyWith(
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            const SizedBox(height: 5),
                            Text(
                              _formatDate(notification.createdAt),
                              style: theme.textTheme.bodySmall,
                            ),
                          ],
                        ),
                      ),
                      Icon(
                        isRead
                            ? Icons.mark_email_read_outlined
                            : Icons.mark_email_unread_outlined,
                        color: isRead ? colors.outline : colors.primary,
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Text(
                    l10n.deliveryStatus(_deliveryLabel(state)),
                    style: theme.textTheme.bodyMedium,
                  ),
                  if (!isRead) ...[
                    const SizedBox(height: 12),
                    Align(
                      alignment: AlignmentDirectional.centerEnd,
                      child: TextButton.icon(
                        onPressed: () => _markAsRead(notification),
                        icon: const Icon(Icons.done),
                        label: Text(
                          l10n.markAsRead,
                        ),
                      ),
                    ),
                  ] else ...[
                    const SizedBox(height: 8),
                    Text(
                      l10n.read,
                      style: theme.textTheme.labelMedium?.copyWith(
                        color: colors.primary,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ],
              ),
            ),
          );
        },
      ),
    );
  }
}
