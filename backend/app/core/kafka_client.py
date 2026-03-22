import json
from typing import Any, Optional

from aiokafka import AIOKafkaProducer
from aiokafka.errors import KafkaConnectionError

from app.core.config import settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)

# ── Topic definitions ────────────────────────────────────────
TOPIC_SESSION_EVENTS = "interview.session.events"
TOPIC_ANSWER_SUBMITTED = "interview.answer.submitted"
TOPIC_FRAME_ANALYSIS = "interview.frame.analysis"
TOPIC_SCORE_COMPUTED = "interview.score.computed"
TOPIC_REPORT_GENERATED = "interview.report.generated"
TOPIC_PROCTORING_EVENTS = "interview.proctoring.events"

ALL_TOPICS = [
    TOPIC_SESSION_EVENTS,
    TOPIC_ANSWER_SUBMITTED,
    TOPIC_FRAME_ANALYSIS,
    TOPIC_SCORE_COMPUTED,
    TOPIC_REPORT_GENERATED,
    TOPIC_PROCTORING_EVENTS,
]

_producer: Optional[AIOKafkaProducer] = None


async def get_kafka_producer() -> AIOKafkaProducer:
    global _producer
    if _producer is None:
        _producer = AIOKafkaProducer(
            bootstrap_servers=settings.kafka_servers_list,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            key_serializer=lambda k: k.encode("utf-8") if k else None,
            acks="all",
            enable_idempotence=True,
            max_in_flight_requests_per_connection=5,
            compression_type="gzip",
            request_timeout_ms=30_000,
        )
        await _producer.start()
        logger.info("kafka_producer_started", servers=settings.kafka_bootstrap_servers)
    return _producer


async def stop_kafka_producer() -> None:
    global _producer
    if _producer:
        await _producer.stop()
        _producer = None
        logger.info("kafka_producer_stopped")


async def publish_event(
    topic: str,
    event_type: str,
    payload: dict[str, Any],
    key: Optional[str] = None,
    correlation_id: Optional[str] = None,
) -> None:
    """Publish a typed event to a Kafka topic."""
    producer = await get_kafka_producer()
    event: dict[str, Any] = {
        "event_type": event_type,
        "correlation_id": correlation_id,
        "payload": payload,
    }
    try:
        await producer.send_and_wait(topic, value=event, key=key)
        logger.info(
            "kafka_event_published",
            topic=topic,
            event_type=event_type,
            key=key,
        )
    except KafkaConnectionError as exc:
        logger.error(
            "kafka_publish_failed",
            topic=topic,
            event_type=event_type,
            error=str(exc),
        )
        raise
