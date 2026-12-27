from fastapi import Response
from fastapi import Request
from backend.app.rate_limit import limiter
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session

from backend.app.services.resume_parser import extract_text_from_pdf
from backend.app.services.skill_extractor import extract_skills
from backend.app.database.connection import get_db
from backend.app.models.resume2 import Resume
from backend.app.models.student import Student
from backend.app.auth import get_current_student
from backend.app.models.skill import ResumeSkill


router = APIRouter(prefix="/resume", tags=["Resume"])

MAX_FILE_SIZE = 5 * 1024 * 1024


@router.post("/upload")
@limiter.limit("5/hour")
async def upload_resume(
    request: Request,
    response: Response,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    try:
        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=400,
                detail="Only PDF resumes are allowed"
            )

        if not file.filename or len(file.filename) > 255:
            raise HTTPException(
                status_code=400,
                detail="Invalid filename"
            )

        with TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "resume.pdf"
            total_size = 0

            with file_path.open("wb") as buffer:
                while chunk := await file.read(1024 * 1024):
                    total_size += len(chunk)

                    if total_size > MAX_FILE_SIZE:
                        raise HTTPException(
                            status_code=413,
                            detail="Resume must be 5 MB or smaller"
                        )

                    buffer.write(chunk)

            if total_size == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty"
                )

            try:
                extracted_text = extract_text_from_pdf(str(file_path))
            except ValueError as exc:
                raise HTTPException(
                    status_code=400,
                    detail=str(exc)
                ) from exc

        skills = extract_skills(extracted_text)

        resume = Resume(
            student_id=current_student.id,
            filename=file.filename,
            file_path=None,
            extracted_text=extracted_text
        )

        db.add(resume)
        db.flush()

        for skill in skills:
            db.add(
                ResumeSkill(
                    resume_id=resume.id,
                    skill_name=skill
                )
            )

        db.commit()
        db.refresh(resume)

        return {
            "message": "Resume processed successfully",
            "resume_id": resume.id,
            "student_id": current_student.id,
            "filename": resume.filename,
            "text_length": len(extracted_text),
            "skills": skills
        }

    except Exception:
        db.rollback()
        raise

    finally:
        await file.close()


@router.get("/{resume_id}")
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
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

    resume_skills = db.query(ResumeSkill).filter(
        ResumeSkill.resume_id == resume.id
    ).all()

    return {
        "resume_id": resume.id,
        "student_id": resume.student_id,
        "filename": resume.filename,
        "text_length": len(resume.extracted_text),
        "skills": [skill.skill_name for skill in resume_skills]
    }
