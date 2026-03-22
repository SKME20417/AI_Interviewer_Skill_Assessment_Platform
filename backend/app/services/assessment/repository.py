from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.assessment_score import AssessmentScore
from app.models.proctoring_event import ProctoringEvent


class AssessmentRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def list_by_session(self, session_id: UUID) -> list[AssessmentScore]:
        result = await self._db.execute(
            select(AssessmentScore)
            .where(AssessmentScore.session_id == session_id)
            .order_by(AssessmentScore.created_at.asc())
        )
        return list(result.scalars().all())

    async def get_composite_by_session(self, session_id: UUID) -> AssessmentScore | None:
        result = await self._db.execute(
            select(AssessmentScore).where(
                AssessmentScore.session_id == session_id,
                AssessmentScore.score_type == "composite",
                AssessmentScore.answer_id.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, score_id: UUID) -> AssessmentScore | None:
        result = await self._db.execute(
            select(AssessmentScore).where(AssessmentScore.id == score_id)
        )
        return result.scalar_one_or_none()

    async def apply_override(
        self,
        score: AssessmentScore,
        override_score: float,
        override_reason: str,
        override_by: str,
    ) -> AssessmentScore:
        """Apply a human score override. All overrides are logged via the score record itself."""
        score.override_score = override_score
        score.override_reason = override_reason
        score.override_by = override_by
        score.score_version = score.score_version + 1
        await self._db.flush()
        await self._db.refresh(score)
        return score


class ProctoringRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def list_by_session(self, session_id: UUID) -> list[ProctoringEvent]:
        result = await self._db.execute(
            select(ProctoringEvent)
            .where(ProctoringEvent.session_id == session_id)
            .order_by(ProctoringEvent.created_at.asc())
        )
        return list(result.scalars().all())
