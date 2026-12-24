from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    ForeignKey
)

from backend.app.database.connection import Base


class PracticeAttempt(Base):
    __tablename__ = "practice_attempts"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False,
        index=True
    )

    question_id = Column(
        Integer,
        ForeignKey("practice_questions.id"),
        nullable=False,
        index=True
    )

    # Role active when this attempt was submitted.
    # NULL is retained for older attempts whose role is unknown.
    target_role = Column(
        String(100),
        nullable=True,
        index=True
    )

    submitted_answer = Column(
        Text,
        nullable=False
    )

    score = Column(
        Float,
        nullable=False,
        default=0.0
    )

    feedback = Column(
        Text,
        nullable=True
    )