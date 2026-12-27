from fastapi import Response
from fastapi import Request
from backend.app.rate_limit import limiter

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional

from backend.app.database.connection import get_db
from backend.app.auth import get_current_student, require_student_owner
from backend.app.models.practice_question import PracticeQuestion
from backend.app.models.practice_attempt import PracticeAttempt
from backend.app.models.student import Student
from backend.app.models.roadmap_progress import RoadmapProgress

from backend.app.services.answer_evaluator import evaluate_answer
from backend.app.services.roadmap_progress import update_skill_progress


router = APIRouter(prefix="/practice", tags=["Practice"])


# ---------------------------------------------------------
# REQUEST MODELS
# ---------------------------------------------------------

class PracticeQuestionCreate(BaseModel):
    skill: str = Field(min_length=1, max_length=100)
    question: str = Field(min_length=5)
    question_type: str = "technical"
    difficulty: str = Field(default="easy", pattern="^(easy|medium|hard)$")
    expected_answer: Optional[str] = None
    explanation: Optional[str] = None


class PracticeSubmit(BaseModel):
    question_id: int
    submitted_answer: str = Field(min_length=1)


# ---------------------------------------------------------
# COMMON HELPERS
# ---------------------------------------------------------

DIFFICULTY_WEIGHT = {
    "easy": 1.0,
    "medium": 1.5,
    "hard": 2.0
}


def question_public_data(question: PracticeQuestion):
    """
    Student-facing question data.
    Never expose expected answers before submission.
    """
    return {
        "id": question.id,
        "question_id": question.id,
        "skill": question.skill,
        "question": question.question,
        "question_type": question.question_type,
        "difficulty": question.difficulty
    }


def get_role_attempts(
    db: Session,
    student_id: int,
    target_role: str,
    question_ids: Optional[list[int]] = None
):
    """
    Return attempts belonging only to the student's active role.
    Legacy attempts with NULL target_role are intentionally excluded.
    """
    query = db.query(PracticeAttempt).filter(
        PracticeAttempt.student_id == student_id,
        PracticeAttempt.target_role == target_role
    )

    if question_ids is not None:
        if not question_ids:
            return []
        query = query.filter(
            PracticeAttempt.question_id.in_(question_ids)
        )

    return query.order_by(desc(PracticeAttempt.id)).all()


# ---------------------------------------------------------
# CREATE PRACTICE QUESTION
# ---------------------------------------------------------

@router.post("/questions")
def create_question(
    payload: PracticeQuestionCreate,
    db: Session = Depends(get_db)
):
    raise HTTPException(
        status_code=403,
        detail="Question creation is disabled."
    )

    skill = payload.skill.strip()
    question_text = payload.question.strip()

    if not skill or not question_text:
        raise HTTPException(
            status_code=400,
            detail="Skill and question cannot be empty."
        )

    question = PracticeQuestion(
        skill=skill,
        question=question_text,
        question_type=payload.question_type.strip(),
        difficulty=payload.difficulty.lower(),
        expected_answer=payload.expected_answer,
        explanation=payload.explanation
    )

    try:
        db.add(question)
        db.commit()
        db.refresh(question)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create practice question."
        )

    # This endpoint is intended for question creation/admin use.
    return {
        "message": "Practice question created successfully.",
        "id": question.id,
        "skill": question.skill,
        "question": question.question,
        "difficulty": question.difficulty,
        "expected_answer": question.expected_answer,
        "explanation": question.explanation
    }


# ---------------------------------------------------------
# GET ALL QUESTIONS
# ---------------------------------------------------------

@router.get("/questions")
def get_all_questions(
    skill: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_student = Depends(get_current_student)
):
    query = db.query(PracticeQuestion)

    if skill:
        query = query.filter(
            PracticeQuestion.skill.ilike(skill.strip())
        )

    if difficulty:
        normalized_difficulty = difficulty.lower().strip()

        if normalized_difficulty not in DIFFICULTY_WEIGHT:
            raise HTTPException(
                status_code=400,
                detail="Difficulty must be easy, medium, or hard."
            )

        query = query.filter(
            PracticeQuestion.difficulty == normalized_difficulty
        )

    questions = query.order_by(PracticeQuestion.id).limit(limit).all()

    return {
        "total": len(questions),
        "questions": [
            question_public_data(q) for q in questions
        ]
    }


# ---------------------------------------------------------
# GET QUESTIONS BY SKILL
# ---------------------------------------------------------

@router.get("/questions/{skill}")
def get_questions_by_skill(
    skill: str,
    db: Session = Depends(get_db),
    current_student = Depends(get_current_student)
):
    questions = (
        db.query(PracticeQuestion)
        .filter(PracticeQuestion.skill.ilike(skill.strip()))
        .order_by(PracticeQuestion.id)
        .all()
    )

    return {
        "skill": skill,
        "total": len(questions),
        "questions": [
            question_public_data(q) for q in questions
        ]
    }


# ---------------------------------------------------------
# UPDATE ROADMAP FROM PRACTICE PERFORMANCE
# ---------------------------------------------------------

