List<T> jsonList<T>(Object? raw, T Function(Map<String, dynamic>) fromJson) =>
    raw is List
        ? raw
            .whereType<Map>()
            .map((item) => fromJson(Map<String, dynamic>.from(item)))
            .toList()
        : <T>[];
