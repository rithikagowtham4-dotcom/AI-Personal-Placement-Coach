from fastapi import Response
from fastapi import Request
from backend.app.rate_limit import limiter

import json
import random
from datetime import datetime
from math import ceil
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.auth import get_current_student, require_student_owner
from backend.app.models.student import Student
from backend.app.models.practice_question import PracticeQuestion
from backend.app.models.interview_session import InterviewSession
from backend.app.models.interview_answer import InterviewAnswer

from backend.app.services.role_skills import get_required_skills
from backend.app.services.answer_evaluator import evaluate_answer


router = APIRouter(
    prefix="/interviews",
    tags=["Mock Interviews"]
)


HR_QUESTIONS = [
    {
        "question": "Tell me about yourself.",
        "expected_answer": "Introduce your education, technical skills, projects, internship experience, achievements, career interests and strengths.",
        "skill": "Communication",
        "question_type": "hr",
        "difficulty": "easy"
    },
    {
        "question": "Why should we hire you?",
        "expected_answer": "Explain your relevant technical skills, problem solving ability, practical projects, willingness to learn, teamwork and contribution to the company.",
        "skill": "Communication",
        "question_type": "hr",
        "difficulty": "medium"
    },
    {
        "question": "What are your strengths and weaknesses?",
        "expected_answer": "Describe relevant strengths such as problem solving, communication, adaptability and teamwork. Mention a genuine weakness and explain how you are improving it.",
        "skill": "Communication",
        "question_type": "hr",
        "difficulty": "medium"
    },
    {
        "question": "Describe a challenging project you worked on.",
        "expected_answer": "Explain the project objective, technical challenge, your individual contribution, approach, tools used and final outcome.",
        "skill": "Project Discussion",
        "question_type": "hr",
        "difficulty": "medium"
    },
    {
        "question": "Where do you see yourself in five years?",
        "expected_answer": "Discuss professional growth, technical expertise, continuous learning, increasing responsibilities and contribution to the organization.",
        "skill": "Career Goals",
        "question_type": "hr",
        "difficulty": "medium"
    },
    {
        "question": "How do you handle pressure and deadlines?",
        "expected_answer": "Explain prioritization, planning, time management, breaking tasks into smaller steps, communication and maintaining quality under pressure.",
        "skill": "Problem Solving",
        "question_type": "hr",
        "difficulty": "medium"
    },
    {
        "question": "Describe a situation where you worked in a team.",
        "expected_answer": "Explain the team objective, your responsibility, communication, collaboration, conflict resolution and the team's result.",
        "skill": "Teamwork",
        "question_type": "hr",
        "difficulty": "medium"
    },
    {
        "question": "Why do you want to join our company?",
        "expected_answer": "Discuss the company's work, products, technology, culture, learning opportunities and how your skills and career goals align with the organization.",
        "skill": "Company Awareness",
        "question_type": "hr",
        "difficulty": "medium"
    }
]


class InterviewStart(BaseModel):
    interview_type: Literal["technical", "hr", "mixed"] = "technical"
    question_count: int = Field(default=5, ge=1, le=15)


class InterviewAnswerSubmit(BaseModel):
    session_id: int
    submitted_answer: str = Field(min_length=1, max_length=10000)


def get_session_or_404(db: Session, session_id: int, student_id: int):
    session = (
        db.query(InterviewSession)
        .filter(
            InterviewSession.id == session_id,
            InterviewSession.student_id == student_id
        )
        .first()
    )

    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    return session


def get_session_questions(session: InterviewSession):
    try:
        return json.loads(session.questions_json)
    except (TypeError, json.JSONDecodeError):
        raise HTTPException(
            status_code=500,
            detail="Interview question data is invalid"
        )


def get_average_score(db: Session, session_id: int):
    answers = (
        db.query(InterviewAnswer)
        .filter(InterviewAnswer.session_id == session_id)
        .all()
    )

    if not answers:
        return 0.0

    return round(
        sum(answer.score for answer in answers) / len(answers),
        2
    )


