"""Celery task bodies — each wraps a data_ingestion / ml-pipeline entrypoint and writes to ingestion_log."""
from app.tasks.celery_app import celery_app


@celery_app.task
def pull_openaq():
    raise NotImplementedError


@celery_app.task
def pull_cpcb():
    raise NotImplementedError


@celery_app.task
def pull_satellite():
    raise NotImplementedError


@celery_app.task
def run_inference():
    # TODO: shells out to / imports ml-pipeline training/predict entrypoint
    raise NotImplementedError
