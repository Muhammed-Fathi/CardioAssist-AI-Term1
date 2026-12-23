/// Everything the patient types in the manual entry form.
class HealthEntry {
  final int? age;
  final int? sex;
  final int? chestPainType;
  final double? bloodPressure;
  final int? restingEcg;

  // Kept on the device only: the backend does not accept them.
  final String cholesterol;
  final String bloodSugar;
  final String water;
  final bool? smoking;
  final bool? familyHistory;
  final bool? hasChronicDiseases;
  final String chronicDiseases;

  const HealthEntry({
    this.age,
    this.sex,
    this.chestPainType,
    this.bloodPressure,
    this.restingEcg,
    this.cholesterol = '',
    this.bloodSugar = '',
    this.water = '',
    this.smoking,
    this.familyHistory,
    this.hasChronicDiseases,
    this.chronicDiseases = '',
  });
}
