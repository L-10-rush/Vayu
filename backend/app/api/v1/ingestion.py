"""
/api/v1/ingestion — manual/debug triggers for data pulls that normally
run on Celery beat schedules (OpenAQ, CPCB, Open-Meteo, GEE/Sentinel-5P/MODIS).
"""
from fastapi import APIRouter

router = APIRouter()


@router.post("/openaq")
async def trigger_openaq_pull():
    raise NotImplementedError


@router.post("/cpcb")
async def trigger_cpcb_pull():
    raise NotImplementedError


@router.post("/satellite")
async def trigger_satellite_pull():
    raise NotImplementedError


@router.get("/logs")
async def ingestion_logs(source: str | None = None, limit: int = 50):
    raise NotImplementedError
