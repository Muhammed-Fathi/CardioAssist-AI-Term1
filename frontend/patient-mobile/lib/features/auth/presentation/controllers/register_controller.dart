import 'package:flutter/foundation.dart';

import '../../domain/entities/registration.dart';
import '../../domain/usecases/register_use_case.dart';

class RegisterController extends ChangeNotifier {
  final RegisterUseCase registerUseCase;

  RegisterController({required this.registerUseCase});

  bool _isLoading = false;
  Object? _error;

  // نحتفظ بالمفتاح نفسه عند إعادة المحاولة.
  String? _idempotencyKey;

  bool get isLoading => _isLoading;
  Object? get error => _error;

  Future<bool> register({
    required String fullName,
    required String phone,
    required String accessCode,
    required String identifier,
    required String email,
    required String password,
    required bool consentAck,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _idempotencyKey ??=
          'cardioassist-${DateTime.now().microsecondsSinceEpoch}';

      await registerUseCase(
        Registration(
          accessCode: accessCode.trim(),
          identifier: identifier.trim(),
          email: email.trim(),
          password: password,
          consentAck: consentAck,
        ),
        fullName: fullName.trim(),
        phone: phone.trim(),
        idempotencyKey: _idempotencyKey!,
      );

      _idempotencyKey = null;
      return true;
    } catch (error) {
      _error = error;
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
}
