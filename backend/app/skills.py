
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.student import Student
from backend.app.models.practice_attempt import PracticeAttempt
from backend.app.models.practice_question import PracticeQuestion

from backend.app.auth import require_student_owner
from backend.app.models.resume2 import Resume

from backend.app.services.skill_extractor import extract_skills
from backend.app.services.role_skills import get_required_skills
from backend.app.services.skill_gap import calculate_skill_gap
from backend.app.services.roadmap_generator import generate_roadmap

from backend.app.services.roadmap_progress import (
    get_student_progress,
    initialize_student_progress,
    update_skill_progress
)



def _assessment_progress(db, student_id, target_role, skills):
    """
    Calculate roadmap progress from distinct assessed questions.
    Repeated attempts use the latest answer only.
    """
    rows = (
        db.query(
            PracticeAttempt.question_id,
            PracticeAttempt.score,
            PracticeQuestion.skill,
            PracticeQuestion.question
        )
        .join(
            PracticeQuestion,
            PracticeQuestion.id == PracticeAttempt.question_id
        )
        .filter(
            PracticeAttempt.student_id == student_id,
            func.lower(func.trim(PracticeAttempt.target_role))
            == target_role.strip().lower()
        )
        .order_by(PracticeAttempt.id.desc())
        .all()
    )

    grouped = {}
    seen = set()

    for question_id, score, skill, question in rows:
        if not skill or not question:
            continue

        skill_key = skill.strip().casefold()
        question_key = question.strip().casefold()
        unique_key = (skill_key, question_key)

        if unique_key in seen:
            continue

        seen.add(unique_key)

        safe_score = max(0.0, min(100.0, float(score or 0)))
        grouped.setdefault(skill_key, []).append(safe_score)

    results = {}

    for skill in skills:
        key = skill.strip().casefold()
        scores = grouped.get(key, [])
        count = len(scores)

        average = round(sum(scores) / count, 2) if count else 0.0

        # Five distinct questions represent full assessment coverage.
        # Accuracy reduces the earned percentage.
        percentage = round(
            min(count, 5) * 20 * average / 100,
            2
        )

        if count == 0:
            status = "not_started"
        elif percentage == 100:
            status = "completed"
        else:
            status = "in_progress"

        results[key] = {
            "skill": skill,
            "status": status,
            "completion_percentage": percentage,
            "distinct_questions": count,
            "average_assessment_score": round(average, 2),
            "tracking_source": "assessment"
        }

    return results


router = APIRouter(
    prefix="/skills",
    tags=["Skills"]
)


# ============================================================
# REQUEST MODEL
# ============================================================

class SkillProgressUpdate(BaseModel):
    status: str = Field(
        ...,
        pattern="^(not_started|in_progress|completed)$"
    )

    completion_percentage: float = Field(
        ge=0,
        le=100
    )


# ============================================================
# 1. SKILL GAP
# ============================================================

