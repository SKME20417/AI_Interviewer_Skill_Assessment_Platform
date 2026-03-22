# Real-Time Infrastructure Rules

Apply these rules when editing WebSocket handlers, Kafka producers/consumers, Spark jobs, or Celery task processing.

## WebSockets (Socket.IO interview gateway)
- Keep Socket.IO handlers stateless — persist all session state in Redis.
- Implement heartbeat/ping-pong to detect stale interview connections.
- Handle reconnection gracefully on both client and server — resume session state from Redis.
- Authenticate Socket.IO connections on handshake using JWT — not after.
- Apply per-connection and per-session rate limiting.
- Never block the event loop in socket handlers — all ML calls go to Celery.
- Emit discrete, typed events for: transcription updates, question changes, proctoring alerts, session state changes.

## Kafka event streaming
- Define explicit JSON schemas (or Avro) for all Kafka topics.
- Key topics: `interview.session.events`, `interview.frame.analysis`, `interview.answer.submitted`, `interview.score.computed`, `interview.report.generated`.
- Use consumer groups for horizontal scaling of event processing workers.
- Implement idempotent consumers — handle duplicate events via event_id deduplication.
- Set appropriate retention policies per topic (session events: 30 days, frame events: 7 days).
- Use dead-letter topics (`*.dlq`) for failed event processing.
- Log event production and consumption with correlation IDs (session_id, candidate_id).

## Spark Streaming (real-time analytics)
- Spark Streaming jobs read from Kafka and write aggregates to BigQuery.
- Keep job logic pure and testable — no side effects outside of defined sinks.
- Use watermarking for late-arriving events (video frame analysis can arrive out of order).
- Checkpoint state to S3 for fault tolerance.
- Jobs: live skill score aggregator, proctoring event aggregator, answer quality real-time tracker.
- Never write raw PII from Kafka events to BigQuery — only aggregate or anonymized metrics.

## Celery async workers
- Separate Celery queues per ML domain: `queue.frame_analysis`, `queue.audio_analysis`, `queue.answer_scoring`, `queue.report_generation`.
- Set explicit timeouts and retries on all Celery tasks.
- Use Redis as both broker and result backend.
- Implement task deduplication for expensive operations (don't re-score the same answer twice).
- Monitor queue depth and worker health via Flower or Prometheus.
- Frame analysis workers: high concurrency, short tasks (< 5s).
- Report generation workers: low concurrency, long tasks (up to 120s), explicit timeout.

## Performance
- Target sub-200ms latency for live transcription delivery via Socket.IO.
- Batch Kafka messages where throughput matters more than latency (frame events).
- Use connection pooling for Redis and PostgreSQL across all workers.
- Profile and optimize hot paths (Socket.IO gateway, answer submission flow).

## Resilience
- Handle backpressure: slow Spark consumers must not crash Kafka producers.
- Gracefully handle worker restarts without losing in-flight interview session state.
- Use distributed locks (Redis) for operations that must not run concurrently (e.g., report generation per session).
- Store in-flight session state in Redis so that a gateway crash does not lose the interview.
