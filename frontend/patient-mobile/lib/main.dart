
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';

import 'core/di/app_dependencies.dart';
import 'core/theme/app_theme.dart';
import 'core/settings/app_settings.dart';
import 'features/onboarding/presentation/screens/onboarding_screen.dart';
import 'features/auth/presentation/screens/login_screen.dart';
import 'features/home/presentation/screens/patient_home_screen.dart';

final GlobalKey<NavigatorState> navigatorKey = GlobalKey<NavigatorState>();

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  await AppSettings.initialize();

  // A rejected session sends the patient back to the login screen.
  AppDependencies.apiClient.onSessionExpired = () {
    navigatorKey.currentState?.pushAndRemoveUntil(
      MaterialPageRoute(builder: (_) => const LoginScreen()),
      (route) => false,
    );
  };

  runApp(const CardioAssistApp());
}

class CardioAssistApp extends StatelessWidget {
  const CardioAssistApp({super.key});

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<Locale>(
      valueListenable: AppSettings.locale,
      builder: (context, currentLocale, _) {
        return ValueListenableBuilder<ThemeMode>(
          valueListenable: AppSettings.themeMode,
          builder: (context, currentThemeMode, _) {
            return MaterialApp(
              title: 'CardioAssist AI',
              debugShowCheckedModeBanner: false,

              locale: currentLocale,

              supportedLocales: const [
                Locale('en'),
                Locale('ar'),
              ],

              localizationsDelegates: const [
                GlobalMaterialLocalizations.delegate,
                GlobalWidgetsLocalizations.delegate,
                GlobalCupertinoLocalizations.delegate,
              ],

              theme: AppTheme.lightTheme,
              darkTheme: AppTheme.darkTheme,
              themeMode: currentThemeMode,

              navigatorKey: navigatorKey,
              home: const _StartScreen(),
            );
          },
        );
      },
    );
  }
}

/// Opens the home screen for a remembered patient, otherwise onboarding.
class _StartScreen extends StatefulWidget {
  const _StartScreen();

  @override
  State<_StartScreen> createState() => _StartScreenState();
}

class _StartScreenState extends State<_StartScreen> {
  late final Future<bool> _restored = AppDependencies.restoreSession();

  @override
  Widget build(BuildContext context) {
    // Rebuild when the language or theme changes.
    Localizations.localeOf(context);
    Theme.of(context);

    return FutureBuilder<bool>(
      future: _restored,
      builder: (context, snapshot) {
        if (!snapshot.hasData) {
          return const Scaffold(
            body: Center(child: CircularProgressIndicator()),
          );
        }

        if (snapshot.data!) return const PatientHomeScreen();

        return OnboardingScreen(
          locale: AppSettings.locale.value,
          onLocaleChanged: AppSettings.changeLocale,
          themeMode: AppSettings.themeMode.value,
          onThemeModeChanged: AppSettings.changeThemeMode,
          onGetStarted: () {
            Navigator.of(context).push(
              MaterialPageRoute(builder: (_) => const LoginScreen()),
            );
          },
        );
      },
    );
  }
}