@router.get("/gap/{student_id}")
def get_skill_gap(
    student_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(require_student_owner)
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    resume = db.query(Resume).filter(
        Resume.student_id == student_id
    ).order_by(
        Resume.id.desc()
    ).first()

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    resume_skills = extract_skills(
        resume.extracted_text
    )

    required_skills = get_required_skills(
        student.target_role
    )

    skill_gap = calculate_skill_gap(
        resume_skills,
        student.target_role
    )

    return {
        "student_id": student.id,
        "student_name": student.name,
        "target_role": student.target_role,
        "resume_id": resume.id,
        "resume_skills": resume_skills,
        "required_skills": required_skills,
        "matched_skills": skill_gap["matched_skills"],
        "missing_skills": skill_gap["missing_skills"],
        "prioritized_missing_skills": skill_gap[
            "prioritized_missing_skills"
        ],
        "match_percentage": skill_gap[
            "skill_match_percentage"
        ],
        "gap_percentage": skill_gap[
            "skill_gap_percentage"
        ]
    }


# ============================================================
# 2. PERSONALIZED ROADMAP
# ============================================================

@router.get("/roadmap/{student_id}")
def get_roadmap(
    student_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(require_student_owner)
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    resume = db.query(Resume).filter(
        Resume.student_id == student_id
    ).order_by(
        Resume.id.desc()
    ).first()

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    resume_skills = extract_skills(
        resume.extracted_text
    )

    skill_gap = calculate_skill_gap(
        resume_skills,
        student.target_role
    )

    roadmap_data = generate_roadmap(
        skill_gap["prioritized_missing_skills"]
    )

    roadmap = roadmap_data["roadmap"]

    total_estimated_days = roadmap_data[
        "total_estimated_days"
    ]

    # Initialize progress for this specific role.
    initialize_student_progress(
        db,
        student_id,
        student.target_role,
        roadmap
    )

    # Retrieve progress only for this role.
    progress = get_student_progress(
        db,
        student_id,
        student.target_role
    )

    progress_lookup = _assessment_progress(
        db,
        student_id,
        student.target_role,
        [item["skill"] for item in roadmap]
    )

    combined_roadmap = []

    for item in roadmap:
        skill = item["skill"]

        current_progress = progress_lookup.get(
            skill.strip().casefold(),
            {
                "status": "not_started",
                "completion_percentage": 0
            }
        )

        combined_item = {
            **item,
            "status": current_progress["status"],
            "distinct_questions": current_progress.get("distinct_questions", 0),
            "average_assessment_score": current_progress.get("average_assessment_score", 0),
            "tracking_source": "assessment",
            "completion_percentage": current_progress[
                "completion_percentage"
            ]
        }

        combined_roadmap.append(combined_item)

    total_skills = len(combined_roadmap)

    completed_skills = sum(
        1
        for item in combined_roadmap
        if item["status"] == "completed"
    )

    total_completion = sum(
        item["completion_percentage"]
        for item in combined_roadmap
    )

    completion_percentage = (
        total_completion / total_skills
        if total_skills > 0
        else 0
    )

    return {
        "student_id": student.id,
        "student_name": student.name,
        "target_role": student.target_role,
        "resume_id": resume.id,
        "total_estimated_days": total_estimated_days,
        "completed_skills": completed_skills,
        "total_skills": total_skills,
        "completion_percentage": round(
            completion_percentage,
            2
        ),
        "roadmap": combined_roadmap
    }


# ============================================================
# 3. GET ACTUAL PROGRESS
# ============================================================

@router.get("/progress/{student_id}")
def get_progress(
    student_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(require_student_owner)
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    resume = db.query(Resume).filter(
        Resume.student_id == student_id
    ).order_by(
        Resume.id.desc()
    ).first()

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    resume_skills = extract_skills(
        resume.extracted_text
    )

    skill_gap = calculate_skill_gap(
        resume_skills,
        student.target_role
    )

    roadmap_data = generate_roadmap(
        skill_gap["prioritized_missing_skills"]
    )

    roadmap = roadmap_data["roadmap"]

    # Initialize progress for the current role.
    initialize_student_progress(
        db,
        student_id,
        student.target_role,
        roadmap
    )

    # Retrieve progress for the current role only.
    saved_progress = get_student_progress(
        db,
        student_id,
        student.target_role
    )

    progress_lookup = _assessment_progress(
        db,
        student_id,
        student.target_role,
        [item["skill"] for item in roadmap]
    )

    current_progress = []

    for roadmap_item in roadmap:
        skill_name = roadmap_item["skill"]

        saved_item = progress_lookup.get(
            skill_name.strip().casefold()
        )

        current_progress.append({
            "skill": skill_name,
            "distinct_questions": saved_item.get("distinct_questions", 0) if saved_item else 0,
            "average_assessment_score": saved_item.get("average_assessment_score", 0) if saved_item else 0,
            "tracking_source": "assessment",
            "status": (
                saved_item["status"]
                if saved_item
                else "not_started"
            ),
            "completion_percentage": (
                saved_item["completion_percentage"]
                if saved_item
                else 0
            )
        })

    total_skills = len(current_progress)

    completed_skills = sum(
        1
        for item in current_progress
        if item["status"] == "completed"
    )

    total_completion = sum(
        item["completion_percentage"]
        for item in current_progress
    )

    completion_percentage = (
        total_completion / total_skills
        if total_skills > 0
        else 0
    )

    return {
        "student_id": student.id,
        "student_name": student.name,
        "target_role": student.target_role,
        "completed_skills": completed_skills,
        "total_skills": total_skills,
        "completion_percentage": round(
            completion_percentage,
            2
        ),
        "progress": current_progress
    }


# ============================================================
# 4. UPDATE SKILL PROGRESS
# ============================================================

@router.patch("/progress/{student_id}/{skill}")
def update_progress(
    student_id: int,
    skill: str,
    progress_data: SkillProgressUpdate,
    db: Session = Depends(get_db),
    current_student: Student = Depends(require_student_owner)
):
    raise HTTPException(
        status_code=410,
        detail=(
            "Manual progress updates are disabled. "
            "Complete practice assessments to earn progress."
        )
    )
