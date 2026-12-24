
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    DateTime,
    ForeignKey
)
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class ATSAnalysis(Base):
    __tablename__ = "ats_analyses"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(Integer, nullable=False, index=True)

    resume_id = Column(
        Integer,
        ForeignKey("resumes.id"),
        nullable=False,
        index=True
    )

    target_role = Column(String(150), nullable=False)

    job_description = Column(Text, nullable=True)

    overall_score = Column(Float, nullable=False)

    category_scores = Column(Text, nullable=False)

    matched_keywords = Column(Text, nullable=False)

    missing_keywords = Column(Text, nullable=False)

    issues = Column(Text, nullable=False)

    strengths = Column(Text, nullable=False)

    recommendations = Column(Text, nullable=False)

    ai_feedback = Column(Text, nullable=True)

    evaluation_method = Column(
        String(100),
        default="Hybrid ATS + Gemini AI"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
