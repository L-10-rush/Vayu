// The only file that knows the /routes/compute HTTP contract.
// Screens/providers talk to this, never to `http` directly — same
// "isolation" principle the backend uses for GraphHopperClient.
import 'dart:convert';
import 'package:http/http.dart' as http;

import '../../../core/constants/api_constants.dart';
import '../models/coordinate.dart';
import '../models/route_option.dart';

class RoutingRepositoryException implements Exception {
  final String message;
  RoutingRepositoryException(this.message);

  @override
  String toString() => 'RoutingRepositoryException: $message';
}

class RoutingRepository {
  final http.Client _client;

  RoutingRepository({http.Client? client}) : _client = client ?? http.Client();

  /// Calls POST /api/v1/routes/compute and returns the list of route
  /// options (Sprint 1: always exactly one, route_type "fastest").
  Future<List<RouteOption>> computeRoute({
    required Coordinate origin,
    required Coordinate destination,
    String optimizeFor = 'fastest',
    String mode = 'run',
  }) async {
    final uri = Uri.parse(ApiConstants.routesComputeEndpoint);

    final response = await _client
        .post(
          uri,
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({
            'origin': origin.toJson(),
            'destination': destination.toJson(),
            'optimize_for': optimizeFor,
            'mode': mode,
          }),
        )
        .timeout(const Duration(seconds: 15));

    if (response.statusCode != 200) {
      throw RoutingRepositoryException(
        'GET /routes/compute failed: ${response.statusCode} ${response.body}',
      );
    }

    final decoded = jsonDecode(response.body) as Map<String, dynamic>;
    final routesJson = decoded['routes'] as List;

    return routesJson
        .map((r) => RouteOption.fromJson(r as Map<String, dynamic>))
        .toList();
  }
}