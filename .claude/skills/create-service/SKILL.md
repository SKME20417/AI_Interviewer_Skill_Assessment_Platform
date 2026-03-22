---
name: create-service
description: Scaffold a new backend service module for the AI Interviewer platform with routes, services, repositories, and schemas
---

# Create Service Skill

## Goal
Scaffold a new service module following the platform's layered architecture.

## Steps
1. Ask for: service name, domain responsibility (interview, assessment, candidate, report, admin), key entities, and initial endpoints needed.
2. Create the module directory structure:
   - `services/{name}/routes.py` — thin route handlers with RBAC dependencies
   - `services/{name}/service.py` — business logic
   - `services/{name}/repository.py` — data access layer (PostgreSQL via SQLAlchemy)
   - `services/{name}/schemas.py` — Pydantic request/response models
   - `services/{name}/models.py` — SQLAlchemy ORM models
   - `services/{name}/exceptions.py` — domain-specific exceptions
   - `services/{name}/constants.py` — enums, status codes, config keys
3. Create SQLAlchemy models with UUID primary keys, timestamps (created_at, updated_at), and soft delete (deleted_at).
4. Create an Alembic migration for the new tables, including appropriate indexes.
5. Wire the router into the main FastAPI app.
6. Add initial unit and API tests.
7. Summarize the scaffolded structure.

## Quality rules
- Follow single-responsibility: one service, one domain.
- Use dependency injection via `Depends()` for auth, DB sessions, Redis, and config.
- Use type hints on all function signatures and return types.
- Add structured JSON logging for key operations with correlation IDs.
- Add indexes on: foreign keys, columns used in common filters (status, job_position_id, candidate_id), and timestamp columns.
- Use soft deletes for all candidate-facing data (set deleted_at, never hard delete).
- Do not skip the Alembic migration step.
- Celery tasks triggered from this service go in `workers/{name}_tasks.py` — not in the service module.
