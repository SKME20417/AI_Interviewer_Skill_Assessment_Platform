import uuid
from typing import Optional

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class Report(Base, TimestampMixin):
    """Generated assessment report for a completed interview session."""

    __tablename__ = "reports"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=generate_uuid
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("interview_sessions.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
        index=True,
    )

    # Status
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending"
    )  # pending | generating | ready | failed

    # Report narrative content (LLM-generated, post-processed)
    executive_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    skill_gap_analysis: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    behavior_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    proctoring_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recommendations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Storage — PDF is in S3, never served from application memory
    pdf_s3_key: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    # Human review
    is_human_reviewed: Mapped[bool] = mapped_column(nullable=False, default=False)
    reviewed_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Generation metadata
    model_version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    generation_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    session: Mapped["InterviewSession"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "InterviewSession", back_populates="report"
    )

    def __repr__(self) -> str:
        return f"<Report id={self.id} session_id={self.session_id} status={self.status}>"
