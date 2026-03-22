from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import CandidateNotFoundException, ForbiddenException
from app.services.candidate.repository import CandidateRepository
from app.services.candidate.schemas import (
    CandidateListResponse,
    CandidateResponse,
    CandidateSummaryResponse,
    CandidateUpdateRequest,
    ResumeUploadResponse,
)


class CandidateService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._repo = CandidateRepository(db)

    async def get_my_profile(self, user_id: str) -> CandidateResponse:
        candidate = await self._repo.get_by_user_id(UUID(user_id))
        if not candidate:
            raise CandidateNotFoundException()
        return CandidateResponse.model_validate(candidate)

    async def update_my_profile(
        self,
        user_id: str,
        request: CandidateUpdateRequest,
    ) -> CandidateResponse:
        candidate = await self._repo.get_by_user_id(UUID(user_id))
        if not candidate:
            raise CandidateNotFoundException()

        update_data = request.model_dump(exclude_none=True)
        await self._repo.update(candidate, **update_data)
        return CandidateResponse.model_validate(candidate)

    async def store_resume_upload(
        self,
        user_id: str,
        s3_key: str,
    ) -> ResumeUploadResponse:
        """
        Called after the resume is uploaded to S3 by the client or worker.
        Increments resume_version and records the new s3_key.
        Parsed data is populated later by the resume parser Celery worker.
        """
        candidate = await self._repo.get_by_user_id(UUID(user_id))
        if not candidate:
            raise CandidateNotFoundException()

        new_version = candidate.resume_version + 1
        await self._repo.update(
            candidate,
            resume_s3_key=s3_key,
            resume_version=new_version,
            resume_parsed_data=None,  # cleared; parser worker will populate
        )
        return ResumeUploadResponse(
            s3_key=s3_key,
            resume_version=new_version,
            message="Resume stored. Parsing will complete shortly.",
        )

    async def get_candidate(
        self,
        candidate_id: UUID,
        requester_role: str,
    ) -> CandidateResponse:
        """Recruiters and admins can fetch any candidate profile."""
        if requester_role not in ("recruiter", "admin", "auditor"):
            raise ForbiddenException()
        candidate = await self._repo.get_by_id(candidate_id)
        if not candidate:
            raise CandidateNotFoundException()
        return CandidateResponse.model_validate(candidate)

    async def list_candidates(
        self,
        page: int,
        page_size: int,
        requester_role: str,
    ) -> CandidateListResponse:
        if requester_role not in ("recruiter", "admin", "auditor"):
            raise ForbiddenException()
        candidates, total = await self._repo.list_candidates(page, page_size)
        return CandidateListResponse(
            items=[CandidateSummaryResponse.model_validate(c) for c in candidates],
            total=total,
            page=page,
            page_size=page_size,
        )
