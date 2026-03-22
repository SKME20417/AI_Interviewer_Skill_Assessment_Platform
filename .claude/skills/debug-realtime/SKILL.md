---
name: debug-realtime
description: Debug real-time issues in interview Socket.IO sessions, Kafka streams, Celery ML workers, or Spark Streaming jobs
---

# Debug Real-Time Skill

## Goal
Diagnose and fix issues in real-time components of the interview platform (Socket.IO, Kafka, Celery, Spark).

## Steps
1. Ask for: symptom description, affected component, and any error logs or monitoring data.
2. Diagnose by component type:
   - **Socket.IO (interview gateway)**: Check connection lifecycle, JWT auth rejection, heartbeat, Redis session state sync, event routing, rate limiting, reconnection resume logic.
   - **Kafka**: Check consumer lag per topic, partition assignment, deserialization errors, dead-letter topic growth, event schema mismatches.
   - **Celery ML workers**: Check task status (pending/retry/failure), retry exhaustion, timeout settings, queue depth per queue (`frame_analysis`, `audio_analysis`, `answer_scoring`, `report_generation`), Flower/Prometheus worker health.
   - **Spark Streaming**: Check checkpoint state, watermark lag, BigQuery write failures, Kafka source lag, late event handling.
3. Check common real-time issues:
   - Event loop blocking (sync ML inference in async Socket.IO handlers)
   - Redis session state corruption or TTL expiry during active sessions
   - Race conditions (concurrent answer submissions to same session)
   - Backpressure (Celery queue overflow, Kafka consumer lag spike)
   - Connection storms (candidates reconnecting without backoff after gateway restart)
   - ML worker starvation (long report generation blocking frame analysis tasks)
4. Identify root cause and implement fix.
5. Add or improve logging/monitoring to catch similar issues earlier (structured logs with session_id, correlation IDs).
6. Add tests to prevent regression.
7. Summarize the root cause, fix, and prevention measures.

## Quality rules
- Never mask symptoms — find and fix root causes.
- Add correlation ID tracing (session_id, candidate_id) to diagnose cross-service issues.
- Check for event loop blocking before assuming network issues.
- Verify Redis session state cleanup on session completion and on disconnect.
- Verify Celery task deduplication is working to avoid double-scoring the same answer.
- Add backpressure handling if missing — slow consumers must not crash producers.
- Verify that ML worker timeouts are set and that timed-out tasks route to dead-letter, not silently drop.
