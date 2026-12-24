from sqlalchemy import Column, Integer, String, Text, ForeignKey
from backend.app.database.connection import Base


class PracticeQuestion(Base):
    __tablename__ = "practice_questions"

    id = Column(Integer, primary_key=True, index=True)

    skill = Column(
        String,
        nullable=False,
        index=True
    )

    question = Column(
        Text,
        nullable=False
    )

    question_type = Column(
        String,
        nullable=False,
        default="technical"
    )

    difficulty = Column(
        String,
        nullable=False,
        default="easy"
    )

    expected_answer = Column(
        Text,
        nullable=True
    )

    explanation = Column(
        Text,
        nullable=True
    )