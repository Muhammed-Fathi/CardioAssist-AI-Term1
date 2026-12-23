
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

class AppSettings {
  AppSettings._();

  static const String _languageKey = 'app_language';
  static const String _themeKey = 'app_theme';

  static final ValueNotifier<Locale> locale =
      ValueNotifier<Locale>(const Locale('en'));

  static final ValueNotifier<ThemeMode> themeMode =
      ValueNotifier<ThemeMode>(ThemeMode.light);

  static Future<void> initialize() async {
    final preferences = await SharedPreferences.getInstance();

    final savedLanguage = preferences.getString(_languageKey);
    final savedTheme = preferences.getString(_themeKey);

    if (savedLanguage == 'ar' || savedLanguage == 'en') {
      locale.value = Locale(savedLanguage!);
    }

    if (savedTheme == 'dark') {
      themeMode.value = ThemeMode.dark;
    } else {
      themeMode.value = ThemeMode.light;
    }
  }

  static Future<void> changeLocale(Locale newLocale) async {
    if (newLocale.languageCode != 'ar' &&
        newLocale.languageCode != 'en') {
      return;
    }

    locale.value = newLocale;

    final preferences = await SharedPreferences.getInstance();
    await preferences.setString(
      _languageKey,
      newLocale.languageCode,
    );
  }

  static Future<void> changeLanguage(String languageCode) async {
    await changeLocale(Locale(languageCode));
  }

  static Future<void> changeThemeMode(ThemeMode newThemeMode) async {
    themeMode.value = newThemeMode;

    final preferences = await SharedPreferences.getInstance();
    await preferences.setString(
      _themeKey,
      newThemeMode == ThemeMode.dark ? 'dark' : 'light',
    );
  }

  static Future<void> changeTheme(bool isDark) async {
    await changeThemeMode(
      isDark ? ThemeMode.dark : ThemeMode.light,
    );
  }
}
