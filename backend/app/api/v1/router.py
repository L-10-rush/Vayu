"""
Aggregates every domain router under /api/v1.
Add new domains here so main.py never needs to change.
"""
from fastapi import APIRouter

from app.api.v1 import routes, aqi, users, predictions, ingestion, health
from app.api.v1.routes import router as routes_router

api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(routes.router, prefix="/routes", tags=["routes"])
api_router.include_router(aqi.router, prefix="/aqi", tags=["aqi"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["predictions"])
api_router.include_router(ingestion.router, prefix="/ingestion", tags=["ingestion (internal)"])
api_router.include_router(routes_router)
