from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


# ── Job position schemas ──────────────────────────────────────

class SkillRequirementIn(BaseModel):
    skill_name: str = Field(max_length=100)
    skill_category: str = Field(max_length=100)
    proficiency_level: str = Field(default="intermediate")
    is_mandatory: bool = True
    weight: float = Field(default=1.0, ge=0.0, le=10.0)


class CreateJobPositionRequest(BaseModel):
    title: str = Field(max_length=255)
    description: str
    department: Optional[str] = Field(default=None, max_length=100)
    session_duration_minutes: int = Field(default=45, ge=10, le=180)
    question_count: int = Field(default=8, ge=1, le=50)
    is_adaptive: bool = True
    proctoring_enabled: bool = True
    language_code: str = Field(default="en", max_length=10)
    scoring_weights: Optional[dict[str, float]] = None
    proctoring_config: Optional[dict[str, Any]] = None
    skill_requirements: list[SkillRequirementIn] = Field(default_factory=list)


class UpdateJobPositionRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    department: Optional[str] = Field(default=None, max_length=100)
    session_duration_minutes: Optional[int] = Field(default=None, ge=10, le=180)
    question_count: Optional[int] = Field(default=None, ge=1, le=50)
    is_adaptive: Optional[bool] = None
    proctoring_enabled: Optional[bool] = None
    is_active: Optional[bool] = None
    scoring_weights: Optional[dict[str, float]] = None
    proctoring_config: Optional[dict[str, Any]] = None


class SkillRequirementResponse(BaseModel):
    id: UUID
    skill_name: str
    skill_category: str
    proficiency_level: str
    is_mandatory: bool
    weight: float

    model_config = {"from_attributes": True}


class JobPositionResponse(BaseModel):
    id: UUID
    title: str
    description: str
    department: Optional[str]
    recruiter_id: UUID
    session_duration_minutes: int
    question_count: int
    is_adaptive: bool
    proctoring_enabled: bool
    language_code: str
    scoring_weights: dict
    proctoring_config: dict
    is_active: bool
    skill_requirements: list[SkillRequirementResponse]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class JobPositionListResponse(BaseModel):
    items: list[JobPositionResponse]
    total: int
    page: int
    page_size: int


# ── Question schemas ──────────────────────────────────────────

class CreateQuestionRequest(BaseModel):
    job_position_id: Optional[UUID] = None
    text: str = Field(min_length=10)
    language_code: str = Field(default="en", max_length=10)
    question_type: str  # technical | behavioral | situational | screening
    difficulty: str = Field(default="intermediate")
    skill_tags: list[str] = Field(default_factory=list)
    expected_key_points: list[str] = Field(default_factory=list)
    rubric_text: Optional[str] = None
    follow_up_triggers: list[str] = Field(default_factory=list)
    is_mandatory: bool = False


class UpdateQuestionRequest(BaseModel):
    text: Optional[str] = Field(default=None, min_length=10)
    difficulty: Optional[str] = None
    skill_tags: Optional[list[str]] = None
    expected_key_points: Optional[list[str]] = None
    rubric_text: Optional[str] = None
    is_mandatory: Optional[bool] = None
    is_approved: Optional[bool] = None


class QuestionResponse(BaseModel):
    id: UUID
    job_position_id: Optional[UUID]
    text: str
    language_code: str
    question_type: str
    difficulty: str
    skill_tags: list
    expected_key_points: list
    rubric_text: Optional[str]
    follow_up_triggers: list
    is_approved: bool
    is_mandatory: bool
    times_used: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class QuestionListResponse(BaseModel):
    items: list[QuestionResponse]
    total: int
    page: int
    page_size: int


# ── User management schemas ───────────────────────────────────

class UpdateUserRequest(BaseModel):
    is_active: Optional[bool] = None
    role: Optional[str] = None
    full_name: Optional[str] = Field(default=None, max_length=255)


class AdminUserResponse(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: str
    is_active: bool
    last_login_at: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class AdminUserListResponse(BaseModel):
    items: list[AdminUserResponse]
    total: int
    page: int
    page_size: int
