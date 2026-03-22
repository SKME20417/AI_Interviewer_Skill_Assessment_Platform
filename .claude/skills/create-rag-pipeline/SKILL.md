---
name: create-rag-pipeline
description: Build or extend a RAG pipeline component for question generation, rubric retrieval, or knowledge-grounded answer evaluation
---

# Create RAG Pipeline Skill

## Goal
Build or extend a RAG pipeline component for the AI interview platform — question bank retrieval, dynamic question generation, or rubric-grounded answer evaluation.

## Steps
1. Ask for: which pipeline stage (question bank ingestion / rubric embedding / question retrieval / dynamic generation / answer evaluation with context), data source type, and specific requirements.
2. For **question bank ingestion**: create a connector that reads job descriptions, rubric documents, and question templates with validation and status tracking.
3. For **rubric embedding**: implement configurable chunking of rubric content with size/overlap per document type; create a provider-agnostic embedding adapter (sentence-transformers default).
4. For **question retrieval**: implement hybrid search (pgvector semantic + tag/difficulty keyword filter) with relevance scoring and minimum confidence threshold.
5. For **dynamic generation (Claude)**: create a generation module with:
   - Structured prompt template in `ml/question_gen/prompts/{template_name}.jinja2`
   - Claude API call with structured JSON output schema
   - Output schema validation before use
   - Bias/quality guardrail checks on generated questions
6. For **answer evaluation with context**: assemble rubric context before scoring, pass to LLM judge, return per-dimension attribution (addressed / partial / missing per rubric key point).
7. Add structured logging: retrieval misses, low-confidence results, generation token usage, fallback triggers.
8. Add tests: unit tests for each stage, mock all LLM/embedding API calls.
9. Summarize the pipeline configuration and data flow.

## Quality rules
- Keep each pipeline stage as a separate, composable module — never chain them inline in route handlers.
- Make chunk size, overlap, and confidence thresholds configurable per document type.
- Do not hardcode embedding or generation providers — use adapter pattern.
- Store embeddings with source metadata (question_id, rubric_version, skill_tags) for attribution.
- Apply content guardrails on generated questions: filter biased, discriminatory, or off-topic output.
- Never score an answer without rubric context — retrieval failure must halt scoring and flag for review.
- Keep prompt templates in dedicated, versioned files — never as inline strings in code.
- Log every LLM call: prompt_hash, model_version, token_usage, latency_ms.
- Cache question generation results per (job_position_id, candidate_profile_hash) in Redis with TTL.
