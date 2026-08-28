"""
Pulls Aerosol Optical Depth (AOD) rasters from Sentinel-5P and MODIS via
Google Earth Engine, clipped to the active validation city's bounding box,
and exports as GeoTIFF/feature-collection for features/aod_processing.py.
"""


def fetch_aod(city_bbox: tuple[float, float, float, float], date: str):
    raise NotImplementedError
