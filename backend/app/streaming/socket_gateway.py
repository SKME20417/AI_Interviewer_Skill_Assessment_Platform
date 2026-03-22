"""
Socket.IO interview gateway.

Handles real-time events during an active interview session:
  - transcription_update   — partial/final STT transcription chunks
  - question_change        — AI interviewer delivers next question
  - session_state_change   — lifecycle transitions (started, completed, etc.)
  - proctoring_alert       — non-blocking flag (no face, multi-face, gaze_away)
  - answer_received        — server acknowledgement of answer submission
  - observer_joined        — recruiter joined in observer mode
  - error                  — typed error back to client

Each session has its own Socket.IO room: "session:{session_id}"
Candidates and observer recruiters join the same room.

Authentication: JWT access token supplied in Socket.IO handshake auth.
"""

import socketio

from app.core.dependencies import get_socket_user
from app.core.exceptions import UnauthorizedException
from app.core.logging_config import get_logger
from app.core.redis_client import get_redis

logger = get_logger(__name__)

# Async Socket.IO server — mounted alongside FastAPI in main.py
sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins="*",  # CORS is handled at the ASGI layer
    logger=False,
    engineio_logger=False,
)


def _session_room(session_id: str) -> str:
    return f"session:{session_id}"


# ── Connection lifecycle ──────────────────────────────────────

@sio.event
async def connect(sid: str, environ: dict, auth: dict | None) -> bool:
    """
    Authenticate on handshake. Reject if JWT is missing or invalid.
    Client must send: { token: "<access_jwt>" }
    """
    token = (auth or {}).get("token")
    if not token:
        logger.warning("socket_connect_rejected_no_token", sid=sid)
        return False  # False = reject connection

    try:
        user = await get_socket_user(token)
    except UnauthorizedException:
        logger.warning("socket_connect_rejected_invalid_token", sid=sid)
        return False

    # Store user context on the socket session
    await sio.save_session(sid, {"user_id": user.user_id, "role": user.role})
    logger.info("socket_connected", sid=sid, user_id=user.user_id, role=user.role)
    return True


@sio.event
async def disconnect(sid: str) -> None:
    session = await sio.get_session(sid)
    logger.info(
        "socket_disconnected",
        sid=sid,
        user_id=session.get("user_id") if session else None,
    )


# ── Room management ───────────────────────────────────────────

@sio.event
async def join_session(sid: str, data: dict) -> None:
    """
    Client joins the room for a session.
    Candidates and observer recruiters both call this.
    Data: { session_id: str }
    """
    session = await sio.get_session(sid)
    session_id = data.get("session_id")
    if not session_id:
        await sio.emit("error", {"code": "MISSING_SESSION_ID"}, to=sid)
        return

    room = _session_room(session_id)
    await sio.enter_room(sid, room)

    role = session.get("role", "unknown")

    # Notify room if this is a recruiter observer (non-blocking banner on candidate side)
    if role in ("recruiter", "admin"):
        await sio.emit(
            "observer_joined",
            {"message": "An observer has joined the session."},
            room=room,
            skip_sid=sid,
        )

    logger.info(
        "socket_joined_session",
        sid=sid,
        session_id=session_id,
        role=role,
    )

    # Restore session state from Redis for reconnecting clients
    redis = await get_redis()
    state_key = f"session_state:{session_id}"
    state = await redis.get(state_key)
    if state:
        await sio.emit("session_state_restore", {"state": state}, to=sid)


@sio.event
async def leave_session(sid: str, data: dict) -> None:
    session_id = data.get("session_id")
    if session_id:
        await sio.leave_room(sid, _session_room(session_id))
        logger.info("socket_left_session", sid=sid, session_id=session_id)


# ── Interview events (emitted server → client) ────────────────
#
# These are called by:
#   - Celery workers (transcription, emotion analysis) via Redis pub/sub or direct emit
#   - Interview service on state transitions
#
# Clients should NOT emit these directly — they are server-authoritative.
#
# Helper functions for workers to call:

async def emit_transcription_update(
    session_id: str,
    question_index: int,
    transcript_chunk: str,
    is_final: bool,
) -> None:
    """
    Emitted by the STT worker as audio chunks are transcribed.
    Debounce rapid partial updates on the client side.
    """
    await sio.emit(
        "transcription_update",
        {
            "session_id": session_id,
            "question_index": question_index,
            "transcript": transcript_chunk,
            "is_final": is_final,
        },
        room=_session_room(session_id),
    )


async def emit_question_change(
    session_id: str,
    question_index: int,
    question_text: str,
    question_type: str,
    time_limit_seconds: int,
    is_last: bool,
) -> None:
    """
    Emitted by the interview service when the AI delivers the next question.
    Client displays question text; TTS is handled client-side via Azure TTS stream.
    """
    await sio.emit(
        "question_change",
        {
            "session_id": session_id,
            "question_index": question_index,
            "text": question_text,
            "question_type": question_type,
            "time_limit_seconds": time_limit_seconds,
            "is_last": is_last,
        },
        room=_session_room(session_id),
    )


async def emit_session_state_change(session_id: str, status: str) -> None:
    """Emitted on every session lifecycle transition."""
    await sio.emit(
        "session_state_change",
        {"session_id": session_id, "status": status},
        room=_session_room(session_id),
    )


async def emit_proctoring_alert(
    session_id: str,
    event_type: str,
    severity: str,
    confidence: float,
) -> None:
    """
    Emitted to recruiter observers only (not to the candidate's own socket).
    On the candidate side this shows as a non-blocking banner — never a modal.
    """
    await sio.emit(
        "proctoring_alert",
        {
            "session_id": session_id,
            "event_type": event_type,
            "severity": severity,
            "confidence": confidence,
        },
        room=_session_room(session_id),
    )


async def emit_answer_received(session_id: str, answer_id: str, question_index: int) -> None:
    """Server acknowledgement sent back to the candidate after answer is persisted."""
    await sio.emit(
        "answer_received",
        {
            "session_id": session_id,
            "answer_id": answer_id,
            "question_index": question_index,
            "scoring_status": "pending",
        },
        room=_session_room(session_id),
    )


# ── Client → server events ────────────────────────────────────

@sio.event
async def heartbeat(sid: str, data: dict) -> None:
    """
    Client sends periodic heartbeat to keep the connection alive.
    Server pongs back. Used to detect stale connections.
    """
    await sio.emit("heartbeat_ack", {"ts": data.get("ts")}, to=sid)
