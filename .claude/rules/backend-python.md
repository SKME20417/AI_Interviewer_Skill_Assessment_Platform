# Backend Python Rules

Apply these rules when editing Python backend files.

## Architecture
- Follow existing service boundaries strictly: interview, assessment, candidate, report, admin, auth.
- Use async/await everywhere — interview sessions and ML inference are latency-sensitive.
- Use dependency injection via FastAPI `Depends()` over global state.
- Keep functions focused, testable, and under 30 lines.
- Never place ML inference logic in route handlers — delegate to ML service modules or Celery workers.

## Code style
- Use type hints on all function signatures and return types.
- Prefer explicit DTOs/Pydantic schemas over loose dictionaries.
- Add docstrings for non-obvious service and ML functions.
- Use clear, descriptive names (e.g., `find_sessions_by_candidate_id`, `score_answer_relevance`).

## Patterns
- Never place business logic in route handlers — delegate to services.
- Use repository pattern for all database access.
- Use adapter pattern for all external integrations (video SDK, ATS, STT providers).
- Raise domain-specific exceptions (e.g., `InterviewSessionNotFoundError`, `InvalidAnswerSubmissionError`).
- Return structured API responses with consistent error formats.

## ML and async workers
- All heavy ML tasks (transcription, emotion analysis, answer scoring, report generation) run in Celery workers — never inline in request handlers.
- Use `asyncio.gather()` for concurrent independent operations (e.g., fetching candidate profile + question bank in parallel).
- Never block the event loop with synchronous ML inference — run in thread pools via `asyncio.run_in_executor()` if needed.
- Offload frame analysis and audio analysis to dedicated Celery queues with separate worker pools.

## Async and performance
- Never use blocking I/O in async handlers.
- Use Redis for caching hot paths (active session state, question banks, candidate profiles).
- Set hard timeouts on all ML inference operations.
- Use connection pooling for PostgreSQL and Redis.

## Logging
- Use structured JSON logging with correlation IDs (session_id, candidate_id, question_id).
- Log service-level decisions and ML model outputs with confidence scores.
- Never log PII (resume content, audio transcripts verbatim), tokens, or credentials.
- Log model version alongside every ML prediction.
