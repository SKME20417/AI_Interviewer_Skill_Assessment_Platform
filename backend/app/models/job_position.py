import uuid
from typing import Optional

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, SoftDeleteMixin, TimestampMixin, generate_uuid


class JobPosition(Base, TimestampMixin, SoftDeleteMixin):
    """Job position that candidates are interviewed for."""

    __tablename__ = "job_positions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=generate_uuid
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    department: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    recruiter_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False, index=True
    )

    # Interview config
    session_duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=45)
    question_count: Mapped[int] = mapped_column(Integer, nullable=False, default=8)
    is_adaptive: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    proctoring_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    language_code: Mapped[str] = mapped_column(String(10), nullable=False, default="en")

    # Scoring weights (sum must equal 1.0)
    scoring_weights: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        default=lambda: {
            "technical_accuracy": 0.35,
            "relevance": 0.30,
            "completeness": 0.20,
            "communication": 0.15,
        },
    )

    # Proctoring thresholds
    proctoring_config: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        default=lambda: {
            "no_face_threshold_seconds": 10,
            "multi_face_flag": True,
            "gaze_away_threshold_seconds": 30,
            "liveness_score_minimum": 0.7,
        },
    )

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Relationships
    skill_requirements: Mapped[list["SkillRequirement"]] = relationship(
        "SkillRequirement", back_populates="job_position", cascade="all, delete-orphan"
    )
    sessions: Mapped[list["InterviewSession"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "InterviewSession", back_populates="job_position", lazy="noload"
    )

    def __repr__(self) -> str:
        return f"<JobPosition id={self.id} title={self.title}>"


class SkillRequirement(Base, TimestampMixin):
    """Skill required for a job position with proficiency level."""

    __tablename__ = "skill_requirements"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=generate_uuid
    )
    job_position_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("job_positions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    skill_name: Mapped[str] = mapped_column(String(100), nullable=False)
    skill_category: Mapped[str] = mapped_column(String(100), nullable=False)
    proficiency_level: Mapped[str] = mapped_column(
        String(20), nullable=False, default="intermediate"
    )  # beginner | intermediate | advanced | expert
    is_mandatory: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    weight: Mapped[float] = mapped_column(nullable=False, default=1.0)

    job_position: Mapped["JobPosition"] = relationship(
        "JobPosition", back_populates="skill_requirements"
    )
