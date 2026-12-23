import 'common_strings.dart';

class AssessmentStrings extends CommonStrings {
  AssessmentStrings.of(super.context) : super.of();

  String get enterAValidPositiveNumber => pick(
        'Enter a valid positive number',
        'أدخلي رقمًا صحيحًا أكبر من صفر',
      );
  String get pleaseSelectAnOption => pick(
        'Please select an option',
        'من فضلك اختاري إجابة',
      );
  String get yes => pick(
        'Yes',
        'نعم',
      );
  String get no => pick(
        'No',
        'لا',
      );
  String get pleaseAnswerAllMedicalHistory => pick(
        'Please answer all medical history questions.',
        'من فضلك أجيبي عن جميع أسئلة التاريخ الطبي.',
      );
  String get pleaseSpecifyYourChronicDiseases => pick(
        'Please specify your chronic diseases.',
        'من فضلك اكتبي أسماء الأمراض المزمنة.',
      );
  String get yourHealthProfileWasSaved => pick(
        'Your health profile was saved as a draft. Add Blood Pressure and Resting ECG to submit the assessment.',
        'تم حفظ بياناتك كمسودة. أضيفي ضغط الدم ورسم القلب لإرسال التقييم.',
      );
  String get assessmentSubmittedSuccessfullyAiScoring => pick(
        'Assessment submitted successfully. AI scoring is currently unavailable.',
        'تم إرسال التقييم بنجاح، لكن نتيجة تحليل الذكاء الاصطناعي غير متاحة حاليًا.',
      );
  String get submissionFailed => pick(
        'Submission failed',
        'فشل الإرسال',
      );
  String get manualHealthEntry => pick(
        'Manual Health Entry',
        'إدخال البيانات الصحية',
      );
  String get enterYourHealthInformationAccurately => pick(
        'Enter your health information accurately.',
        'أدخلي بياناتك الصحية بدقة.',
      );
  String get basicInformation => pick(
        'Basic Information',
        'البيانات الأساسية',
      );
  String get age => pick(
        'Age',
        'العمر',
      );
  String get enterYourAgeInYears => pick(
        'Enter your age in years',
        'أدخلي عمرك بالسنوات',
      );
  String get sex => pick(
        'Sex',
        'الجنس',
      );
  String get female => pick(
        'Female',
        'أنثى',
      );
  String get male => pick(
        'Male',
        'ذكر',
      );
  String get medicalMeasurements => pick(
        'Medical Measurements',
        'القياسات الطبية',
      );
  String get chestPainType => pick(
        'Chest Pain Type',
        'نوع ألم الصدر',
      );
  String get typicalAngina => pick(
        'Typical angina',
        'ذبحة صدرية نمطية',
      );
  String get atypicalAngina => pick(
        'Atypical angina',
        'ذبحة غير نمطية',
      );
  String get nonAnginalPain => pick(
        'Non-anginal pain',
        'ألم غير ذبحي',
      );
  String get asymptomatic => pick(
        'Asymptomatic',
        'بدون أعراض',
      );
  String get restingBloodPressure => pick(
        'Resting Blood Pressure',
        'ضغط الدم أثناء الراحة',
      );
  String get optional => pick(
        'Optional',
        'اختياري',
      );
  String get restingEcg => pick(
        'Resting ECG',
        'رسم القلب أثناء الراحة',
      );
  String get normal => pick(
        'Normal',
        'طبيعي',
      );
  String get stTWaveAbnormality => pick(
        'ST-T wave abnormality',
        'تغيرات موجة ST-T',
      );
  String get leftVentricularHypertrophy => pick(
        'Left ventricular hypertrophy',
        'تضخم البطين الأيسر',
      );
  String get cholesterolLevel => pick(
        'Cholesterol Level',
        'مستوى الكوليسترول',
      );
  String get enterLabResult => pick(
        'Enter lab result',
        'أدخلي نتيجة التحليل',
      );
  String get bloodSugarLevel => pick(
        'Blood Sugar Level',
        'مستوى السكر في الدم',
      );
  String get dailyHealthHabits => pick(
        'Daily Health Habits',
        'العادات الصحية اليومية',
      );
  String get dailyWaterIntake => pick(
        'Daily Water Intake',
        'كمية المياه اليومية',
      );
  String get example25 => pick(
        'Example: 2.5',
        'مثال: 2.5',
      );
  String get liters => pick(
        'Liters',
        'لتر',
      );
  String get doYouSmoke => pick(
        'Do you smoke?',
        'هل تدخن؟',
      );
  String get medicalHistory => pick(
        'Medical History',
        'التاريخ الطبي',
      );
  String get isThereAFamilyHistory => pick(
        'Is there a family history of heart disease?',
        'هل يوجد تاريخ عائلي لأمراض القلب؟',
      );
  String get doYouHaveChronicDiseases => pick(
        'Do you have chronic diseases?',
        'هل تعاني من أمراض مزمنة؟',
      );
  String get specifyYourChronicDiseases => pick(
        'Specify your chronic diseases',
        'اذكر الأمراض المزمنة',
      );
  String get exampleDiabetesHypertension => pick(
        'Example: Diabetes, hypertension...',
        'مثال: السكر، الضغط...',
      );
  String get pleaseSpecifyTheDiseases => pick(
        'Please specify the diseases',
        'من فضلك اذكري الأمراض',
      );
  String get continueLabel => pick(
        'Continue',
        'متابعة',
      );
  String get unableToSelectTheFile => pick(
        'Unable to select the file. Please try again.',
        'تعذر اختيار الملف. حاولي مرة أخرى.',
      );
  String get uploadYourMedicalReport => pick(
        'Upload Your Medical Report',
        'ارفعي تقريرك الطبي',
      );
  String get selectAMedicalReportFrom => pick(
        'Select a medical report from your device to continue.',
        'اختاري تقريرًا طبيًا من جهازك للمتابعة.',
      );
  String get chooseAFile => pick(
        'Choose a file',
        'اختاري ملفًا',
      );
  String get supportedFormatsPdfJpgJpeg => pick(
        'Supported formats: PDF, JPG, JPEG, PNG',
        'الصيغ المدعومة: PDF, JPG, JPEG, PNG',
      );
  String get browseFiles => pick(
        'Browse Files',
        'تصفح الملفات',
      );
  String get selectedFile => pick(
        'Selected File',
        'الملف المحدد',
      );
  String get removeFile => pick(
        'Remove file',
        'حذف الملف',
      );
  String get ocrProcessing => pick(
        'OCR Processing',
        'استخراج البيانات من التقرير',
      );
  String get automaticReportReadingAndData => pick(
        'Automatic report reading and data extraction are currently in progress. Your selected file will not be uploaded or analyzed yet.',
        'خاصية قراءة التقارير واستخراج البيانات تلقائيًا ما زالت قيد التطوير. لن يتم رفع الملف أو تحليله حاليًا.',
      );
  String get fileSelectedUploadAndOcr => pick(
        'File selected. Upload and OCR processing are not available yet.',
        'تم اختيار الملف. رفع التقارير واستخراج البيانات غير متاحين حاليًا.',
      );
}
