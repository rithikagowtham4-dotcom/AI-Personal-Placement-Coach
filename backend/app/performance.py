
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.auth import require_student_owner
from backend.app.models.student import Student
from backend.app.models.practice_question import PracticeQuestion
from backend.app.models.practice_attempt import PracticeAttempt
from backend.app.services.role_skills import get_required_skills


router = APIRouter(
    prefix="/performance",
    tags=["Performance"]
)


@router.get("/{student_id}")
def get_student_performance(
    student_id: int,
    db: Session = Depends(get_db),
    current_student = Depends(require_student_owner)
):
    """
    Return practice performance for skills required by the
    student's currently selected target role.
    Practice attempts are isolated by target role.
    """

    # 1. Find student
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # 2. Get skills for the selected role only
    roadmap_skills = get_required_skills(student.target_role)

    if not roadmap_skills:
        raise HTTPException(
            status_code=400,
            detail=f"No skills configured for role: {student.target_role}"
        )

    performance = []

    # 3. Calculate performance skill by skill
    for skill in roadmap_skills:

        questions = db.query(PracticeQuestion).filter(
            PracticeQuestion.skill.ilike(skill)
        ).all()

        question_ids = [question.id for question in questions]

        if question_ids:
            attempts = db.query(PracticeAttempt).filter(
                PracticeAttempt.student_id == student_id,
                PracticeAttempt.target_role == student.target_role,
                PracticeAttempt.question_id.in_(question_ids)
            ).all()
        else:
            attempts = []

        total_questions = len(questions)

        questions_attempted = len({
            attempt.question_id for attempt in attempts
        })

        total_attempts = len(attempts)

        if total_attempts:
            average_score = round(
                sum(attempt.score for attempt in attempts)
                / total_attempts,
                2
            )

            best_score = round(
                max(attempt.score for attempt in attempts),
                2
            )
        else:
            average_score = 0.0
            best_score = 0.0

        # 4. Determine performance level
        if total_attempts == 0:
            performance_level = "Not Started"
        elif average_score >= 80:
            performance_level = "Strong"
        elif average_score >= 60:
            performance_level = "Moderate"
        else:
            performance_level = "Needs Improvement"

        performance.append({
            "skill": skill,
            "total_questions": total_questions,
            "questions_attempted": questions_attempted,
            "total_attempts": total_attempts,
            "average_score": average_score,
            "best_score": best_score,
            "performance_level": performance_level
        })

    # 5. Return role-specific performance report
    return {
        "student_id": student.id,
        "student_name": student.name,
        "target_role": student.target_role,
        "total_skills": len(roadmap_skills),
        "performance": performance
    }
