from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.answer import Answer
from app.models.interview_session import InterviewSession
from app.models.question import Question


class InterviewSessionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, session_id: UUID) -> InterviewSession | None:
        result = await self._db.execute(
            select(InterviewSession).where(InterviewSession.id == session_id)
        )
        return result.scalar_one_or_none()

    async def list_by_candidate(
        self,
        candidate_id: UUID,
        page: int,
        page_size: int,
    ) -> tuple[list[InterviewSession], int]:
        offset = (page - 1) * page_size
        where = InterviewSession.candidate_id == candidate_id

        total = (
            await self._db.execute(
                select(func.count()).select_from(InterviewSession).where(where)
            )
        ).scalar_one()
        rows = (
            await self._db.execute(
                select(InterviewSession)
                .where(where)
                .order_by(InterviewSession.created_at.desc())
                .offset(offset)
                .limit(page_size)
            )
        ).scalars().all()
        return list(rows), total

    async def list_by_position(
        self,
        job_position_id: UUID,
        page: int,
        page_size: int,
    ) -> tuple[list[InterviewSession], int]:
        offset = (page - 1) * page_size
        where = InterviewSession.job_position_id == job_position_id

        total = (
            await self._db.execute(
                select(func.count()).select_from(InterviewSession).where(where)
            )
        ).scalar_one()
        rows = (
            await self._db.execute(
                select(InterviewSession)
                .where(where)
                .order_by(InterviewSession.created_at.desc())
                .offset(offset)
                .limit(page_size)
            )
        ).scalars().all()
        return list(rows), total

    async def create(
        self,
        candidate_id: UUID,
        job_position_id: UUID,
        delivery_mode: str,
        language_code: str,
        resume_version: int,
        scheduled_at: str | None,
    ) -> InterviewSession:
        session = InterviewSession(
            candidate_id=candidate_id,
            job_position_id=job_position_id,
            delivery_mode=delivery_mode,
            language_code=language_code,
            resume_version=resume_version,
            scheduled_at=scheduled_at,
            status="scheduled",
        )
        self._db.add(session)
        await self._db.flush()
        await self._db.refresh(session)
        return session

    async def update_status(
        self,
        session: InterviewSession,
        status: str,
        **extra_fields: object,
    ) -> InterviewSession:
        session.status = status
        for key, value in extra_fields.items():
            setattr(session, key, value)
        await self._db.flush()
        await self._db.refresh(session)
        return session


class AnswerRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, answer_id: UUID) -> Answer | None:
        result = await self._db.execute(
            select(Answer).where(Answer.id == answer_id)
        )
        return result.scalar_one_or_none()

    async def list_by_session(self, session_id: UUID) -> list[Answer]:
        result = await self._db.execute(
            select(Answer)
            .where(Answer.session_id == session_id)
            .order_by(Answer.question_index.asc())
        )
        return list(result.scalars().all())

    async def count_final_by_session(self, session_id: UUID) -> int:
        result = await self._db.execute(
            select(func.count())
            .select_from(Answer)
            .where(Answer.session_id == session_id, Answer.is_final.is_(True))
        )
        return result.scalar_one()

    async def create(
        self,
        session_id: UUID,
        question_id: UUID,
        question_index: int,
        transcript: str | None,
        audio_s3_key: str | None,
        modality: str,
        time_to_answer_seconds: int | None,
        attempt_number: int,
    ) -> Answer:
        answer = Answer(
            session_id=session_id,
            question_id=question_id,
            question_index=question_index,
            transcript=transcript,
            audio_s3_key=audio_s3_key,
            modality=modality,
            time_to_answer_seconds=time_to_answer_seconds,
            attempt_number=attempt_number,
            is_final=True,
            scoring_status="pending",
        )
        self._db.add(answer)
        await self._db.flush()
        await self._db.refresh(answer)
        return answer


class QuestionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def list_approved_by_position(
        self,
        job_position_id: UUID,
        limit: int,
    ) -> list[Question]:
        result = await self._db.execute(
            select(Question)
            .where(
                Question.job_position_id == job_position_id,
                Question.is_approved.is_(True),
                Question.deleted_at.is_(None),
            )
            .order_by(Question.is_mandatory.desc(), Question.times_used.asc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_id(self, question_id: UUID) -> Question | None:
        result = await self._db.execute(
            select(Question).where(Question.id == question_id)
        )
        return result.scalar_one_or_none()
