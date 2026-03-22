from uuid import UUID

from fastapi import APIRouter, Query

from app.core.database import DbSession
from app.core.dependencies import AuthenticatedUser
from app.services.interview.schemas import (
    AnswerListResponse,
    AnswerResponse,
    CreateSessionRequest,
    NextQuestionResponse,
    SessionListResponse,
    SessionResponse,
    SubmitAnswerRequest,
)
from app.services.interview.service import InterviewService

router = APIRouter()


@router.post("/", response_model=SessionResponse, status_code=201)
async def create_session(
    body: CreateSessionRequest,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> SessionResponse:
    return await InterviewService(db).create_session(body, current_user.role)


@router.get("/", response_model=SessionListResponse)
async def list_sessions(
    current_user: AuthenticatedUser,
    db: DbSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    job_position_id: UUID | None = Query(default=None),
) -> SessionListResponse:
    return await InterviewService(db).list_sessions(
        current_user.user_id,
        current_user.role,
        page,
        page_size,
        job_position_id,
    )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> SessionResponse:
    return await InterviewService(db).get_session(
        session_id, current_user.user_id, current_user.role
    )


@router.post("/{session_id}/start", response_model=SessionResponse)
async def start_session(
    session_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> SessionResponse:
    return await InterviewService(db).start_session(session_id, current_user.role)


@router.post("/{session_id}/complete", response_model=SessionResponse)
async def complete_session(
    session_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
    termination_reason: str | None = Query(default=None),
    candidate_initiated: bool = Query(default=False),
) -> SessionResponse:
    return await InterviewService(db).complete_session(
        session_id, current_user.role, termination_reason, candidate_initiated
    )


@router.post("/{session_id}/answers", response_model=AnswerResponse, status_code=201)
async def submit_answer(
    session_id: UUID,
    body: SubmitAnswerRequest,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> AnswerResponse:
    return await InterviewService(db).submit_answer(
        session_id, body, current_user.user_id, current_user.role
    )


@router.get("/{session_id}/answers", response_model=AnswerListResponse)
async def list_answers(
    session_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> AnswerListResponse:
    return await InterviewService(db).list_answers(
        session_id, current_user.user_id, current_user.role
    )


@router.get("/{session_id}/next-question", response_model=NextQuestionResponse)
async def get_next_question(
    session_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> NextQuestionResponse:
    return await InterviewService(db).get_next_question(session_id, current_user.user_id)
