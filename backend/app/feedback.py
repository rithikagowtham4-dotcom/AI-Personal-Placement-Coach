from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.student import Student
from backend.app.models.user_feedback import UserFeedback
from backend.app.auth import get_current_student

router = APIRouter(prefix="/feedback", tags=["User Feedback"])


class FeedbackCreate(BaseModel):
    rating: int | None = Field(default=None, ge=1, le=5)
    category: str | None = None
    message: str | None = Field(default=None, max_length=1000)


@router.post("/", status_code=201)
def submit_feedback(
    payload: FeedbackCreate,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    allowed_categories = [
        "Bug",
        "Feature Request",
        "User Experience",
        "Other"
    ]

    category = payload.category or None
    message = (payload.message or "").strip() or None

    if category and category not in allowed_categories:
        raise HTTPException(
            status_code=400,
            detail="Invalid feedback category"
        )

    if not any([payload.rating, category, message]):
        raise HTTPException(
            status_code=400,
            detail="Please share a rating, category, or feedback."
        )

    feedback = UserFeedback(
        student_id=current_student.id,
        rating=payload.rating,
        category=category,
        message=message
    )

    try:
        db.add(feedback)
        db.commit()
        db.refresh(feedback)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save feedback"
        )

    return {
        "message": "Feedback submitted successfully",
        "feedback_id": feedback.id
    }
