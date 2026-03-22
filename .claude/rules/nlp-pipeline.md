# NLP Pipeline Rules

Apply these rules when editing resume parsing, question generation, answer scoring, or LLM evaluation.

## Architecture
- Keep resume parsing, question generation, answer relevance scoring, and report generation as separate composable modules under `backend/app/ml/`.
- Never couple ML logic directly to route handlers or interview session logic — use a service layer.
- Use a pipeline pattern: input > preprocessing > model inference > postprocessing > structured output.
- Support swappable model backends via adapter pattern (e.g., swap Claude for GPT-4, or local model).

## Resume parsing
- Use spaCy + PyMuPDF for extracting structured entities: skills, experience (years, companies, roles), education, certifications.
- Normalize skill names against a canonical skills taxonomy — do not store raw extracted strings as-is.
- Return a structured `CandidateProfile` schema, not a raw dict, from the parser.
- Flag low-confidence extractions for human review rather than silently guessing.
- Never store raw resume PDF content in logs or analytics — only structured extracted data.

## Question generation
- Generate questions from: job description, required skills, candidate resume, and question bank templates.
- Use Claude API for LLM-based question generation with structured output (question text, expected answer points, difficulty level, skill tags).
- Version all prompt templates in dedicated files — never hardcode prompts in service code.
- Support difficulty levels: screening, technical, behavioral, situational.
- Cache generated question sets per (job_position_id, candidate_profile_hash) in Redis with TTL.

## Answer relevance scoring
- Score answers using a multi-signal pipeline: semantic similarity (sentence-transformers), NLI entailment (HuggingFace), and LLM judge (Claude).
- Always return a confidence-weighted composite score, not a single model output.
- Store rubric reference answers per question — score relative to rubric, not in isolation.
- Return per-dimension scores (technical accuracy, completeness, clarity, relevance) alongside the composite.
- Never auto-pass or auto-fail a candidate based solely on ML scores — always flag borderline cases for human review.

## LLM evaluation (Claude as judge)
- Use structured prompts with explicit scoring rubrics when calling Claude for answer evaluation.
- Request JSON-structured output from Claude — validate schema before accepting.
- Log every LLM call: prompt hash, model version, token usage, latency, and output.
- Set max token limits on generation outputs to prevent runaway costs.
- Never expose raw LLM output to candidates without post-processing and human review.

## Model management
- Version all ML models and track which version produced each score.
- Store model artifacts in S3, not in the codebase.
- Track model performance metrics (accuracy, latency, score distribution drift) in BigQuery.
- Support A/B testing between model versions per job position.

## Confidence and thresholds
- Use explicit confidence thresholds for all classifications and scores.
- Never silently drop low-confidence results — log them and apply fallback logic.
- Return confidence scores alongside all predictions in API responses.
- Make thresholds configurable per job position and assessment type.
