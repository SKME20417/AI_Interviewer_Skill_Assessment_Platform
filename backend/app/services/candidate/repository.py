from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.candidate import Candidate


class CandidateRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, candidate_id: UUID) -> Candidate | None:
        result = await self._db.execute(
            select(Candidate).where(
                Candidate.id == candidate_id,
                Candidate.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: UUID) -> Candidate | None:
        result = await self._db.execute(
            select(Candidate).where(
                Candidate.user_id == user_id,
                Candidate.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def list_candidates(
        self,
        page: int,
        page_size: int,
    ) -> tuple[list[Candidate], int]:
        offset = (page - 1) * page_size
        base_where = Candidate.deleted_at.is_(None)

        total_result = await self._db.execute(
            select(func.count()).select_from(Candidate).where(base_where)
        )
        total = total_result.scalar_one()

        rows_result = await self._db.execute(
            select(Candidate)
            .where(base_where)
            .order_by(Candidate.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        candidates = list(rows_result.scalars().all())
        return candidates, total

    async def update(self, candidate: Candidate, **fields: object) -> Candidate:
        for key, value in fields.items():
            if value is not None:
                setattr(candidate, key, value)
        await self._db.flush()
        await self._db.refresh(candidate)
        return candidate
