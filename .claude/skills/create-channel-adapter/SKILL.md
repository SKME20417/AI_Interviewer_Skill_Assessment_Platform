---
name: create-ml-model-adapter
description: Add a new ML model adapter for interview analysis (STT provider, emotion model, answer scorer, video analysis backend)
---

# Create ML Model Adapter Skill

## Goal
Add a new ML model or provider backend to the platform's adapter layer, making it swappable without changing business logic.

## Steps
1. Ask for: ML domain (STT/transcription, emotion detection, answer scoring, face analysis, prosody), new provider/model name, API type (REST, SDK, local inference), and interface contract.
2. Create the adapter module under `ml/{domain}/adapters/{provider}/`:
   - `adapter.py` — implements the common domain adapter interface
   - `client.py` — provider-specific API client with auth, retries, timeouts, circuit breaker
   - `schemas.py` — provider request/response models + field mapping to internal schema
   - `config.py` — model version, endpoint config, credentials reference (never hardcoded)
3. Implement input preprocessing specific to this provider (format conversion, sample rate, chunking).
4. Implement output postprocessing: map provider-specific output to internal typed result schema `{prediction, confidence, model_version, latency_ms, metadata}`.
5. Register the adapter in the domain's adapter registry / factory.
6. Add configuration to select the adapter via environment/config (not hardcoded).
7. Add tests: unit tests for input/output mapping, mock all external API calls, test error scenarios (timeout, auth failure, invalid response).
8. Summarize the adapter capabilities and configuration.

## Quality rules
- Implement the domain's common interface — business logic must not import from this adapter directly, only through the factory.
- Never hardcode API keys, endpoints, or model names — use secrets manager and config.
- Set hard timeouts on all provider API calls.
- Add circuit breaker for provider availability.
- Log every inference call: provider, model_version, input_hash, latency_ms, confidence.
- Never log raw audio, video frames, or resume text — only structural metadata.
- Test error scenarios: timeout, rate limit, malformed response, provider outage fallback.
