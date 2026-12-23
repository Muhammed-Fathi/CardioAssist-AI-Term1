import 'package:flutter/material.dart';

/// Base class for every strings file: picks English or Arabic.
class L10n {
  final bool isArabic;

  L10n(BuildContext context)
      : isArabic = Localizations.localeOf(context).languageCode == 'ar';

  String pick(String en, String ar) => isArabic ? ar : en;
}
