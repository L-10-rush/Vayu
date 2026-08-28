// Mirrors backend/app/schemas/routing.py::Coordinate exactly.
// Kept as a plain, tiny model since it's used everywhere (request body,
// response geometry, flutter_map LatLng conversion).
import 'package:latlong2/latlong.dart';

class Coordinate {
  final double lat;
  final double lon;

  const Coordinate({required this.lat, required this.lon});

  factory Coordinate.fromJson(Map<String, dynamic> json) {
    return Coordinate(
      lat: (json['lat'] as num).toDouble(),
      lon: (json['lon'] as num).toDouble(),
    );
  }

  Map<String, dynamic> toJson() => {'lat': lat, 'lon': lon};

  // Convenience: flutter_map's Polyline/Marker widgets expect LatLng,
  // not our Coordinate type — this keeps that conversion in one place.
  LatLng toLatLng() => LatLng(lat, lon);
}