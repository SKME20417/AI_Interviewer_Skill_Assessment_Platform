from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.report import Report


class ReportRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_session_id(self, session_id: UUID) -> Report | None:
        result = await self._db.execute(
            select(Report).where(Report.session_id == session_id)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, report_id: UUID) -> Report | None:
        result = await self._db.execute(
            select(Report).where(Report.id == report_id)
        )
        return result.scalar_one_or_none()

    async def create_pending(self, session_id: UUID) -> Report:
        report = Report(session_id=session_id, status="pending")
        self._db.add(report)
        await self._db.flush()
        await self._db.refresh(report)
        return report

    async def update_status(
        self,
        report: Report,
        status: str,
        **fields: object,
    ) -> Report:
        report.status = status
        for key, value in fields.items():
            setattr(report, key, value)
        await self._db.flush()
        await self._db.refresh(report)
        return report
