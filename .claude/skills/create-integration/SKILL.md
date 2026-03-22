---
name: create-integration
description: Add a new third-party integration (ATS, video provider, calendar, notification service, cloud storage)
---

# Create Integration Skill

## Goal
Add a new third-party integration using the adapter/gateway pattern.

## Steps
1. Ask for: integration name, provider (Greenhouse, Lever, Workday, Daily.co, Agora, Azure, etc.), API docs reference, sync direction (inbound/outbound/bidirectional), key data entities.
2. Create the integration module under `services/integrations/{name}/`:
   - `adapter.py` — implements the common integration interface for this category (ATS, video, STT, notification)
   - `client.py` — HTTP client with auth, retries (exponential backoff + jitter), circuit breaker, explicit timeouts
   - `schemas.py` — provider request/response models and field mappings to internal schema
   - `webhook.py` — inbound webhook handler (if applicable) with signature validation
   - `config.py` — endpoints, credentials references (AWS Secrets Manager), feature flags
3. Implement field mapping between external and internal data models explicitly — document unmapped fields.
4. Add circuit breaker and retry logic with exponential backoff.
5. Add webhook signature validation for inbound events (HMAC-SHA256 or provider-specific).
6. Add idempotent event processing for webhooks using event_id deduplication.
7. For ATS integrations: map internal score tiers to ATS-specific disposition values. Never push in-progress scores — only finalized reports.
8. Add tests: mock all external APIs, test error scenarios (timeout, rate limit, auth failure, partial failure).
9. Summarize integration capabilities and configuration.

## Quality rules
- Use adapter pattern — never leak external API models into core services.
- Never hardcode API endpoints, room IDs, or credentials.
- Keep credentials in AWS Secrets Manager references only.
- Add circuit breakers and explicit timeouts on all outbound calls.
- Log all outbound calls with status, latency, and error details — never log credentials or tokens.
- Validate webhook signatures — reject unsigned payloads immediately.
- Process webhook events idempotently — log duplicate detection.
- Use dead-letter queues for events that fail processing after max retries.
- Mock all external APIs in tests — never call real services in CI.
- For video provider integrations: generate tokens server-side only, never expose API keys to frontend.
