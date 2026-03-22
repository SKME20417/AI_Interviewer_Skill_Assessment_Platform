import uuid
from typing import Optional

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, SoftDeleteMixin, TimestampMixin, generate_uuid


class Question(Base, TimestampMixin, SoftDeleteMixin):
    """Question in the question bank."""

    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=generate_uuid
    )
    job_position_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("job_positions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Question content
    text: Mapped[str] = mapped_column(Text, nullable=False)
    language_code: Mapped[str] = mapped_column(String(10), nullable=False, default="en")
    question_type: Mapped[str] = mapped_column(
        String(30), nullable=False
    )  # technical | behavioral | situational | screening
    difficulty: Mapped[str] = mapped_column(
        String(20), nullable=False, default="intermediate"
    )  # screening | easy | intermediate | hard | expert
    skill_tags: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    # Evaluation rubric
    expected_key_points: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    rubric_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    follow_up_triggers: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    # Admin flags
    is_approved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    times_used: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Relationships
    answers: Mapped[list["Answer"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Answer", back_populates="question", lazy="noload"
    )
    embedding: Mapped[Optional["QuestionEmbedding"]] = relationship(
        "QuestionEmbedding", back_populates="question", uselist=False
    )

    def __repr__(self) -> str:
        return f"<Question id={self.id} type={self.question_type} difficulty={self.difficulty}>"


class QuestionEmbedding(Base, TimestampMixin):
    """Stores the vector embedding for a question for semantic search."""

    __tablename__ = "question_embeddings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=generate_uuid
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    # Store as JSON array since pgvector extension may not always be available
    embedding: Mapped[list] = mapped_column(JSON, nullable=False)

    question: Mapped["Question"] = relationship("Question", back_populates="embedding")
