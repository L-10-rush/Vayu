"""
Maps to `aqi_predictions` — TimescaleDB hypertable of satellite/ML-derived
gridded PM2.5 predictions, indexed by H3 cell for O(1) grid lookups and by
geom (GiST) for radius/bbox queries.
"""
from datetime import datetime

from geoalchemy2 import Geometry
from sqlalchemy import Float, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AQIPrediction(Base):
    __tablename__ = "aqi_predictions"

    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    h3_cell: Mapped[str] = mapped_column(String, primary_key=True)
    geom = mapped_column(Geometry(geometry_type="POINT", srid=4326))
    pm25_predicted: Mapped[float | None] = mapped_column(Float)
    aqi_predicted: Mapped[int | None] = mapped_column(Integer)
    confidence: Mapped[float | None] = mapped_column(Float)
    model_version_id: Mapped[int | None] = mapped_column(ForeignKey("model_versions.id"))
