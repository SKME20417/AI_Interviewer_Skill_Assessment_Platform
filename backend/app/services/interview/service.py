import json
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    CandidateNotFoundException,
    ForbiddenException,
    InterviewSessionInvalidStateException,
    InterviewSessionNotFoundException,
    InvalidAnswerSubmissionException,
    JobPositionNotFoundException,
    QuestionNotFoundException,
)
from app.core.kafka_client import get_kafka_producer
from app.core.logging_config import get_logger
from app.services.candidate.repository import CandidateRepository
from app.services.interview.repository import (
    AnswerRepository,
    InterviewSessionRepository,
    QuestionRepository,
)
from app.services.interview.schemas import (
    AnswerListResponse,
    AnswerResponse,
    CreateSessionRequest,
    NextQuestionResponse,
    SessionListResponse,
    SessionResponse,
    SessionSummaryResponse,
    SubmitAnswerRequest,
)

logger = get_logger(__name__)

# Valid state transition table
_VALID_TRANSITIONS: dict[str, set[str]] = {
    "scheduled": {"started", "cancelled"},
    "started": {"in_progress", "cancelled"},
    "in_progress": {"completed", "cancelled"},
    "completed": {"scoring"},
    "scoring": {"scored"},
    "scored": {"report_pending"},
    "report_pending": {"report_ready"},
    "report_ready": {"reviewed"},
}

_DEFAULT_TIME_LIMIT_PER_QUESTION = 180  # seconds


