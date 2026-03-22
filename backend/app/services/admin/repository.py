from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.job_position import JobPosition, SkillRequirement
from app.models.question import Question
from app.models.user import User


class JobPositionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, position_id: UUID) -> JobPosition | None:
        result = await self._db.execute(
            select(JobPosition)
            .options(selectinload(JobPosition.skill_requirements))
            .where(JobPosition.id == position_id, JobPosition.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def list_positions(
        self,
        page: int,
        page_size: int,
        recruiter_id: UUID | None = None,
    ) -> tuple[list[JobPosition], int]:
        offset = (page - 1) * page_size
        where = [JobPosition.deleted_at.is_(None)]
        if recruiter_id:
            where.append(JobPosition.recruiter_id == recruiter_id)

        total = (
            await self._db.execute(
                select(func.count()).select_from(JobPosition).where(*where)
            )
        ).scalar_one()
        rows = (
            await self._db.execute(
                select(JobPosition)
                .options(selectinload(JobPosition.skill_requirements))
                .where(*where)
                .order_by(JobPosition.created_at.desc())
                .offset(offset)
                .limit(page_size)
            )
        ).scalars().all()
        return list(rows), total

    async def create(
        self,
        title: str,
        description: str,
        recruiter_id: UUID,
        department: str | None,
        session_duration_minutes: int,
        question_count: int,
        is_adaptive: bool,
        proctoring_enabled: bool,
        language_code: str,
        scoring_weights: dict,
        proctoring_config: dict,
    ) -> JobPosition:
        position = JobPosition(
            title=title,
            description=description,
            recruiter_id=recruiter_id,
            department=department,
            session_duration_minutes=session_duration_minutes,
            question_count=question_count,
            is_adaptive=is_adaptive,
            proctoring_enabled=proctoring_enabled,
            language_code=language_code,
            scoring_weights=scoring_weights,
            proctoring_config=proctoring_config,
        )
        self._db.add(position)
        await self._db.flush()
        await self._db.refresh(position, ["skill_requirements"])
        return position

    async def update(self, position: JobPosition, **fields: object) -> JobPosition:
        for key, value in fields.items():
            if value is not None:
                setattr(position, key, value)
        await self._db.flush()
        await self._db.refresh(position, ["skill_requirements"])
        return position

    async def soft_delete(self, position: JobPosition) -> None:
        from datetime import datetime, timezone  # noqa: PLC0415
        position.deleted_at = datetime.now(timezone.utc)
        await self._db.flush()

    async def add_skill_requirements(
        self,
        position_id: UUID,
        skill_reqs: list[dict],
    ) -> None:
        for req in skill_reqs:
            sr = SkillRequirement(job_position_id=position_id, **req)
            self._db.add(sr)
        await self._db.flush()


class QuestionAdminRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, question_id: UUID) -> Question | None:
        result = await self._db.execute(
            select(Question).where(Question.id == question_id, Question.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def list_questions(
        self,
        page: int,
        page_size: int,
        job_position_id: UUID | None = None,
        question_type: str | None = None,
    ) -> tuple[list[Question], int]:
        offset = (page - 1) * page_size
        where = [Question.deleted_at.is_(None)]
        if job_position_id:
            where.append(Question.job_position_id == job_position_id)
        if question_type:
            where.append(Question.question_type == question_type)

        total = (
            await self._db.execute(
                select(func.count()).select_from(Question).where(*where)
            )
        ).scalar_one()
        rows = (
            await self._db.execute(
                select(Question)
                .where(*where)
                .order_by(Question.created_at.desc())
                .offset(offset)
                .limit(page_size)
            )
        ).scalars().all()
        return list(rows), total

    async def create(self, **fields: object) -> Question:
        question = Question(**fields)
        self._db.add(question)
        await self._db.flush()
        await self._db.refresh(question)
        return question

    async def update(self, question: Question, **fields: object) -> Question:
        for key, value in fields.items():
            if value is not None:
                setattr(question, key, value)
        await self._db.flush()
        await self._db.refresh(question)
        return question

    async def soft_delete(self, question: Question) -> None:
        from datetime import datetime, timezone  # noqa: PLC0415
        question.deleted_at = datetime.now(timezone.utc)
        await self._db.flush()


class AdminUserRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self._db.execute(
            select(User).where(User.id == user_id, User.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def list_users(
        self,
        page: int,
        page_size: int,
        role: str | None = None,
    ) -> tuple[list[User], int]:
        offset = (page - 1) * page_size
        where = [User.deleted_at.is_(None)]
        if role:
            where.append(User.role == role)

        total = (
            await self._db.execute(
                select(func.count()).select_from(User).where(*where)
            )
        ).scalar_one()
        rows = (
            await self._db.execute(
                select(User)
                .where(*where)
                .order_by(User.created_at.desc())
                .offset(offset)
                .limit(page_size)
            )
        ).scalars().all()
        return list(rows), total

    async def update(self, user: User, **fields: object) -> User:
        for key, value in fields.items():
            if value is not None:
                setattr(user, key, value)
        await self._db.flush()
        await self._db.refresh(user)
        return user
