
import 'package:flutter/material.dart';
import '../../../../core/localization/home_strings.dart';

import '../../../assessment/presentation/screens/manual_health_entry_screen.dart';
import '../../../assessment/presentation/screens/upload_medical_report_screen.dart';
import '../../../messages/presentation/screens/messages_screen.dart';
import '../../../history/presentation/screens/history_screen.dart';
import '../../../profile/presentation/screens/profile_screen.dart';
import '../../../notifications/presentation/screens/notifications_screen.dart';

class PatientHomeScreen extends StatefulWidget {
  const PatientHomeScreen({super.key});

  @override
  State<PatientHomeScreen> createState() => _PatientHomeScreenState();
}

class _PatientHomeScreenState extends State<PatientHomeScreen> {
  int _selectedIndex = 0;
  HomeStrings get l10n => HomeStrings.of(context);

  @override
  Widget build(BuildContext context) {
   final List<Widget> pages = [
  _buildHomePage(),
  _buildAssessmentPage(),
  const MessagesScreen(),
  const HistoryScreen(),
  const ProfileScreen(),
];

    return Directionality(
      textDirection: l10n.isArabic ? TextDirection.rtl : TextDirection.ltr,
      child: Scaffold(
        appBar: AppBar(
          title: const Text(
            'CardioAssist AI',
            style: TextStyle(fontWeight: FontWeight.bold),
          ),
          centerTitle: false,
          actions: [
            IconButton(
  icon: const Icon(Icons.notifications_outlined),
  tooltip: l10n.notifications,
  onPressed: () {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => const NotificationsScreen(),
      ),
    );
  },
),
            const SizedBox(width: 8),
          ],
        ),
        body: SafeArea(
          child: IndexedStack(
            index: _selectedIndex,
            children: pages,
          ),
        ),
        bottomNavigationBar: NavigationBar(
          selectedIndex: _selectedIndex,
          onDestinationSelected: (index) {
            setState(() {
              _selectedIndex = index;
            });
          },
          destinations: [
            NavigationDestination(
              icon: const Icon(Icons.home_outlined),
              selectedIcon: const Icon(Icons.home),
              label: l10n.home,
            ),
            NavigationDestination(
              icon: const Icon(Icons.favorite_border),
              selectedIcon: const Icon(Icons.favorite),
              label: l10n.cadAssessment,
            ),
            NavigationDestination(
              icon: const Icon(Icons.chat_bubble_outline),
              selectedIcon: const Icon(Icons.chat_bubble),
              label: l10n.messages,
            ),
            NavigationDestination(
              icon: const Icon(Icons.history),
              selectedIcon: const Icon(Icons.history),
              label: l10n.history,
            ),
            NavigationDestination(
              icon: const Icon(Icons.person_outline),
              selectedIcon: const Icon(Icons.person),
              label: l10n.profile,
            ),
          ],
        ),
      ),
    );
  }

  // ==================================================
  // 1. HOME PAGE
  // ==================================================

  Widget _buildHomePage() {
    final theme = Theme.of(context);

    return ListView(
      padding: const EdgeInsets.all(20),
      children: [
        Text(
          l10n.welcomeBack,
          style: theme.textTheme.headlineSmall?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 6),
        Text(
          l10n.keepTrackOfYourHeart,
          style: theme.textTheme.bodyMedium?.copyWith(
            color: theme.colorScheme.onSurfaceVariant,
          ),
        ),
        const SizedBox(height: 24),
        _buildStatusCard(
          icon: Icons.favorite,
          title: l10n.heartHealthAssessment,
          description: l10n.noHealthAssessmentHasBeen,
          buttonText: l10n.startAssessment,
          onTap: () => _selectTab(1),
        ),
        const SizedBox(height: 24),
        Text(
          l10n.quickAccess,
          style: theme.textTheme.titleLarge?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 14),
        Row(
          children: [
            Expanded(
              child: _buildQuickAction(
                icon: Icons.favorite_outline,
                title: l10n.cadAssessment,
                onTap: () => _selectTab(1),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildQuickAction(
                icon: Icons.chat_outlined,
                title: l10n.messages2,
                onTap: () => _selectTab(2),
              ),
            ),
          ],
        ),
        const SizedBox(height: 24),
        Text(
          l10n.heartHealthTips,
          style: theme.textTheme.titleLarge?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 14),
        _buildInfoCard(
          icon: Icons.directions_walk,
          title: l10n.stayActive,
          description: l10n.maintainSuitablePhysicalActivityAccording,
        ),
        const SizedBox(height: 12),
        _buildInfoCard(
          icon: Icons.restaurant_outlined,
          title: l10n.healthyNutrition,
          description: l10n.aimForBalancedAndVaried,
        ),
        const SizedBox(height: 12),
        _buildInfoCard(
          icon: Icons.medical_services_outlined,
          title: l10n.stayConnectedWithYourDoctor,
          description: l10n.keepYourMedicalAppointmentsAnd,
        ),
      ],
    );
  }

  // ==================================================
  // 2. CAD ASSESSMENT PAGE
  // ==================================================

  Widget _buildAssessmentPage() {
    final theme = Theme.of(context);

    return ListView(
      padding: const EdgeInsets.all(20),
      children: [
        Text(
          l10n.cadAssessment,
          style: theme.textTheme.headlineSmall?.copyWith(
            fontWeight: FontWeight.bold,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          l10n.enterYourHealthInformationAnd,
          style: theme.textTheme.bodyMedium?.copyWith(
            color: theme.colorScheme.onSurfaceVariant,
          ),
        ),
        const SizedBox(height: 24),
        _buildFeatureCard(
          icon: Icons.edit_note,
          title: l10n.manualHealthDataEntry,
          description: l10n.enterYourBasicHealthInformation,
          onTap: () {
            Navigator.push(
              context,
              MaterialPageRoute(
                builder: (context) => const ManualHealthEntryScreen(),
              ),
            );
          },
        ),
        const SizedBox(height: 14),
        _buildFeatureCard(
          icon: Icons.upload_file_outlined,
          title: l10n.uploadMedicalReport,
          description: l10n.uploadAMedicalReportFrom,
          onTap: () {
            Navigator.push(
              context,
              MaterialPageRoute(
                builder: (context) => const UploadMedicalReportScreen(),
              ),
            );
          },
        ),
        const SizedBox(height: 14),
        _buildFeatureCard(
          icon: Icons.document_scanner_outlined,
          title: l10n.medicalReportOcr,
          description: l10n.extractingInformationFromMedicalReports,
          onTap: _showComingSoonMessage,
        ),
        const SizedBox(height: 14),
        _buildFeatureCard(
          icon: Icons.watch_outlined,
          title: l10n.smartwatchIntegration,
          description: l10n.smartwatchConnectionAndDataSynchronization,
          onTap: _showComingSoonMessage,
        ),
        const SizedBox(height: 14),
        _buildFeatureCard(
          icon: Icons.analytics_outlined,
          title: l10n.assessmentResults,
          description: l10n.resultsWillAppearWhenThe,
          onTap: _showComingSoonMessage,
        ),
      ],
    );
  }

 
  // ==================================================
  // REUSABLE WIDGETS
  // ==================================================

  void _selectTab(int index) {
    setState(() {
      _selectedIndex = index;
    });
  }

  Widget _buildStatusCard({
    required IconData icon,
    required String title,
    required String description,
    required String buttonText,
    required VoidCallback onTap,
  }) {
    final theme = Theme.of(context);

    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: theme.colorScheme.primary.withValues(alpha: 0.09),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: theme.colorScheme.primary.withValues(alpha: 0.20),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, size: 32, color: theme.colorScheme.primary),
          const SizedBox(height: 14),
          Text(
            title,
            style: theme.textTheme.titleLarge?.copyWith(
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 8),
          Text(description),
          const SizedBox(height: 16),
          SizedBox(
            width: double.infinity,
            child: FilledButton(
              onPressed: onTap,
              child: Text(buttonText),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildQuickAction({
    required IconData icon,
    required String title,
    required VoidCallback onTap,
  }) {
    final theme = Theme.of(context);

    return Card(
      elevation: 0,
      color: theme.colorScheme.surfaceContainerHighest
          .withValues(alpha: 0.45),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(16),
        child: Padding(
          padding: const EdgeInsets.symmetric(
            vertical: 22,
            horizontal: 12,
          ),
          child: Column(
            children: [
              Icon(icon, size: 32, color: theme.colorScheme.primary),
              const SizedBox(height: 10),
              Text(
                title,
                textAlign: TextAlign.center,
                style: theme.textTheme.titleSmall?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildInfoCard({
    required IconData icon,
    required String title,
    required String description,
  }) {
    final theme = Theme.of(context);

    return Card(
      elevation: 0,
      color: theme.colorScheme.surfaceContainerHighest
          .withValues(alpha: 0.35),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, size: 28, color: theme.colorScheme.primary),
            const SizedBox(width: 14),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: theme.textTheme.titleSmall?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(description),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildFeatureCard({
    required IconData icon,
    required String title,
    required String description,
    required VoidCallback onTap,
  }) {
    final theme = Theme.of(context);

    return Card(
      elevation: 0,
      color: theme.colorScheme.surfaceContainerHighest
          .withValues(alpha: 0.35),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
      child: ListTile(
        contentPadding: const EdgeInsets.all(14),
        leading: CircleAvatar(
          backgroundColor:
              theme.colorScheme.primary.withValues(alpha: 0.10),
          child: Icon(icon, color: theme.colorScheme.primary),
        ),
        title: Text(
          title,
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
        subtitle: Padding(
          padding: const EdgeInsets.only(top: 6),
          child: Text(description),
        ),
        trailing: const Icon(Icons.arrow_forward_ios, size: 16),
        onTap: onTap,
      ),
    );
  }

  // ==================================================
  // ACTIONS
  // ==================================================

  void _showComingSoonMessage() {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          l10n.weWillImplementThisFeature,
        ),
      ),
    );
  }
}
