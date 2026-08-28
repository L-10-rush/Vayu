"""
/api/v1/aqi — current readings, gridded predictions, station history.
Heavily cached (Redis) since AQI changes on the order of minutes, not
every request.
"""
from fastapi import APIRouter

from app.schemas.aqi import AQICurrentResponse, AQIGridResponse, StationOut

router = APIRouter()


@router.get("/current", response_model=AQICurrentResponse)
async def current_aqi(lat: float, lon: float, radius_m: int = 2000):
    # TODO: nearest station(s) via PostGIS ST_DWithin + interpolate if sparse
    raise NotImplementedError


@router.get("/grid", response_model=AQIGridResponse)
async def aqi_grid(min_lat: float, min_lon: float, max_lat: float, max_lon: float):
    """Gridded (H3 cell) current/predicted AQI for map overlay rendering."""
    # TODO: read from Redis cache -> fall back to aqi_predictions hypertable
    raise NotImplementedError


@router.get("/forecast")
async def aqi_forecast(lat: float, lon: float, hours: int = 24):
    # TODO: query aqi_predictions for the containing H3 cell across time
    raise NotImplementedError


@router.get("/stations", response_model=list[StationOut])
async def list_stations(city: str | None = None):
    raise NotImplementedError


@router.get("/stations/{station_id}/history")
async def station_history(station_id: int, hours: int = 24):
    raise NotImplementedError
