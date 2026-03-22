import uuid
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class InterviewSession(Base, TimestampMixin):
    """A single interview session between a candidate and the AI interviewer."""

    __tablename__ = "interview_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=generate_uuid
    )
    candidate_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    job_position_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("job_positions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    # Lifecycle state
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="scheduled", index=True
    )
    # scheduled | started | in_progress | completed | scoring | scored | report_pending | report_ready | reviewed | cancelled

    # Session config (snapshot at time of session creation)
    delivery_mode: Mapped[str] = mapped_column(
        String(30), nullable=False, default="live_ai"
    )  # live_ai | live_with_observer | async_video
    language_code: Mapped[str] = mapped_column(String(10), nullable=False, default="en")
    resume_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    # Scheduling
    scheduled_at: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    started_at: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    completed_at: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Video room
    video_room_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    video_provider: Mapped[str] = mapped_column(String(50), nullable=False, default="daily")
    recording_s3_key: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Quality metadata
    connection_quality_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    proctoring_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Termination
    termination_reason: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_candidate_initiated_termination: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    # Relationships
    candidate: Mapped["Candidate"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Candidate", back_populates="sessions"
    )
    job_position: Mapped["JobPosition"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "JobPosition", back_populates="sessions"
    )
    answers: Mapped[list["Answer"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Answer", back_populates="session", cascade="all, delete-orphan"
    )
    scores: Mapped[list["AssessmentScore"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "AssessmentScore", back_populates="session", cascade="all, delete-orphan"
    )
    proctoring_events: Mapped[list["ProctoringEvent"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "ProctoringEvent", back_populates="session", cascade="all, delete-orphan"
    )
    report: Mapped[Optional["Report"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Report", back_populates="session", uselist=False
    )

    def __repr__(self) -> str:
        return f"<InterviewSession id={self.id} status={self.status}>"
