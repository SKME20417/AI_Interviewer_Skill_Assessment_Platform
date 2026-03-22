"""
Celery application configuration.

Queues:
  queue.frame_analysis    — high concurrency, short tasks (< 5s)
  queue.audio_analysis    — medium concurrency, medium tasks
  queue.answer_scoring    — medium concurrency, medium tasks
  queue.report_generation — low concurrency, long tasks (up to 120s)
"""

from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "ai_interviewer",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.workers.report_worker",
        # TODO: add frame_analysis_worker, audio_analysis_worker, answer_scoring_worker
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,  # ack only after task completes — prevents loss on worker crash
    worker_prefetch_multiplier=1,  # fair dispatch — don't hoard tasks
    task_routes={
        "workers.frame_analysis.*": {"queue": "queue.frame_analysis"},
        "workers.audio_analysis.*": {"queue": "queue.audio_analysis"},
        "workers.answer_scoring.*": {"queue": "queue.answer_scoring"},
        "workers.aggregate_scores": {"queue": "queue.report_generation"},
        "workers.generate_narrative": {"queue": "queue.report_generation"},
        "workers.compile_pdf": {"queue": "queue.report_generation"},
        "workers.upload_report_to_s3": {"queue": "queue.report_generation"},
        "workers.notify_recruiter": {"queue": "queue.report_generation"},
    },
)
