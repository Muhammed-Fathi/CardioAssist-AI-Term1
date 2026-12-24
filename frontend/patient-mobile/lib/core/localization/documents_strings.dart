import 'common_strings.dart';

class DocumentsStrings extends CommonStrings {
  DocumentsStrings.of(super.context) : super.of();

  String get title => pick('My Documents', 'مستنداتي');
  String get empty => pick('No documents yet.', 'لا توجد مستندات بعد.');
  String get review => pick('Review values', 'مراجعة القيم');
  String get confirm => pick('Confirm', 'تأكيد');
  String get confirmed => pick('Confirmed', 'تم التأكيد');
  String get demoAck => pick(
      'I confirm these are demo values.', 'أؤكد أن هذه قيم تجريبية.');
  String get labReport => pick('Lab report', 'تقرير تحاليل');
  String get cardiacReport => pick('Cardiac report', 'تقرير قلب');

  String field(String name) => switch (name) {
        'age' => pick('Age', 'العمر'),
        'sex' => pick('Sex (0 female, 1 male)', 'الجنس (0 أنثى، 1 ذكر)'),
        'cp' => pick('Chest pain type (1-4)', 'نوع ألم الصدر (1-4)'),
        'trestbps' => pick('Blood pressure', 'ضغط الدم'),
        'restecg' => pick('Resting ECG (0-2)', 'رسم القلب (0-2)'),
        _ => name,
      };

    String get attachHint => pick(
      'Checked documents are attached to your next assessment (up to 5).',
      'المستندات المحددة هتترفق بالتقييم الجاي (5 بحد أقصى).');
}