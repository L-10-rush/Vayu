from pydantic import BaseModel


class Coordinate(BaseModel):
    lat: float
    lon: float


class RouteResult(BaseModel):
    """Internal shape — decoupled from GraphHopper's raw response format."""
    geometry: list[Coordinate]
    distance_m: float
    duration_s: float