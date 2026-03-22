from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ScoreResponse(BaseModel):
    id: UUID
    session_id: UUID
    answer_id: Optional[UUID]
    score_type: str  # per_answer | composite | skill_gap
    relevance_score: Optional[float]
    technical_accuracy_score: Optional[float]
    completeness_score: Optional[float]
    communication_score: Optional[float]
    composite_score: Optional[float]
    confidence: Optional[float]
    skill_scores: Optional[str]  # JSON
    rubric_points_addressed: Optional[str]  # JSON
    needs_human_review: bool
    review_reason: Optional[str]
    override_score: Optional[float]
    override_reason: Optional[str]
    override_by: Optional[str]
    model_version: Optional[str]
    score_version: int
    effective_score: Optional[float]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SessionScoresResponse(BaseModel):
    session_id: UUID
    scores: list[ScoreResponse]
    composite: Optional[ScoreResponse]


class ScoreOverrideRequest(BaseModel):
    override_score: float = Field(ge=0.0, le=1.0)
    override_reason: str = Field(min_length=10, max_length=1000)


class ProctoringEventResponse(BaseModel):
    id: UUID
    session_id: UUID
    event_type: str
    severity: str
    confidence: Optional[float]
    duration_seconds: Optional[float]
    frame_reference: Optional[str]
    is_reviewed: bool
    review_decision: Optional[str]
    reviewed_by: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
