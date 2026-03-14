"""
JobRadar Worker — Celery worker for background tasks.
"""
from celery import Celery
from infra.config import get_settings
from infra.logging_config import configure_logging

configure_logging()
settings = get_settings()

celery_app = Celery(
    "jobradar_worker",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "apps.worker.tasks.ingestion",
        "apps.worker.tasks.scoring",
        "apps.worker.tasks.notifications",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
)

# Load beat schedule for periodic tasks
from apps.worker.tasks.scheduler import CELERY_BEAT_SCHEDULE
celery_app.conf.beat_schedule = CELERY_BEAT_SCHEDULE
