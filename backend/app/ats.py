from fastapi import Response
from fastapi import Request
from backend.app.rate_limit import limiter

import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database.connection import SessionLocal
from backend.app.auth import get_current_student, require_student_owner
from backend.app.models.resume2 import Resume
from backend.app.models.ats_analysis import ATSAnalysis
from backend.app.services.ats_analyzer import analyze_resume


router = APIRouter(prefix="/ats", tags=["ATS Resume Analysis"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class ATSAnalyzeRequest(BaseModel):
    target_role: str = Field(min_length=2, max_length=150)
    job_description: Optional[str] = Field(
        default=None,
        max_length=12000
    )


def serialize_report(report: ATSAnalysis) -> dict:
    """Convert database JSON strings into normal response objects."""

    return {
        "analysis_id": report.id,
        "student_id": report.student_id,
        "resume_id": report.resume_id,
        "target_role": report.target_role,
        "job_description": report.job_description,
        "overall_score": report.overall_score,
        "category_scores": json.loads(report.category_scores),
        "matched_keywords": json.loads(report.matched_keywords),
        "missing_keywords": json.loads(report.missing_keywords),
        "issues": json.loads(report.issues),
        "strengths": json.loads(report.strengths),
        "recommendations": json.loads(report.recommendations),
        "ai_feedback": report.ai_feedback,
        "evaluation_method": report.evaluation_method,
        "created_at": report.created_at,
    }


@router.post("/analyze/{resume_id}")
@limiter.limit("5/hour")
def analyze_resume_endpoint(
    request: Request,
    response: Response,
    resume_id: int,
    payload: ATSAnalyzeRequest,
    db: Session = Depends(get_db),
    current_student = Depends(get_current_student),
):
    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id,
            Resume.student_id == current_student.id
        )
        .first()
    )

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found."
        )

    if not resume.extracted_text or not resume.extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found in this resume."
        )

    try:
        result = analyze_resume(
            resume_text=resume.extracted_text,
            target_role=payload.target_role,
            job_description=payload.job_description or "",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    analysis = ATSAnalysis(
        student_id=resume.student_id,
        resume_id=resume.id,
        target_role=result["target_role"],
        job_description=payload.job_description,
        overall_score=result["overall_score"],
        category_scores=json.dumps(result["category_scores"]),
        matched_keywords=json.dumps(result["matched_keywords"]),
        missing_keywords=json.dumps(result["missing_keywords"]),
        issues=json.dumps(result["issues"]),
        strengths=json.dumps(result["strengths"]),
        recommendations=json.dumps(result["recommendations"]),
        ai_feedback=result["ai_feedback"],
        evaluation_method=result["evaluation_method"],
    )

    try:
        db.add(analysis)
        db.commit()
        db.refresh(analysis)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save the ATS analysis report."
        )

    return {
        "message": "ATS analysis completed successfully.",
        **serialize_report(analysis),
        "ai_model": result["ai_model"],
        "job_description_provided": result["job_description_provided"],
        "score_limitation": result["score_limitation"],
    }


@router.get("/history/{student_id}")
def get_ats_history(
    student_id: int,
    db: Session = Depends(get_db),
    current_student = Depends(require_student_owner),
):
    reports = (
        db.query(ATSAnalysis)
        .filter(ATSAnalysis.student_id == student_id)
        .order_by(ATSAnalysis.created_at.desc())
        .all()
    )

    return {
        "student_id": student_id,
        "total_reports": len(reports),
        "reports": [
            {
                "analysis_id": report.id,
                "resume_id": report.resume_id,
                "target_role": report.target_role,
                "overall_score": report.overall_score,
                "created_at": report.created_at,
            }
            for report in reports
        ],
    }


@router.get("/report/{analysis_id}")
def get_ats_report(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_student = Depends(get_current_student),
):
    report = (
        db.query(ATSAnalysis)
        .filter(
            ATSAnalysis.id == analysis_id,
            ATSAnalysis.student_id == current_student.id
        )
        .first()
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="ATS report not found."
        )

    return serialize_report(report)
