import 'common_strings.dart';

class AccountStrings extends CommonStrings {
  AccountStrings.of(super.context) : super.of();

  String get title => pick('Account & Security', 'الحساب والأمان');
  String get changePassword => pick('Change password', 'تغيير كلمة المرور');
  String get currentPassword => pick('Current password', 'كلمة المرور الحالية');
  String get newPassword =>
      pick('New password (12+ characters)', 'كلمة المرور الجديدة (12 على الأقل)');
  String get wrongPassword =>
      pick('Current password is wrong.', 'كلمة المرور الحالية غير صحيحة.');
  String get sessions => pick('Active sessions', 'الجلسات المفتوحة');
  String get thisDevice => pick('This device', 'هذا الجهاز');
  String get link => pick('Link a doctor', 'ربط دكتور');
  String get code => pick('Invitation code', 'كود الدعوة');
  String get identifier => pick('Patient identifier', 'رقم تعريف المريض');
  String get agreeLink => pick('Agree and link', 'موافقة وربط');
  String get unlink => pick('Remove my doctor', 'إلغاء ربط الدكتور');
  String get noDoctor => pick('No linked doctor.', 'لا يوجد دكتور مرتبط.');
  String get consent => pick('Withdraw consent', 'سحب الموافقة');
  String get sure => pick('Are you sure?', 'هل أنتِ متأكدة؟');
  String get cancel => pick('Cancel', 'إلغاء');
  String get ok => pick('OK', 'موافق');
  String get done => pick('Done.', 'تم.');
  String get timeline => pick('Full history', 'السجل الكامل');
  String get explanation => pick('Explanation', 'شرح التقييم');
}