def update_roadmap_from_practice(
    db: Session,
    student_id: int,
    target_role: str,
    skill: str
):
    questions = (
        db.query(PracticeQuestion)
        .filter(PracticeQuestion.skill.ilike(skill))
        .all()
    )

    if not questions:
        return {
            "updated": False,
            "reason": "No questions are available for this skill."
        }

    question_ids = [q.id for q in questions]

    attempts = get_role_attempts(
        db,
        student_id,
        target_role,
        question_ids
    )

    if not attempts:
        return {
            "updated": False,
            "reason": "No practice attempts found for this role."
        }

    average_score = sum(a.score for a in attempts) / len(attempts)

    attempted_question_ids = {
        a.question_id for a in attempts
    }

    total_weight = sum(
        DIFFICULTY_WEIGHT.get(q.difficulty.lower(), 1.0)
        for q in questions
    )

    attempted_weight = sum(
        DIFFICULTY_WEIGHT.get(q.difficulty.lower(), 1.0)
        for q in questions
        if q.id in attempted_question_ids
    )

    coverage_percentage = (
        attempted_weight / total_weight * 100
        if total_weight > 0 else 0
    )

    calculated_progress = (
        coverage_percentage * average_score / 100
    )

    # Reward consistent performance across question difficulty levels.
    if coverage_percentage >= 60 and average_score >= 70:
        calculated_progress = max(calculated_progress, 70)

    if coverage_percentage >= 80 and average_score >= 80:
        calculated_progress = max(calculated_progress, 85)

    if coverage_percentage >= 95 and average_score >= 85:
        calculated_progress = 100

    calculated_progress = round(
        max(0, min(100, calculated_progress)), 2
    )

    roadmap_record = (
        db.query(RoadmapProgress)
        .filter(
            RoadmapProgress.student_id == student_id,
            RoadmapProgress.target_role == target_role,
            RoadmapProgress.skill.ilike(skill)
        )
        .first()
    )

    if not roadmap_record:
        return {
            "updated": False,
            "reason": "This skill is not present in the selected role roadmap.",
            "coverage_percentage": round(coverage_percentage, 2),
            "average_score": round(average_score, 2)
        }

    if calculated_progress >= 100:
        status = "completed"
    elif calculated_progress > 0:
        status = "in_progress"
    else:
        status = "not_started"

    update_skill_progress(
        db,
        student_id,
        target_role,
        roadmap_record.skill,
        status,
        calculated_progress
    )

    return {
        "updated": True,
        "target_role": target_role,
        "skill": roadmap_record.skill,
        "status": status,
        "completion_percentage": calculated_progress,
        "coverage_percentage": round(coverage_percentage, 2),
        "average_score": round(average_score, 2)
    }


# ---------------------------------------------------------
# SUBMIT ANSWER AND EVALUATE
# ---------------------------------------------------------

@router.post("/submit")
@limiter.limit("10/hour")
def submit_answer(
    request: Request,
    response: Response,
    payload: PracticeSubmit,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    student = current_student

    question = (
        db.query(PracticeQuestion)
        .filter(PracticeQuestion.id == payload.question_id)
        .first()
    )

    if not question:
        raise HTTPException(
            status_code=404,
            detail="Practice question not found."
        )

    if not payload.submitted_answer.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter an answer before submitting."
        )

    if not question.expected_answer:
        raise HTTPException(
            status_code=400,
            detail="An expected answer has not been configured for this question."
        )

    evaluation = evaluate_answer(
        payload.submitted_answer.strip(),
        question.expected_answer,
        question=question.question,
        skill=question.skill
    )

    score = float(evaluation.get("score", 0))
    score = max(0, min(100, score))

    feedback = evaluation.get(
        "feedback",
        "Answer evaluated."
    )

    attempt = PracticeAttempt(
        student_id=student.id,
        question_id=question.id,
        target_role=student.target_role,
        submitted_answer=payload.submitted_answer.strip(),
        score=score,
        feedback=feedback
    )

    try:
        db.add(attempt)
        db.commit()
        db.refresh(attempt)

        roadmap_update = update_roadmap_from_practice(
            db,
            student.id,
            student.target_role,
            question.skill
        )

        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save practice attempt or update roadmap."
        )

    return {
        "message": "Answer submitted successfully.",
        "attempt_id": attempt.id,
        "student_id": student.id,
        "target_role": student.target_role,
        "question_id": question.id,
        "skill": question.skill,
        "difficulty": question.difficulty,
        "submitted_answer": attempt.submitted_answer,
        "score": score,
        "feedback": feedback,
        "matched_keywords": evaluation.get("matched_keywords", []),
        "missing_keywords": evaluation.get("missing_keywords", []),
        "strengths": evaluation.get("strengths", []),
        "improvements": evaluation.get("improvements", []),
        "suggested_answer": evaluation.get("suggested_answer", ""),
        "evaluation_method": evaluation.get("evaluation_method", ""),

        # Answer is revealed only after submission.
        "expected_answer": question.expected_answer,
        "explanation": question.explanation,

        "roadmap_update": roadmap_update
    }


