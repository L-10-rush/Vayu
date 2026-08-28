// Resolves the actual VectorTileLayer widget to render, reacting to
// effectiveMapSourceProvider. FutureProvider since the offline layer
// needs an async PMTiles file open.
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:vector_map_tiles/vector_map_tiles.dart';

import '../data/tile_providers.dart';
import 'map_source_provider.dart';

final tileLayerProvider = FutureProvider<VectorTileLayer>((ref) async {
  final source = ref.watch(effectiveMapSourceProvider);
  return switch (source) {
    MapSource.online => TileLayerFactory.online(),
    MapSource.offline => await TileLayerFactory.offline(),
  };
});