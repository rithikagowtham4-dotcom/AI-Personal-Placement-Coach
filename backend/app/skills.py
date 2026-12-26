
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.student import Student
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

    progress_lookup = {
        item["skill"].lower(): item
        for item in progress
    }

    combined_roadmap = []

    for item in roadmap:
        skill = item["skill"]

        current_progress = progress_lookup.get(
            skill.lower(),
            {
                "status": "not_started",
                "completion_percentage": 0
            }
        )

        combined_item = {
            **item,
            "status": current_progress["status"],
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

    progress_lookup = {
        item["skill"].lower(): item
        for item in saved_progress
    }

    current_progress = []

    for roadmap_item in roadmap:
        skill_name = roadmap_item["skill"]

        saved_item = progress_lookup.get(
            skill_name.lower()
        )

        current_progress.append({
            "skill": skill_name,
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
    # Check student.
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Get latest resume.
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

    # Calculate current skill gap.
    resume_skills = extract_skills(
        resume.extracted_text
    )

    skill_gap = calculate_skill_gap(
        resume_skills,
        student.target_role
    )

    # Generate current roadmap.
    roadmap_data = generate_roadmap(
        skill_gap["prioritized_missing_skills"]
    )

    roadmap = roadmap_data["roadmap"]

    # Find requested skill in roadmap.
    roadmap_item = next(
        (
            item
            for item in roadmap
            if item["skill"].lower() == skill.lower()
        ),
        None
    )

    if not roadmap_item:
        raise HTTPException(
            status_code=404,
            detail="Skill not found in the student's roadmap"
        )

    # Check prerequisites using current role progress.
    
    # Check prerequisites using resume skills and roadmap progress.
    prerequisites = roadmap_item.get("prerequisites", [])

    if prerequisites:
        progress = get_student_progress(
            db,
            student_id,
            student.target_role
        )

        # Skills already demonstrated in the resume
        # count as satisfied prerequisites.
        resume_skill_set = {
            item.strip().casefold()
            for item in resume_skills
            if isinstance(item, str)
        }

        progress_lookup = {
            item["skill"].strip().casefold(): item
            for item in progress
        }

        incomplete_prerequisites = []

        for prerequisite in prerequisites:
            normalized = prerequisite.strip().casefold()

            # No need to relearn a skill already in the resume.
            if normalized in resume_skill_set:
                continue

            prerequisite_progress = progress_lookup.get(
                normalized
            )

            if (
                not prerequisite_progress
                or float(
                    prerequisite_progress["completion_percentage"]
                ) < 100
            ):
                incomplete_prerequisites.append(prerequisite)

        if incomplete_prerequisites:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": (
                        f"Cannot update {roadmap_item['skill']} "
                        "because its prerequisites are not completed."
                    ),
                    "skill": roadmap_item["skill"],
                    "required_prerequisites": prerequisites,
                    "incomplete_prerequisites": (
                        incomplete_prerequisites
                    )
                }
            )

    # Update progress for the current role only.
    record = update_skill_progress(
        db=db,
        student_id=student_id,
        target_role=student.target_role,
        skill=roadmap_item["skill"],
        status=progress_data.status,
        completion_percentage=(
            progress_data.completion_percentage
        )
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Skill progress record not found"
        )

    return {
        "student_id": student_id,
        "target_role": student.target_role,
        "skill": record.skill,
        "status": record.status,
        "completion_percentage": (
            record.completion_percentage
        )
    }
