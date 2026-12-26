from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
import os
from uuid import uuid4

from backend.app.services.resume_parser import extract_text_from_pdf
from backend.app.services.skill_extractor import extract_skills
from backend.app.database.connection import SessionLocal
from backend.app.models.resume2 import Resume
from backend.app.models.student import Student
from backend.app.auth import get_current_student
from backend.app.models.skill import ResumeSkill


router = APIRouter(
    prefix="/resume",
    tags=["Resume"]
)


UPLOAD_DIR = "backend/app/uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)


# Database connection
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):

    # Check file type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF resumes are allowed"
        )

    student_id = current_student.id

    # Create file path
    file_path = os.path.join(
        UPLOAD_DIR,
        f"{student_id}_{uuid4().hex}.pdf"
    )

    # Save uploaded PDF
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)

    # Extract text from PDF
    try:
        extracted_text = extract_text_from_pdf(file_path)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Resume processing failed: {str(e)}"
        )

    # Extract skills
    skills = extract_skills(extracted_text)

    # Save resume in database
    resume = Resume(
        student_id=student_id,
        filename=file.filename,
        file_path=file_path,
        extracted_text=extracted_text
    )

    db.add(resume)
    db.commit()
    db.refresh(resume)

    # Save extracted skills
    for skill in skills:

        resume_skill = ResumeSkill(
            resume_id=resume.id,
            skill_name=skill
        )

        db.add(resume_skill)

    db.commit()

    return {
        "message": "Resume uploaded and saved successfully",
        "resume_id": resume.id,
        "student_id": student_id,
        "filename": file.filename,
        "text_length": len(extracted_text),
        "skills": skills
    }
@router.get("/{resume_id}")
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):

    # Find resume
    resume = db.query(Resume).filter(
        Resume.id == resume_id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    if resume.student_id != current_student.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot access another student's resume"
        )

    # Find skills belonging to this resume
    resume_skills = db.query(ResumeSkill).filter(
        ResumeSkill.resume_id == resume.id
    ).all()

    skills = [
        skill.skill_name
        for skill in resume_skills
    ]

    return {
        "resume_id": resume.id,
        "student_id": resume.student_id,
        "filename": resume.filename,
        "text_length": len(resume.extracted_text),
        "skills": skills
    }