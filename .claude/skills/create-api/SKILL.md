---
name: create-api
description: Create a production-grade FastAPI endpoint for the AI Interviewer platform
---

# Create API Skill

## Goal
Create a new FastAPI endpoint following the AI Interviewer platform's layered architecture.

## Steps
1. Ask for: endpoint purpose, HTTP method, request/response shape, and which service domain it belongs to (interview, assessment, candidate, report, admin, auth).
2. Create or update Pydantic request/response schemas in `services/{domain}/schemas.py`.
3. Create or update repository methods in `services/{domain}/repository.py` for data access.
4. Create or update service logic in `services/{domain}/service.py` for business rules.
5. Create or update the route in `services/{domain}/routes.py` — keep it thin (max 10-15 lines).
6. Register the route in the appropriate router.
7. Add unit tests for the service layer.
8. Add API tests for the endpoint.
9. Summarize all changes.

## Quality rules
- Keep routes thin — delegate to services, never embed business or ML logic.
- Put business logic in services, data access in repositories, ML calls in Celery workers.
- Use Pydantic for all request/response validation.
- Use async/await for all I/O operations.
- Add structured JSON logging with session_id/candidate_id correlation IDs.
- Handle edge cases: session not found, invalid state transitions, unauthorized access.
- Add clear error handling with consistent error response format.
- Apply RBAC via FastAPI `Depends()` — validate permissions in the dependency, not in the route.
- Never hardcode secrets, model names, or provider URLs.
- Do not skip tests.
