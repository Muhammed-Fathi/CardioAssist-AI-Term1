import 'common_strings.dart';

class ProfileStrings extends CommonStrings {
  ProfileStrings.of(super.context) : super.of();

  String get patient => pick(
        'Patient',
        'مريض',
      );
  String get doctor => pick(
        'Doctor',
        'طبيب',
      );
  String get administrator => pick(
        'Administrator',
        'مسؤول',
      );
  String get active => pick(
        'Active',
        'نشط',
      );
  String get pending => pick(
        'Pending',
        'قيد الانتظار',
      );
  String get suspended => pick(
        'Suspended',
        'موقوف',
      );
  String get disabled => pick(
        'Disabled',
        'معطل',
      );
  String get cardioassistUser => pick(
        'CardioAssist User',
        'مستخدم CardioAssist',
      );
  String get unavailable => pick(
        'Unavailable',
        'غير متاح',
      );
  String get accountInformation => pick(
        'Account Information',
        'معلومات الحساب',
      );
  String get displayName => pick(
        'Display Name',
        'الاسم',
      );
  String get accountRole => pick(
        'Account Role',
        'نوع الحساب',
      );
  String get accountStatus => pick(
        'Account Status',
        'حالة الحساب',
      );
  String get profileId => pick(
        'Profile ID',
        'رقم الملف الشخصي',
      );
  String get refreshInformation => pick(
        'Refresh Information',
        'تحديث البيانات',
      );
  String get logout => pick(
        'Logout',
        'تسجيل الخروج',
      );
  String get myProfile => pick(
        'My Profile',
        'الملف الشخصي',
      );
  String get unableToLoadAccountInformation => pick(
        'Unable to load account information.',
        'تعذر تحميل بيانات الحساب.',
      );
  String get tryAgain2 => pick(
        'Try Again',
        'إعادة المحاولة',
      );
  String get noAccountInformationAvailable => pick(
        'No account information available.',
        'لا توجد بيانات للحساب.',
      );
}
