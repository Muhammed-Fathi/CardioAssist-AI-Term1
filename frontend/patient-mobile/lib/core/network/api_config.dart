class ApiConfig {
  // Android emulator by default.
  // Real phone over USB: run `adb reverse tcp:8000 tcp:8000`, then
  // `flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000`
  static const String baseUrl = String.fromEnvironment(
        'CAI_API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000',
  );

  static const Duration timeout = Duration(seconds: 20);
}
