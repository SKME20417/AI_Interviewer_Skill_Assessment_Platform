from uuid import UUID

from fastapi import APIRouter, Query

from app.core.database import DbSession
from app.core.dependencies import AuthenticatedUser
from app.services.admin.schemas import (
    AdminUserListResponse,
    AdminUserResponse,
    CreateJobPositionRequest,
    CreateQuestionRequest,
    JobPositionListResponse,
    JobPositionResponse,
    QuestionListResponse,
    QuestionResponse,
    UpdateJobPositionRequest,
    UpdateQuestionRequest,
    UpdateUserRequest,
)
from app.services.admin.service import AdminService

router = APIRouter()


# ── Job positions ─────────────────────────────────────────────

@router.post("/positions", response_model=JobPositionResponse, status_code=201)
async def create_position(
    body: CreateJobPositionRequest,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> JobPositionResponse:
    return await AdminService(db).create_position(body, current_user.user_id, current_user.role)


@router.get("/positions", response_model=JobPositionListResponse)
async def list_positions(
    current_user: AuthenticatedUser,
    db: DbSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> JobPositionListResponse:
    return await AdminService(db).list_positions(
        current_user.user_id, current_user.role, page, page_size
    )


@router.get("/positions/{position_id}", response_model=JobPositionResponse)
async def get_position(
    position_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> JobPositionResponse:
    return await AdminService(db).get_position(position_id, current_user.role)


@router.put("/positions/{position_id}", response_model=JobPositionResponse)
async def update_position(
    position_id: UUID,
    body: UpdateJobPositionRequest,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> JobPositionResponse:
    return await AdminService(db).update_position(position_id, body, current_user.role)


@router.delete("/positions/{position_id}", status_code=204)
async def delete_position(
    position_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> None:
    """Soft delete — preserves historical interview data."""
    await AdminService(db).delete_position(position_id, current_user.role)


# ── Questions ─────────────────────────────────────────────────

@router.post("/questions", response_model=QuestionResponse, status_code=201)
async def create_question(
    body: CreateQuestionRequest,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> QuestionResponse:
    return await AdminService(db).create_question(body, current_user.role)


@router.get("/questions", response_model=QuestionListResponse)
async def list_questions(
    current_user: AuthenticatedUser,
    db: DbSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    job_position_id: UUID | None = Query(default=None),
    question_type: str | None = Query(default=None),
) -> QuestionListResponse:
    return await AdminService(db).list_questions(
        current_user.role, page, page_size, job_position_id, question_type
    )


@router.put("/questions/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: UUID,
    body: UpdateQuestionRequest,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> QuestionResponse:
    return await AdminService(db).update_question(question_id, body, current_user.role)


@router.delete("/questions/{question_id}", status_code=204)
async def delete_question(
    question_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> None:
    """Archives the question (soft delete) — scoring history is preserved."""
    await AdminService(db).delete_question(question_id, current_user.role)


# ── User management ───────────────────────────────────────────

@router.get("/users", response_model=AdminUserListResponse)
async def list_users(
    current_user: AuthenticatedUser,
    db: DbSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    role: str | None = Query(default=None),
) -> AdminUserListResponse:
    return await AdminService(db).list_users(current_user.role, page, page_size, role)


@router.put("/users/{user_id}", response_model=AdminUserResponse)
async def update_user(
    user_id: UUID,
    body: UpdateUserRequest,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> AdminUserResponse:
    return await AdminService(db).update_user(
        user_id, body, current_user.role, current_user.user_id
    )
