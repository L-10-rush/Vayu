// Builds the two VectorTileLayer configurations. Kept separate from the
// screen widget so the tile-source logic is testable and swappable
// without touching map/gesture code.
import 'package:vector_map_tiles/vector_map_tiles.dart';
import 'package:vector_map_tiles_pmtiles/vector_map_tiles_pmtiles.dart';

class TileLayerFactory {
  static VectorTileLayer online() {
    return VectorTileLayer(
      tileProviders: TileProviders({
        'openfreemap': NetworkVectorTileProvider(
          urlTemplate: 'https://tiles.openfreemap.org/planet/{z}/{x}/{y}.pbf',
          maximumZoom: 19,
        ),
      }),
      theme: ProtomapsThemes.light(),
    );
  }

  static Future<VectorTileLayer> offline() async {
    final provider = await PmTilesVectorTileProvider.fromSource(
      'assets/maps/chennai.pmtiles',
    );
    return VectorTileLayer(
      tileProviders: TileProviders({'protomaps': provider}),
      theme: ProtomapsThemes.light(),
    );
  }
}