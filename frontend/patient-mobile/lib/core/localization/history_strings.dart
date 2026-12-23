import 'common_strings.dart';

class HistoryStrings extends CommonStrings {
  HistoryStrings.of(super.context) : super.of();

  String get inputValidated => pick(
        'Input validated',
        'تم التحقق من البيانات',
      );
  String get processing => pick(
        'Processing',
        'جارٍ تنفيذ التحليل',
      );
  String get aiAnalysisUnavailable => pick(
        'AI analysis unavailable',
        'التحليل بالذكاء الاصطناعي غير متاح حاليًا',
      );
  String get noResultIssued => pick(
        'No result issued',
        'لم يتم إصدار نتيجة',
      );
  String get analysisError => pick(
        'Analysis error',
        'حدث خطأ أثناء التحليل',
      );
  String get unknownStatus => pick(
        'Unknown status',
        'حالة غير معروفة',
      );
  String get notReviewed => pick(
        'Not reviewed',
        'لم يراجعه الطبيب',
      );
  String get underReview => pick(
        'Under review',
        'قيد مراجعة الطبيب',
      );
  String get reviewUpdated => pick(
        'Review updated',
        'تم تحديث المراجعة',
      );
  String get accepted => pick(
        'Accepted',
        'تمت الموافقة',
      );
  String get dateUnavailable => pick(
        'Date unavailable',
        'التاريخ غير متاح',
      );
  String get assessmentDetails => pick(
        'Assessment details',
        'تفاصيل التقييم',
      );
  String get status => pick(
        'Status',
        'الحالة',
      );
  String get doctorReview => pick(
        'Doctor review',
        'مراجعة الطبيب',
      );
  String get assessmentDate => pick(
        'Assessment date',
        'تاريخ التقييم',
      );
  String get reason => pick(
        'Reason',
        'سبب الحالة',
      );
  String get noRiskScoreOrAi => pick(
        'No risk score or AI result is currently available for this assessment.',
        'لا توجد نتيجة أو درجة خطورة متاحة لهذا التقييم حاليًا.',
      );
  String get doctorReview2 => pick(
        'Doctor review:',
        'مراجعة الطبيب:',
      );
  String get noAssessmentsYet => pick(
        'No assessments yet',
        'لا توجد تقييمات حتى الآن',
      );
  String get yourCadAssessmentsWillAppear => pick(
        'Your CAD assessments will appear here after you complete one.',
        'عندما تقومين بإجراء تقييم CAD، سيظهر هنا في سجل التقييمات.',
      );
  String get assessmentHistory => pick(
        'Assessment History',
        'سجل التقييمات',
      );
  String get couldNotLoadAssessmentHistory => pick(
        'Could not load assessment history. Please check your server connection.',
        'تعذر تحميل سجل التقييمات. تأكدي من اتصالك بالخادم.',
      );
  String get yourCadAssessmentRecords => pick(
        'Your CAD assessment records',
        'جميع تقييمات CAD الخاصة بك',
      );
}
