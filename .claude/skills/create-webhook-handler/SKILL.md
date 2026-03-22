---
name: create-webhook-handler
description: Build a secure inbound webhook handler for ATS, calendar, video provider, or notification service events
---

# Create Webhook Handler Skill

## Goal
Build a production-grade inbound webhook handler for processing external events from ATS integrations (Greenhouse, Lever, Workday), calendar providers, or video SDK providers.

## Steps
1. Ask for: source service (ATS name, video provider, etc.), event types handled, signature validation method (HMAC-SHA256 is default), and processing requirements.
2. Create the webhook handler under `services/integrations/{source}/`:
   - `webhook.py` — FastAPI endpoint that receives, validates, and routes events
   - `validator.py` — signature verification logic (HMAC-SHA256 or provider-specific)
   - `processor.py` — idempotent event processing by event type
   - `schemas.py` — event payload Pydantic models matching provider spec
3. Implement signature validation — reject unsigned or invalid payloads immediately with 401.
4. Implement idempotent event processing using provider event_id (deduplicate via Redis or DB).
5. Route events by type to appropriate processors (e.g., `application.advanced` → schedule interview, `job.closed` → archive position).
6. Return 200 immediately, process heavy work async via Celery or Kafka.
7. Add dead-letter handling for events that fail after max retries — alert admin.
8. Add structured logging: event_type, source, event_id, processing outcome.
9. Add tests: signature validation, each event type, duplicate handling, error scenarios.
10. Summarize the webhook endpoint, supported event types, and retry behavior.

## Quality rules
- Validate signatures before any processing — fail fast on invalid payloads.
- Process events idempotently — handle duplicate deliveries without side effects.
- Return 200 quickly — process heavy work async (Celery/Kafka), never synchronously.
- Log every webhook with event_type, source, event_id, and processing result.
- Use dead-letter queues for events that fail processing after max retries.
- Never expose internal errors, stack traces, or system paths in webhook responses.
- Mock all provider payloads in tests — use real provider payload schema examples from docs.
- For ATS webhooks: never trigger score pushes from inbound webhook processing — only read/schedule actions.
