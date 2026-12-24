from typing import List, Dict
from sqlalchemy.orm import Session

from backend.app.models.roadmap_progress import RoadmapProgress


def initialize_student_progress(
    db: Session,
    student_id: int,
    target_role: str,
    roadmap: List[Dict]
):
    for item in roadmap:
        skill = item["skill"]

        existing_record = db.query(RoadmapProgress).filter(
            RoadmapProgress.student_id == student_id,
            RoadmapProgress.target_role == target_role,
            RoadmapProgress.skill == skill
        ).first()

        if not existing_record:
            db.add(
                RoadmapProgress(
                    student_id=student_id,
                    target_role=target_role,
                    skill=skill,
                    status="not_started",
                    completion_percentage=0.0
                )
            )

    db.commit()


def get_student_progress(
    db: Session,
    student_id: int,
    target_role: str
) -> List[Dict]:

    records = db.query(RoadmapProgress).filter(
        RoadmapProgress.student_id == student_id,
        RoadmapProgress.target_role == target_role
    ).all()

    return [
        {
            "skill": record.skill,
            "status": record.status,
            "completion_percentage": record.completion_percentage
        }
        for record in records
    ]


def create_progress_record(
    db: Session,
    student_id: int,
    target_role: str,
    skill: str
):
    existing_record = db.query(RoadmapProgress).filter(
        RoadmapProgress.student_id == student_id,
        RoadmapProgress.target_role == target_role,
        RoadmapProgress.skill == skill
    ).first()

    if existing_record:
        return existing_record

    new_record = RoadmapProgress(
        student_id=student_id,
        target_role=target_role,
        skill=skill,
        status="not_started",
        completion_percentage=0.0
    )

    db.add(new_record)
    db.commit()
    db.refresh(new_record)

    return new_record


def update_skill_progress(
    db: Session,
    student_id: int,
    target_role: str,
    skill: str,
    status: str,
    completion_percentage: float
):
    record = db.query(RoadmapProgress).filter(
        RoadmapProgress.student_id == student_id,
        RoadmapProgress.target_role == target_role,
        RoadmapProgress.skill == skill
    ).first()

    if not record:
        return None

    completion_percentage = max(
        0,
        min(float(completion_percentage), 100)
    )

    if completion_percentage == 0:
        status = "not_started"
    elif completion_percentage >= 100:
        completion_percentage = 100
        status = "completed"
    else:
        status = "in_progress"

    record.status = status
    record.completion_percentage = completion_percentage

    db.commit()
    db.refresh(record)

    return record