
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.auth import require_student_owner
from backend.app.models.student import Student
from backend.app.models.resume2 import Resume
from backend.app.models.practice_attempt import PracticeAttempt
from backend.app.services.skill_extractor import extract_skills
from backend.app.services.skill_gap import calculate_skill_gap
from backend.app.skills import _assessment_progress
from backend.app.services.roadmap_generator import generate_roadmap


router = APIRouter(
    prefix="/readiness",
    tags=["Placement Readiness"]
)


def calculate_readiness_level(score: float) -> str:
    if score >= 80:
        return "Placement Ready"
    if score >= 60:
        return "Nearly Ready"
    if score >= 40:
        return "Developing"
    return "Needs Improvement"


@router.get("/{student_id}")
def get_placement_readiness(
    student_id: int,
    db: Session = Depends(get_db),
    current_student = Depends(require_student_owner)
):
    """
    Calculate role-specific placement readiness.

    Base component weights:
    Resume match: 30%
    Roadmap progress: 20%
    Practice performance: 50%

    Components without available data are excluded and
    the remaining weights are proportionally normalized.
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

    # 2. Find latest resume
    resume = db.query(Resume).filter(
        Resume.student_id == student_id
    ).order_by(
        Resume.id.desc()
    ).first()

    # 3. Calculate resume match, if available
    resume_skill_match = None
    resume_skills = []
    skill_gap = None

    if resume and resume.extracted_text:
        resume_skills = extract_skills(
            resume.extracted_text
        )

        skill_gap = calculate_skill_gap(
            resume_skills,
            student.target_role
        )

        resume_skill_match = float(
            skill_gap["skill_match_percentage"]
        )

    # 4. Calculate role-specific roadmap progress
    progress = []

    if skill_gap is not None:
        roadmap_data = generate_roadmap(
            skill_gap["prioritized_missing_skills"]
        )
        roadmap = roadmap_data["roadmap"]

        assessment = _assessment_progress(
            db,
            student_id,
            student.target_role,
            [item["skill"] for item in roadmap]
        )

        progress = list(assessment.values())

    total_skills = len(progress)

    roadmap_completion = None

    if total_skills > 0:
        roadmap_completion = round(
            sum(
                item["completion_percentage"]
                for item in progress
            ) / total_skills,
            2
        )

    # 5. Calculate role-specific practice performance
    attempts = db.query(PracticeAttempt).filter(
        PracticeAttempt.student_id == student_id,
        PracticeAttempt.target_role == student.target_role
    ).all()

    total_attempts = len(attempts)

    practice_average = None

    if total_attempts > 0:
        practice_average = round(
            sum(attempt.score for attempt in attempts)
            / total_attempts,
            2
        )

    # 6. Calculate readiness using available components
    base_weights = {
        "resume_skill_match": 30,
        "roadmap_completion": 20,
        "practice_average": 50
    }

    component_values = {
        "resume_skill_match": resume_skill_match,
        "roadmap_completion": roadmap_completion,
        "practice_average": practice_average
    }

    available_weight = sum(
        base_weights[name]
        for name, value in component_values.items()
        if value is not None
    )

    if available_weight == 0:
        readiness_score = 0.0
    else:
        readiness_score = sum(
            value * base_weights[name]
            for name, value in component_values.items()
            if value is not None
        ) / available_weight

    readiness_score = round(readiness_score, 2)

    # 7. Calculate effective weights
    effective_weights = {}

    for name, value in component_values.items():
        if value is not None and available_weight > 0:
            effective_weights[name] = round(
                base_weights[name] / available_weight * 100,
                2
            )
        else:
            effective_weights[name] = 0.0

    # 8. Determine readiness level
    readiness_level = calculate_readiness_level(
        readiness_score
    )

    # 9. Identify strengths and weaknesses
    strengths = []
    weaknesses = []

    labels = {
        "resume_skill_match": "Resume skill match",
        "roadmap_completion": "Learning roadmap progress",
        "practice_average": "Practice performance"
    }

    for name, value in component_values.items():

        if value is None:
            continue

        if value >= 70:
            strengths.append(
                f"Strong {labels[name].lower()}"
            )
        else:
            weaknesses.append(
                f"{labels[name]} needs improvement"
            )

    # 10. Generate recommendations
    recommendations = []

    if resume is None or resume_skill_match is None:
        recommendations.append(
            "Upload a resume to calculate your role-specific resume match."
        )
    elif resume_skill_match < 70:
        recommendations.append(
            "Learn missing role-specific skills and update your resume "
            "after gaining practical experience."
        )

    if roadmap_completion is None:
        recommendations.append(
            "Generate and initialize your learning roadmap."
        )
    elif roadmap_completion < 70:
        recommendations.append(
            "Continue your personalized roadmap and complete "
            "high-priority missing skills."
        )

    if practice_average is None:
        recommendations.append(
            "Start practicing technical questions for your target role."
        )
    elif practice_average < 70:
        recommendations.append(
            "Practice more technical questions and improve weak areas."
        )

    if not recommendations:
        recommendations.append(
            "Maintain your preparation and start mock interviews."
        )

    if not strengths:
        strengths.append(
            "Continue building skills and collecting measurable progress."
        )

    # 11. Return readiness report
    return {
        "student_id": student.id,
        "student_name": student.name,
        "target_role": student.target_role,
        "readiness_score": readiness_score,
        "readiness_level": readiness_level,

        "components": {
            "resume_skill_match": (
                round(resume_skill_match, 2)
                if resume_skill_match is not None else None
            ),
            "roadmap_completion": (
                round(roadmap_completion, 2)
                if roadmap_completion is not None else None
            ),
            "practice_average": (
                round(practice_average, 2)
                if practice_average is not None else None
            )
        },

        "weights": effective_weights,

        "base_weights": base_weights,

        "statistics": {
            "total_practice_attempts": total_attempts,
            "total_roadmap_skills": total_skills,
            "resume_available": resume is not None,
            "available_components": sum(
                value is not None
                for value in component_values.values()
            )
        },

        "strengths": strengths,
        "weaknesses": weaknesses,
        "recommendations": recommendations
    }
