"""
Centralized settings, loaded from environment (.env in local dev).
Backed by pydantic-settings so every consumer (routers, services, tasks)
reads from one validated source instead of scattering os.environ calls.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ENV: str = "local"
    CORS_ORIGINS: list[str] = ["*"]

    # Supabase / Postgres
    DATABASE_URL: str  # postgresql+asyncpg://... (pooled, via Supabase)
    SUPABASE_URL: str = ""
    SUPABASE_JWT_SECRET: str = ""

    # Redis / Upstash
    REDIS_URL: str

    # GraphHopper
    GRAPHHOPPER_BASE_URL: str = "http://localhost:8989"

    # External data sources
    OPENAQ_API_KEY: str = ""
    CPCB_API_KEY: str = ""
    OPEN_METEO_BASE_URL: str = "https://api.open-meteo.com/v1"
    GEE_SERVICE_ACCOUNT_JSON: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
