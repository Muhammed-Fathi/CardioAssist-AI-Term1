import 'common_strings.dart';

class AuthStrings extends CommonStrings {
  AuthStrings.of(super.context) : super.of();

  String get ok => pick(
        'OK',
        'حسنًا',
      );
  String get ar => pick(
        'ar',
        'en',
      );
  String get text => pick(
        'العربية',
        'English',
      );
  String get yourHeartHealthOurPriority => pick(
        'Your heart health, our priority.',
        'صحة قلبك أولويتنا.',
      );
  String get welcomeBack => pick(
        'Welcome Back!',
        'أهلاً بعودتك!',
      );
  String get signInToContinueTo => pick(
        'Sign in to continue to your account.',
        'سجلي الدخول للمتابعة إلى حسابك.',
      );
  String get enterYourEmail => pick(
        'Enter your email',
        'أدخلي بريدك الإلكتروني',
      );
  String get pleaseEnterYourEmail => pick(
        'Please enter your email',
        'من فضلك أدخلي البريد الإلكتروني',
      );
  String get pleaseEnterAValidEmail => pick(
        'Please enter a valid email',
        'من فضلك أدخلي بريدًا إلكترونيًا صحيحًا',
      );
  String get password => pick(
        'Password',
        'كلمة المرور',
      );
  String get enterYourPassword => pick(
        'Enter your password',
        'أدخلي كلمة المرور',
      );
  String get pleaseEnterYourPassword => pick(
        'Please enter your password',
        'من فضلك أدخلي كلمة المرور',
      );
  String get rememberMe => pick(
        'Remember Me',
        'تذكرني',
      );
  String get passwordResetIsNotAvailable => pick(
        'Password reset is not available in the current backend.',
        'استعادة كلمة المرور غير متاحة حاليًا.',
      );
  String get forgotPassword => pick(
        'Forgot Password?',
        'نسيتِ كلمة المرور؟',
      );
  String get login => pick(
        'Login',
        'تسجيل الدخول',
      );
  String get dontHaveAnAccount => pick(
        'Don\'t have an account?',
        'ليس لديك حساب؟',
      );
  String get createAccount => pick(
        'Create Account',
        'إنشاء حساب',
      );
  String get enterYourPhoneNumber => pick(
        'Enter your phone number',
        'أدخلي رقم التليفون',
      );
  String get enterAValidPhoneNumber => pick(
        'Enter a valid phone number',
        'رقم التليفون غير صحيح',
      );
  String get enterYourEmail2 => pick(
        'Enter your email',
        'أدخلي البريد الإلكتروني',
      );
  String get enterAValidEmailAddress => pick(
        'Enter a valid email address',
        'البريد الإلكتروني غير صحيح',
      );
  String get useTheEmailAssociatedWith => pick(
        'Use the email associated with your invitation',
        'استخدمي البريد المرتبط بدعوة التسجيل',
      );
  String get enterYourPatientIdentifier => pick(
        'Enter your patient identifier',
        'أدخلي رقم تعريف المريض',
      );
  String get expectedFormatDemoId15386 => pick(
        'Expected format: DEMO-ID-15386',
        'الصيغة المطلوبة مثل DEMO-ID-15386',
      );
  String get passwordMustBeAtLeast => pick(
        'Password must be at least 12 bytes',
        'كلمة المرور يجب أن تكون 12 بايت على الأقل',
      );
  String get confirmYourPassword => pick(
        'Confirm your password',
        'أعيدي كتابة كلمة المرور',
      );
  String get passwordsDoNotMatch => pick(
        'Passwords do not match',
        'كلمتا المرور غير متطابقتين',
      );
  String get youMustAcceptTheConsent => pick(
        'You must accept the consent first',
        'يجب الموافقة على الشروط أولاً',
      );
  String get registrationSuccessful => pick(
        'Registration successful',
        'تم إنشاء الحساب',
      );
  String get yourRegistrationRequestWasSubmitted => pick(
        'Your registration request was submitted successfully. You can return to login.',
        'تم إرسال طلب إنشاء الحساب بنجاح. يمكنك العودة إلى تسجيل الدخول.',
      );
  String get backToLogin => pick(
        'Back to Login',
        'العودة للدخول',
      );
  String get joinCardioassistAi => pick(
        'Join CardioAssist AI',
        'انضمي إلى CardioAssist AI',
      );
  String get enterYourPersonalDetailsAnd => pick(
        'Enter your personal details and the invitation information provided by your doctor.',
        'أدخلي بياناتك وبيانات الدعوة التي حصلتِ عليها من الطبيب لإنشاء حسابك.',
      );
  String get fullName => pick(
        'Full Name',
        'الاسم بالكامل',
      );
  String get accessCode => pick(
        'Access Code',
        'كود الدعوة',
      );
  String get patientIdentifier => pick(
        'Patient Identifier',
        'رقم تعريف المريض',
      );
  String get confirmPassword => pick(
        'Confirm Password',
        'تأكيد كلمة المرور',
      );
  String get iConsentToTheProcessing => pick(
        'I consent to the processing and use of my health data according to the privacy policy.',
        'أوافق على معالجة بياناتي الصحية واستخدامها وفقًا لسياسة الخصوصية.',
      );
  String get createAccount2 => pick(
        'Create Account',
        'إنشاء الحساب',
      );
  String get alreadyHaveAnAccountLogin => pick(
        'Already have an account? Login',
        'لديك حساب بالفعل؟ تسجيل الدخول',
      );
}
