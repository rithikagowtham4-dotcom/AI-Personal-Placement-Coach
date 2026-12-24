from sqlalchemy import Column, Integer, String, Float, ForeignKey
from backend.app.database.connection import Base


class RoadmapProgress(Base):
    __tablename__ = "roadmap_progress"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    target_role = Column(
        String(100),
        nullable=False,
        default="AI/ML Engineer"
    )

    skill = Column(String, nullable=False)

    status = Column(
        String,
        default="not_started",
        nullable=False
    )

    completion_percentage = Column(
        Float,
        default=0.0,
        nullable=False
    )