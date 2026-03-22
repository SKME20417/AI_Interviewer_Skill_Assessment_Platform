---
name: create-migration
description: Create an Alembic database migration for schema changes in the AI Interviewer platform
---

# Create Migration Skill

## Goal
Create a safe, production-ready Alembic migration for database schema changes.

## Steps
1. Ask for: what changed (new table, new column, index, constraint, etc.) and the target model.
2. Review the current SQLAlchemy model and existing migrations.
3. Generate the Alembic migration with both `upgrade()` and `downgrade()` functions.
4. Verify the migration:
   - UUID primary keys on all new tables.
   - Proper indexes on hot query paths (candidate_id, session_id, job_position_id, status, timestamps).
   - Correct nullability and defaults.
   - Soft delete column (deleted_at TIMESTAMP nullable) on candidate-facing tables.
   - Timestamps (created_at, updated_at) on all new tables.
5. Check for destructive operations and flag them:
   - Column drops on tables with scoring or session data require data backup plan and confirmation.
   - Type changes may need a data migration step.
   - Index creation on large tables (sessions, answers, frame_analysis) should use `CONCURRENTLY`.
6. Summarize the migration and any risks.

## Quality rules
- Always include both upgrade and downgrade.
- Never drop columns or tables without explicit user confirmation.
- Use `op.create_index` with meaningful, descriptive index names.
- Add `server_default` for new non-nullable columns on existing tables.
- Keep migration descriptions clear and specific (e.g., `add_proctoring_flags_to_sessions`).
- Test the migration runs without errors before marking complete.
- Scoring and report tables are audit-sensitive — flag any destructive changes for admin review.
