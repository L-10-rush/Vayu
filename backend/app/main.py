"""
Vayu API — entrypoint.
Wires together config, DB, routers, and startup/shutdown hooks.
Run locally with: uvicorn app.main:app --reload
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.router import api_router

app = FastAPI(
    title="Vayu API",
    version="0.1.0",
    description="Route optimization + air-quality-aware routing for runners.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.on_event("startup")
async def on_startup() -> None:
    # TODO: warm Redis connection pool, verify GraphHopper reachability
    pass
