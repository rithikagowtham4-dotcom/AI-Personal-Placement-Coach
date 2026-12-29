# AI Personal Placement Coach

A full-stack AI-powered platform that helps students analyze resumes, identify skill gaps, prepare for interviews, and track placement readiness.

**Live Application:** https://ai-personal-placement-coach.vercel.app

## Features

- Student registration and JWT authentication
- PDF resume upload and skill extraction
- Role-based skill gap analysis
- Personalized learning roadmaps
- Automatic skill progress tracking based on AI-evaluated practice assessments, using the latest attempt for each distinct question
- AI practice questions and feedback
- Technical and HR mock interviews
- Placement readiness scoring
- Estimated ATS scoring and job-description matching
- ATS report history and comparison

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| Database | PostgreSQL (Neon) |
| AI | Google Gemini API |
| Authentication | JWT, Argon2 |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |

## Architecture

    React + Vite
         |
    FastAPI REST API
         |
         +-- PostgreSQL
         +-- Gemini API

## Local Development

### Backend

    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r backend/requirements.txt
    python -m uvicorn backend.app.main:app --reload

Configure environment variables using `.env.example`.

### Frontend

    cd frontend
    npm install
    npm run dev

Configure frontend variables using `frontend/.env.example`.

## Limitations

- ATS and readiness scores are estimates, not hiring predictions.
- AI feedback depends on external API availability and usage limits.
- SQLite is supported for local development.
- Cloud OCR is disabled; use text-based PDF resumes.
- This is a student beta, not a production-hardened recruitment platform.

## Responsible Use

Use fictional or anonymized resumes when testing. Do not upload confidential or sensitive personal information.

## Application screenshots

### Dashboard
![Dashboard](screenshots/01-dashboard.png)

### Resume skill analysis
![Skill analysis](screenshots/02-skill-analysis.png)

### Learning roadmap
![Roadmap](screenshots/03-roadmap.png)

### ATS report
![ATS report](screenshots/04-ats-report.png)

### AI practice evaluation
![Practice evaluation](screenshots/05-practice-evaluation.png)
