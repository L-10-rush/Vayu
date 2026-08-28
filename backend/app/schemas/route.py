"""Pydantic contracts for /routes — mirrors contracts/openapi.yaml."""
from enum import Enum
from pydantic import BaseModel


class OptimizeFor(str, Enum):
    fastest = "fastest"
    cleanest = "cleanest"
    balanced = "balanced"


class LatLon(BaseModel):
    lat: float
    lon: float


class RouteComputeRequest(BaseModel):
    origin: LatLon
    destination: LatLon
    optimize_for: OptimizeFor = OptimizeFor.fastest
    mode: str = "run"  # run | walk | cycle
    depart_at: str | None = None  # ISO8601, for AQI-forecast-aware routing


class RouteOption(BaseModel):
    route_id: str
    route_type: OptimizeFor
    geometry: dict  # GeoJSON LineString
    distance_m: float
    duration_s: float
    avg_aqi_exposure: float | None = None


class RouteComputeResponse(BaseModel):
    options: list[RouteOption]
    # e.g. cleanest route's exposure reduction vs fastest, for the UI's headline stat
    cleanest_vs_fastest_delta_pct: float | None = None
