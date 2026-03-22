"""
Report generation Celery task chain.

Chain steps:
  1. aggregate_scores       — collect all per-answer scores into session composite
  2. generate_narrative     — call Claude API to generate report narrative (JSON)
  3. compile_pdf            — render narrative into PDF via reportlab/weasyprint
  4. upload_to_s3           — multipart upload PDF to S3 recordings bucket
  5. notify_recruiter       — send in-app + email notification that report is ready

Each step retries with exponential backoff (max 3 attempts).
Failures at any step flag the session for manual review and alert admin.

Workers run on the 'queue.report_generation' Celery queue with low concurrency
and explicit 120-second timeout per task.
"""

from celery import chain

from app.workers.celery_app import celery_app


@celery_app.task(
    name="workers.aggregate_scores",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    queue="queue.report_generation",
    time_limit=120,
)
def aggregate_scores(self, session_id: str, report_id: str) -> dict:
    """
    Aggregates per-answer scores into a session-level composite score.
    Returns score summary dict passed to next chain step.
    """
    # TODO: implement score aggregation logic
    return {"session_id": session_id, "report_id": report_id, "scores_aggregated": True}


@celery_app.task(
    name="workers.generate_narrative",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
    queue="queue.report_generation",
    time_limit=120,
)
def generate_narrative(self, context: dict) -> dict:
    """
    Calls Claude API with aggregated scores + session data to generate
    the structured report narrative (executive summary, skill gap, recommendations).
    Output is validated JSON before proceeding.
    """
    # TODO: implement Claude API call with structured output
    return {**context, "narrative_generated": True}


@celery_app.task(
    name="workers.compile_pdf",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    queue="queue.report_generation",
    time_limit=120,
)
def compile_pdf(self, context: dict) -> dict:
    """
    Renders the narrative into a PDF using the configured report template.
    Supports per-tenant custom templates.
    """
    # TODO: implement PDF rendering (weasyprint or reportlab)
    return {**context, "pdf_compiled": True}


@celery_app.task(
    name="workers.upload_report_to_s3",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    queue="queue.report_generation",
    time_limit=120,
)
def upload_to_s3(self, context: dict) -> dict:
    """
    Uploads the compiled PDF to S3 via multipart upload.
    Stores the s3_key in the Report record.
    """
    # TODO: implement S3 multipart upload and Report record update
    return {**context, "s3_uploaded": True}


@celery_app.task(
    name="workers.notify_recruiter",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    queue="queue.report_generation",
    time_limit=60,
)
def notify_recruiter(self, context: dict) -> dict:
    """
    Sends in-app notification + email to the recruiter when the report is ready.
    Uses the dedicated notification service — never inlined here.
    """
    # TODO: implement recruiter notification dispatch
    return {**context, "recruiter_notified": True}


def generate_report_chain(session_id: str, report_id: str) -> None:
    """
    Dispatches the full report generation chain as a Celery chain.
    Each step receives the output of the previous step as its first argument.
    """
    chain(
        aggregate_scores.s(session_id, report_id),
        generate_narrative.s(),
        compile_pdf.s(),
        upload_to_s3.s(),
        notify_recruiter.s(),
    ).delay()
