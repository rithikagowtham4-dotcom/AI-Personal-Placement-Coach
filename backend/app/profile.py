from fastapi import Response
from fastapi import Request
from backend.app.rate_limit import limiter
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.auth import hash_password, get_current_student
from backend.app.database.connection import SessionLocal
from backend.app.models.student import Student


class StudentProfile(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=150)
    degree: str = Field(min_length=1, max_length=100)
    branch: str = Field(min_length=1, max_length=150)
    year: int = Field(ge=1, le=5)
    cgpa: float = Field(ge=0, le=10)
    skills: List[str]
    target_role: str = Field(min_length=1, max_length=100)
    target_company: str = Field(min_length=1, max_length=100)



class StudentRegistration(StudentProfile):
    password: str = Field(min_length=12, max_length=128)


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


def get_student_or_404(db: Session, student_id: int):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found"
        )

    return student


def profile_response(student):
    return {
        "student_id": student.id,
        "name": student.name,
        "email": student.email,
        "degree": student.degree,
        "branch": student.branch,
        "year": student.year,
        "cgpa": student.cgpa,
        "skills": [
            skill.strip()
            for skill in student.skills.split(",")
            if skill.strip()
        ],
        "target_role": student.target_role,
        "target_company": student.target_company
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
@limiter.limit("5/hour")
def create_profile(
    request: Request,
    response: Response,
    profile: StudentRegistration,
    db: Session = Depends(get_db)
):
    email = profile.email.strip().lower()

    existing = db.query(Student).filter(
        func.lower(Student.email) == email
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A profile with this email already exists"
        )

    student = Student(
        name=profile.name.strip(),
        email=email,
        password_hash=hash_password(profile.password),
        degree=profile.degree.strip(),
        branch=profile.branch.strip(),
        year=profile.year,
        cgpa=profile.cgpa,
        skills=", ".join(
            skill.strip() for skill in profile.skills
            if skill.strip()
        ),
        target_role=profile.target_role.strip(),
        target_company=profile.target_company.strip()
    )

    try:
        db.add(student)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A profile with this email already exists"
        )

    db.refresh(student)

    return {
        "message": "Student profile saved successfully",
        "student_id": student.id,
        "profile": profile_response(student)
    }


@router.get("/{student_id}")
def get_profile(
    student_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    if current_student.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot access another student's profile"
        )

    student = get_student_or_404(db, student_id)
    return profile_response(student)


@router.put("/{student_id}")
def update_profile(
    student_id: int,
    profile: StudentProfile,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    if current_student.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot access another student's profile"
        )

    student = get_student_or_404(db, student_id)
    email = profile.email.strip().lower()

    existing = db.query(Student).filter(
        func.lower(Student.email) == email,
        Student.id != student_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A profile with this email already exists"
        )

    student.name = profile.name.strip()
    student.email = email
    student.degree = profile.degree.strip()
    student.branch = profile.branch.strip()
    student.year = profile.year
    student.cgpa = profile.cgpa
    student.skills = ", ".join(
        skill.strip() for skill in profile.skills
        if skill.strip()
    )
    student.target_role = profile.target_role.strip()
    student.target_company = profile.target_company.strip()

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A profile with this email already exists"
        )

    db.refresh(student)

    return {
        "message": "Student profile updated successfully",
        "student_id": student.id,
        "profile": profile_response(student)
    }


@router.delete("/{student_id}")
def delete_profile(
    student_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    if current_student.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot access another student's profile"
        )

    student = get_student_or_404(db, student_id)

    db.delete(student)
    db.commit()

    return {
        "message": "Student profile deleted successfully",
        "student_id": student_id
    }