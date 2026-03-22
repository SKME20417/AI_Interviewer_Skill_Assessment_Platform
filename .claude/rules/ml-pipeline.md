# ML Pipeline Rules

Apply these rules when editing ML model inference, training pipelines, model versioning, or Delta Lake data pipelines.

## Model architecture and boundaries
- Keep each ML concern as a separate module: resume parser, question generator, answer scorer, emotion detector, fraud detector, prosody analyzer.
- Each module exposes a clean typed interface — no raw numpy arrays or unstructured dicts crossing module boundaries.
- Use adapter pattern for all model backends — business logic must not depend on a specific framework (PyTorch, ONNX, API call).
- Run all ML inference asynchronously via Celery workers — never synchronously in request handlers.

## Inference standards
- All inference functions must return a typed result object: `{prediction, confidence, model_version, latency_ms, metadata}`.
- Never return a raw model output — always post-process into a domain-meaningful result.
- Set hard timeouts on every inference call — if a model call exceeds timeout, fail explicitly, do not hang.
- Log every inference call: input hash, model_id, model_version, latency_ms, confidence, output_hash.
- Never log raw input data (audio, video frames, resume text) — log only structural metadata and hashes.

## Model versioning
- Every deployed model has an explicit version identifier (semantic version or hash).
- Store all model artifacts in S3 under `models/{module_name}/{version}/`.
- Never load models from local disk in production — load from S3 at worker startup, cache in memory.
- Track which model version produced each score in the database — required for audit and re-scoring.
- When deploying a new model version, run shadow scoring on a sample of recent sessions before promoting.

## MediaPipe and OpenCV (video analysis)
- Run MediaPipe face mesh and pose estimation on sampled frames (1 fps default) — configurable per session.
- Never process every frame in real time — use frame sampling with configurable rate.
- Produce per-frame structured results: `{face_detected, face_count, gaze_direction, head_pose, expression_scores, liveness_score}`.
- Aggregate frame results into session-level time-series — store as JSONB in PostgreSQL or in Delta Lake for large sessions.
- Flag frames with liveness score below threshold for fraud review.

## Audio ML (SpeechBrain, librosa, pyannote)
- Extract prosody features per answer segment: pitch mean/variance, tempo, pause frequency/duration, energy envelope.
- Run emotion recognition on complete answer audio — return per-emotion probability distribution, not a single label.
- Speaker diarization is used to separate candidate speech from interviewer TTS — process only candidate segments.
- Store audio features as structured metadata per answer record — separate from transcription text.

## Delta Lake and training data
- Write labeled interview data (answers, scores, human reviews) to Delta Lake for model retraining.
- Apply consent checks before writing any session data to the training pipeline — only write explicitly consented sessions.
- Anonymize PII fields (name, contact info, company names in experience) before writing to Delta Lake.
- Partition Delta tables by `event_date` and `job_category` for efficient training data queries.
- Support time-travel queries on Delta Lake for reproducible training runs.

## Model drift monitoring
- Track score distributions per model version in BigQuery — alert if distribution shifts > configured threshold.
- Compare ML scores vs. human reviewer scores on reviewed sessions — compute agreement rate per model version.
- Trigger model review process if agreement rate drops below threshold.
- Never auto-rollback a model without human approval — raise an alert and require explicit action.
