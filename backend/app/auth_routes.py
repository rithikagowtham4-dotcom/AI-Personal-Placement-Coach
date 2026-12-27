from fastapi import Response
from fastapi import Request
from backend.app.rate_limit import limiter
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.app.auth import (
    create_access_token,
    get_current_student,
    hash_password,
    verify_password
)
from backend.app.database.connection import get_db
from backend.app.models.student import Student
from backend.app.profile import profile_response


router = APIRouter(prefix="/auth", tags=["Authentication"])

DUMMY_HASH = hash_password("DummyPassword123456")


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=150)
    password: str = Field(min_length=1, max_length=128)


@router.post("/login")
@limiter.limit("10/15minutes")
def login(
    request: Request,
    response: Response,
    credentials: LoginRequest,
    db: Session = Depends(get_db)
):
    email = credentials.email.strip().lower()

    student = db.query(Student).filter(
        func.lower(Student.email) == email
    ).first()

    stored_hash = (
        student.password_hash
        if student and student.password_hash
        else DUMMY_HASH
    )

    valid_password = verify_password(
        credentials.password,
        stored_hash
    )

    if not student or not student.password_hash or not valid_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    return {
        "access_token": create_access_token(student.id),
        "token_type": "bearer",
        "student": profile_response(student)
    }


@router.get("/me")
def get_my_profile(
    current_student: Student = Depends(get_current_student)
):
    return profile_response(current_student)
