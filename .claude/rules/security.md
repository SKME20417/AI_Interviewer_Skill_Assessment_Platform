# Security Rules

Apply these rules to all sensitive changes.

## Input and data handling
- Treat all external input as untrusted — validate and sanitize.
- Validate file uploads (resumes): check MIME types (PDF, DOCX only), file size (max 10MB), and scan for embedded scripts.
- Apply input length limits on all user-facing fields.
- Sanitize all content before passing to LLM prompts — prevent prompt injection from resume content or answer text.

## Authentication and authorization
- Use JWT with short expiry (15 min access + refresh token rotation) on all API endpoints.
- Implement RBAC: candidate, recruiter, admin, auditor roles with granular permissions.
- Generate signed, time-limited tokens for video room entry — never expose media server keys to clients.
- Validate permissions on every request — never trust client-side role checks.
- Apply least-privilege access patterns for all service accounts and Celery workers.

## Interview integrity
- All proctoring events must be tamper-evident — store with cryptographic hash of the session data.
- Never allow candidates to access other candidates' sessions, answers, or scores.
- Validate that answer submissions belong to the active session and question — reject out-of-order submissions.
- Rate-limit answer submission endpoints to prevent replay attacks.
- Log all session events with server-side timestamps — never trust client-supplied timestamps for scoring.

## Anti-fraud
- Detect face spoofing (static image/video replay) using liveness detection — flag sessions with low liveness scores.
- Flag sessions where face disappears for more than a configurable threshold (default: 10 seconds).
- Store fraud detection flags separately from performance scores with their own audit trail.
- Never auto-disqualify based on fraud flags alone — always require human review.

## PII and compliance
- Resume content is PII — never log raw text, only structured extracted fields.
- Audio transcripts are PII — store encrypted at rest in S3 (AES-256), never in plaintext in logs.
- Apply GDPR-compliant data handling: right to deletion (cascade delete sessions, recordings, scores, reports), data export on request.
- Maintain audit logs for all privileged operations (admin config changes, score overrides, report access).
- Support configurable data retention policies per tenant — auto-delete recordings after retention period.
- Never use candidate interview data for model training without explicit consent.

## Infrastructure security
- Keep all API keys, DB credentials, and media server secrets in a secrets manager (AWS Secrets Manager) — never in code or env files.
- Encrypt data at rest (AES-256 for S3 recordings, PostgreSQL encryption) and in transit (TLS 1.3).
- Apply rate limiting on all public-facing endpoints (resume upload, answer submission, session creation).
- Use circuit breakers for external API calls (Claude API, STT providers, ATS webhooks).
- Never expose stack traces, internal paths, or system details to end users or candidates.

## Incident response
- Flag any change that impacts auth flows, recording storage, PII handling, or scoring logic.
- Log security-relevant events (auth failures, proctoring triggers, score overrides) with dedicated severity levels.
- All admin actions (score overrides, candidate disqualification, data deletion) must be logged in an immutable audit trail.