# ---------------------------------------------------------
# PRACTICE HISTORY - ROLE SPECIFIC
# ---------------------------------------------------------

@router.get("/history/{student_id}")
def get_practice_history(
    student_id: int,
    db: Session = Depends(get_db),
    current_student = Depends(require_student_owner)
):
    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    attempts = get_role_attempts(
        db,
        student_id,
        student.target_role
    )

    history = []

    for attempt in attempts:
        question = (
            db.query(PracticeQuestion)
            .filter(PracticeQuestion.id == attempt.question_id)
            .first()
        )

        history.append({
            "attempt_id": attempt.id,
            "question_id": attempt.question_id,
            "target_role": attempt.target_role,
            "question": question.question if question else None,
            "skill": question.skill if question else None,
            "difficulty": question.difficulty if question else None,
            "submitted_answer": attempt.submitted_answer,
            "score": attempt.score,
            "feedback": attempt.feedback
        })

    return {
        "student_id": student_id,
        "student_name": student.name,
        "target_role": student.target_role,
        "total_attempts": len(history),
        "history": history
    }


# ---------------------------------------------------------
# SKILL-WISE PRACTICE PERFORMANCE
# ---------------------------------------------------------

@router.get("/performance/{student_id}/{skill}")
def get_skill_performance(
    student_id: int,
    skill: str,
    db: Session = Depends(get_db),
    current_student = Depends(require_student_owner)
):
    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    questions = (
        db.query(PracticeQuestion)
        .filter(PracticeQuestion.skill.ilike(skill.strip()))
        .all()
    )

    question_ids = [q.id for q in questions]

    attempts = get_role_attempts(
        db,
        student_id,
        student.target_role,
        question_ids
    )

    unique_questions_attempted = len({
        a.question_id for a in attempts
    })

    average_score = (
        sum(a.score for a in attempts) / len(attempts)
        if attempts else 0
    )

    best_score = max(
        (a.score for a in attempts),
        default=0
    )

    if not attempts:
        level = "Not Started"
    elif average_score >= 80:
        level = "Strong"
    elif average_score >= 60:
        level = "Moderate"
    else:
        level = "Needs Improvement"

    return {
        "student_id": student_id,
        "target_role": student.target_role,
        "skill": skill,
        "total_available_questions": len(questions),
        "unique_questions_attempted": unique_questions_attempted,
        "total_attempts": len(attempts),
        "average_score": round(average_score, 2),
        "best_score": round(best_score, 2),
        "level": level
    }


# ---------------------------------------------------------
# ADAPTIVE NEXT QUESTION
# ---------------------------------------------------------

@router.get("/next/{student_id}/{skill}")
def get_next_question(
    student_id: int,
    skill: str,
    db: Session = Depends(get_db),
    current_student = Depends(require_student_owner)
):
    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    questions = (
        db.query(PracticeQuestion)
        .filter(PracticeQuestion.skill.ilike(skill.strip()))
        .order_by(PracticeQuestion.id)
        .all()
    )

    if not questions:
        raise HTTPException(
            status_code=404,
            detail=f"No practice questions found for skill: {skill}"
        )

    question_ids = [q.id for q in questions]

    attempts = get_role_attempts(
        db,
        student_id,
        student.target_role,
        question_ids
    )

    # Use the most recent three attempts for adaptive difficulty.
    recent_attempts = attempts[:3]

    if not recent_attempts:
        desired_difficulty = "easy"
    else:
        recent_average = (
            sum(a.score for a in recent_attempts)
            / len(recent_attempts)
        )

        if recent_average < 40:
            desired_difficulty = "easy"
        elif recent_average <= 70:
            desired_difficulty = "medium"
        else:
            desired_difficulty = "hard"

    attempted_ids = {
        a.question_id for a in attempts
    }

    unanswered = [
        q for q in questions
        if q.id not in attempted_ids
    ]

    difficulty_order = {
        "easy": ["easy", "medium", "hard"],
        "medium": ["medium", "easy", "hard"],
        "hard": ["hard", "medium", "easy"]
    }

    candidates = unanswered if unanswered else questions

    selected_question = None

    for difficulty in difficulty_order[desired_difficulty]:
        selected_question = next(
            (
                q for q in candidates
                if q.difficulty.lower() == difficulty
            ),
            None
        )

        if selected_question:
            break

    if not selected_question:
        selected_question = candidates[0]

    return {
        "student_id": student_id,
        "target_role": student.target_role,
        "skill": selected_question.skill,
        "question": selected_question.question,
        "question_id": selected_question.id,
        "id": selected_question.id,
        "question_type": selected_question.question_type,
        "difficulty": selected_question.difficulty,
        "recommended_difficulty": desired_difficulty,
        "adaptive": True,
        "previous_attempts": len(attempts),
        "is_repeat": selected_question.id in attempted_ids

        # expected_answer and explanation are deliberately excluded.
    }
