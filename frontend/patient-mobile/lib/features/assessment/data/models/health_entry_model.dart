import '../../domain/entities/health_entry.dart';

class HealthEntryModel {
  static Map<String, dynamic> toLocalJson(HealthEntry e) => {
        'age': e.age,
        'sex': e.sex,
        'cp': e.chestPainType,
        'trestbps': e.bloodPressure,
        'restecg': e.restingEcg,
        'cholesterol': e.cholesterol,
        'blood_sugar': e.bloodSugar,
        'water': e.water,
        'smoking': e.smoking,
        'family_history': e.familyHistory,
        'has_chronic': e.hasChronicDiseases,
        'chronic': e.chronicDiseases,
      };

  static HealthEntry fromLocalJson(Map<String, dynamic> j) => HealthEntry(
        age: j['age'] as int?,
        sex: j['sex'] as int?,
        chestPainType: j['cp'] as int?,
        bloodPressure: (j['trestbps'] as num?)?.toDouble(),
        restingEcg: j['restecg'] as int?,
        cholesterol: j['cholesterol'] as String? ?? '',
        bloodSugar: j['blood_sugar'] as String? ?? '',
        water: j['water'] as String? ?? '',
        smoking: j['smoking'] as bool?,
        familyHistory: j['family_history'] as bool?,
        hasChronicDiseases: j['has_chronic'] as bool?,
        chronicDiseases: j['chronic'] as String? ?? '',
      );

  /// The backend panel: only supported fields, and absent ones are omitted.
  static Map<String, dynamic> toPanel(HealthEntry e) => {
        'inputs': {
          'age': e.age,
          'sex': e.sex,
          'cp': e.chestPainType,
          if (e.bloodPressure != null) 'trestbps': e.bloodPressure,
          if (e.restingEcg != null) 'restecg': e.restingEcg,
        },
        'units': {
          'age': 'years',
          if (e.bloodPressure != null) 'trestbps': 'mmHg',
        },
        'missing_reasons': <String, dynamic>{},
      };
}
