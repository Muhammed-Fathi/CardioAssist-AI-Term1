

import 'package:flutter/material.dart';
import '../../../../core/localization/assessment_strings.dart';
import '../../../../core/di/app_dependencies.dart';
import '../../domain/entities/health_entry.dart';
import '../../domain/usecases/submit_assessment_use_case.dart';

class ManualHealthEntryScreen extends StatefulWidget {
  const ManualHealthEntryScreen({super.key});

  @override
  State<ManualHealthEntryScreen> createState() =>
      _ManualHealthEntryScreenState();
}

class _ManualHealthEntryScreenState
    extends State<ManualHealthEntryScreen> {
  final _formKey = GlobalKey<FormState>();

  final _ageController = TextEditingController();
  final _bpController = TextEditingController();
  final _cholesterolController = TextEditingController();
  final _sugarController = TextEditingController();
  final _waterController = TextEditingController();
  final _chronicDiseasesController = TextEditingController();

  int? _sex;
  int? _chestPainType;
  int? _restingEcg;

  bool? _familyHistory;
  bool? _smoking;
  bool? _hasChronicDiseases;

  bool _isSubmitting = false;
  bool _isLoadingEntry = true;

  @override
  void initState() {
    super.initState();
    _loadEntry();
  }

  /// Fills the form with what this patient entered last time.
  Future<void> _loadEntry() async {
    try {
      final account = await AppDependencies.auth.currentAccount();
      final entry =
          await AppDependencies.assessments.loadLocalEntry(account.userId);
      if (!mounted) return;

      _ageController.text = entry.age?.toString() ?? '';
      _sex = entry.sex;
      _chestPainType = entry.chestPainType;
      final bp = entry.bloodPressure;
      _bpController.text = bp == null
          ? ''
          : (bp == bp.roundToDouble() ? bp.toInt().toString() : bp.toString());
      _restingEcg = entry.restingEcg;
      _cholesterolController.text = entry.cholesterol;
      _sugarController.text = entry.bloodSugar;
      _waterController.text = entry.water;
      _smoking = entry.smoking;
      _familyHistory = entry.familyHistory;
      _hasChronicDiseases = entry.hasChronicDiseases;
      _chronicDiseasesController.text = entry.chronicDiseases;
    } catch (_) {
      // Start with an empty form.
    } finally {
      if (mounted) setState(() => _isLoadingEntry = false);
    }
  }

  AssessmentStrings get l10n => AssessmentStrings.of(context);

  @override
  void dispose() {
    _ageController.dispose();
    _bpController.dispose();
    _cholesterolController.dispose();
    _sugarController.dispose();
    _waterController.dispose();
    _chronicDiseasesController.dispose();
    super.dispose();
  }

  // Required positive integer validator.
  String? _requiredNumber(String? value) {
    if (value == null || value.trim().isEmpty) {
      return l10n.thisFieldIsRequired;
    }

    final number = int.tryParse(value.trim());

    if (number == null || number <= 0) {
      return l10n.enterAValidPositiveNumber;
    }

    return null;
  }

  // Optional positive number validator.
  String? _optionalPositiveNumber(String? value) {
    if (value == null || value.trim().isEmpty) {
      return null;
    }

    final number = double.tryParse(value.trim());

    if (number == null || number <= 0) {
      return l10n.enterAValidPositiveNumber;
    }

    return null;
  }

  Widget _sectionTitle(String title, IconData icon) {
    return Padding(
      padding: const EdgeInsets.only(top: 22, bottom: 12),
      child: Row(
        children: [
          Icon(
            icon,
            color: Theme.of(context).colorScheme.primary,
          ),
          const SizedBox(width: 10),
          Text(
            title,
            style: const TextStyle(
              fontSize: 17,
              fontWeight: FontWeight.bold,
            ),
          ),
        ],
      ),
    );
  }

  Widget _textField({
    required String label,
    required TextEditingController controller,
    String? hint,
    String? suffix,
    String? Function(String?)? validator,
    TextInputType keyboardType = TextInputType.number,
    int maxLines = 1,
  }) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: TextFormField(
        controller: controller,
        keyboardType: keyboardType,
        maxLines: maxLines,
        validator: validator,
        decoration: InputDecoration(
          labelText: label,
          hintText: hint,
          suffixText: suffix,
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(14),
          ),
        ),
      ),
    );
  }

  // Updated Dropdown using initialValue.
  Widget _dropdown<T>({
    required String label,
    required T? value,
    required List<DropdownMenuItem<T>> items,
    required ValueChanged<T?> onChanged,
    bool requiredField = true,
  }) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: DropdownButtonFormField<T>(
        initialValue: value,
        isExpanded: true,
        decoration: InputDecoration(
          labelText: label,
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(14),
          ),
        ),
        items: items,
        onChanged: onChanged,
        validator: requiredField
            ? (v) => v == null
                ? l10n.pleaseSelectAnOption
                : null
            : null,
      ),
    );
  }

  // Updated RadioGroup for Yes/No questions.
  Widget _yesNoQuestion({
    required String question,
    required bool? value,
    required ValueChanged<bool?> onChanged,
  }) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 14),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            question,
            style: const TextStyle(
              fontWeight: FontWeight.w600,
            ),
          ),
          const SizedBox(height: 8),
          RadioGroup<bool>(
            groupValue: value,
            onChanged: onChanged,
            child: Row(
              children: [
                Expanded(
                  child: RadioListTile<bool>(
                    value: true,
                    title: Text(l10n.yes),
                    contentPadding: EdgeInsets.zero,
                  ),
                ),
                Expanded(
                  child: RadioListTile<bool>(
                    value: false,
                    title: Text(l10n.no),
                    contentPadding: EdgeInsets.zero,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  // Submit health profile and assessment.
  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;

    if (_familyHistory == null ||
        _smoking == null ||
        _hasChronicDiseases == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            l10n.pleaseAnswerAllMedicalHistory,
          ),
        ),
      );
      return;
    }

    if (_hasChronicDiseases == true &&
        _chronicDiseasesController.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            l10n.pleaseSpecifyYourChronicDiseases,
          ),
        ),
      );
      return;
    }

    setState(() => _isSubmitting = true);

    try {
      final result = await AppDependencies.submitAssessment(
        HealthEntry(
          age: int.parse(_ageController.text.trim()),
          sex: _sex,
          chestPainType: _chestPainType,
          bloodPressure: double.tryParse(_bpController.text.trim()),
          restingEcg: _restingEcg,
          cholesterol: _cholesterolController.text.trim(),
          bloodSugar: _sugarController.text.trim(),
          water: _waterController.text.trim(),
          smoking: _smoking,
          familyHistory: _familyHistory,
          hasChronicDiseases: _hasChronicDiseases,
          chronicDiseases: _hasChronicDiseases == true
              ? _chronicDiseasesController.text.trim()
              : '',
        ),
      );

      if (!mounted) return;

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            result == SubmissionResult.draft
                ? l10n.yourHealthProfileWasSaved
                : l10n.assessmentSubmittedSuccessfullyAiScoring,
          ),
          duration: const Duration(seconds: 6),
        ),
      );
    } catch (e) {
      if (!mounted) return;

      final reason = l10n.errorText(e);

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            '${l10n.submissionFailed}: $reason',
          ),
          duration: const Duration(seconds: 6),
        ),
      );
    } finally {
      if (mounted) {
        setState(() => _isSubmitting = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          l10n.manualHealthEntry,
        ),
      ),
      body: _isLoadingEntry
          ? const Center(child: CircularProgressIndicator())
          : SafeArea(
        child: Form(
          key: _formKey,
          child: ListView(
            padding: const EdgeInsets.all(20),
            children: [
              Text(
                l10n.enterYourHealthInformationAccurately,
                style: TextStyle(
                  color: Theme.of(context)
                      .colorScheme
                      .onSurfaceVariant,
                ),
              ),

              // Basic Information

              _sectionTitle(
                l10n.basicInformation,
                Icons.person_outline,
              ),

              _textField(
                label: l10n.age,
                controller: _ageController,
                hint: l10n.enterYourAgeInYears,
                validator: _requiredNumber,
              ),

              _dropdown<int>(
                label: l10n.sex,
                value: _sex,
                onChanged: (v) => setState(() => _sex = v),
                items: [
                  DropdownMenuItem(
                    value: 0,
                    child: Text(l10n.female),
                  ),
                  DropdownMenuItem(
                    value: 1,
                    child: Text(l10n.male),
                  ),
                ],
              ),

              // Medical Measurements

              _sectionTitle(
                l10n.medicalMeasurements,
                Icons.monitor_heart_outlined,
              ),

              _dropdown<int>(
                label: l10n.chestPainType,
                value: _chestPainType,
                onChanged: (v) =>
                    setState(() => _chestPainType = v),
                items: [
                  DropdownMenuItem(
                    value: 1,
                    child: Text(
                      l10n.typicalAngina,
                    ),
                  ),
                  DropdownMenuItem(
                    value: 2,
                    child: Text(
                      l10n.atypicalAngina,
                    ),
                  ),
                  DropdownMenuItem(
                    value: 3,
                    child: Text(
                      l10n.nonAnginalPain,
                    ),
                  ),
                  DropdownMenuItem(
                    value: 4,
                    child: Text(
                      l10n.asymptomatic,
                    ),
                  ),
                ],
              ),

              _textField(
                label: l10n.restingBloodPressure,
                controller: _bpController,
                hint: l10n.optional,
                suffix: 'mmHg',
                validator: _optionalPositiveNumber,
              ),

              _dropdown<int>(
                label: l10n.restingEcg,
                value: _restingEcg,
                requiredField: false,
                onChanged: (v) =>
                    setState(() => _restingEcg = v),
                items: [
                  DropdownMenuItem(
                    value: 0,
                    child: Text(l10n.normal),
                  ),
                  DropdownMenuItem(
                    value: 1,
                    child: Text(
                      l10n.stTWaveAbnormality,
                    ),
                  ),
                  DropdownMenuItem(
                    value: 2,
                    child: Text(
                      l10n.leftVentricularHypertrophy,
                    ),
                  ),
                ],
              ),

              _textField(
                label: l10n.cholesterolLevel,
                controller: _cholesterolController,
                hint: l10n.enterLabResult,
                suffix: 'mg/dL',
                validator: _optionalPositiveNumber,
              ),

              _textField(
                label: l10n.bloodSugarLevel,
                controller: _sugarController,
                hint: l10n.enterLabResult,
                suffix: 'mg/dL',
                validator: _optionalPositiveNumber,
              ),

              // Daily Health Habits

              _sectionTitle(
                l10n.dailyHealthHabits,
                Icons.water_drop_outlined,
              ),

              _textField(
                label: l10n.dailyWaterIntake,
                controller: _waterController,
                hint: l10n.example25,
                suffix: l10n.liters,
                keyboardType:
                    const TextInputType.numberWithOptions(
                  decimal: true,
                ),
                validator: _optionalPositiveNumber,
              ),

              _yesNoQuestion(
                question: l10n.doYouSmoke,
                value: _smoking,
                onChanged: (v) =>
                    setState(() => _smoking = v),
              ),

              // Medical History

              _sectionTitle(
                l10n.medicalHistory,
                Icons.medical_information_outlined,
              ),

              _yesNoQuestion(
                question: l10n.isThereAFamilyHistory,
                value: _familyHistory,
                onChanged: (v) =>
                    setState(() => _familyHistory = v),
              ),

              _yesNoQuestion(
                question: l10n.doYouHaveChronicDiseases,
                value: _hasChronicDiseases,
                onChanged: (v) {
                  setState(() {
                    _hasChronicDiseases = v;

                    if (v != true) {
                      _chronicDiseasesController.clear();
                    }
                  });
                },
              ),

              if (_hasChronicDiseases == true)
                _textField(
                  label: l10n.specifyYourChronicDiseases,
                  controller: _chronicDiseasesController,
                  hint: l10n.exampleDiabetesHypertension,
                  keyboardType: TextInputType.text,
                  maxLines: 3,
                  validator: (value) {
                    if (_hasChronicDiseases == true &&
                        (value == null ||
                            value.trim().isEmpty)) {
                      return l10n.pleaseSpecifyTheDiseases;
                    }

                    return null;
                  },
                ),

              const SizedBox(height: 24),

              // Submit Button

              SizedBox(
                height: 54,
                child: ElevatedButton(
                  onPressed:
                      _isSubmitting ? null : _submit,
                  child: _isSubmitting
                      ? const CircularProgressIndicator()
                      : Text(
                          l10n.continueLabel,
                          style: const TextStyle(
                            fontSize: 16,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                ),
              ),

              const SizedBox(height: 20),
            ],
          ),
        ),
      ),
    );
  }
}
