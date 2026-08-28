"""Pydantic contracts for /users."""
from pydantic import BaseModel


class ProfileOut(BaseModel):
    id: str
    display_name: str | None
    home_city: str | None
    pollution_sensitivity: str
    preferred_units: str


class ProfileUpdate(BaseModel):
    display_name: str | None = None
    home_city: str | None = None
    pollution_sensitivity: str | None = None
    preferred_units: str | None = None
