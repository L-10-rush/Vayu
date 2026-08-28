"""
/api/v1/predictions — ML model administration and inspection.
Internal/admin-only; the actual scheduled inference run lives in
app/tasks (Celery beat), this just exposes manual trigger + introspection.
"""
from fastapi import APIRouter

router = APIRouter()


@router.post("/trigger")
async def trigger_prediction_run():
    # TODO: enqueue Celery task -> ml-pipeline inference entrypoint
    raise NotImplementedError


@router.get("/model-versions")
async def list_model_versions():
    raise NotImplementedError


@router.get("/latest")
async def latest_predictions(min_lat: float, min_lon: float, max_lat: float, max_lon: float):
    raise NotImplementedError
