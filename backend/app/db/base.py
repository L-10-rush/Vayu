"""Declarative base — import every model module here so Alembic autogenerate sees them."""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# noqa: F401 — imported for Alembic's benefit
from app.db.models import profile, station, aqi_reading, aqi_prediction, route, model_version, ingestion_log  # noqa: E402,F401
