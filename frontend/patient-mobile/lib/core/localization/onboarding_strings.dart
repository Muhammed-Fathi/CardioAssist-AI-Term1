import 'package:flutter/material.dart';

class AppStrings {
  final Locale locale;

  AppStrings(this.locale);

  bool get isArabic => locale.languageCode == 'ar';

  String get appName =>
      isArabic ? 'CardioAssist AI' : 'CardioAssist AI';

  String get skip => isArabic ? 'تخطي' : 'Skip';

  String get next => isArabic ? 'التالي' : 'Next';

  String get getStarted =>
      isArabic ? 'ابدأ الآن' : 'Get Started';

  String get page1Title =>
      isArabic ? 'قلبك أولويتنا' : 'Your Heart, Our Priority.';

  String get page1Description => isArabic
      ? 'ابدأ رحلتك نحو صحة أفضل للقلب مع CardioAssist AI.'
      : 'Start your journey towards better heart health with CardioAssist AI.';

  String get page2Title =>
      isArabic ? 'تابع صحة قلبك' : 'Monitor Your Heart Health.';

  String get page2Description => isArabic
      ? 'تابع بياناتك الصحية وسجل قياساتك بسهولة في مكان واحد.'
      : 'Track your health data and manage your measurements in one place.';

  String get page3Title =>
      isArabic ? 'افهم صحة قلبك بشكل أفضل' : 'Understand Your Heart Better.';

  String get page3Description => isArabic
      ? 'اكتشف تقييم مخاطر القلب المدعوم بالذكاء الاصطناعي وافهم العوامل المؤثرة في النتيجة.'
      : 'Explore AI-powered heart risk assessment and understand the factors behind your results.';

  String get language => isArabic ? 'العربية' : 'English';

  String get welcomeMessage => isArabic
      ? 'أهلاً بك في CardioAssist AI'
      : 'Welcome to CardioAssist AI';
}
