// Decides which tile source the map should render from.
// - online: OpenFreeMap's hosted vector style (production-safe, no key)
// - offline: bundled chennai.pmtiles asset (zero network calls)
// Starts in "auto" mode: online when connected, falls back to offline
// automatically when connectivity drops — useful for a running app,
// since routes often cross patchy-signal areas.
import 'package:connectivity_plus/connectivity_plus.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

enum MapSource { online, offline }

// Manual override — null means "follow connectivity automatically".
final mapSourceOverrideProvider = StateProvider<MapSource?>((ref) => null);

// Live connectivity status.
final connectivityProvider = StreamProvider<List<ConnectivityResult>>((ref) {
  return Connectivity().onConnectivityChanged;
});

// The resolved source actually used by the map: manual override wins;
// otherwise derived from connectivity.
final effectiveMapSourceProvider = Provider<MapSource>((ref) {
  final override = ref.watch(mapSourceOverrideProvider);
  if (override != null) return override;

  final connectivity = ref.watch(connectivityProvider);
  return connectivity.when(
    data: (results) {
      final hasConnection = results.any((r) => r != ConnectivityResult.none);
      return hasConnection ? MapSource.online : MapSource.offline;
    },
    loading: () => MapSource.online, // optimistic default while checking
    error: (_, __) => MapSource.offline, // fail safe toward offline
  );
});