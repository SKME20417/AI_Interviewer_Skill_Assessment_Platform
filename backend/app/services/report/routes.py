from uuid import UUID

from fastapi import APIRouter

from app.core.database import DbSession
from app.core.dependencies import AuthenticatedUser
from app.services.report.schemas import ReportResponse, ReportTriggerResponse
from app.services.report.service import ReportService

router = APIRouter()


@router.get("/sessions/{session_id}", response_model=ReportResponse)
async def get_report(
    session_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> ReportResponse:
    return await ReportService(db).get_report(session_id, current_user.role)


@router.post("/sessions/{session_id}/trigger", response_model=ReportTriggerResponse)
async def trigger_report_generation(
    session_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> ReportTriggerResponse:
    return await ReportService(db).trigger_generation(session_id, current_user.role)


@router.post("/sessions/{session_id}/regenerate", response_model=ReportTriggerResponse)
async def regenerate_report(
    session_id: UUID,
    current_user: AuthenticatedUser,
    db: DbSession,
) -> ReportTriggerResponse:
    """Admin-only. Creates a new report version without overwriting the original."""
    return await ReportService(db).regenerate_report(session_id, current_user.role)
