"""
Read-path for AQI data: merges ground truth (aqi_readings) with
predictions (aqi_predictions), preferring the freshest/most confident
source per cell, with Redis caching in front of both.
"""
from app.services.cache_service import cache


async def current_for_point(lat: float, lon: float, radius_m: int) -> dict:
    # TODO: ST_DWithin nearest station lookup; fall back to grid prediction
    raise NotImplementedError


async def grid_for_bbox(min_lat: float, min_lon: float, max_lat: float, max_lon: float) -> list[dict]:
    cache_key = f"aqi:grid:{min_lat}:{min_lon}:{max_lat}:{max_lon}"
    cached = await cache.get(cache_key)
    if cached:
        return cached
    # TODO: query aqi_predictions (+ aqi_readings) within bbox, group by h3_cell
    raise NotImplementedError
