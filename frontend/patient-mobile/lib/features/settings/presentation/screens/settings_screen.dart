
import 'package:flutter/material.dart';
import '../../../../core/localization/settings_strings.dart';
import '../../../../core/settings/app_settings.dart';

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final l10n = SettingsStrings.of(context);
    final theme = Theme.of(context);
    final colors = theme.colorScheme;

    return Scaffold(
      appBar: AppBar(
        title: Text(
          l10n.settings,
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
      ),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          _sectionTitle(
            l10n.appearanceLanguage,
            colors,
          ),
          const SizedBox(height: 12),

          Card(
            elevation: 0,
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Icon(Icons.language, color: colors.primary),
                      const SizedBox(width: 12),
                      Text(
                        l10n.appLanguage,
                        style: theme.textTheme.titleMedium?.copyWith(
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 14),
                  ValueListenableBuilder<Locale>(
                    valueListenable: AppSettings.locale,
                    builder: (context, locale, _) {
                      return SegmentedButton<String>(
                        segments: const [
                          ButtonSegment(
                            value: 'en',
                            label: Text('English'),
                          ),
                          ButtonSegment(
                            value: 'ar',
                            label: Text('العربية'),
                          ),
                        ],
                        selected: {locale.languageCode},
                        onSelectionChanged: (selection) {
                          AppSettings.changeLanguage(selection.first);
                        },
                      );
                    },
                  ),
                ],
              ),
            ),
          ),

          const SizedBox(height: 12),

          Card(
            elevation: 0,
            child: ValueListenableBuilder<ThemeMode>(
              valueListenable: AppSettings.themeMode,
              builder: (context, mode, _) {
                final isDark = mode == ThemeMode.dark;

                return SwitchListTile(
                  secondary: Icon(
                    isDark ? Icons.dark_mode : Icons.light_mode,
                    color: colors.primary,
                  ),
                  title: Text(
                    l10n.darkMode,
                    style: const TextStyle(fontWeight: FontWeight.w600),
                  ),
                  subtitle: Text(
                    l10n.switchTheApplicationToDark,
                  ),
                  value: isDark,
                  onChanged: AppSettings.changeTheme,
                );
              },
            ),
          ),

          const SizedBox(height: 28),

          _sectionTitle(
            l10n.about,
            colors,
          ),
          const SizedBox(height: 12),

          Card(
            elevation: 0,
            child: ListTile(
              leading: Icon(
                Icons.favorite_outline,
                color: colors.primary,
              ),
              title: Text(
                l10n.cardioassistAi,
                style: const TextStyle(fontWeight: FontWeight.w600),
              ),
              subtitle: Text(
                l10n.aiAssistedPlatformForCoronary,
              ),
            ),
          ),

          const SizedBox(height: 12),

          Card(
            elevation: 0,
            child: ListTile(
              leading: Icon(
                Icons.info_outline,
                color: colors.primary,
              ),
              title: Text(
                l10n.appVersion,
              ),
              subtitle: const Text('1.0.0'),
            ),
          ),
        ],
      ),
    );
  }

  Widget _sectionTitle(String title, ColorScheme colors) {
    return Text(
      title,
      style: TextStyle(
        color: colors.primary,
        fontSize: 17,
        fontWeight: FontWeight.bold,
      ),
    );
  }
}
