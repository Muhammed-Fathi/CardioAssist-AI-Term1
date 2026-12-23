import 'common_strings.dart';

class MessagesStrings extends CommonStrings {
  MessagesStrings.of(super.context) : super.of();

  String get couldNotLoadMessages => pick(
        'Could not load messages',
        'تعذر تحميل الرسائل',
      );
  String get checkYourConnectionAndTry => pick(
        'Check your connection and try again.',
        'تأكدي من اتصالك بالإنترنت وحاولي مرة أخرى.',
      );
  String get noMessagesYet => pick(
        'No messages yet',
        'لا توجد رسائل حتى الآن',
      );
  String get messagesAndUpdatesFromYour => pick(
        'Messages and updates from your doctor will appear here.',
        'ستظهر هنا الرسائل والتحديثات التي يرسلها طبيبك.',
      );
  String get readUpdatesAndAvailableMessages => pick(
        'Read updates and available messages from your doctor.',
        'اقرئي التحديثات والرسائل المتاحة من طبيبك.',
      );
  String get readOnlyInboxRepliesAre => pick(
        'Read-only inbox. Replies are not currently available.',
        'صندوق الرسائل للقراءة فقط. الردود غير متاحة حاليًا.',
      );
  String get assignedDoctor => pick(
        'Assigned Doctor',
        'طبيبك المعيّن',
      );
  String get messageFromYourDoctor => pick(
        'Message from your doctor',
        'رسالة من طبيبك',
      );
  String get read => pick(
        'Read',
        'مقروءة',
      );
  String get messageDetails => pick(
        'Message Details',
        'تفاصيل الرسالة',
      );
  String get messageContent => pick(
        'Message Content',
        'محتوى الرسالة',
      );
  String get assignedDoctor2 => pick(
        'Assigned Doctor',
        'الطبيب المعيّن',
      );
  String get thisMessageIsReadOnly => pick(
        'This message is read-only. Replies cannot currently be sent from the app.',
        'هذه الرسالة للقراءة فقط. لا يمكن إرسال رد من التطبيق حاليًا.',
      );
}
