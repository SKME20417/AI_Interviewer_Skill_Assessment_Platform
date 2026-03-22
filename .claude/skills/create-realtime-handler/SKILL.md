---
name: create-realtime-handler
description: Build a Socket.IO handler, Kafka producer/consumer, or Spark Streaming job for interview real-time features
---

# Create Real-Time Handler Skill

## Goal
Build a real-time component (Socket.IO handler, Kafka producer/consumer, or Spark Streaming job) for the interview platform.

## Steps
1. Ask for: component type (Socket.IO handler / Kafka producer / Kafka consumer / Spark Streaming job), event types, and data flow.
2. For **Socket.IO handler** (interview gateway):
   - Create the handler with JWT authentication on handshake — reject unauthenticated connections.
   - Add heartbeat/ping-pong for connection health monitoring.
   - Implement event routing by typed event name (transcription_update, proctoring_alert, question_delivered, session_state).
   - Store all connection and session state in Redis — never in memory.
   - Add per-session rate limiting.
   - Emit typed, documented event schemas to client.
3. For **Kafka producer**:
   - Define the event schema (JSON with explicit fields: event_type, session_id, candidate_id, timestamp, payload).
   - Implement production with correlation ID propagation.
   - Add error handling, delivery confirmation, and dead-letter fallback.
4. For **Kafka consumer**:
   - Implement idempotent processing with event_id deduplication (Redis bloom filter or DB check).
   - Add error handling with dead-letter topic routing (`{topic}.dlq`).
   - Use consumer groups for horizontal scaling.
   - Define this consumer's Kafka topic and consumer group name explicitly.
5. For **Spark Streaming job**:
   - Read from Kafka topic with watermarking for late events.
   - Write aggregated results to BigQuery — never raw PII.
   - Checkpoint state to S3 for fault tolerance.
   - Define the job's purpose, input topic, output sink, and windowing logic.
6. Add structured logging with correlation IDs (session_id, candidate_id, event_id).
7. Add tests for handlers and event processing logic.
8. Summarize the component behavior, event schema, and operational requirements.

## Quality rules
- Never block the event loop in Socket.IO handlers — all ML calls go to Celery workers via Kafka events.
- Keep Socket.IO handlers stateless — use Redis for all state.
- Authenticate WebSocket connections on handshake, not after.
- Define explicit JSON schemas for all Kafka topics — document in `streaming/schemas/`.
- Implement idempotent consumers — handle duplicates gracefully using event_id.
- Use dead-letter topics for failed event processing — never silently discard failed events.
- Target sub-200ms latency for live transcription delivery.
- Handle backpressure: slow Spark/Kafka consumers must not crash producers.
- Spark jobs must never write candidate PII to BigQuery — only aggregate or anonymized data.
