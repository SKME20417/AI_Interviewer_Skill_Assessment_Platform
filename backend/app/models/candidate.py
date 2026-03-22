import uuid
from typing import Optional

from sqlalchemy import JSON, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, SoftDeleteMixin, TimestampMixin, generate_uuid


class Candidate(Base, TimestampMixin, SoftDeleteMixin):
    """Candidate profile — linked to a User account."""

    __tablename__ = "candidates"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=generate_uuid
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False, index=True, unique=True
    )
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Resume — structured extracted data (not raw text)
    resume_s3_key: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    resume_parsed_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    resume_version: Mapped[int] = mapped_column(nullable=False, default=1)

    # Consent flags
    recording_consent: Mapped[bool] = mapped_column(nullable=False, default=False)
    training_data_consent: Mapped[bool] = mapped_column(nullable=False, default=False)

    # Relationships
    sessions: Mapped[list["InterviewSession"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "InterviewSession", back_populates="candidate", lazy="noload"
    )

    def __repr__(self) -> str:
        return f"<Candidate id={self.id} email={self.email}>"
