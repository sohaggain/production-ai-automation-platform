"""
Celery application configured against Redis, used for long-running or
externally-triggered work (agent workflows, RAG ingestion) so API requests
return immediately instead of blocking on LLM latency.
"""
from celery import Celery

from src.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "ai_automation_platform",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["src.queue.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,          # redelivers task if worker crashes mid-execution
    worker_prefetch_multiplier=1,  # avoids one worker hoarding tasks
    task_reject_on_worker_lost=True,
)
