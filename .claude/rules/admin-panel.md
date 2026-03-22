# Admin Panel Rules

Apply these rules when editing admin configuration, recruiter management, question banks, or platform settings.

## Access control
- Apply strict RBAC — admin, recruiter, auditor roles with granular permissions.
- Log all admin actions in an immutable audit trail (user, action, target, timestamp, before/after state).
- Require confirmation dialogs for destructive operations (delete question bank, archive position, revoke access).
- Never expose system internals (DB queries, internal IPs, raw ML model configs) in the admin UI.

## Job position management
- Recruiters manage job positions: title, required skills (with proficiency levels), difficulty settings, question bank assignment.
- Support configuring per-position interview settings: session duration, question count, proctoring rules, scoring weights.
- Support enabling/disabling positions without deleting them — preserve historical interview data.
- Track interview counts, completion rates, and average scores per position.

## Question bank management
- Support bulk question import via CSV/JSON with schema validation.
- Show per-question usage stats: times used, average candidate score, discriminatory power.
- Allow preview of generated follow-up questions for a sample resume before publishing.
- Support tagging questions with skill tags, difficulty, and question type.
- Require review and approval before newly added questions are used in live interviews.
- Support archiving questions without deleting (preserve scoring history).

## ML model configuration
- ML model settings (scoring weights, confidence thresholds, proctoring thresholds) must not require restarts — support hot reload via Redis config cache.
- Version all model configuration changes and support rollback.
- Validate configuration changes before applying — prevent invalid threshold combinations.
- Show the current active configuration alongside the edit form.
- Log all model config changes with admin identity and rationale field.

## Score override and review
- Recruiters can override ML-assigned scores with a mandatory reason field.
- All score overrides are logged in the audit trail and visible in the candidate report.
- Support flagging sessions for manual review — route to designated reviewers.
- Never allow bulk score overrides without per-record confirmation.

## API key management
- Generate, rotate, and revoke API keys for ATS integrations from the admin panel.
- Show usage statistics per API key (requests/day, last used, associated integration).
- Apply scoped permissions per key — never issue full-access keys by default.
- Mask key values after creation — show only prefix for identification.
