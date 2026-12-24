
import 'package:flutter/material.dart';
import '../../../../core/localization/history_strings.dart';

import '../../../../core/di/app_dependencies.dart';
import '../../domain/entities/assessment_record.dart';
import '../../../../core/localization/account_strings.dart';
import '../../../account/presentation/screens/text_list_screen.dart';

class HistoryScreen extends StatefulWidget {
  const HistoryScreen({super.key});

  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> {
  bool _isLoading = true;
  bool _hasError = false;
  List<AssessmentRecord> _assessments = [];

  HistoryStrings get l10n => HistoryStrings.of(context);

  @override
  void initState() {
    super.initState();
    _loadHistory();
  }

  Future<void> _loadHistory() async {
    if (mounted) {
      setState(() {
        _isLoading = true;
        _hasError = false;
      });
    }

    try {
      final items = await AppDependencies.history.getHistory();

      if (!mounted) return;

      setState(() {
        _assessments = items;
        _isLoading = false;
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        _isLoading = false;
        _hasError = true;
      });
    }
  }

  String _statusLabel(String? status) {
    switch (status) {
      case 'INPUT_VALIDATED':
        return l10n.inputValidated;
      case 'INFERENCE_RUNNING':
        return l10n.processing;
      case 'INFERENCE_UNAVAILABLE':
        return l10n.aiAnalysisUnavailable;
      case 'INFERENCE_ABSTAINED':
        return l10n.noResultIssued;
      case 'INFERENCE_ERROR':
        return l10n.analysisError;
      default:
        return l10n.unknownStatus;
    }
  }

  String _reviewLabel(String? state) {
    switch (state) {
      case 'NOT_REVIEWED':
        return l10n.notReviewed;
      case 'IN_REVIEW':
        return l10n.underReview;
      case 'CHANGED':
        return l10n.reviewUpdated;
      case 'ACCEPTED':
        return l10n.accepted;
      default:
        return l10n.notSpecified;
    }
  }

  String _formatDate(dynamic value) {
    if (value == null) {
      return l10n.dateUnavailable;
    }

    final date = DateTime.tryParse(value.toString())?.toLocal();

    if (date == null) {
      return value.toString();
    }

    final day = date.day.toString().padLeft(2, '0');
    final month = date.month.toString().padLeft(2, '0');
    final year = date.year.toString();

    final hour = date.hour.toString().padLeft(2, '0');
    final minute = date.minute.toString().padLeft(2, '0');

    return '$day/$month/$year  $hour:$minute';
  }

  void _showAssessmentDetails(AssessmentRecord item) {
    final assessmentId = item.id;
    final status = item.status;
    final reviewState = item.reviewState;
    final reasonCode = item.reasonCode;
    final createdAt = item.createdAt;

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Theme.of(context).colorScheme.surface,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (context) {
        return Padding(
          padding: const EdgeInsets.fromLTRB(20, 24, 20, 32),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Center(
                child: Container(
                  width: 42,
                  height: 4,
                  decoration: BoxDecoration(
                    color: Theme.of(context).dividerColor,
                    borderRadius: BorderRadius.circular(10),
                  ),
                ),
              ),
              const SizedBox(height: 24),
              Text(
                l10n.assessmentDetails,
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
              ),
              const SizedBox(height: 20),
              _detailRow(
                l10n.status,
                _statusLabel(status),
              ),
              _detailRow(
                l10n.doctorReview,
                _reviewLabel(reviewState),
              ),
              _detailRow(
                l10n.assessmentDate,
                _formatDate(createdAt),
              ),
              if (reasonCode != null && reasonCode != 'null')
                _detailRow(
                  l10n.reason,
                  reasonCode,
                ),
              const SizedBox(height: 12),
              Text(
                l10n.noRiskScoreOrAi,
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      color: Theme.of(context).colorScheme.onSurfaceVariant,
                    ),
              ),
              const SizedBox(height: 16),
              SelectableText(
                '${l10n.assessmentId}:\n$assessmentId',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        );
      },
    );
  }

