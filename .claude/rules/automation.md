# Automation Rules

Apply these rules when editing interview scheduling, report generation, ATS sync, notification, or workflow automation features.

## Interview scheduling
- Auto-send interview invites via email/SMS after candidate applies or is shortlisted (configurable per position).
- Support calendar integration (Google Calendar, Outlook) for scheduling — use OAuth, never store calendar credentials.
- Send reminders at configurable intervals: 24h, 1h, 15 min before the interview.
- Support self-scheduling links with configurable time slot windows per job position.
- Never auto-schedule without candidate consent — scheduling workflows require candidate action to confirm.

## Session lifecycle automation
- Auto-start sessions at scheduled time if the candidate has joined — log if they haven't.
- Auto-complete sessions when all questions are answered or max duration is reached.
- Trigger Celery scoring pipeline automatically on session completion — no manual trigger needed.
- Trigger report generation automatically after all answer scores are computed.
- Notify recruiter via email + in-app notification when a report is ready.

## Report generation workflow
- Report generation is a multi-step Celery chain: aggregate scores > generate narrative (Claude) > compile PDF > upload to S3 > notify recruiter.
- Each step in the chain logs its status — failures in any step are retried with exponential backoff (max 3 retries).
- Failed report generation after max retries flags the session for manual review and notifies admin.
- Never regenerate a report automatically — regeneration must be an explicit admin/recruiter action.
- Support configurable report templates per tenant (enterprise customers may have custom report formats).

## ATS integration automation
- Auto-push assessment results to ATS (Greenhouse, Lever, Workday) when report is finalized.
- Map internal scores and recommendations to ATS-specific field formats via adapter layer.
- Queue ATS push operations — retry with exponential backoff if ATS is unavailable.
- Log all ATS sync attempts with status, payload hash, and response.
- Support manual re-sync trigger from admin panel for failed syncs.

## Notification rules
- Never send duplicate notifications for the same event — implement idempotent notification delivery.
- Support per-tenant notification preferences: email, SMS, in-app, webhook.
- Send notifications from a dedicated notification service — never inline in session handlers.
- Apply rate limits on outbound notifications to avoid spamming candidates.

## Workflow configuration
- All automation rules (scheduling, notifications, ATS sync, report templates) are configurable per tenant/job position via admin panel.
- Keep workflow definitions inspectable and versionable — no hardcoded if/else automation chains.
- Log every automated action with trigger source, actor (system), and outcome.
