
import 'package:flutter_test/flutter_test.dart';
import 'package:cardio_assist_app/main.dart';

void main() {
  testWidgets('CardioAssist app starts successfully', (WidgetTester tester) async {
    await tester.pumpWidget(const CardioAssistApp());

    expect(find.byType(CardioAssistApp), findsOneWidget);
  });
}
