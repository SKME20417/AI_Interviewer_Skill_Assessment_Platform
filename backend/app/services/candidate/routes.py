from uuid import UUID

from fastapi import APIRouter, Query

from app.core.database import DbSession
from app.core.dependencies import AuthenticatedUser, RequireCandidate
from app.services.candidate.schemas import (
    CandidateListResponse,
    CandidateResponse,
    CandidateUpdateRequest,
    ResumeUploadResponse,
)
from app.services.candidate.service import CandidateService

router = APIRouter()


@router.get("/me", response_model=CandidateResponse)
async def get_my_profile(
    current_user: RequireCandidate,
    db: DbSession,
) -> CandidateResponse:
    return await CandidateService(db).get_my_profile(current_user.user_id)


@router.put("/me", response_model=CandidateResponse)
async def update_my_profile(
    body: CandidateUpdateRequest,
    current_user: RequireCandidate,
    db: DbSession,
) -> CandidateResponse:
    return await CandidateService(db).update_my_profile(current_user.user_id, body)


@router.post("/me/resume", response_model=ResumeUploadResponse)
async def confirm_resume_upload(
    s3_key: str,
    current_user: RequireCandidate,
    db: DbSession,
) -> ResumeUploadResponse:
    """
    Called after the client has uploaded the resume to S3 via a pre-signed URL.
    Records the s3_key and bumps resume_version. The Celery worker handles parsing.
    """
    return await CandidateService(db).store_resume_upload(current_user.user_id, s3_key)


@router.get("/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> CandidateResponse:
    return await CandidateService(db).get_candidate(candidate_id, current_user.role)


@router.get("/", response_model=CandidateListResponse)
async def list_candidates(
    current_user: AuthenticatedUser,
    db: DbSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> CandidateListResponse:
    return await CandidateService(db).list_candidates(page, page_size, current_user.role)
