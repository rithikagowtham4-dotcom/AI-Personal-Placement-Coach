from sqlalchemy import Column, Integer, Float, String, Text
from backend.app.database.connection import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    email = Column(String(150), unique=True, nullable=False)

    password_hash = Column(String(255), nullable=True)

    degree = Column(String(100), nullable=False)

    branch = Column(String(150), nullable=False)

    year = Column(Integer, nullable=False)

    cgpa = Column(Float, nullable=False)

    skills = Column(Text, nullable=False)

    target_role = Column(String(100), nullable=False)

    target_company = Column(String(100), nullable=False)