
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    ForeignKey,
    DateTime
)
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("interview_sessions.id"),
        nullable=False,
        index=True
    )

    question_number = Column(Integer, nullable=False)

    question = Column(Text, nullable=False)

    expected_answer = Column(Text, nullable=True)

    submitted_answer = Column(Text, nullable=False)

    score = Column(Float, nullable=False, default=0.0)

    feedback = Column(Text, nullable=True)

    matched_keywords = Column(Text, nullable=True)

    missing_keywords = Column(Text, nullable=True)

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )
