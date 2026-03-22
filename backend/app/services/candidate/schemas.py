from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class CandidateUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=50)
    recording_consent: Optional[bool] = None
    training_data_consent: Optional[bool] = None


class CandidateResponse(BaseModel):
    id: UUID
    user_id: UUID
    email: str
    full_name: str
    phone: Optional[str]
    resume_version: int
    recording_consent: bool
    training_data_consent: bool
    # Parsed resume data is included but PII-filtered before passing to LLM pipelines
    resume_parsed_data: Optional[dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CandidateSummaryResponse(BaseModel):
    """Trimmed view used in list endpoints — excludes parsed resume data."""

    id: UUID
    user_id: UUID
    email: str
    full_name: str
    resume_version: int
    created_at: datetime

    model_config = {"from_attributes": True}


class CandidateListResponse(BaseModel):
    items: list[CandidateSummaryResponse]
    total: int
    page: int
    page_size: int


class ResumeUploadResponse(BaseModel):
    s3_key: str
    resume_version: int
    message: str
