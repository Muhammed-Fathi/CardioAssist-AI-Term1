

import 'package:flutter/material.dart';
import '../../../../core/localization/auth_strings.dart';
import 'register_screen.dart';
import '../../../../core/di/app_dependencies.dart';
import '../../../../core/settings/app_settings.dart';
import '../controllers/login_controller.dart';
import '../../../home/presentation/screens/patient_home_screen.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();

  late final LoginController _loginController;

  bool _obscurePassword = true;
  bool _rememberMe = false;

  AuthStrings get l10n => AuthStrings.of(context);

  static const Color primaryColor = Color(0xFFB4233B);

  @override
  void initState() {
    super.initState();

    _loginController = LoginController(
      loginUseCase: AppDependencies.login,
    );
  }

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    _loginController.dispose();

    super.dispose();
  }

  Future<void> _login() async {
  if (!_formKey.currentState!.validate()) return;

  FocusScope.of(context).unfocus();

  final success = await _loginController.login(
    email: _emailController.text.trim(),
    password: _passwordController.text,
    remember: _rememberMe,
  );

  if (!mounted) return;

  if (success) {
    Navigator.of(context).pushAndRemoveUntil(
      MaterialPageRoute(
        builder: (_) => const PatientHomeScreen(),
      ),
      (route) => false,
    );
  } else {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(
          l10n.errorText(_loginController.error!),
        ),
        backgroundColor: Colors.red,
      ),
    );
  }
}

  void _showMessage(String message) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        content: Text(message),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text(l10n.ok),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    final background = Theme.of(context).scaffoldBackgroundColor;
    final textColor = Theme.of(context).colorScheme.onSurface;

    final secondaryColor =
        isDark ? Colors.white70 : Colors.blueGrey;

    return Scaffold(
      backgroundColor: background,
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.symmetric(
              horizontal: 26,
              vertical: 24,
            ),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 430),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Align(
                      alignment: AlignmentDirectional.centerEnd,
                      child: TextButton.icon(
                        onPressed: () => AppSettings.changeLanguage(
                          l10n.ar,
                        ),
                        icon: const Icon(Icons.language, color: primaryColor),
                        // Shows the language you can switch to.
                        label: Text(
                          l10n.text,
                          style: const TextStyle(color: primaryColor),
                        ),
                      ),
                    ),

                    Center(
                      child: Container(
                        width: 85,
                        height: 85,
                        decoration: BoxDecoration(
                          color: primaryColor.withValues(alpha: 0.10),
                          borderRadius: BorderRadius.circular(25),
                        ),
                        child: const Icon(
                          Icons.favorite,
                          color: primaryColor,
                          size: 48,
                        ),
                      ),
                    ),

                    const SizedBox(height: 22),

                    Text(
                      'CardioAssist AI',
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        fontSize: 27,
                        fontWeight: FontWeight.bold,
                        color: textColor,
                      ),
                    ),

                    const SizedBox(height: 8),

                    Text(
                      l10n.yourHeartHealthOurPriority,
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        fontSize: 15,
                        color: secondaryColor,
                      ),
                    ),

                    const SizedBox(height: 42),

                    Text(
                      l10n.welcomeBack,
                      style: TextStyle(
                        fontSize: 25,
                        fontWeight: FontWeight.bold,
                        color: textColor,
                      ),
                    ),

                    const SizedBox(height: 8),

                    Text(
                      l10n.signInToContinueTo,
                      style: TextStyle(
                        fontSize: 14,
                        color: secondaryColor,
                      ),
                    ),

                    const SizedBox(height: 28),

                    Text(
                      l10n.emailAddress,
                      style: TextStyle(fontWeight: FontWeight.w600),
                    ),

                    const SizedBox(height: 9),

                    TextFormField(
                      controller: _emailController,
                      keyboardType: TextInputType.emailAddress,
                      textInputAction: TextInputAction.next,
                      decoration: InputDecoration(
                        hintText: l10n.enterYourEmail,
                        prefixIcon: const Icon(Icons.email_outlined),
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(14),
                        ),
                      ),
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return l10n.pleaseEnterYourEmail;
                        }

                        if (!RegExp(
                          r'^[^@\s]+@[^@\s]+\.[^@\s]+$',
                        ).hasMatch(value.trim())) {
                          return l10n.pleaseEnterAValidEmail;
                        }

                        return null;
                      },
                    ),

                    const SizedBox(height: 21),

                    Text(
                      l10n.password,
                      style: TextStyle(fontWeight: FontWeight.w600),
                    ),

                    const SizedBox(height: 9),

                    TextFormField(
                      controller: _passwordController,
                      obscureText: _obscurePassword,
                      textInputAction: TextInputAction.done,
                      onFieldSubmitted: (_) => _login(),
                      decoration: InputDecoration(
                        hintText: l10n.enterYourPassword,
                        prefixIcon: const Icon(Icons.lock_outline),
                        suffixIcon: IconButton(
                          icon: Icon(
                            _obscurePassword
                                ? Icons.visibility_off_outlined
                                : Icons.visibility_outlined,
                          ),
                          onPressed: () {
                            setState(() {
                              _obscurePassword = !_obscurePassword;
                            });
                          },
                        ),
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(14),
                        ),
                      ),
                      validator: (value) {
                        if (value == null || value.isEmpty) {
                          return l10n.pleaseEnterYourPassword;
                        }

                        return null;
                      },
                    ),

                    const SizedBox(height: 12),

                    Row(
                      children: [
                        Checkbox(
                          value: _rememberMe,
                          activeColor: primaryColor,
                          onChanged: (value) {
                            setState(() {
                              _rememberMe = value ?? false;
                            });
                          },
                        ),

                        Expanded(
                          child: Text(
                            l10n.rememberMe,
                            style: TextStyle(fontSize: 13),
                          ),
                        ),

                        TextButton(
                          onPressed: () {
                            _showMessage(
                              l10n.passwordResetIsNotAvailable,
                            );
                          },
                          child: Text(
                            l10n.forgotPassword,
                            style: TextStyle(
                              color: primaryColor,
                              fontSize: 13,
                            ),
                          ),
                        ),
                      ],
                    ),

                    const SizedBox(height: 20),

                    AnimatedBuilder(
                      animation: _loginController,
                      builder: (context, child) {
                        return SizedBox(
                          height: 55,
                          child: ElevatedButton(
                            onPressed: _loginController.isLoading
                                ? null
                                : _login,
                            style: ElevatedButton.styleFrom(
                              backgroundColor: primaryColor,
                              foregroundColor: Colors.white,
                              shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(14),
                              ),
                            ),
                            child: _loginController.isLoading
                                ? const SizedBox(
                                    width: 23,
                                    height: 23,
                                    child: CircularProgressIndicator(
                                      color: Colors.white,
                                      strokeWidth: 2,
                                    ),
                                  )
                                : Text(
                                    l10n.login,
                                    style: TextStyle(
                                      fontSize: 17,
                                      fontWeight: FontWeight.bold,
                                    ),
                                  ),
                          ),
                        );
                      },
                    ),

                    const SizedBox(height: 24),

                    Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Text(l10n.dontHaveAnAccount),
                        TextButton(
  onPressed: () {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (context) => const RegisterScreen(),
      ),
    );
  },
  child: Text(
    l10n.createAccount,
    style: TextStyle(
      color: primaryColor,
      fontWeight: FontWeight.bold,
    ),
  ),
),
                      ],
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
