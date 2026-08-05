import 'package:flutter_test/flutter_test.dart';

import 'package:artapp/main.dart';

void main() {
  testWidgets('Müze Rehberi ana ekranı yüklenir', (WidgetTester tester) async {
    await tester.pumpWidget(const MyApp());

    expect(find.text('Müze Rehberi'), findsOneWidget);
    expect(find.text('Galeri'), findsOneWidget);
    expect(find.text('Kamera'), findsOneWidget);
    expect(find.text('Resim Seçin'), findsOneWidget);
  });
}
