from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class ReportResponse(BaseModel):
    id: UUID
    session_id: UUID
    status: str  # pending | generating | ready | failed
    executive_summary: Optional[str]
    skill_gap_analysis: Optional[str]  # JSON string
    behavior_summary: Optional[str]
    proctoring_summary: Optional[str]
    recommendations: Optional[str]
    pdf_s3_key: Optional[str]
    version: int
    is_human_reviewed: bool
    reviewed_by: Optional[str]
    model_version: Optional[str]
    generation_error: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ReportTriggerResponse(BaseModel):
    session_id: UUID
    message: str
    report_status: str
