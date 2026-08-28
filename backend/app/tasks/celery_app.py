"""Celery app + beat schedule for recurring ingestion and ML inference jobs."""
from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery("vayu", broker=settings.REDIS_URL, backend=settings.REDIS_URL)

celery_app.conf.beat_schedule = {
    "pull-openaq-hourly": {
        "task": "app.tasks.scheduled_ingestion.pull_openaq",
        "schedule": crontab(minute=0),
    },
    "pull-cpcb-hourly": {
        "task": "app.tasks.scheduled_ingestion.pull_cpcb",
        "schedule": crontab(minute=5),
    },
    "pull-satellite-daily": {
        "task": "app.tasks.scheduled_ingestion.pull_satellite",
        "schedule": crontab(hour=3, minute=0),
    },
    "run-ml-inference-daily": {
        "task": "app.tasks.scheduled_ingestion.run_inference",
        "schedule": crontab(hour=4, minute=0),
    },
}
