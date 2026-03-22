from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


# ── Session schemas ───────────────────────────────────────────

class CreateSessionRequest(BaseModel):
    candidate_id: UUID
    job_position_id: UUID
    delivery_mode: str = Field(default="live_ai")  # live_ai | live_with_observer | async_video
    language_code: str = Field(default="en", max_length=10)
    scheduled_at: Optional[str] = None  # ISO-8601 datetime string


class SessionResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    job_position_id: UUID
    status: str
    delivery_mode: str
    language_code: str
    resume_version: int
    scheduled_at: Optional[str]
    started_at: Optional[str]
    completed_at: Optional[str]
    duration_seconds: Optional[int]
    video_room_id: Optional[str]
    video_provider: str
    termination_reason: Optional[str]
    is_candidate_initiated_termination: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SessionSummaryResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    job_position_id: UUID
    status: str
    delivery_mode: str
    scheduled_at: Optional[str]
    started_at: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class SessionListResponse(BaseModel):
    items: list[SessionSummaryResponse]
    total: int
    page: int
    page_size: int


# ── Answer schemas ────────────────────────────────────────────

class SubmitAnswerRequest(BaseModel):
    question_id: UUID
    question_index: int = Field(ge=0)
    transcript: Optional[str] = Field(default=None, max_length=20_000)
    audio_s3_key: Optional[str] = None
    modality: str = Field(default="audio")  # audio | text | audio_text
    time_to_answer_seconds: Optional[int] = Field(default=None, ge=0)
    attempt_number: int = Field(default=1, ge=1)


class AnswerResponse(BaseModel):
    id: UUID
    session_id: UUID
    question_id: UUID
    question_index: int
    transcript: Optional[str]
    audio_s3_key: Optional[str]
    modality: str
    time_to_answer_seconds: Optional[int]
    is_final: bool
    attempt_number: int
    scoring_status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AnswerListResponse(BaseModel):
    items: list[AnswerResponse]
    total: int


# ── Next question schema ──────────────────────────────────────

class NextQuestionResponse(BaseModel):
    question_id: UUID
    question_index: int
    text: str
    question_type: str
    difficulty: str
    skill_tags: list[str]
    time_limit_seconds: int
    is_last: bool
