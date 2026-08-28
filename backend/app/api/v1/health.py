"""GET /api/v1/health — liveness + readiness checks."""
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db

router = APIRouter()


@router.get("")
async def liveness():
    return {"status": "ok"}


@router.get("/ready")
async def readiness(db: AsyncSession = Depends(get_db)):
    # TODO: also ping Redis and GraphHopper; return per-dependency status
    await db.execute(text("SELECT 1"))
    return {"status": "ready", "db": "ok"}
