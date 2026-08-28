"""Maps to `routes` — computed and optionally saved fastest/cleanest routes."""
import uuid
from datetime import datetime

from geoalchemy2 import Geometry
from sqlalchemy import String, Float, Boolean, DateTime, func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Route(Base):
    __tablename__ = "routes"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("profiles.id"))
    route_type: Mapped[str] = mapped_column(String)  # 'fastest' | 'cleanest' | 'balanced'
    start_geom = mapped_column(Geometry(geometry_type="POINT", srid=4326))
    end_geom = mapped_column(Geometry(geometry_type="POINT", srid=4326))
    geometry = mapped_column(Geometry(geometry_type="LINESTRING", srid=4326))
    distance_m: Mapped[float | None] = mapped_column(Float)
    duration_s: Mapped[float | None] = mapped_column(Float)
    avg_aqi_exposure: Mapped[float | None] = mapped_column(Float)
    is_saved: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