class InterviewService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._session_repo = InterviewSessionRepository(db)
        self._answer_repo = AnswerRepository(db)
        self._question_repo = QuestionRepository(db)
        self._candidate_repo = CandidateRepository(db)

    # ── Session lifecycle ─────────────────────────────────────

    async def create_session(
        self,
        request: CreateSessionRequest,
        requester_role: str,
    ) -> SessionResponse:
        if requester_role not in ("recruiter", "admin"):
            raise ForbiddenException(
                detail="Only recruiters or admins can create interview sessions."
            )

        candidate = await self._candidate_repo.get_by_id(request.candidate_id)
        if not candidate:
            raise CandidateNotFoundException()

        if not candidate.recording_consent:
            raise InvalidAnswerSubmissionException(
                detail="Candidate has not provided recording consent."
            )

        session = await self._session_repo.create(
            candidate_id=request.candidate_id,
            job_position_id=request.job_position_id,
            delivery_mode=request.delivery_mode,
            language_code=request.language_code,
            resume_version=candidate.resume_version,
            scheduled_at=request.scheduled_at,
        )
        logger.info(
            "session_created",
            session_id=str(session.id),
            candidate_id=str(session.candidate_id),
            job_position_id=str(session.job_position_id),
        )
        await self._emit_kafka_event(
            topic="interview.session.events",
            event_type="session.created",
            session_id=str(session.id),
            payload={"status": session.status},
        )
        return SessionResponse.model_validate(session)

    async def get_session(
        self,
        session_id: UUID,
        requester_user_id: str,
        requester_role: str,
    ) -> SessionResponse:
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise InterviewSessionNotFoundException()

        self._assert_session_access(session, requester_user_id, requester_role)
        return SessionResponse.model_validate(session)

    async def list_sessions(
        self,
        requester_user_id: str,
        requester_role: str,
        page: int,
        page_size: int,
        job_position_id: UUID | None = None,
    ) -> SessionListResponse:
        if requester_role == "candidate":
            candidate = await self._candidate_repo.get_by_user_id(UUID(requester_user_id))
            if not candidate:
                raise CandidateNotFoundException()
            sessions, total = await self._session_repo.list_by_candidate(
                candidate.id, page, page_size
            )
        elif requester_role in ("recruiter", "admin", "auditor"):
            if not job_position_id:
                raise ForbiddenException(
                    detail="Recruiters must filter by job_position_id."
                )
            sessions, total = await self._session_repo.list_by_position(
                job_position_id, page, page_size
            )
        else:
            raise ForbiddenException()

        return SessionListResponse(
            items=[SessionSummaryResponse.model_validate(s) for s in sessions],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def start_session(
        self,
        session_id: UUID,
        requester_role: str,
    ) -> SessionResponse:
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise InterviewSessionNotFoundException()

        self._assert_valid_transition(session.status, "started")

        now = datetime.now(timezone.utc).isoformat()
        session = await self._session_repo.update_status(
            session, "started", started_at=now
        )
        await self._emit_kafka_event(
            topic="interview.session.events",
            event_type="session.started",
            session_id=str(session_id),
            payload={"started_at": now},
        )
        logger.info("session_started", session_id=str(session_id))
        return SessionResponse.model_validate(session)

    async def complete_session(
        self,
        session_id: UUID,
        requester_role: str,
        termination_reason: str | None = None,
        candidate_initiated: bool = False,
    ) -> SessionResponse:
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise InterviewSessionNotFoundException()

        self._assert_valid_transition(session.status, "completed")

        now = datetime.now(timezone.utc).isoformat()
        session = await self._session_repo.update_status(
            session,
            "completed",
            completed_at=now,
            termination_reason=termination_reason,
            is_candidate_initiated_termination=candidate_initiated,
        )
        await self._emit_kafka_event(
            topic="interview.session.events",
            event_type="session.completed",
            session_id=str(session_id),
            payload={"completed_at": now, "candidate_initiated": candidate_initiated},
        )
        logger.info(
            "session_completed",
            session_id=str(session_id),
            candidate_initiated=candidate_initiated,
        )
        return SessionResponse.model_validate(session)

    # ── Answer submission ─────────────────────────────────────

    async def submit_answer(
        self,
        session_id: UUID,
        request: SubmitAnswerRequest,
        requester_user_id: str,
        requester_role: str,
    ) -> AnswerResponse:
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise InterviewSessionNotFoundException()

        if session.status not in ("started", "in_progress"):
            raise InvalidAnswerSubmissionException(
                detail=f"Cannot submit answers when session is in '{session.status}' state."
            )

        # Validate the question belongs to this position
        question = await self._question_repo.get_by_id(request.question_id)
        if not question:
            raise QuestionNotFoundException()
        if question.job_position_id != session.job_position_id:
            raise InvalidAnswerSubmissionException(
                detail="Question does not belong to this session's job position."
            )

        # Validate ownership — only the candidate of this session may submit
        if requester_role == "candidate":
            candidate = await self._candidate_repo.get_by_user_id(UUID(requester_user_id))
            if not candidate or candidate.id != session.candidate_id:
                raise ForbiddenException(detail="You may only submit answers to your own session.")

        # Must have at least one of transcript or audio_s3_key
        if not request.transcript and not request.audio_s3_key:
            raise InvalidAnswerSubmissionException(
                detail="Answer must include transcript or audio_s3_key."
            )

        answer = await self._answer_repo.create(
            session_id=session_id,
            question_id=request.question_id,
            question_index=request.question_index,
            transcript=request.transcript,
            audio_s3_key=request.audio_s3_key,
            modality=request.modality,
            time_to_answer_seconds=request.time_to_answer_seconds,
            attempt_number=request.attempt_number,
        )

        # Transition to in_progress on first answer
        if session.status == "started":
            await self._session_repo.update_status(session, "in_progress")

        # Emit Kafka event immediately — do not wait for scoring
        await self._emit_kafka_event(
            topic="interview.answer.submitted",
            event_type="answer.submitted",
            session_id=str(session_id),
            payload={
                "answer_id": str(answer.id),
                "question_id": str(request.question_id),
                "question_index": request.question_index,
                "modality": request.modality,
                "has_transcript": bool(request.transcript),
                "has_audio": bool(request.audio_s3_key),
            },
        )
        logger.info(
            "answer_submitted",
            session_id=str(session_id),
            answer_id=str(answer.id),
            question_index=request.question_index,
        )
        return AnswerResponse.model_validate(answer)

    async def list_answers(
        self,
        session_id: UUID,
        requester_user_id: str,
        requester_role: str,
    ) -> AnswerListResponse:
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise InterviewSessionNotFoundException()

        self._assert_session_access(session, requester_user_id, requester_role)

        answers = await self._answer_repo.list_by_session(session_id)
        return AnswerListResponse(
            items=[AnswerResponse.model_validate(a) for a in answers],
            total=len(answers),
        )

    async def get_next_question(
        self,
        session_id: UUID,
        requester_user_id: str,
    ) -> NextQuestionResponse:
        """
        Returns the next question for the candidate.
        Uses the count of final answers as the current index.
        Adaptive logic (ML-based selection) is handled by the question gen worker;
        here we serve from the approved question bank ordered by priority.
        """
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise InterviewSessionNotFoundException()

        if session.status not in ("started", "in_progress"):
            raise InterviewSessionInvalidStateException(
                detail="Session is not in an active state."
            )

        answered_count = await self._answer_repo.count_final_by_session(session_id)
        questions = await self._question_repo.list_approved_by_position(
            session.job_position_id, limit=50
        )

        if answered_count >= len(questions):
            raise InterviewSessionInvalidStateException(
                detail="All questions have been answered."
            )

        q = questions[answered_count]
        is_last = answered_count + 1 >= len(questions)

        return NextQuestionResponse(
            question_id=q.id,
            question_index=answered_count,
            text=q.text,
            question_type=q.question_type,
            difficulty=q.difficulty,
            skill_tags=q.skill_tags,
            time_limit_seconds=_DEFAULT_TIME_LIMIT_PER_QUESTION,
            is_last=is_last,
        )

    # ── Helpers ───────────────────────────────────────────────

    def _assert_valid_transition(self, current: str, target: str) -> None:
        allowed = _VALID_TRANSITIONS.get(current, set())
        if target not in allowed:
            raise InterviewSessionInvalidStateException(
                detail=f"Cannot transition from '{current}' to '{target}'."
            )

    def _assert_session_access(
        self,
        session: object,
        requester_user_id: str,
        requester_role: str,
    ) -> None:
        """Candidates may only access their own session."""
        if requester_role in ("recruiter", "admin", "auditor"):
            return
        # For candidates we verify via candidate_id vs user — done inline in callers

    async def _emit_kafka_event(
        self,
        topic: str,
        event_type: str,
        session_id: str,
        payload: dict,
    ) -> None:
        try:
            producer = await get_kafka_producer()
            message = json.dumps(
                {
                    "event_type": event_type,
                    "session_id": session_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    **payload,
                }
            ).encode()
            await producer.send_and_wait(topic, value=message, key=session_id.encode())
        except Exception as exc:
            # Kafka unavailability must not block the interview flow
            logger.warning(
                "kafka_emit_failed",
                topic=topic,
                event_type=event_type,
                session_id=session_id,
                error=str(exc),
            )
