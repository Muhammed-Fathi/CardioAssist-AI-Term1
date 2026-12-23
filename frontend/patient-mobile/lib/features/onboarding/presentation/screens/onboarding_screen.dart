
import 'package:flutter/material.dart';
import '../../../../core/localization/onboarding_strings.dart';
import '../models/onboarding_model.dart';
import '../widgets/onboarding_page.dart';
import '../widgets/onboarding_indicator.dart';
import '../widgets/onboarding_button.dart';

class OnboardingScreen extends StatefulWidget {
  final Locale locale;
  final ValueChanged<Locale> onLocaleChanged;

  final ThemeMode themeMode;
  final ValueChanged<ThemeMode> onThemeModeChanged;

  final VoidCallback onGetStarted;

  const OnboardingScreen({
    super.key,
    required this.locale,
    required this.onLocaleChanged,
    required this.themeMode,
    required this.onThemeModeChanged,
    required this.onGetStarted,
  });

  @override
  State<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends State<OnboardingScreen> {
  final PageController _pageController = PageController();

  int _currentIndex = 0;

  @override
  void dispose() {
    _pageController.dispose();
    super.dispose();
  }

  List<OnboardingModel> _getPages(AppStrings strings) {
    return [
      OnboardingModel(
        title: strings.page1Title,
        description: strings.page1Description,
        illustrationIndex: 0,
      ),
      OnboardingModel(
        title: strings.page2Title,
        description: strings.page2Description,
        illustrationIndex: 1,
      ),
      OnboardingModel(
        title: strings.page3Title,
        description: strings.page3Description,
        illustrationIndex: 2,
      ),
    ];
  }

  void _nextPage() {
    if (_currentIndex < 2) {
      _pageController.nextPage(
        duration: const Duration(milliseconds: 450),
        curve: Curves.easeInOut,
      );
    } else {
      widget.onGetStarted();
    }
  }

  void _skipOnboarding() {
    _pageController.animateToPage(
      2,
      duration: const Duration(milliseconds: 450),
      curve: Curves.easeInOut,
    );
  }

  void _toggleLanguage() {
    final newLocale = widget.locale.languageCode == 'en'
        ? const Locale('ar')
        : const Locale('en');

    widget.onLocaleChanged(newLocale);
  }

  void _toggleTheme() {
    final newTheme = widget.themeMode == ThemeMode.light
        ? ThemeMode.dark
        : ThemeMode.light;

    widget.onThemeModeChanged(newTheme);
  }

  @override
  Widget build(BuildContext context) {
    final strings = AppStrings(widget.locale);
    final pages = _getPages(strings);

    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 12, 20, 20),
          child: Column(
            children: [
              // Top Bar
              Row(
                children: [
                  Text(
                    strings.appName,
                    style: TextStyle(
                      color: Theme.of(context).colorScheme.primary,
                      fontWeight: FontWeight.bold,
                      fontSize: 17,
                    ),
                  ),

                  const Spacer(),

                  // Language Button
                  TextButton(
                    onPressed: _toggleLanguage,
                    child: Text(
                      widget.locale.languageCode == 'en'
                          ? 'عربي'
                          : 'English',
                      style: TextStyle(
                        color: Theme.of(context).colorScheme.primary,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),

                  // Theme Button
                  IconButton(
                    onPressed: _toggleTheme,
                    icon: Icon(
                      isDark
                          ? Icons.light_mode_rounded
                          : Icons.dark_mode_rounded,
                      color: Theme.of(context).colorScheme.primary,
                    ),
                    tooltip: isDark ? 'Light Mode' : 'Dark Mode',
                  ),

                  // Skip Button
                  TextButton(
                    onPressed: _skipOnboarding,
                    child: Text(
                      strings.skip,
                      style: TextStyle(
                        color: Theme.of(context).colorScheme.primary,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                ],
              ),

              // Pages
              Expanded(
                child: PageView.builder(
                  controller: _pageController,
                  itemCount: pages.length,
                  onPageChanged: (index) {
                    setState(() {
                      _currentIndex = index;
                    });
                  },
                  itemBuilder: (context, index) {
                    return OnboardingPage(
                      key: ValueKey(
                        '${widget.locale.languageCode}-$index',
                      ),
                      model: pages[index],
                      strings: strings,
                    );
                  },
                ),
              ),

              const SizedBox(height: 16),

              // Page Indicator
              OnboardingIndicator(
                currentIndex: _currentIndex,
                pageCount: pages.length,
              ),

              const SizedBox(height: 28),

              // Next / Get Started
              OnboardingButton(
                text: _currentIndex == 2
                    ? strings.getStarted
                    : strings.next,
                onPressed: _nextPage,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
