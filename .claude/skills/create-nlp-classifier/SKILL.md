---
name: create-nlp-classifier
description: Build a new NLP/ML classifier for the interview platform (answer scorer, resume parser, skill extractor, emotion classifier, fraud detector)
---

# Create NLP Classifier Skill

## Goal
Build a new ML classification or scoring module that fits into the platform's composable ML pipeline under `backend/app/ml/`.

## Steps
1. Ask for: classifier type (answer relevance scorer / resume skill extractor / emotion classifier / liveness fraud detector / prosody analyzer), model backend (HuggingFace, sentence-transformers, scikit-learn, SpeechBrain, MediaPipe), confidence threshold requirements.
2. Create the classifier module under `ml/{domain}/{name}/`:
   - `classifier.py` — implements the common classifier interface for this domain
   - `preprocessing.py` — input normalization (text cleaning, audio resampling, frame extraction)
   - `postprocessing.py` — output formatting, threshold application, confidence computation
   - `config.py` — model version (loaded from S3), thresholds, feature flags
   - `schemas.py` — typed input/output Pydantic models: `{prediction, confidence, model_version, latency_ms, metadata}`
3. Implement the pipeline: input > preprocessing > model inference > postprocessing > typed output.
4. Load model artifacts from S3 at worker startup — never from local disk in production.
5. Add confidence thresholds with configurable fallback behavior (flag for human review if below threshold).
6. Add model versioning — embed model_version in every output record.
7. Add structured logging: input_hash, model_id, model_version, confidence, latency_ms, output_hash.
8. Add Celery task wrapper in `workers/` for async invocation.
9. Add tests with fixture data covering normal cases, edge cases, and low-confidence scenarios.
10. Summarize classifier capabilities, configuration, and known limitations.

## Quality rules
- Use explicit confidence thresholds — never silently drop or ignore low-confidence results.
- Return confidence scores alongside all predictions in the typed output schema.
- Make thresholds configurable via config, not hardcoded.
- Version all models and log which version produced each prediction.
- Support swappable model backends via adapter pattern.
- Never couple ML logic to route handlers or session managers.
- Never log raw audio, video frames, or resume text — use input hashes and structural metadata.
- Set hard timeouts on every inference call — fail explicitly on timeout.
- For answer scoring: always score relative to a rubric, never in isolation.
- For fraud detection: never auto-disqualify — always flag for human review.
