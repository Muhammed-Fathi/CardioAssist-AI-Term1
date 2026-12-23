
import 'dart:convert';

import 'package:flutter/material.dart';
import '../../../../core/localization/auth_strings.dart';

import '../../../../core/di/app_dependencies.dart';
import '../controllers/register_controller.dart';

class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final _formKey = GlobalKey<FormState>();

  // Form controllers
  final _fullNameController = TextEditingController();
  final _phoneController = TextEditingController();
  final _accessCodeController = TextEditingController();
  final _identifierController = TextEditingController();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  final _confirmPasswordController = TextEditingController();

  late final RegisterController _registerController;

  bool _consentAccepted = false;
  bool _obscurePassword = true;
  bool _obscureConfirmPassword = true;

  AuthStrings get l10n => AuthStrings.of(context);

  @override
  void initState() {
    super.initState();

    _registerController = RegisterController(
      registerUseCase: AppDependencies.register,
    );
  }

  @override
  void dispose() {
    _registerController.dispose();

    _fullNameController.dispose();
    _phoneController.dispose();
    _accessCodeController.dispose();
    _identifierController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    _confirmPasswordController.dispose();

    super.dispose();
  }

  // ---------------- VALIDATION ----------------

  String? _validateRequired(String? value) {
    if (value == null || value.trim().isEmpty) {
      return l10n.thisFieldIsRequired;
    }

    return null;
  }

  String? _validatePhone(String? value) {
    if (value == null || value.trim().isEmpty) {
      return l10n.enterYourPhoneNumber;
    }

    if (!RegExp(r'^\+?[0-9]{8,15}$')
        .hasMatch(value.trim())) {
      return l10n.enterAValidPhoneNumber;
    }

    return null;
  }

  String? _validateEmail(String? value) {
    if (value == null || value.trim().isEmpty) {
      return l10n.enterYourEmail2;
    }

    final email = value.trim();

    final emailPattern =
        RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');

    if (!emailPattern.hasMatch(email)) {
      return l10n.enterAValidEmailAddress;
    }

    if (!email.toLowerCase().endsWith('@cardioassist.local')) {
      return l10n.useTheEmailAssociatedWith;
    }

    return null;
  }

  String? _validateIdentifier(String? value) {
    if (value == null || value.trim().isEmpty) {
      return l10n.enterYourPatientIdentifier;
    }

    if (!RegExp(r'^DEMO-ID-\d{3,6}$')
        .hasMatch(value.trim())) {
      return l10n.expectedFormatDemoId15386;
    }

    return null;
  }

  String? _validatePassword(String? value) {
    if (value == null || value.isEmpty) {
      return l10n.enterYourPassword;
    }

    if (utf8.encode(value).length < 12) {
      return l10n.passwordMustBeAtLeast;
    }

    return null;
  }

  String? _validateConfirmPassword(String? value) {
    if (value == null || value.isEmpty) {
      return l10n.confirmYourPassword;
    }

    if (value != _passwordController.text) {
      return l10n.passwordsDoNotMatch;
    }

    return null;
  }

  // ---------------- REGISTER ----------------

  Future<void> _submitRegistration() async {
    FocusScope.of(context).unfocus();

    if (!_formKey.currentState!.validate()) {
      return;
    }

    if (!_consentAccepted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            l10n.youMustAcceptTheConsent,
          ),
        ),
      );
      return;
    }

    final success = await _registerController.register(
      fullName: _fullNameController.text,
      phone: _phoneController.text,
      accessCode: _accessCodeController.text,
      identifier: _identifierController.text,
      email: _emailController.text,
      password: _passwordController.text,
      consentAck: _consentAccepted,
    );

    if (!mounted) return;

    if (success) {
      await showDialog<void>(
        context: context,
        barrierDismissible: false,
        builder: (dialogContext) => AlertDialog(
          icon: const Icon(
            Icons.check_circle_outline,
            color: Colors.green,
            size: 48,
          ),
          title: Text(
            l10n.registrationSuccessful,
          ),
          content: Text(
            l10n.yourRegistrationRequestWasSubmitted,
          ),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(dialogContext).pop();
                Navigator.of(context).pop();
              },
              child: Text(
                l10n.backToLogin,
              ),
            ),
          ],
        ),
      );
    }
  }

  // ---------------- INPUT DECORATION ----------------

  InputDecoration _inputDecoration({
    required String label,
    required IconData icon,
    Widget? suffixIcon,
  }) {
    return InputDecoration(
      labelText: label,
      prefixIcon: Icon(icon),
      suffixIcon: suffixIcon,
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(
          color: Theme.of(context).colorScheme.outline,
        ),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: BorderSide(
          color: Theme.of(context).colorScheme.primary,
          width: 1.8,
        ),
      ),
    );
  }

  Widget _buildTextField({
    required TextEditingController controller,
    required String label,
    required IconData icon,
    String? Function(String?)? validator,
    TextInputType keyboardType = TextInputType.text,
    bool obscureText = false,
    Widget? suffixIcon,
  }) {
    return TextFormField(
      controller: controller,
      keyboardType: keyboardType,
      obscureText: obscureText,
      validator: validator,
      decoration: _inputDecoration(
        label: label,
        icon: icon,
        suffixIcon: suffixIcon,
      ),
    );
  }

  // ---------------- BUILD ----------------

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;

    return Directionality(
      textDirection:
          l10n.isArabic ? TextDirection.rtl : TextDirection.ltr,
      child: Scaffold(
        appBar: AppBar(
          title: Text(
            l10n.createAccount,
          ),
          centerTitle: true,
        ),
        body: SafeArea(
          child: Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(22),
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 480),
                child: Form(
                  key: _formKey,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Icon(
                        Icons.favorite,
                        size: 58,
                        color: theme.colorScheme.primary,
                      ),

                      const SizedBox(height: 16),

                      Text(
                        l10n.joinCardioassistAi,
                        textAlign: TextAlign.center,
                        style: theme.textTheme.headlineSmall?.copyWith(
                          fontWeight: FontWeight.bold,
                        ),
                      ),

                      const SizedBox(height: 8),

                      Text(
                        l10n.enterYourPersonalDetailsAnd,
                        textAlign: TextAlign.center,
                        style: theme.textTheme.bodyMedium?.copyWith(
                          color: theme.colorScheme.onSurfaceVariant,
                        ),
                      ),

                      const SizedBox(height: 28),

                      // FULL NAME

                      _buildTextField(
                        controller: _fullNameController,
                        label: l10n.fullName,
                        icon: Icons.person_outline,
                        validator: _validateRequired,
                      ),

                      const SizedBox(height: 16),

                      // PHONE NUMBER

                      _buildTextField(
                        controller: _phoneController,
                        label: l10n.phoneNumber,
                        icon: Icons.phone_outlined,
                        keyboardType: TextInputType.phone,
                        validator: _validatePhone,
                      ),

                      const SizedBox(height: 16),

                      // ACCESS CODE

                      _buildTextField(
                        controller: _accessCodeController,
                        label: l10n.accessCode,
                        icon: Icons.vpn_key_outlined,
                        validator: _validateRequired,
                      ),

                      const SizedBox(height: 16),

                      // PATIENT IDENTIFIER

                      _buildTextField(
                        controller: _identifierController,
                        label: l10n.patientIdentifier,
                        icon: Icons.badge_outlined,
                        validator: _validateIdentifier,
                      ),

                      const SizedBox(height: 16),

                      // EMAIL

                      _buildTextField(
                        controller: _emailController,
                        label: l10n.emailAddress,
                        icon: Icons.email_outlined,
                        keyboardType: TextInputType.emailAddress,
                        validator: _validateEmail,
                      ),

                      const SizedBox(height: 16),

                      // PASSWORD

                      _buildTextField(
                        controller: _passwordController,
                        label: l10n.password,
                        icon: Icons.lock_outline,
                        obscureText: _obscurePassword,
                        validator: _validatePassword,
                        suffixIcon: IconButton(
                          onPressed: () {
                            setState(() {
                              _obscurePassword = !_obscurePassword;
                            });
                          },
                          icon: Icon(
                            _obscurePassword
                                ? Icons.visibility_off
                                : Icons.visibility,
                          ),
                        ),
                      ),

                      const SizedBox(height: 16),

                      // CONFIRM PASSWORD

                      _buildTextField(
                        controller: _confirmPasswordController,
                        label: l10n.confirmPassword,
                        icon: Icons.lock_reset_outlined,
                        obscureText: _obscureConfirmPassword,
                        validator: _validateConfirmPassword,
                        suffixIcon: IconButton(
                          onPressed: () {
                            setState(() {
                              _obscureConfirmPassword =
                                  !_obscureConfirmPassword;
                            });
                          },
                          icon: Icon(
                            _obscureConfirmPassword
                                ? Icons.visibility_off
                                : Icons.visibility,
                          ),
                        ),
                      ),

                      const SizedBox(height: 18),

                      // CONSENT

                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: isDark
                              ? theme.colorScheme.surface
                              : theme.colorScheme.surfaceContainerHighest
                                  .withValues(alpha: 0.45),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: CheckboxListTile(
                          value: _consentAccepted,
                          onChanged: (value) {
                            setState(() {
                              _consentAccepted = value ?? false;
                            });
                          },
                          contentPadding: EdgeInsets.zero,
                          controlAffinity:
                              ListTileControlAffinity.leading,
                          title: Text(
                            l10n.iConsentToTheProcessing,
                            style: theme.textTheme.bodySmall,
                          ),
                        ),
                      ),

                      const SizedBox(height: 22),

                      // REGISTER BUTTON

                      AnimatedBuilder(
                        animation: _registerController,
                        builder: (context, child) {
                          return SizedBox(
                            height: 54,
                            child: ElevatedButton(
                              onPressed:
                                  _registerController.isLoading
                                      ? null
                                      : _submitRegistration,
                              style: ElevatedButton.styleFrom(
                                backgroundColor:
                                    theme.colorScheme.primary,
                                foregroundColor:
                                    theme.colorScheme.onPrimary,
                                shape: RoundedRectangleBorder(
                                  borderRadius:
                                      BorderRadius.circular(14),
                                ),
                              ),
                              child: _registerController.isLoading
                                  ? const SizedBox(
                                      height: 24,
                                      width: 24,
                                      child: CircularProgressIndicator(
                                        strokeWidth: 2.5,
                                      ),
                                    )
                                  : Text(
                                      l10n.createAccount2,
                                      style: const TextStyle(
                                        fontSize: 16,
                                        fontWeight: FontWeight.bold,
                                      ),
                                    ),
                            ),
                          );
                        },
                      ),

                      // ERROR MESSAGE

                      AnimatedBuilder(
                        animation: _registerController,
                        builder: (context, child) {
                          if (_registerController.error == null) {
                            return const SizedBox.shrink();
                          }

                          return Padding(
                            padding: const EdgeInsets.only(top: 16),
                            child: Text(
                              l10n.errorText(_registerController.error!),
                              textAlign: TextAlign.center,
                              style: TextStyle(
                                color: theme.colorScheme.error,
                              ),
                            ),
                          );
                        },
                      ),

                      const SizedBox(height: 20),

                      // BACK TO LOGIN

                      TextButton(
                        onPressed: () {
                          Navigator.of(context).pop();
                        },
                        child: Text(
                          l10n.alreadyHaveAnAccountLogin,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