  Widget _detailRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 125,
            child: Text(
              label,
              style: TextStyle(
                color: Theme.of(context).colorScheme.onSurfaceVariant,
              ),
            ),
          ),
          Expanded(
            child: Text(
              value,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
  }

  Color _statusColor(String? status, BuildContext context) {
    switch (status) {
      case 'INPUT_VALIDATED':
        return Colors.blue;
      case 'INFERENCE_RUNNING':
        return Colors.orange;
      case 'INFERENCE_UNAVAILABLE':
        return Colors.deepOrange;
      case 'INFERENCE_ABSTAINED':
      case 'INFERENCE_ERROR':
        return Theme.of(context).colorScheme.error;
      default:
        return Theme.of(context).colorScheme.primary;
    }
  }

  Widget _buildAssessmentCard(AssessmentRecord item) {
    final status = item.status;
    final reviewState = item.reviewState;
    final createdAt = item.createdAt;

    final color = _statusColor(status, context);

    return Card(
      margin: const EdgeInsets.only(bottom: 14),
      elevation: 0,
      color: Theme.of(context).colorScheme.surface,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(18),
        side: BorderSide(color: Theme.of(context).dividerColor),
      ),
      child: InkWell(
        borderRadius: BorderRadius.circular(18),
        onTap: () => _showAssessmentDetails(item),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    width: 46,
                    height: 46,
                    decoration: BoxDecoration(
                      color: color.withValues(alpha: 0.12),
                      borderRadius: BorderRadius.circular(14),
                    ),
                    child: Icon(
                      Icons.monitor_heart_outlined,
                      color: color,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          l10n.cadAssessment,
                          style: const TextStyle(
                            fontWeight: FontWeight.bold,
                            fontSize: 16,
                          ),
                        ),
                        const SizedBox(height: 5),
                        Text(
                          _formatDate(createdAt),
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                      ],
                    ),
                  ),
                  Icon(
                    l10n.isArabic
                        ? Icons.arrow_back_ios_new
                        : Icons.arrow_forward_ios,
                    size: 16,
                    color: Theme.of(context).colorScheme.onSurfaceVariant,
                  ),
                ],
              ),
              const SizedBox(height: 16),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 10,
                ),
                decoration: BoxDecoration(
                  color: color.withValues(alpha: 0.09),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Text(
                  _statusLabel(status),
                  style: TextStyle(
                    color: color,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
              const SizedBox(height: 12),
              Row(
                children: [
                  Icon(
                    Icons.medical_services_outlined,
                    size: 17,
                    color: Theme.of(context).colorScheme.onSurfaceVariant,
                  ),
                  const SizedBox(width: 7),
                  Expanded(
                    child: Text(
                      '${l10n.doctorReview2} ${_reviewLabel(reviewState)}',
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ),
                ],
              ),
                          TextButton(
                onPressed: () {
                  final strings = AccountStrings.of(context);
                  Navigator.of(context).push(
                    MaterialPageRoute(
                      builder: (_) => TextListScreen(
                        title: strings.explanation,
                        load: () => AppDependencies.account.reading(
                          item.id,
                          strings.isArabic ? 'ar-EG' : 'en',
                        ),
                      ),
                    ),
                  );
                },
                child: Text(AccountStrings.of(context).explanation),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildEmptyState() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(28),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              Icons.history_rounded,
              size: 72,
              color: Theme.of(context).colorScheme.onSurfaceVariant,
            ),
            const SizedBox(height: 18),
            Text(
              l10n.noAssessmentsYet,
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 8),
            Text(
              l10n.yourCadAssessmentsWillAppear,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(context).colorScheme.onSurfaceVariant,
                  ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Theme.of(context).scaffoldBackgroundColor,
      appBar: AppBar(
        title: Text(l10n.assessmentHistory),
        centerTitle: true,
        actions: [
          IconButton(
            onPressed: _isLoading ? null : _loadHistory,
            tooltip: l10n.refresh,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: _loadHistory,
        child: _isLoading
            ?  ListView(
                physics: AlwaysScrollableScrollPhysics(),
                children: [
                  SizedBox(height: 260),
                  Center(child: CircularProgressIndicator()),
                ],
              )
            : _hasError
                ? ListView(
                    physics: const AlwaysScrollableScrollPhysics(),
                    children: [
                      const SizedBox(height: 150),
                      Padding(
                        padding: const EdgeInsets.all(24),
                        child: Column(
                          children: [
                            const Icon(
                              Icons.cloud_off_outlined,
                              size: 58,
                              color: Colors.grey,
                            ),
                            const SizedBox(height: 16),
                            Text(
                              (l10n.couldNotLoadAssessmentHistory),
                              textAlign: TextAlign.center,
                            ),
                            const SizedBox(height: 16),
                            ElevatedButton.icon(
                              onPressed: _loadHistory,
                              icon: const Icon(Icons.refresh),
                              label: Text(
                                l10n.tryAgain,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  )
                : _assessments.isEmpty
                    ? ListView(
                        physics: const AlwaysScrollableScrollPhysics(),
                        children: [
                          SizedBox(
                            height: MediaQuery.of(context).size.height * 0.55,
                            child: _buildEmptyState(),
                          ),
                        ],
                      )
                    : ListView(
                        padding: const EdgeInsets.all(16),
                        physics: const AlwaysScrollableScrollPhysics(),
                        children: [
                          Text(
                            l10n.yourCadAssessmentRecords,
                            style: Theme.of(context).textTheme.bodyMedium,
                          ),
                          const SizedBox(height: 16),
                          ..._assessments.map(_buildAssessmentCard),
                          const SizedBox(height: 20),
                        ],
                      ),
      ),
    );
  }
}
