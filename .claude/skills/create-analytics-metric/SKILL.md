---
name: create-analytics-metric
description: Add a new analytics metric, skill gap report, dashboard widget, or BigQuery pipeline for the assessment platform
---

# Create Analytics Metric Skill

## Goal
Add a new metric, skill gap analysis dimension, or dashboard component to the assessment reporting system.

## Steps
1. Ask for: metric name, definition, data source (PostgreSQL, Kafka, BigQuery), aggregation method, and visualization type.
2. Define the metric:
   - Source tables/events and aggregation logic.
   - Time granularity options (per-session, daily, weekly, cohort).
   - Dimensions for drill-down (job_position, skill_category, candidate_cohort, session_date).
   - Whether this is a per-candidate metric or aggregate/cohort metric.
3. Implement the data pipeline:
   - For real-time metrics: Spark Streaming job reading from Kafka → BigQuery.
   - For batch metrics: Celery task or materialized view in PostgreSQL.
   - Store computed metrics in a dedicated BigQuery analytics table or PostgreSQL materialized view.
4. Create the API endpoint with time-range and dimension filtering.
5. Create the frontend dashboard widget (if applicable):
   - Recharts/Nivo chart component with loading and empty states.
   - Real-time updates via Socket.IO for live recruiter monitoring.
   - RBAC-aware rendering (candidate sees own, recruiter sees position, admin sees all).
6. Add tests for the aggregation logic and API endpoint.
7. Summarize the metric definition, data flow, and access patterns.

## Quality rules
- Never compute metrics in request handlers — use background workers or pre-computed tables.
- Use BigQuery for aggregate analytics — never run ad-hoc aggregations on PostgreSQL for dashboards.
- Support time-range filtering and cohort comparison on all analytics endpoints.
- Apply RBAC: candidates see own metrics, recruiters see their positions, admins see all.
- Apply PII masking in all analytics pipelines — never write candidate PII to BigQuery.
- Keep metric definitions documented and versioned.
- Skill gap metrics must include confidence intervals, not just point estimates.
- Proctoring integrity scores are stored and reported separately from performance scores.
