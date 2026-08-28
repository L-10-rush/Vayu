"""Pydantic contracts for /aqi."""
from pydantic import BaseModel


class StationOut(BaseModel):
    id: int
    source: str
    name: str | None
    city: str | None
    lat: float
    lon: float
    is_active: bool


class AQICurrentResponse(BaseModel):
    lat: float
    lon: float
    aqi_value: int | None
    pm25: float | None
    nearest_station_id: int | None
    interpolated: bool


class AQIGridCell(BaseModel):
    h3_cell: str
    lat: float
    lon: float
    aqi_value: int | None
    pm25_predicted: float | None
    source: str  # "ground_truth" | "predicted"


class AQIGridResponse(BaseModel):
    cells: list[AQIGridCell]
    generated_at: str