@router.post("/start")
@limiter.limit("5/hour")
def start_interview(
    request: Request,
    response: Response,
    payload: InterviewStart,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    student = current_student

    selected_questions = []

    if payload.interview_type in ["technical", "mixed"]:

        required_skills = get_required_skills(student.target_role)

        if not required_skills:
            raise HTTPException(
                status_code=400,
                detail=f"No skills configured for role: {student.target_role}"
            )

        technical_questions = (
            db.query(PracticeQuestion)
            .filter(
                PracticeQuestion.skill.in_(required_skills),
                PracticeQuestion.expected_answer.isnot(None)
            )
            .all()
        )

        if not technical_questions:
            raise HTTPException(
                status_code=404,
                detail="No technical interview questions available for this role"
            )

        if payload.interview_type == "technical":
            technical_count = payload.question_count
        else:
            technical_count = ceil(payload.question_count * 0.7)

        technical_count = min(
            technical_count,
            len(technical_questions)
        )

        chosen_technical = random.sample(
            technical_questions,
            technical_count
        )

        for question in chosen_technical:
            selected_questions.append({
                "question": question.question,
                "expected_answer": question.expected_answer or "",
                "explanation": question.explanation or "",
                "skill": question.skill,
                "question_type": "technical",
                "difficulty": question.difficulty
            })

    if payload.interview_type in ["hr", "mixed"]:

        remaining_count = payload.question_count - len(selected_questions)

        if remaining_count > len(HR_QUESTIONS):
            raise HTTPException(
                status_code=400,
                detail="Not enough HR questions available"
            )

        selected_hr = random.sample(
            HR_QUESTIONS,
            remaining_count
        )

        selected_questions.extend(selected_hr)

    random.shuffle(selected_questions)

    if len(selected_questions) != payload.question_count:
        raise HTTPException(
            status_code=400,
            detail="Unable to generate the requested number of questions"
        )

    interview = InterviewSession(
        student_id=student.id,
        target_role=student.target_role,
        interview_type=payload.interview_type,
        status="in_progress",
        questions_json=json.dumps(selected_questions),
        current_question_index=0
    )

    db.add(interview)
    db.commit()
    db.refresh(interview)

    return {
        "message": "Mock interview started successfully",
        "session_id": interview.id,
        "student_id": student.id,
        "target_role": interview.target_role,
        "interview_type": interview.interview_type,
        "total_questions": len(selected_questions),
        "status": interview.status
    }


@router.get("/{session_id}/next")
def get_next_question(
    session_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    interview = get_session_or_404(db, session_id, current_student.id)

    if interview.status == "completed":
        return {
            "session_id": session_id,
            "completed": True,
            "message": "Interview already completed",
            "average_score": get_average_score(db, session_id)
        }

    questions = get_session_questions(interview)

    index = interview.current_question_index

    if index >= len(questions):
        interview.status = "completed"
        interview.completed_at = datetime.utcnow()
        db.commit()

        return {
            "session_id": session_id,
            "completed": True,
            "message": "Interview completed",
            "average_score": get_average_score(db, session_id)
        }

    question = questions[index]

    return {
        "session_id": session_id,
        "question_number": index + 1,
        "total_questions": len(questions),
        "question": question["question"],
        "skill": question["skill"],
        "question_type": question["question_type"],
        "difficulty": question["difficulty"],
        "completed": False
    }


@router.post("/answer")
@limiter.limit("10/hour")
def submit_interview_answer(
    request: Request,
    response: Response,
    payload: InterviewAnswerSubmit,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    interview = get_session_or_404(db, payload.session_id, current_student.id)

    if interview.status != "in_progress":
        raise HTTPException(
            status_code=400,
            detail="This interview is not accepting answers"
        )

    submitted_answer = payload.submitted_answer.strip()

    if not submitted_answer:
        raise HTTPException(
            status_code=400,
            detail="Answer cannot be empty"
        )

    questions = get_session_questions(interview)

    index = interview.current_question_index

    if index >= len(questions):
        raise HTTPException(
            status_code=400,
            detail="All interview questions have already been answered"
        )

    question_data = questions[index]

    existing_answer = (
        db.query(InterviewAnswer)
        .filter(
            InterviewAnswer.session_id == interview.id,
            InterviewAnswer.question_number == index + 1
        )
        .first()
    )

    if existing_answer:
        raise HTTPException(
            status_code=409,
            detail="This question has already been answered"
        )

    evaluation = evaluate_answer(
        submitted_answer,
        question_data["expected_answer"],
        question=question_data["question"],
        skill=question_data.get("skill", "")
    )

    answer = InterviewAnswer(
        session_id=interview.id,
        question_number=index + 1,
        question=question_data["question"],
        expected_answer=question_data["expected_answer"],
        submitted_answer=submitted_answer,
        score=evaluation["score"],
        feedback=evaluation["feedback"],
        matched_keywords=json.dumps(
            evaluation["matched_keywords"]
        ),
        missing_keywords=json.dumps(
            evaluation["missing_keywords"]
        )
    )

    db.add(answer)

    interview.current_question_index += 1

    if interview.current_question_index >= len(questions):
        interview.status = "completed"
        interview.completed_at = datetime.utcnow()

    db.commit()
    db.refresh(answer)

    return {
        "message": "Interview answer evaluated successfully",
        "session_id": interview.id,
        "question_number": index + 1,
        "score": evaluation["score"],
        "feedback": evaluation["feedback"],
        "matched_keywords": evaluation["matched_keywords"],
        "missing_keywords": evaluation["missing_keywords"],
        "strengths": evaluation.get("strengths", []),
        "improvements": evaluation.get("improvements", []),
        "suggested_answer": evaluation.get("suggested_answer", ""),
        "evaluation_method": evaluation.get("evaluation_method", ""),
        "interview_completed": interview.status == "completed",
        "average_score": get_average_score(db, interview.id)
    }


@router.get("/report/{session_id}")
def get_interview_report(
    session_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    interview = get_session_or_404(db, session_id, current_student.id)

    answers = (
        db.query(InterviewAnswer)
        .filter(InterviewAnswer.session_id == session_id)
        .order_by(InterviewAnswer.question_number)
        .all()
    )

    total_questions = len(get_session_questions(interview))
    answered_questions = len(answers)

    average_score = get_average_score(db, session_id)

    return {
        "session_id": interview.id,
        "student_id": interview.student_id,
        "target_role": interview.target_role,
        "interview_type": interview.interview_type,
        "status": interview.status,
        "total_questions": total_questions,
        "answered_questions": answered_questions,
        "average_score": average_score,
        "completed_at": interview.completed_at,
        "results": [
            {
                "question_number": answer.question_number,
                "question": answer.question,
                "expected_answer": answer.expected_answer,
                "submitted_answer": answer.submitted_answer,
                "score": answer.score,
                "feedback": answer.feedback,
                "matched_keywords": json.loads(
                    answer.matched_keywords or "[]"
                ),
                "missing_keywords": json.loads(
                    answer.missing_keywords or "[]"
                )
            }
            for answer in answers
        ]
    }


@router.get("/history/{student_id}")
def get_interview_history(
    student_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(require_student_owner)
):
    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    sessions = (
        db.query(InterviewSession)
        .filter(
            InterviewSession.student_id == student_id
        )
        .order_by(InterviewSession.id.desc())
        .all()
    )

    history = []

    for interview in sessions:
        answers = (
            db.query(InterviewAnswer)
            .filter(InterviewAnswer.session_id == interview.id)
            .all()
        )

        history.append({
            "session_id": interview.id,
            "target_role": interview.target_role,
            "interview_type": interview.interview_type,
            "status": interview.status,
            "total_questions": len(get_session_questions(interview)),
            "answered_questions": len(answers),
            "average_score": get_average_score(db, interview.id),
            "created_at": interview.created_at,
            "completed_at": interview.completed_at
        })

    return {
        "student_id": student_id,
        "total_interviews": len(history),
        "history": history
    }
