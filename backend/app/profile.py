from pydantic import BaseModel
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database.connection import SessionLocal
from backend.app.models.student import Student


class StudentProfile(BaseModel):
    name: str
    email: str
    degree: str
    branch: str
    year: int
    cgpa: float
    skills: List[str]
    target_role: str
    target_company: str


router = APIRouter(
    prefix="/profile",
    tags=["Student Profile"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# CREATE PROFILE
@router.post("/")
def create_profile(
    profile: StudentProfile,
    db: Session = Depends(get_db)
):
    student = Student(
        name=profile.name,
        email=profile.email,
        degree=profile.degree,
        branch=profile.branch,
        year=profile.year,
        cgpa=profile.cgpa,
        skills=", ".join(profile.skills),
        target_role=profile.target_role,
        target_company=profile.target_company
    )

    db.add(student)
    db.commit()
    db.refresh(student)

    return {
        "message": "Student profile saved successfully",
        "student_id": student.id,
        "profile": profile
    }


# GET PROFILE
@router.get("/{student_id}")
def get_profile(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        return {
            "message": "Student profile not found"
        }

    return {
        "student_id": student.id,
        "name": student.name,
        "email": student.email,
        "degree": student.degree,
        "branch": student.branch,
        "year": student.year,
        "cgpa": student.cgpa,
        "skills": student.skills.split(", "),
        "target_role": student.target_role,
        "target_company": student.target_company
    }


# UPDATE PROFILE
@router.put("/{student_id}")
def update_profile(
    student_id: int,
    profile: StudentProfile,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        return {
            "message": "Student profile not found"
        }

    student.name = profile.name
    student.email = profile.email
    student.degree = profile.degree
    student.branch = profile.branch
    student.year = profile.year
    student.cgpa = profile.cgpa
    student.skills = ", ".join(profile.skills)
    student.target_role = profile.target_role
    student.target_company = profile.target_company

    db.commit()
    db.refresh(student)

    return {
        "message": "Student profile updated successfully",
        "student_id": student.id,
        "profile": profile
    }


# DELETE PROFILE
@router.delete("/{student_id}")
def delete_profile(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        return {
            "message": "Student profile not found"
        }

    db.delete(student)
    db.commit()

    return {
        "message": "Student profile deleted successfully",
        "student_id": student_id
    }