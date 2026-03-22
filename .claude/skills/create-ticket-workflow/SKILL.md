---
name: create-assessment-workflow
description: Create or extend an assessment automation workflow (scoring pipeline, report generation, ATS sync, score review routing)
---

# Create Assessment Workflow Skill

## Goal
Build or extend an assessment workflow within the platform's evaluation and reporting system.

## Steps
1. Ask for: workflow type (scoring pipeline step / report generation stage / ATS sync flow / score review routing / notification rule), trigger conditions, and actions.
2. Define the workflow as a Celery task chain or declarative configuration:
   - Trigger conditions (session completed, all answers scored, score below threshold, proctoring flag raised)
   - Evaluation logic (ML scoring, human review routing, confidence-based branching)
   - Actions (compute score, generate report, push to ATS, notify recruiter, flag for review)
   - Fallback behavior (ML failure → queue for manual scoring; ATS sync failure → retry queue)
3. Implement the workflow as a Celery task chain with explicit retry policies and timeouts per step.
4. Add configurable parameters exposed via admin panel (scoring weights, review routing thresholds, notification recipients).
5. Add logging at every step: trigger source, input session_id, action taken, confidence (if ML-based), outcome.
6. Add dead-letter handling: if a workflow step fails after max retries, flag the session and alert admin.
7. Add tests covering: happy path, step failure + retry, max retries exhausted + DLQ routing, score override flow.
8. Summarize the workflow behavior and configuration options.

## Quality rules
- Use Celery task chains with explicit error callbacks — avoid ad-hoc retry logic.
- All ML-assigned scores must be overridable by human reviewers with a mandatory reason field.
- Score overrides are logged in the immutable audit trail — never silently applied.
- ATS sync failures must not block internal report finalization.
- Never auto-reject or auto-accept candidates based solely on ML scores.
- Log every state transition with timestamp, actor (system or human), session_id, and reason.
- Make all scoring weights, thresholds, and routing rules configurable without code changes.
- Proctoring integrity scores are handled in a separate workflow — never averaged into performance scores.
- Report generation must be idempotent — regenerating must not overwrite the original report version.
