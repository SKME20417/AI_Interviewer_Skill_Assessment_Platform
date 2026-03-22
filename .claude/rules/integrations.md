# Integration Rules

Apply these rules when editing ATS integrations, video SDK, STT providers, cloud storage, or third-party service integrations.

## Architecture
- All integrations must use the adapter/gateway pattern under `backend/app/services/integrations/`.
- Define a common interface per integration category (ATS, video provider, STT provider, notification).
- Never hardcode external API endpoints, room names, or credentials in business logic.
- Keep all integration credentials in AWS Secrets Manager — never in code, env files, or config commits.

## Resilience
- Add circuit breakers for all external API calls (Claude API, ATS, STT providers, video SDK).
- Implement retry logic with exponential backoff and jitter for transient failures.
- Set explicit timeouts on all outbound requests.
- Queue outbound operations (ATS sync, notifications) when the external service is unavailable.
- Log all outbound API calls with status, latency, and error details.

## ATS integrations
- **Greenhouse**: Push candidate assessment reports, map scores to scorecards, handle webhook events for application stage changes.
- **Lever**: Sync interview feedback as structured notes, support stage advancement triggers.
- **Workday**: Read job requisitions, push assessment outcomes — read-only access to HR data by default.
- Map internal score tiers (strong yes / yes / maybe / no) to ATS-specific disposition values per integration.
- Never sync candidate data to ATS without a completed, finalized report — never push in-progress scores.

## Video provider integration (Daily.co / Agora)
- Generate room tokens server-side with scoped permissions (candidate: send audio/video; recruiter observer: receive only).
- Set room expiry aligned with session max duration + 15 min buffer.
- Never expose video provider API keys to the frontend — all room creation happens server-side.
- Handle room creation failures gracefully — retry once, then return a user-friendly error and log for investigation.
- Store room metadata (room_id, provider, creation time, expiry) in PostgreSQL linked to the session.

## STT provider integration (Whisper / Azure Speech)
- Use streaming STT for live transcription — batch STT for post-session finalization.
- Abstract STT provider behind a `TranscriptionAdapter` — support swapping providers without changing interview logic.
- Handle STT errors (connection drops, service unavailability) gracefully — fall back to text-only mode with notification.
- Never cache raw audio content in the application layer — stream directly to S3.

## Cloud storage (AWS S3)
- All recording uploads use multipart upload for files > 5MB.
- Generate pre-signed S3 URLs for upload from the Celery worker — never upload from the gateway.
- Use S3 lifecycle policies for automatic transition to Glacier after retention period.
- Enforce server-side encryption (SSE-S3 or SSE-KMS) on all recording buckets.

## Webhook handling (inbound from ATS/calendar)
- Validate webhook signatures on all inbound webhooks (HMAC-SHA256).
- Idempotently process webhook events — deduplicate via event_id.
- Log webhook processing with event type, source, and outcome.
- Use dead-letter queue for failed webhook processing — alert on DLQ growth.

## Testing
- Mock all external APIs in tests — never call real services in CI.
- Add contract tests for ATS integration points.
- Test error scenarios: timeouts, rate limits, auth failures, malformed responses, partial failures.
