import 'common_strings.dart';

class NotificationsStrings extends CommonStrings {
  NotificationsStrings.of(super.context) : super.of();

  String get notificationDataIsIncomplete => pick(
        'Notification data is incomplete.',
        'بيانات الإشعار غير مكتملة.',
      );
  String get notificationMarkedAsRead => pick(
        'Notification marked as read.',
        'تم تحديد الإشعار كمقروء.',
      );
  String get couldNotUpdateNotificationPlease => pick(
        'Could not update notification. Please try again.',
        'لم نتمكن من تحديث الإشعار. حاولي مرة أخرى.',
      );
  String get newDoctorMessage => pick(
        'New doctor message',
        'رسالة جديدة من الطبيب',
      );
  String get assessmentReviewCompleted => pick(
        'Assessment review completed',
        'تمت مراجعة التقييم',
      );
  String get newNotification => pick(
        'New notification',
        'إشعار جديد',
      );
  String get pending => pick(
        'Pending',
        'قيد الإرسال',
      );
  String get failed => pick(
        'Failed',
        'فشل الإرسال',
      );
  String get unknown => pick(
        'Unknown',
        'غير محدد',
      );
  String get couldNotLoadNotifications => pick(
        'Could not load notifications',
        'تعذر تحميل الإشعارات',
      );
  String get checkYourServerConnectionAnd => pick(
        'Check your server connection and try again.',
        'تأكدي من اتصالك بالسيرفر وحاولي مرة أخرى.',
      );
  String get noNotificationsYet => pick(
        'No notifications yet',
        'لا توجد إشعارات',
      );
  String get newNotificationsWillAppearHere => pick(
        'New notifications will appear here when available.',
        'ستظهر هنا الإشعارات الجديدة عندما تصلك.',
      );
  String deliveryStatus(Object? p0) => pick(
        'Delivery status: ${p0}',
        'حالة الإشعار: ${p0}',
      );
  String get markAsRead => pick(
        'Mark as read',
        'تحديد كمقروء',
      );
  String get read => pick(
        'Read',
        'تمت القراءة',
      );
}
