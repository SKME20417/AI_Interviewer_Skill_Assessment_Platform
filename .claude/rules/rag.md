# RAG and Question Generation Rules

Apply these rules when editing question bank retrieval, dynamic question generation, or knowledge-grounded evaluation.

## Separation of concerns
- Keep question bank retrieval, resume-driven personalization, LLM generation, and evaluation rubric management as separate modules.
- Never mix question generation logic into route handlers or interview session managers.
- Keep prompt templates in dedicated versioned files under `ml/question_gen/prompts/` — never hardcode in service code.

## Question bank management
- Store canonical questions in PostgreSQL with: skill tags, difficulty level, question type (technical, behavioral, situational), expected answer rubric.
- Support semantic search over the question bank using sentence-transformer embeddings + pgvector.
- Use hybrid search (semantic + keyword/tag filter) to retrieve candidate-relevant questions.
- Version the question bank — track which questions were used per session for bias analysis.

## Dynamic question generation (Claude)
- Generate personalized follow-up questions based on: previous answer content, resume skills, and job requirements.
- Use structured prompts that include: job description, required skills, candidate skill profile, and current conversation context.
- Request structured JSON output from Claude: `{question, expected_key_points[], difficulty, skill_tags[], follow_up_triggers[]}`.
- Validate schema of LLM output before injecting into the interview session.
- Apply content guardrails: filter questions that are discriminatory, biased, or off-topic.
- Cache generated question sets per (job_position_id, candidate_profile_hash) with TTL to reduce API costs.

## Answer evaluation with context
- Retrieve rubric reference answers and expected key points before scoring each answer.
- Pass rubric context to the LLM judge along with the candidate's answer — never score without rubric context.
- Support multi-document context: rubric, job description, skill definitions.
- Apply minimum relevance threshold before passing retrieved context to the LLM — log retrieval misses.
- Return attribution: which rubric points were addressed, partially addressed, or missing.

## Knowledge base for evaluation
- Maintain a skill knowledge base (definitions, seniority levels, assessment criteria) per skill taxonomy.
- Support admin-managed update of rubrics and expected answers without redeployment.
- Auto-chunk and embed updated rubric documents on save.
- Provide admin endpoints for re-indexing and cache invalidation.

## Generation quality controls
- Apply length limits and format validation to all LLM-generated questions and evaluations.
- Run toxicity/bias detection on generated questions before storing or using them.
- Never return raw LLM-generated questions or evaluations without validation and post-processing.
- Log all generation calls: prompt hash, model version, token usage, latency, output.
