import 'package:flutter/material.dart';

import '../errors/api_exception.dart';
import 'l10n.dart';

/// Texts shared by more than one feature, and error messages.
class CommonStrings extends L10n {
  CommonStrings.of(super.context);

  String get notSpecified => pick(
        'Not specified',
        'غير محدد',
      );
  String get assessmentId => pick(
        'Assessment ID',
        'رقم التقييم',
      );
  String get cadAssessment => pick(
        'CAD Assessment',
        'تقييم CAD',
      );
  String get refresh => pick(
        'Refresh',
        'تحديث',
      );
  String get tryAgain => pick(
        'Try again',
        'إعادة المحاولة',
      );
  String get emailAddress => pick(
        'Email Address',
        'البريد الإلكتروني',
      );
  String get thisFieldIsRequired => pick(
        'This field is required',
        'هذا الحقل مطلوب',
      );
  String get phoneNumber => pick(
        'Phone Number',
        'رقم التليفون',
      );
  String get uploadMedicalReport => pick(
        'Upload Medical Report',
        'رفع تقرير طبي',
      );
  String get settings => pick(
        'Settings',
        'الإعدادات',
      );
  String get delivered => pick(
        'Delivered',
        'تم التسليم',
      );
  String get notifications => pick(
        'Notifications',
        'الإشعارات',
      );
  String get messages => pick(
        'Messages',
        'الرسائل',
      );

  String errorText(Object error) {
    final code = error is ApiException ? error.code : null;
    switch (code) {
      case 'network':
        return pick('Unable to connect to the server.', 'تعذر الاتصال بالخادم.');
      case 'invalid_credentials':
        return pick('Wrong email or password.', 'البريد الإلكتروني أو كلمة المرور غير صحيحة.');
      case 'rate_limited':
        return pick('Too many attempts. Please try again later.', 'محاولات كثيرة. حاولي مرة أخرى لاحقًا.');
      case 'invalid_session':
        return pick('Your session has expired. Please log in again.', 'انتهت الجلسة. سجلي الدخول مرة أخرى.');
      case 'authentication_required':
        return pick('Your session has expired. Please log in again.', 'انتهت الجلسة. سجلي الدخول مرة أخرى.');
      case 'invalid_invitation':
        return pick('The invitation code is not valid.', 'كود الدعوة غير صالح.');
      case 'account_registration_unavailable':
        return pick('This account cannot be created.', 'لا يمكن إنشاء هذا الحساب.');
      case 'subject_identity_conflict':
        return pick('This patient identifier cannot be used.', 'لا يمكن استخدام رقم تعريف المريض هذا.');
      case 'invalid_demo_identifier':
        return pick('Check the patient identifier and email.', 'راجعي رقم تعريف المريض والبريد الإلكتروني.');
      case 'password_policy_violation':
        return pick('The password does not meet the requirements.', 'كلمة المرور لا تحقق الشروط.');
      case 'validation_failed':
        return pick('Please check the data you entered.', 'راجعي البيانات المدخلة.');
      case 'invalid_panel_input':
        return pick('Please check the medical values.', 'راجعي القيم الطبية المدخلة.');
      case 'consent_required':
        return pick('Consent is required.', 'الموافقة مطلوبة.');
      case 'not_patient':
        return pick('This app is for patients only.', 'هذا التطبيق للمرضى فقط.');
      case 'no_active_doctor':
        return pick('No active doctor assignment was found.', 'لا يوجد طبيب مرتبط بحسابك حاليًا.');
      case 'multiple_doctors':
        return pick('More than one active doctor was found.', 'يوجد أكثر من طبيب نشط مرتبط بحسابك.');
            case 'worker_unavailable':
        return pick('Report reading service is unavailable.',
            'خدمة قراءة التقارير غير متاحة.');
      case 'invalid_document_content':
      case 'unsupported_media_type':
        return pick('Only the demo sample files are accepted.',
            'المقبول فقط ملفات العينة التجريبية.');
      case 'payload_too_large':
        return pick('The file is too large.', 'حجم الملف كبير.');
      case 'document_limit_reached':
        return pick('Document limit reached.', 'وصلتِ للحد الأقصى للمستندات.');
      default:
        return pick(
          'Something went wrong. Please try again.',
          'حدث خطأ. حاولي مرة أخرى.',
        );
    }
  }
}
