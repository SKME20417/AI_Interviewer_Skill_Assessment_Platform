from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenException, ReportNotFoundException
from app.core.logging_config import get_logger
from app.services.report.repository import ReportRepository
from app.services.report.schemas import ReportResponse, ReportTriggerResponse

logger = get_logger(__name__)


class ReportService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db
        self._repo = ReportRepository(db)

    async def get_report(
        self,
        session_id: UUID,
        requester_role: str,
    ) -> ReportResponse:
        """
        Candidates can view their own completed reports.
        In-progress scoring details are never exposed to candidates.
        """
        report = await self._repo.get_by_session_id(session_id)
        if not report:
            raise ReportNotFoundException()

        if requester_role == "candidate" and report.status != "ready":
            raise ReportNotFoundException(
                detail="Report is not yet available."
            )

        return ReportResponse.model_validate(report)

    async def trigger_generation(
        self,
        session_id: UUID,
        requester_role: str,
    ) -> ReportTriggerResponse:
        """
        Creates a pending report record and dispatches the Celery generation chain.
        Recruiters/admins trigger this; it runs automatically via automation rules
        after session scoring completes.
        """
        if requester_role not in ("recruiter", "admin"):
            raise ForbiddenException()

        existing = await self._repo.get_by_session_id(session_id)
        if existing and existing.status in ("generating", "ready"):
            return ReportTriggerResponse(
                session_id=session_id,
                message="Report is already being generated or is ready.",
                report_status=existing.status,
            )

        if existing:
            report = await self._repo.update_status(existing, "pending")
        else:
            report = await self._repo.create_pending(session_id)

        # Dispatch Celery chain: aggregate scores > generate narrative > compile PDF > upload S3 > notify
        # The workers are in app/workers/ — imported here to avoid circular deps
        try:
            from app.workers.report_worker import generate_report_chain  # noqa: PLC0415
            generate_report_chain.delay(str(session_id), str(report.id))
        except Exception as exc:
            logger.warning(
                "report_celery_dispatch_failed",
                session_id=str(session_id),
                error=str(exc),
            )

        logger.info("report_generation_triggered", session_id=str(session_id))
        return ReportTriggerResponse(
            session_id=session_id,
            message="Report generation triggered.",
            report_status=report.status,
        )

    async def regenerate_report(
        self,
        session_id: UUID,
        requester_role: str,
    ) -> ReportTriggerResponse:
        """
        Admin-only explicit regeneration. Creates a new report version;
        never overwrites the original (immutability rule).
        """
        if requester_role != "admin":
            raise ForbiddenException(detail="Only admins may regenerate reports.")

        existing = await self._repo.get_by_session_id(session_id)
        if not existing:
            raise ReportNotFoundException()

        # Bump version and reset for regeneration
        new_version = existing.version + 1
        report = await self._repo.update_status(
            existing, "pending", version=new_version, generation_error=None
        )

        try:
            from app.workers.report_worker import generate_report_chain  # noqa: PLC0415
            generate_report_chain.delay(str(session_id), str(report.id))
        except Exception as exc:
            logger.warning(
                "report_regeneration_celery_failed",
                session_id=str(session_id),
                error=str(exc),
            )

        logger.info(
            "report_regeneration_triggered",
            session_id=str(session_id),
            version=new_version,
        )
        return ReportTriggerResponse(
            session_id=session_id,
            message=f"Report v{new_version} regeneration triggered.",
            report_status=report.status,
        )
