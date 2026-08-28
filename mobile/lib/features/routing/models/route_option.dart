// Mirrors backend/app/schemas/routes.py::RouteOption.
// avg_aqi_exposure is nullable until Sprint 6 wires up AQI penalization —
// keep it nullable here too so the UI can conditionally show/hide that stat.
import 'coordinate.dart';

class RouteOption {
  final String routeType; // "fastest" | "cleanest" | "balanced"
  final List<Coordinate> geometry;
  final double distanceM;
  final double durationS;
  final double? avgAqiExposure;

  const RouteOption({
    required this.routeType,
    required this.geometry,
    required this.distanceM,
    required this.durationS,
    this.avgAqiExposure,
  });

  factory RouteOption.fromJson(Map<String, dynamic> json) {
    return RouteOption(
      routeType: json['route_type'] as String,
      geometry: (json['geometry'] as List)
          .map((point) => Coordinate.fromJson(point as Map<String, dynamic>))
          .toList(),
      distanceM: (json['distance_m'] as num).toDouble(),
      durationS: (json['duration_s'] as num).toDouble(),
      avgAqiExposure: json['avg_aqi_exposure'] == null
          ? null
          : (json['avg_aqi_exposure'] as num).toDouble(),
    );
  }
}