# Analytics and Monitoring Rules

Apply these rules when editing dashboards, skill gap analytics, assessment reports, or observability features.

## BigQuery data pipeline
- Write only aggregated or anonymized data from Spark Streaming jobs to BigQuery — no raw PII.
- Use partitioned tables (by date) and clustered by job_position_id and skill_category for query efficiency.
- Keep raw event data in Delta Lake (S3) separate from computed metrics in BigQuery.
- Version all BigQuery schema changes — never alter a production table without a migration plan.
- Use materialized views for dashboard queries — never run ad-hoc aggregations in request handlers.

## Skill gap analytics
- Compute skill gap scores per candidate relative to: job requirement baseline, cohort average, top percentile.
- Support multi-dimensional skill breakdowns: technical depth, communication clarity, problem-solving, domain knowledge.
- Track skill gap trends over time (for universities/bootcamps tracking cohort progress).
- Never expose one candidate's raw scores to another — only aggregate benchmarks are shareable.
- Skill gap reports must include confidence intervals, not just point estimates.

## Key metrics
- **Answer relevance score**: per question, per skill dimension, composite session score.
- **Communication quality**: speech clarity, vocabulary richness, filler word frequency, pace.
- **Emotional consistency**: speech emotion stability, stress indicators, confidence levels.
- **Proctoring integrity score**: time with face present, gaze consistency, spoofing risk.
- **Interview completion rate**: per job position, per candidate cohort.
- **Score distribution**: mean, median, p25, p75, p95 per job position.
- **Time-to-hire impact**: for hiring platforms integrating with ATS.

## Dashboard rules
- Use Socket.IO streaming for live recruiter monitoring during active interviews.
- Show skeleton loaders while analytics load — never empty screens.
- Support drill-down from cohort summary to individual candidate session.
- Apply RBAC: candidates see own results, recruiters see their positions, admins see all.
- Support date range filtering and cohort comparison on all analytics endpoints.

## Observability
- Use structured JSON logging with correlation IDs across all services and Celery workers.
- Monitor: ML inference latency (p50, p95, p99), Kafka consumer lag, Celery queue depth, BigQuery write latency.
- Set up alerts for: score pipeline failures, Kafka lag spikes, Celery dead-letter queue growth, model drift.
- Track model performance metrics (score distribution shift, answer scoring accuracy vs human labels) in a dedicated BigQuery dataset.

## Report generation
- Assessment reports are generated asynchronously via Celery after session completion.
- Reports include: overall score, per-skill breakdown, emotion/behavior analysis summary, proctoring summary, recommended areas for improvement.
- Store generated report PDFs in S3 with signed URLs for access — never serve from application memory.
- Support report versioning — regenerating a report should not overwrite the original.
- Reports are PII — apply access controls and audit logging on every download.
