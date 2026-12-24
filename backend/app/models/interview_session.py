
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False,
        index=True
    )

    target_role = Column(String(100), nullable=False)

    interview_type = Column(
        String(30),
        nullable=False,
        default="technical"
    )

    status = Column(
        String(30),
        nullable=False,
        default="in_progress"
    )

    questions_json = Column(Text, nullable=False)

    current_question_index = Column(
        Integer,
        nullable=False,
        default=0
    )

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    completed_at = Column(DateTime, nullable=True)
