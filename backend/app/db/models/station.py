"""Maps to `stations` — OpenAQ/CPCB ground-truth monitoring stations."""
from datetime import datetime

from geoalchemy2 import Geometry
from sqlalchemy import String, Boolean, DateTime, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Station(Base):
    __tablename__ = "stations"
    __table_args__ = (UniqueConstraint("source", "external_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String)  # 'openaq' | 'cpcb'
    external_id: Mapped[str] = mapped_column(String)
    name: Mapped[str | None] = mapped_column(String)
    city: Mapped[str | None] = mapped_column(String)
    geom = mapped_column(Geometry(geometry_type="POINT", srid=4326))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
