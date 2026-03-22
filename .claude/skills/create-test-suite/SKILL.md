---
name: create-test-suite
description: Generate a comprehensive test suite for an interview platform service, ML pipeline, endpoint, or real-time feature
---

# Create Test Suite Skill

## Goal
Generate a thorough test suite covering unit, API, integration, ML, and real-time tests.

## Steps
1. Ask for: target module/feature, critical paths to test, and any known edge cases.
2. Analyze the target code to identify testable units and integration points.
3. Create tests by layer:
   - **Unit tests**: Service functions, repository methods, ML preprocessing/postprocessing, utility functions.
   - **API tests**: Endpoint request/response validation, RBAC enforcement, error handling, invalid input.
   - **Integration tests**: Multi-step flows (session create → start → submit answer → score triggered), service-to-service interactions.
   - **Socket.IO tests**: Connection lifecycle, auth rejection, event delivery, reconnection resume, rate limiting.
   - **ML pipeline tests**: Fixture-based assertions on model outputs (not exact scores), confidence threshold behavior, fallback on low confidence, model versioning in output.
   - **Celery worker tests**: Task triggering, retry behavior, timeout handling, dead-letter routing.
4. Cover edge cases: session not found, invalid state transitions, unauthorized candidate access, ML timeout, STT failure, S3 upload failure, ATS sync failure.
5. Mock external dependencies: PostgreSQL (for unit tests), Redis, Celery, Kafka, Claude API, STT providers, video SDK, S3, ATS APIs.
6. Add test fixtures and factory functions for: candidates, job positions, interview sessions, question banks, answer records.
7. Verify all tests pass.
8. Summarize test coverage and any gaps.

## Quality rules
- Test behavior, not implementation details.
- Use fixture-based assertions for ML outputs — never exact score match (scores may vary by model version).
- Mock all external APIs — never call real services (Claude, STT, ATS, video SDK) in tests.
- Test error scenarios, not just happy paths: model failures, connection drops, invalid state transitions.
- Keep tests independent — no shared mutable state between tests.
- Use async test runners (pytest-asyncio) for all async code.
- Name tests descriptively: `test_{action}_{condition}_{expected_result}`.
- Test RBAC: verify that candidates cannot access other candidates' data, recruiters cannot access other positions' data.
- For proctoring/fraud tests: verify flags are created correctly but never auto-disqualify candidates.
