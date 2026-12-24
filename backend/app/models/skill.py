from sqlalchemy import Column, Integer, String, ForeignKey
from backend.app.database.connection import Base


class ResumeSkill(Base):
    __tablename__ = "resume_skills"

    id = Column(Integer, primary_key=True, index=True)

    resume_id = Column(Integer, nullable=False)

    skill_name = Column(String(100), nullable=False)