import uuid
from typing import Optional

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class AssessmentScore(Base, TimestampMixin):
    """Scores computed for a single answer or for an entire session composite."""

    __tablename__ = "assessment_scores"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=generate_uuid
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("interview_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    answer_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("answers.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )  # NULL means this is a session-level composite score

    score_type: Mapped[str] = mapped_column(
        String(30), nullable=False
    )  # per_answer | composite | skill_gap

    # Core score dimensions (0.0 – 1.0)
    relevance_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    technical_accuracy_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    completeness_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    communication_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    composite_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    confidence: Mapped[Optional[float]] = mapped_column(nullable=True)

    # Skill-level breakdown
    skill_scores: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON

    # Attribution
    rubric_points_addressed: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    needs_human_review: Mapped[bool] = mapped_column(nullable=False, default=False)
    review_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Human review override
    override_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    override_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    override_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Model versioning
    model_version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    score_version: Mapped[int] = mapped_column(nullable=False, default=1)

    # Relationships
    session: Mapped["InterviewSession"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "InterviewSession", back_populates="scores"
    )
    answer: Mapped[Optional["Answer"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Answer", back_populates="score"
    )

    @property
    def effective_score(self) -> Optional[float]:
        """Returns override score if set, otherwise composite score."""
        return self.override_score if self.override_score is not None else self.composite_score

    def __repr__(self) -> str:
        return f"<AssessmentScore id={self.id} type={self.score_type} composite={self.composite_score}>"
