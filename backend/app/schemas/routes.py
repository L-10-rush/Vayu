from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from app.schemas.routing import Coordinate


class RouteComputeRequest(BaseModel):
    origin: Coordinate
    destination: Coordinate
    optimize_for: Literal["fastest", "cleanest", "balanced"] = "fastest"
    mode: Literal["walk", "run"] = "run"
    depart_at: datetime | None = None


class RouteOption(BaseModel):
    route_type: Literal["fastest", "cleanest", "balanced"]
    geometry: list[Coordinate]
    distance_m: float
    duration_s: float
    avg_aqi_exposure: float | None = None  # populated from Sprint 6 onward


class RouteComputeResponse(BaseModel):
    routes: list[RouteOption]