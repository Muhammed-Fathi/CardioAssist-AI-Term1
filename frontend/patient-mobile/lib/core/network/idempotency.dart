/// Builds a unique Idempotency-Key header for write requests.
Map<String, String> idempotencyHeader(String prefix) => {
      'Idempotency-Key': '$prefix-${DateTime.now().microsecondsSinceEpoch}',
    };
