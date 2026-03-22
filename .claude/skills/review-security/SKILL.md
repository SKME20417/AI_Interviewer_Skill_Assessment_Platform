---
name: review-security
description: Perform a security review on an interview platform file, endpoint, ML pipeline, or feature
---

# Review Security Skill

## Goal
Perform a focused security review and identify vulnerabilities, compliance gaps, or interview integrity issues.

## Steps
1. Ask for: target file/feature/endpoint to review, and context (public-facing, handles PII, auth-related, scoring-related, recording-related, proctoring-related).
2. Review for OWASP Top 10 vulnerabilities:
   - Injection (SQL injection, prompt injection via resume/answer content fed to LLMs, command injection)
   - Broken authentication/authorization (missing JWT validation, missing RBAC checks, candidate accessing other sessions)
   - Sensitive data exposure (raw audio/video in logs, resume text in API responses, scores exposed before finalization)
   - Insecure deserialization (Kafka event schemas, webhook payloads)
   - Security misconfiguration (S3 bucket public access, unsigned video room URLs, exposed model configs)
3. Review for platform-specific concerns:
   - PII in logs: resume content, audio transcripts, candidate contact details
   - Missing RBAC: candidate accessing another candidate's session/score, recruiter accessing positions they don't own
   - Prompt injection: resume or answer text fed unsanitized to LLM prompts
   - Interview integrity: client-supplied timestamps accepted for scoring, answer submissions out-of-session-state accepted
   - Proctoring data: fraud flags stored alongside performance scores (must be decoupled)
   - Recording access: S3 URLs not signed/expiring, recordings accessible without auth
   - Model outputs: raw LLM output returned to candidates without validation
   - Hardcoded credentials: API keys for video SDK, STT providers, ATS in code or env files
   - Missing webhook signature validation on ATS inbound webhooks
4. Review for compliance:
   - GDPR: right to deletion (cascade delete sessions, recordings, scores, reports), data export on request
   - Consent: interview recording consent acknowledged before session start
   - Audit logging: score overrides, admin config changes, recording access, data deletion
   - Data retention: recordings auto-deleted after configured retention period
   - Training data: candidate data written to Delta Lake only with explicit consent flag
5. Report findings with severity (critical / high / medium / low) and recommended fixes.
6. Implement fixes for critical and high severity issues immediately.

## Quality rules
- Check every input path: form data, query params, headers, file uploads (resumes), Socket.IO events, webhook payloads, Kafka event payloads.
- Verify RBAC on every endpoint and Socket.IO event handler.
- Confirm PII is masked/excluded in logs, Kafka events to BigQuery, and analytics pipelines.
- Verify all secrets are in AWS Secrets Manager references, not in code or env files.
- Verify all LLM prompts sanitize user-provided content to prevent prompt injection.
- Flag any change that impacts auth, recording storage, scoring logic, or PII handling.
