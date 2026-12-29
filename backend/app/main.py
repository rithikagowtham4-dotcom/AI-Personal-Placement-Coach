from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from backend.app.rate_limit import limiter, GlobalRateLimitMiddleware
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.database.connection import Base, engine
from backend.app.feedback_migration import migrate_feedback_columns

# ==========================================
# DATABASE MODELS
# ==========================================

from backend.app.models.student import Student
from backend.app.models.user_feedback import UserFeedback
from backend.app.models.resume2 import Resume
from backend.app.models.roadmap_progress import RoadmapProgress
from backend.app.models.practice_question import PracticeQuestion
from backend.app.models.practice_attempt import PracticeAttempt

# Mock Interview Models
from backend.app.models.interview_session import InterviewSession
from backend.app.models.interview_answer import InterviewAnswer
from backend.app.models.ats_analysis import ATSAnalysis


# ==========================================
# API ROUTERS
# ==========================================

from backend.app.auth_routes import router as auth_router
from backend.app.feedback import router as feedback_router
from backend.app.profile import router as profile_router
from backend.app.resume import router as resume_router
from backend.app.skills import router as skills_router
from backend.app.practice import router as practice_router
from backend.app.readiness import router as readiness_router
from backend.app.performance import router as performance_router
from backend.app.interviews import router as interviews_router
from backend.app.ats import router as ats_router


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="AI Personal Placement Coach",
    description=(
        "Personalized placement preparation platform with "
        "resume analysis, skill-gap detection, learning roadmaps, "
        "technical practice, performance analytics, placement "
        "readiness and mock interviews."
    ),
    version="1.0.0"
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
]

frontend_url = os.getenv("FRONTEND_URL", "").strip()

if frontend_url:
    allowed_origins.append(frontend_url)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(GlobalRateLimitMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# DATABASE TABLE CREATION
# ==========================================

Base.metadata.create_all(bind=engine)
migrate_feedback_columns(engine)


# ==========================================
# REGISTER API ROUTERS
# ==========================================

app.include_router(auth_router)
app.include_router(feedback_router)
app.include_router(profile_router)
app.include_router(resume_router)
app.include_router(skills_router)
app.include_router(practice_router)
app.include_router(readiness_router)
app.include_router(performance_router)

# Mock Interview API
app.include_router(interviews_router)
app.include_router(ats_router)


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/")
def root():
    return {
        "message": "AI Personal Placement Coach API is running",
        "status": "success",
        "version": "1.0.0",
        "modules": [
            "Student Profile",
            "Resume Analysis",
            "Skill Gap Analysis",
            "Learning Roadmap",
            "Practice Arena",
            "Performance Analytics",
            "Placement Readiness",
            "Mock Interviews"
        ]
    }
