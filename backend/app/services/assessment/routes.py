from uuid import UUID

from fastapi import APIRouter

from app.core.database import DbSession
from app.core.dependencies import AuthenticatedUser
from app.services.assessment.schemas import (
    ProctoringEventResponse,
    ScoreOverrideRequest,
    ScoreResponse,
    SessionScoresResponse,
)
from app.services.assessment.service import AssessmentService

router = APIRouter()


@router.get("/sessions/{session_id}/scores", response_model=SessionScoresResponse)
async def get_session_scores(
    session_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> SessionScoresResponse:
    return await AssessmentService(db).get_session_scores(session_id, current_user.role)


@router.post("/scores/{score_id}/override", response_model=ScoreResponse)
async def override_score(
    score_id: UUID,
    body: ScoreOverrideRequest,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> ScoreResponse:
    """Override an ML-assigned score. Requires a mandatory reason (min 10 chars)."""
    return await AssessmentService(db).override_score(
        score_id, body, current_user.user_id, current_user.role
    )


@router.get("/sessions/{session_id}/proctoring", response_model=list[ProctoringEventResponse])
async def get_proctoring_events(
    session_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> list[ProctoringEventResponse]:
    return await AssessmentService(db).get_proctoring_events(session_id, current_user.role)
