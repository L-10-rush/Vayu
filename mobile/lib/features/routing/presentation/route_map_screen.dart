// The Sprint 1 demo screen: tap two points on the map, see a real
// route line drawn between them. This is the "first genuine demo"
// milestone from the sprint plan.
import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:latlong2/latlong.dart';

import '../models/coordinate.dart';
import '../providers/routing_providers.dart';
import '../providers/map_source_provider.dart';
import '../providers/tile_layer_provider.dart';

class RouteMapScreen extends ConsumerWidget {
  const RouteMapScreen({super.key});

  // Chennai center — matches the OSM extract you're routing against.
  static const _initialCenter = LatLng(13.0827, 80.2707);

  void _handleTap(WidgetRef ref, LatLng point) {
    final origin = ref.read(originProvider);
    final destination = ref.read(destinationProvider);
    final tileLayerAsync = ref.watch(tileLayerProvider);

    if (origin == null) {
      // First tap: set origin, clear any previous destination/route.
      ref.read(originProvider.notifier).state =
          Coordinate(lat: point.latitude, lon: point.longitude);
      ref.read(destinationProvider.notifier).state = null;
    } else if (destination == null) {
      // Second tap: set destination — this triggers computedRouteProvider.
      ref.read(destinationProvider.notifier).state =
          Coordinate(lat: point.latitude, lon: point.longitude);
    } else {
      // Third tap: start over with a fresh origin.
      ref.read(originProvider.notifier).state =
          Coordinate(lat: point.latitude, lon: point.longitude);
      ref.read(destinationProvider.notifier).state = null;
    }
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final origin = ref.watch(originProvider);
    final destination = ref.watch(destinationProvider);
    final routeAsync = ref.watch(computedRouteProvider);
    final tileLayerAsync = ref.watch(tileLayerProvider);

    return Scaffold(
      // appBar: AppBar(
      //   title: const Text('Vayu — Route'),
      // ),
        appBar: AppBar(
        title: const Text('Vayu — Route'),
        actions: [
          Consumer(
            builder: (context, ref, _) {
              final source = ref.watch(effectiveMapSourceProvider);
              return IconButton(
                icon: Icon(
                  source == MapSource.online ? Icons.cloud_done : Icons.cloud_off,
                ),
                tooltip: source == MapSource.online
                    ? 'Online map — tap to force offline'
                    : 'Offline map — tap to force online',
                onPressed: () {
                  final next = source == MapSource.online
                      ? MapSource.offline
                      : MapSource.online;
                  ref.read(mapSourceOverrideProvider.notifier).state = next;
                },
              );
            },
          ),
        ],
      ),
      body: Stack(
        children: [
          FlutterMap(
            options: MapOptions(
              initialCenter: _initialCenter,
              initialZoom: 13,
              onTap: (tapPosition, point) => _handleTap(ref, point),
            ),
            children: [
              // Vector tile layer — swaps between OpenFreeMap (online)
              // and bundled Protomaps chennai.pmtiles (offline) based on
              // effectiveMapSourceProvider (auto-detects connectivity,
              // or manual override via the toggle in the AppBar).
              tileLayerAsync.when(
                data: (layer) => layer,
                loading: () => const SizedBox.shrink(),
                error: (err, stack) => const SizedBox.shrink(),
              ),

              // Origin/destination markers
              MarkerLayer(
                markers: [
                  if (origin != null)
                    Marker(
                      point: origin.toLatLng(),
                      child: const Icon(Icons.trip_origin, color: Colors.green),
                    ),
                  if (destination != null)
                    Marker(
                      point: destination.toLatLng(),
                      child: const Icon(Icons.flag, color: Colors.red),
                    ),
                ],
              ),

              // The actual route polyline, once computed.
              // routeAsync.when(
              //   data: (routes) {
              //     if (routes == null || routes.isEmpty) {
              //       return const PolylineLayer(polylines: []);
              //     }
              //     final geometry = routes.first.geometry;
              //     return PolylineLayer(
              //       polylines: [
              //         Polyline(
              //           points: geometry.map((c) => c.toLatLng()).toList(),
              //           strokeWidth: 4,
              //           color: Colors.blue,
              //         ),
              //       ],
              //     );
              //   },
              //   loading: () => const PolylineLayer(polylines: []),
              //   error: (err, stack) => const PolylineLayer(polylines: []),
              // ),
              // The actual route polyline, once computed.
              // Explicit <Object> type argument avoids a generic-inference
              // failure across the three `.when()` branches (empty-list
              // branches can't infer R on their own).
              routeAsync.when(
                data: (routes) {
                  if (routes == null || routes.isEmpty) {
                    return const PolylineLayer<Object>(polylines: []);
                  }
                  final geometry = routes.first.geometry;
                  return PolylineLayer<Object>(
                    polylines: [
                      Polyline(
                        points: geometry.map((c) => c.toLatLng()).toList(),
                        strokeWidth: 4,
                        color: Colors.blue,
                      ),
                    ],
                  );
                },
                loading: () => const PolylineLayer<Object>(polylines: []),
                error: (err, stack) => const PolylineLayer<Object>(polylines: []),
              ),
            ],
          ),

          // Status banner: instructions, loading, error, or route summary.
          Positioned(
            top: 12,
            left: 12,
            right: 12,
            child: _StatusBanner(
              origin: origin,
              destination: destination,
              routeAsync: routeAsync,
            ),
          ),
        ],
      ),
    );
  }
}

class _StatusBanner extends StatelessWidget {
  final Coordinate? origin;
  final Coordinate? destination;
  final AsyncValue<List<dynamic>?> routeAsync;

  const _StatusBanner({
    required this.origin,
    required this.destination,
    required this.routeAsync,
  });

  @override
  Widget build(BuildContext context) {
    String message;

    if (origin == null) {
      message = 'Tap the map to set your start point';
    } else if (destination == null) {
      message = 'Tap again to set your destination';
    } else {
      message = routeAsync.when(
        data: (routes) {
          if (routes == null || routes.isEmpty) return 'No route found';
          final r = routes.first;
          final km = (r.distanceM / 1000).toStringAsFixed(2);
          final min = (r.durationS / 60).round();
          return '$km km · $min min · ${r.routeType}';
        },
        loading: () => 'Computing route…',
        error: (err, stack) => 'Route failed: $err',
      );
    }

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Text(message, style: const TextStyle(fontSize: 14)),
      ),
    );
  }
}