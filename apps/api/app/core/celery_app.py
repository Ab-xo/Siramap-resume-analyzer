from celery import Celery
from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "siramap",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.workers.parse_tasks",
        "app.workers.analysis_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,
    task_soft_time_limit=3000,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
    result_expires=86400,
    task_routes={
        "app.workers.parse_tasks.parse_resume_task": {"queue": "parsing"},
        "app.workers.analysis_tasks.run_analysis_task": {"queue": "analysis"},
    },
)