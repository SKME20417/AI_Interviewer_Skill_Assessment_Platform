import uuid
from typing import Optional

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class ProctoringEvent(Base, TimestampMixin):
    """A single proctoring flag raised during an interview session."""

    __tablename__ = "proctoring_events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=generate_uuid
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("interview_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    event_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )
    # no_face_detected | multiple_faces | face_spoofing | gaze_away | audio_anomaly

    severity: Mapped[str] = mapped_column(
        String(20), nullable=False, default="warning"
    )  # info | warning | critical

    confidence: Mapped[Optional[float]] = mapped_column(nullable=True)
    duration_seconds: Mapped[Optional[float]] = mapped_column(nullable=True)
    frame_reference: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    metadata: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON

    # Review state
    is_reviewed: Mapped[bool] = mapped_column(nullable=False, default=False)
    review_decision: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True
    )  # confirmed | dismissed
    reviewed_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    session: Mapped["InterviewSession"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "InterviewSession", back_populates="proctoring_events"
    )

    def __repr__(self) -> str:
        return f"<ProctoringEvent id={self.id} type={self.event_type} severity={self.severity}>"
