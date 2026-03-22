from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    ForbiddenException,
    JobPositionNotFoundException,
    NotFoundException,
    QuestionNotFoundException,
)
from app.core.logging_config import get_logger
from app.services.admin.repository import (
    AdminUserRepository,
    JobPositionRepository,
    QuestionAdminRepository,
)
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

logger = get_logger(__name__)

_DEFAULT_SCORING_WEIGHTS = {
    "technical_accuracy": 0.35,
    "relevance": 0.30,
    "completeness": 0.20,
    "communication": 0.15,
}
_DEFAULT_PROCTORING_CONFIG = {
    "no_face_threshold_seconds": 10,
    "multi_face_flag": True,
    "gaze_away_threshold_seconds": 30,
    "liveness_score_minimum": 0.7,
}


class AdminService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._position_repo = JobPositionRepository(db)
        self._question_repo = QuestionAdminRepository(db)
        self._user_repo = AdminUserRepository(db)

    def _require_admin(self, role: str) -> None:
        if role != "admin":
            raise ForbiddenException()

    def _require_recruiter_or_admin(self, role: str) -> None:
        if role not in ("recruiter", "admin"):
            raise ForbiddenException()

    # ── Job positions ─────────────────────────────────────────

    async def create_position(
        self,
        request: CreateJobPositionRequest,
        requester_user_id: str,
        requester_role: str,
    ) -> JobPositionResponse:
        self._require_recruiter_or_admin(requester_role)

        scoring_weights = request.scoring_weights or _DEFAULT_SCORING_WEIGHTS
        proctoring_config = request.proctoring_config or _DEFAULT_PROCTORING_CONFIG

        position = await self._position_repo.create(
            title=request.title,
            description=request.description,
            recruiter_id=UUID(requester_user_id),
            department=request.department,
            session_duration_minutes=request.session_duration_minutes,
            question_count=request.question_count,
            is_adaptive=request.is_adaptive,
            proctoring_enabled=request.proctoring_enabled,
            language_code=request.language_code,
            scoring_weights=scoring_weights,
            proctoring_config=proctoring_config,
        )
        if request.skill_requirements:
            await self._position_repo.add_skill_requirements(
                position.id,
                [sr.model_dump() for sr in request.skill_requirements],
            )

        logger.info(
            "job_position_created",
            position_id=str(position.id),
            created_by=requester_user_id,
        )
        return JobPositionResponse.model_validate(position)

    async def get_position(
        self,
        position_id: UUID,
        requester_role: str,
    ) -> JobPositionResponse:
        self._require_recruiter_or_admin(requester_role)
        position = await self._position_repo.get_by_id(position_id)
        if not position:
            raise JobPositionNotFoundException()
        return JobPositionResponse.model_validate(position)

    async def list_positions(
        self,
        requester_user_id: str,
        requester_role: str,
        page: int,
        page_size: int,
    ) -> JobPositionListResponse:
        self._require_recruiter_or_admin(requester_role)
        # Recruiters see only their own positions; admins see all
        recruiter_filter = (
            UUID(requester_user_id) if requester_role == "recruiter" else None
        )
        positions, total = await self._position_repo.list_positions(
            page, page_size, recruiter_id=recruiter_filter
        )
        return JobPositionListResponse(
            items=[JobPositionResponse.model_validate(p) for p in positions],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def update_position(
        self,
        position_id: UUID,
        request: UpdateJobPositionRequest,
        requester_role: str,
    ) -> JobPositionResponse:
        self._require_recruiter_or_admin(requester_role)
        position = await self._position_repo.get_by_id(position_id)
        if not position:
            raise JobPositionNotFoundException()

        update_data = request.model_dump(exclude_none=True)
        position = await self._position_repo.update(position, **update_data)
        logger.info("job_position_updated", position_id=str(position_id))
        return JobPositionResponse.model_validate(position)

    async def delete_position(self, position_id: UUID, requester_role: str) -> None:
        self._require_admin(requester_role)
        position = await self._position_repo.get_by_id(position_id)
        if not position:
            raise JobPositionNotFoundException()
        await self._position_repo.soft_delete(position)
        logger.info("job_position_deleted", position_id=str(position_id))

    # ── Questions ─────────────────────────────────────────────

    async def create_question(
        self,
        request: CreateQuestionRequest,
        requester_role: str,
    ) -> QuestionResponse:
        self._require_recruiter_or_admin(requester_role)
        # New questions require approval before use in live interviews
        question = await self._question_repo.create(
            job_position_id=request.job_position_id,
            text=request.text,
            language_code=request.language_code,
            question_type=request.question_type,
            difficulty=request.difficulty,
            skill_tags=request.skill_tags,
            expected_key_points=request.expected_key_points,
            rubric_text=request.rubric_text,
            follow_up_triggers=request.follow_up_triggers,
            is_mandatory=request.is_mandatory,
            is_approved=False,  # requires review before live use
        )
        logger.info("question_created", question_id=str(question.id))
        return QuestionResponse.model_validate(question)

    async def list_questions(
        self,
        requester_role: str,
        page: int,
        page_size: int,
        job_position_id: UUID | None = None,
        question_type: str | None = None,
    ) -> QuestionListResponse:
        self._require_recruiter_or_admin(requester_role)
        questions, total = await self._question_repo.list_questions(
            page, page_size, job_position_id, question_type
        )
        return QuestionListResponse(
            items=[QuestionResponse.model_validate(q) for q in questions],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def update_question(
        self,
        question_id: UUID,
        request: UpdateQuestionRequest,
        requester_role: str,
    ) -> QuestionResponse:
        self._require_recruiter_or_admin(requester_role)
        question = await self._question_repo.get_by_id(question_id)
        if not question:
            raise QuestionNotFoundException()

        update_data = request.model_dump(exclude_none=True)
        question = await self._question_repo.update(question, **update_data)
        logger.info("question_updated", question_id=str(question_id))
        return QuestionResponse.model_validate(question)

    async def delete_question(self, question_id: UUID, requester_role: str) -> None:
        """Soft delete — preserves scoring history."""
        self._require_admin(requester_role)
        question = await self._question_repo.get_by_id(question_id)
        if not question:
            raise QuestionNotFoundException()
        await self._question_repo.soft_delete(question)
        logger.info("question_archived", question_id=str(question_id))

    # ── User management ───────────────────────────────────────

    async def list_users(
        self,
        requester_role: str,
        page: int,
        page_size: int,
        role: str | None = None,
    ) -> AdminUserListResponse:
        self._require_admin(requester_role)
        users, total = await self._user_repo.list_users(page, page_size, role)
        return AdminUserListResponse(
            items=[AdminUserResponse.model_validate(u) for u in users],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def update_user(
        self,
        user_id: UUID,
        request: UpdateUserRequest,
        requester_role: str,
        requester_user_id: str,
    ) -> AdminUserResponse:
        self._require_admin(requester_role)
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException(detail="User not found.")

        update_data = request.model_dump(exclude_none=True)
        user = await self._user_repo.update(user, **update_data)
        logger.info(
            "user_updated_by_admin",
            target_user_id=str(user_id),
            updated_by=requester_user_id,
            changes=list(update_data.keys()),
        )
        return AdminUserResponse.model_validate(user)
