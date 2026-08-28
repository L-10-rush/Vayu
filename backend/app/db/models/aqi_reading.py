"""
Maps to `aqi_readings` — TimescaleDB hypertable of ground-truth readings.
Hypertable conversion + compression/retention policies are set in the
Supabase migration SQL (infra/supabase/migrations), not here.
"""
from datetime import datetime

from sqlalchemy import ForeignKey, Float, Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AQIReading(Base):
    __tablename__ = "aqi_readings"

    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    station_id: Mapped[int] = mapped_column(ForeignKey("stations.id"), primary_key=True)
    pm25: Mapped[float | None] = mapped_column(Float)
    pm10: Mapped[float | None] = mapped_column(Float)
    no2: Mapped[float | None] = mapped_column(Float)
    o3: Mapped[float | None] = mapped_column(Float)
    aqi_value: Mapped[int | None] = mapped_column(Integer)
    source: Mapped[str | None] = mapped_column(String)
