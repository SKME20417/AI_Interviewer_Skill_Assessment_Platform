import uuid
from typing import Optional

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class Answer(Base, TimestampMixin):
    """A candidate's answer to a single interview question."""

    __tablename__ = "answers"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=generate_uuid
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("interview_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("questions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    # Answer content
    transcript: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    audio_s3_key: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    modality: Mapped[str] = mapped_column(
        String(20), nullable=False, default="audio"
    )  # audio | text | audio_text
    question_index: Mapped[int] = mapped_column(Integer, nullable=False)  # 0-based position

    # Timing
    time_to_answer_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_final: Mapped[bool] = mapped_column(nullable=False, default=False)
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    # Audio analysis metadata (from ML workers)
    audio_features: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string
    emotion_scores: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON string

    # Scoring state
    scoring_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending"
    )  # pending | scoring | scored | failed | needs_review
    model_version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Relationships
    session: Mapped["InterviewSession"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "InterviewSession", back_populates="answers"
    )
    question: Mapped["Question"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Question", back_populates="answers"
    )
    score: Mapped[Optional["AssessmentScore"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "AssessmentScore", back_populates="answer", uselist=False
    )

    def __repr__(self) -> str:
        return f"<Answer id={self.id} session_id={self.session_id} q_index={self.question_index}>"
