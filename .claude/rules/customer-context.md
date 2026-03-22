# Candidate Context Rules

Apply these rules when editing candidate profiles, resume data, session history, or personalization features.

## Data access
- Use repository pattern for all candidate data access — never query PostgreSQL directly from service layer.
- Cache active candidate profiles in Redis with TTL (profile data, parsed resume skills, active session state).
- Support lazy loading of full session history — do not fetch all past sessions on profile load.
- Use pagination for candidate history (past interviews, scores, reports).

## Candidate profile assembly
- Assemble a `CandidateContext` from multiple sources: profile metadata, parsed resume, session history, and ATS data (if linked).
- Keep context assembly in a dedicated `candidate_context_service` — never inline in interview session handlers.
- Apply PII filtering before passing candidate context to LLM prompts — strip contact details, only pass skill and experience data.
- Track which context fields are used for ML scoring vs. which are for recruiter display only.

## Resume data
- Store parsed resume data as structured JSON (skills, experience entries, education entries, certifications) — not raw text.
- Version resume data per upload — candidates may update their resume between interviews.
- Link each interview session to the specific resume version used at the time of the interview.
- Never overwrite a past session's resume snapshot — preserve for audit and historical scoring accuracy.

## Session history
- Maintain a complete record per session: questions asked, answers given (text + audio reference), scores per question, proctoring flags, timestamps.
- Recruiters can view session history for their job positions — never across positions they don't own.
- Candidates can view their own completed session reports — never in-progress scoring details.
- Support anonymized session history export for training data pipelines (requires explicit consent flag).

## Privacy and compliance
- Respect data access permissions — recruiters see only candidates who applied to their positions.
- Support GDPR data export: generate a complete data package per candidate on request.
- Support GDPR deletion: cascade delete all sessions, recordings, scores, reports, and extracted resume data.
- Track all candidate data access in audit logs (who accessed, what, when).
- Apply data retention policies per tenant: auto-delete recording data after configurable period (default: 90 days), anonymize scores after 2 years.
