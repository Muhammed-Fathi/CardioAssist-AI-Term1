import 'common_strings.dart';

class SettingsStrings extends CommonStrings {
  SettingsStrings.of(super.context) : super.of();

  String get appearanceLanguage => pick(
        'Appearance & Language',
        'المظهر واللغة',
      );
  String get appLanguage => pick(
        'App Language',
        'لغة التطبيق',
      );
  String get darkMode => pick(
        'Dark Mode',
        'الوضع الداكن',
      );
  String get switchTheApplicationToDark => pick(
        'Switch the application to dark appearance',
        'تغيير مظهر التطبيق إلى الوضع الداكن',
      );
  String get about => pick(
        'About',
        'عن التطبيق',
      );
  String get cardioassistAi => pick(
        'CardioAssist AI',
        'CardioAssist AI',
      );
  String get aiAssistedPlatformForCoronary => pick(
        'AI-assisted platform for coronary artery disease assessment',
        'منصة ذكية لدعم تقييم أمراض الشرايين التاجية',
      );
  String get appVersion => pick(
        'App Version',
        'إصدار التطبيق',
      );
}
