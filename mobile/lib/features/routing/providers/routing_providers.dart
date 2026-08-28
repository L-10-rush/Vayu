// Riverpod state for the routing feature:
//   - origin/destination the user has tapped
//   - the computed route (async, since it's a network call)
// Screens read these providers; they never call the repository directly.
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/routing_repository.dart';
import '../models/coordinate.dart';
import '../models/route_option.dart';

final routingRepositoryProvider = Provider<RoutingRepository>((ref) {
  return RoutingRepository();
});

// The two tapped points. Null until the user has tapped the map.
final originProvider = StateProvider<Coordinate?>((ref) => null);
final destinationProvider = StateProvider<Coordinate?>((ref) => null);

// Triggers /routes/compute whenever both origin and destination are set.
// Returns null (not loading/error) until both points exist, so the UI
// can distinguish "haven't tapped yet" from "request in flight".
final computedRouteProvider = FutureProvider<List<RouteOption>?>((ref) async {
  final origin = ref.watch(originProvider);
  final destination = ref.watch(destinationProvider);

  if (origin == null || destination == null) {
    return null;
  }

  final repository = ref.watch(routingRepositoryProvider);
  return repository.computeRoute(origin: origin, destination: destination);
});