import 'package:flutter/foundation.dart';

import '../../domain/usecases/login_use_case.dart';

class LoginController extends ChangeNotifier {
  final LoginUseCase loginUseCase;

  LoginController({required this.loginUseCase});

  bool _isLoading = false;
  Object? _error;

  bool get isLoading => _isLoading;
  Object? get error => _error;

  Future<bool> login({
    required String email,
    required String password,
    required bool remember,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      await loginUseCase(email: email, password: password, remember: remember);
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
