
import 'package:flutter/material.dart';
import '../../../../core/localization/profile_strings.dart';

import '../../../../core/di/app_dependencies.dart';
import '../../../auth/domain/entities/account.dart';
import '../../../auth/presentation/screens/login_screen.dart';
import '../../../settings/presentation/screens/settings_screen.dart';
import '../../domain/entities/patient_details.dart';
import '../../../../core/localization/account_strings.dart';
import '../../../account/presentation/screens/account_screen.dart';

class ProfileScreen extends StatefulWidget {
  const ProfileScreen({super.key});

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  bool _isLoading = true;
  bool _hasError = false;
  Account? _profile;
  PatientDetails _details = const PatientDetails();

  ProfileStrings get l10n => ProfileStrings.of(context);

  @override
  void initState() {
    super.initState();
    _loadProfile();
  }

  Future<void> _loadProfile() async {
    setState(() {
      _isLoading = true;
      _hasError = false;
    });

    try {
      final account = await AppDependencies.auth.currentAccount();
      final details =
          await AppDependencies.patientDetails.load(account.userId);

      if (!mounted) return;

      setState(() {
        _profile = account;
        _details = details;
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

  Future<void> _logout() async {
    try {
      await AppDependencies.auth.logout();
    } catch (_) {
      // The local session is cleared even if the server is unreachable.
    }

    if (!mounted) return;

    Navigator.of(context, rootNavigator: true).pushAndRemoveUntil(
      MaterialPageRoute(builder: (_) => const LoginScreen()),
      (route) => false,
    );
  }

  String _roleLabel(String? role) {
    switch (role?.toLowerCase()) {
      case 'patient':
        return l10n.patient;
      case 'doctor':
        return l10n.doctor;
      case 'admin':
        return l10n.administrator;
      default:
        return role ?? (l10n.notSpecified);
    }
  }

  String _statusLabel(String? status) {
    switch (status?.toUpperCase()) {
      case 'ACTIVE':
        return l10n.active;
      case 'PENDING':
        return l10n.pending;
      case 'SUSPENDED':
        return l10n.suspended;
      case 'DISABLED':
        return l10n.disabled;
      default:
        return status ?? (l10n.notSpecified);
    }
  }

  Widget _buildInfoCard({
    required IconData icon,
    required String title,
    required String value,
  }) {
    final theme = Theme.of(context);

    return Container(
      margin: const EdgeInsets.only(bottom: 14),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: theme.colorScheme.surface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: theme.dividerColor),
      ),
      child: Row(
        children: [
          Container(
            width: 46,
            height: 46,
            decoration: BoxDecoration(
              color: theme.colorScheme.primary.withValues(alpha: 0.10),
              borderRadius: BorderRadius.circular(13),
            ),
            child: Icon(
              icon,
              color: theme.colorScheme.primary,
            ),
          ),
          const SizedBox(width: 14),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: theme.colorScheme.onSurfaceVariant,
                  ),
                ),
                const SizedBox(height: 5),
                SelectableText(
                  value,
                  style: theme.textTheme.bodyLarge?.copyWith(
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildProfileContent() {
    final data = _profile!;

    final displayName = _details.fullName ??
        (l10n.cardioassistUser);

    final email = _details.email ?? (l10n.unavailable);

    final phone = _details.phone ?? (l10n.unavailable);

    final role = data.role;
    final status = data.status;
    final profileId = data.profileId;

    return RefreshIndicator(
      onRefresh: _loadProfile,
      child: ListView(
        physics: const AlwaysScrollableScrollPhysics(),
        padding: const EdgeInsets.all(20),
        children: [
          const SizedBox(height: 12),

          Center(
            child: Container(
              width: 100,
              height: 100,
              decoration: BoxDecoration(
                color: Theme.of(context)
                    .colorScheme
                    .primary
                    .withValues(alpha: 0.12),
                shape: BoxShape.circle,
              ),
              child: Icon(
                Icons.person_outline_rounded,
                size: 55,
                color: Theme.of(context).colorScheme.primary,
              ),
            ),
          ),

          const SizedBox(height: 16),

          Center(
            child: Text(
              displayName,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
            ),
          ),

          const SizedBox(height: 6),

          Center(
            child: Text(
              email,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(context).colorScheme.onSurfaceVariant,
                  ),
            ),
          ),

          const SizedBox(height: 30),

          Text(
            l10n.accountInformation,
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
          ),

          const SizedBox(height: 16),

          _buildInfoCard(
            icon: Icons.person_outline,
            title: l10n.displayName,
            value: displayName,
          ),

          _buildInfoCard(
            icon: Icons.email_outlined,
            title: l10n.emailAddress,
            value: email,
          ),

          _buildInfoCard(
            icon: Icons.phone_outlined,
            title: l10n.phoneNumber,
            value: phone,
          ),

          _buildInfoCard(
            icon: Icons.badge_outlined,
            title: l10n.accountRole,
            value: _roleLabel(role),
          ),

          _buildInfoCard(
            icon: Icons.verified_user_outlined,
            title: l10n.accountStatus,
            value: _statusLabel(status),
          ),

          if (profileId != null)
            _buildInfoCard(
              icon: Icons.fingerprint,
              title: l10n.profileId,
              value: profileId,
            ),

          const SizedBox(height: 12),

          OutlinedButton.icon(
            onPressed: _loadProfile,
            icon: const Icon(Icons.refresh),
            label: Text(
              l10n.refreshInformation,
            ),
            style: OutlinedButton.styleFrom(
              padding: const EdgeInsets.symmetric(vertical: 14),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
            ),
          ),

          const SizedBox(height: 12),

          OutlinedButton.icon(
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute(builder: (_) => const AccountScreen()),
            ),
            icon: const Icon(Icons.security),
            label: Text(AccountStrings.of(context).title),
          ),

          const SizedBox(height: 12),

          OutlinedButton.icon(
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute(builder: (_) => const SettingsScreen()),
            ),
            icon: const Icon(Icons.settings_outlined),
            label: Text(
              l10n.settings,
            ),
            style: OutlinedButton.styleFrom(
              padding: const EdgeInsets.symmetric(vertical: 14),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
            ),
          ),

          const SizedBox(height: 12),

          OutlinedButton.icon(
            onPressed: _logout,
            icon: const Icon(Icons.logout),
            label: Text(
              l10n.logout,
            ),
            style: OutlinedButton.styleFrom(
              padding: const EdgeInsets.symmetric(vertical: 14),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
            ),
          ),

          const SizedBox(height: 24),

          Center(
            child: Text(
              'CardioAssist AI',
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: Theme.of(context).colorScheme.onSurfaceVariant,
                  ),
            ),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Theme.of(context).scaffoldBackgroundColor,
      appBar: AppBar(
        title: Text(l10n.myProfile),
        centerTitle: true,
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _hasError
              ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        const Icon(
                          Icons.person_off_outlined,
                          size: 60,
                          color: Colors.grey,
                        ),
                        const SizedBox(height: 16),
                        Text(
                          l10n.unableToLoadAccountInformation,
                          textAlign: TextAlign.center,
                        ),
                        const SizedBox(height: 16),
                        ElevatedButton.icon(
                          onPressed: _loadProfile,
                          icon: const Icon(Icons.refresh),
                          label: Text(
                            l10n.tryAgain2,
                          ),
                        ),
                      ],
                    ),
                  ),
                )
              : _profile == null
                  ? Center(
                      child: Text(
                        l10n.noAccountInformationAvailable,
                      ),
                    )
                  : _buildProfileContent(),
    );
  }
}
