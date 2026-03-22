from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AssessmentNotFoundException, ForbiddenException
from app.core.logging_config import get_logger
from app.services.assessment.repository import AssessmentRepository, ProctoringRepository
from app.services.assessment.schemas import (
    ProctoringEventResponse,
    ScoreOverrideRequest,
    ScoreResponse,
    SessionScoresResponse,
)

logger = get_logger(__name__)


class AssessmentService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._repo = AssessmentRepository(db)
        self._proctoring_repo = ProctoringRepository(db)

    async def get_session_scores(
        self,
        session_id: UUID,
        requester_role: str,
    ) -> SessionScoresResponse:
        if requester_role not in ("recruiter", "admin", "auditor"):
            raise ForbiddenException(detail="Score details are available after session completion.")

        scores = await self._repo.list_by_session(session_id)
        composite = await self._repo.get_composite_by_session(session_id)

        return SessionScoresResponse(
            session_id=session_id,
            scores=[ScoreResponse.model_validate(s) for s in scores],
            composite=ScoreResponse.model_validate(composite) if composite else None,
        )

    async def override_score(
        self,
        score_id: UUID,
        request: ScoreOverrideRequest,
        requester_user_id: str,
        requester_role: str,
    ) -> ScoreResponse:
        """
        Recruiter or admin overrides an ML-assigned score.
        Requires a mandatory reason field. Logged in the score record (audit trail).
        Never allows bulk override — per-record confirmation enforced at route level.
        """
        if requester_role not in ("recruiter", "admin"):
            raise ForbiddenException(detail="Only recruiters or admins may override scores.")

        score = await self._repo.get_by_id(score_id)
        if not score:
            raise AssessmentNotFoundException()

        score = await self._repo.apply_override(
            score=score,
            override_score=request.override_score,
            override_reason=request.override_reason,
            override_by=requester_user_id,
        )
        logger.info(
            "score_overridden",
            score_id=str(score_id),
            override_by=requester_user_id,
            override_score=request.override_score,
        )
        return ScoreResponse.model_validate(score)

    async def get_proctoring_events(
        self,
        session_id: UUID,
        requester_role: str,
    ) -> list[ProctoringEventResponse]:
        if requester_role not in ("recruiter", "admin", "auditor"):
            raise ForbiddenException()
        events = await self._proctoring_repo.list_by_session(session_id)
        return [ProctoringEventResponse.model_validate(e) for e in events]
