
import os
import re
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from backend.app.services.role_skills import (
    get_canonical_role,
    get_required_skills,
)


# --------------------------------------------------
# GEMINI CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(dotenv_path=ENV_FILE)

MODEL_CANDIDATES = [
    "gemini-3.8-flash",
    "gemini-flash-lite-latest",
    "gemini-3.5-flash",
]

REQUEST_TIMEOUT_MS = 15000


class ATSFeedback(BaseModel):
    feedback: str
    strengths: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)


# --------------------------------------------------
# TEXT PROCESSING
# --------------------------------------------------

def normalize_text(text: str) -> str:
    text = (text or "").lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def contains_phrase(text: str, phrase: str) -> bool:
    normalized_text = normalize_text(text)
    normalized_phrase = normalize_text(phrase)

    if not normalized_phrase:
        return False

    pattern = (
        r"(?<![a-z0-9])"
        + re.escape(normalized_phrase)
        + r"(?![a-z0-9])"
    )

    return bool(re.search(pattern, normalized_text))


def calculate_percentage(obtained: float, total: float) -> float:
    if total <= 0:
        return 0.0

    return round((obtained / total) * 100, 2)


# --------------------------------------------------
# DETERMINISTIC ATS CHECKS
# --------------------------------------------------

def check_parseability(text: str) -> tuple[float, list]:
    issues = []
    score = 100.0

    if not text or len(text.strip()) < 100:
        return 0.0, ["Very little readable text was extracted from the resume."]

    words = re.findall(r"\b[a-zA-Z0-9]+\b", text)

    if len(words) < 80:
        score -= 30
        issues.append("Resume contains very little readable content.")

    if not re.search(r"\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b", text):
        score -= 15
        issues.append("Email address was not detected.")

    if not re.search(r"(\+?\d[\d\s().-]{7,}\d)", text):
        score -= 15
        issues.append("Phone number was not detected.")

    if len(text) > 15000:
        score -= 10
        issues.append("Resume text is unusually long; consider shortening it.")

    return max(0.0, score), issues


def check_sections(text: str) -> tuple[float, list, list]:
    section_patterns = {
        "Education": r"\beducation\b|\bacademic background\b",
        "Skills": r"\bskills\b|\btechnical skills\b",
        "Projects": r"\bprojects\b|\bproject experience\b",
        "Experience": r"\bexperience\b|\binternship\b|\bwork history\b",
        "Certifications": r"\bcertifications\b|\bcertificates\b",
        "Summary": r"\bsummary\b|\bobjective\b|\bprofile\b",
    }

    found = []
    missing = []

    for section, pattern in section_patterns.items():
        if re.search(pattern, text, re.IGNORECASE):
            found.append(section)
        else:
            missing.append(section)

    score = calculate_percentage(len(found), len(section_patterns))

    return score, found, missing


def check_role_alignment(
    text: str,
    target_role: str
) -> tuple[float, list, list]:

    required_skills = get_required_skills(target_role)

    if not required_skills:
        raise ValueError(f"Unsupported job role: {target_role}")

    matched = []
    missing = []

    for skill in required_skills:
        if contains_phrase(text, skill):
            matched.append(skill)
        else:
            missing.append(skill)

    score = calculate_percentage(
        len(matched),
        len(required_skills)
    )

    return score, matched, missing


def extract_job_keywords(job_description: str) -> list:
    stop_words = {
        "and", "the", "for", "with", "from", "this", "that",
        "are", "you", "your", "our", "will", "have", "has",
        "was", "were", "who", "what", "when", "where", "how",
        "to", "of", "in", "on", "at", "by", "as", "an", "a",
        "or", "is", "be", "we", "their", "they", "it", "must",
        "should", "can", "able", "ability", "work", "working",
        "experience", "years", "including", "such", "using",
        "knowledge", "strong", "good", "preferred", "required",
    }

    words = re.findall(
        r"\b[a-zA-Z][a-zA-Z+#.-]{1,}\b",
        job_description.lower()
    )

    keywords = []

    for word in words:
        cleaned = word.strip(".-+#")

        if len(cleaned) >= 3 and cleaned not in stop_words:
            if cleaned not in keywords:
                keywords.append(cleaned)

    return keywords[:100]


def check_job_description(
    text: str,
    job_description: str
) -> tuple[float, list, list]:

    if not job_description or not job_description.strip():
        return 0.0, [], []

    keywords = extract_job_keywords(job_description)

    if not keywords:
        return 0.0, [], []

    matched = []
    missing = []

    normalized_resume = normalize_text(text)

    for keyword in keywords:
        if contains_phrase(normalized_resume, keyword):
            matched.append(keyword)
        else:
            missing.append(keyword)

    score = calculate_percentage(
        len(matched),
        len(keywords)
    )

    return score, matched, missing


def check_achievements(text: str) -> tuple[float, list]:
    issues = []

    action_verbs = [
        "developed", "built", "created", "designed",
        "implemented", "analyzed", "improved", "managed",
        "automated", "reduced", "increased", "optimized",
        "trained", "deployed", "tested", "led",
        "delivered", "engineered",
    ]

    has_numbers = bool(
        re.search(r"\b\d+(\.\d+)?\s*%?\b", text)
    )

    action_count = sum(
        1 for verb in action_verbs
        if contains_phrase(text, verb)
    )

    score = 0

    if has_numbers:
        score += 50
    else:
        issues.append(
            "Add measurable results where possible, such as percentages, "
            "time saved, or project scale."
        )

    if action_count >= 3:
        score += 50
    elif action_count >= 1:
        score += 25
        issues.append(
            "Use more specific action verbs to describe your contributions."
        )
    else:
        issues.append(
            "Describe your work using clear action verbs."
        )

    return float(score), issues


def check_readability(text: str) -> tuple[float, list]:
    issues = []
    words = re.findall(r"\b\w+\b", text)

    score = 100.0

    if len(words) < 100:
        score -= 20
        issues.append("Resume may need more relevant detail.")

    if len(words) > 1200:
        score -= 20
        issues.append("Resume may be too lengthy.")

    if re.search(r" {3,}", text):
        score -= 10
        issues.append("Multiple consecutive spaces were detected.")

    paragraphs = [
        p.strip()
        for p in re.split(r"[\r\n]+", text)
        if p.strip()
    ]

    if paragraphs and max(len(p) for p in paragraphs) > 1500:
        score -= 10
        issues.append("Some text blocks are unusually long.")

    return max(0.0, score), issues


# --------------------------------------------------
# GEMINI QUALITATIVE FEEDBACK
# --------------------------------------------------

def generate_ai_feedback(
    resume_text: str,
    target_role: str,
    matched_skills: list,
    missing_skills: list,
    issues: list,
) -> dict:

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return {
            "feedback": (
                "AI feedback is unavailable because the Gemini API key "
                "is not configured. The deterministic ATS report is available."
            ),
            "strengths": [],
            "recommendations": [],
            "model": None,
        }

    prompt = f"""
You are a professional resume reviewer.

Review this resume for the target role: {target_role}

RESUME TEXT:
{resume_text[:12000]}

DETERMINISTICALLY MATCHED SKILLS:
{matched_skills}

DETERMINISTICALLY MISSING ROLE SKILLS:
{missing_skills}

DETECTED ISSUES:
{issues}

Return:
1. Specific, honest feedback about the resume.
2. Strengths supported by the supplied resume.
3. Practical recommendations to improve the resume for this role.

Rules:
- Do not invent experience, qualifications, projects, or achievements.
- Do not claim the candidate has a skill unless the resume supports it.
- Do not calculate or change any numeric ATS score.
- Do not guarantee selection, shortlisting, or ATS passage.
- Focus on entry-level placement expectations.
- Keep the feedback clear and actionable.
"""

    try:
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=REQUEST_TIMEOUT_MS
            )
        )

        errors = []

        for model_name in MODEL_CANDIDATES:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=ATSFeedback,
                        temperature=0.2,
                    )
                )

                if not response.text:
                    raise ValueError("Empty Gemini response.")

                result = ATSFeedback.model_validate_json(
                    response.text
                )

                return {
                    "feedback": result.feedback,
                    "strengths": result.strengths,
                    "recommendations": result.recommendations,
                    "model": model_name,
                }

            except Exception as exc:
                errors.append(
                    f"{model_name}: {type(exc).__name__}: {exc}"
                )

        print("ATS Gemini feedback unavailable:", errors)

    except Exception as exc:
        print("ATS Gemini initialization failed:", exc)

    return {
        "feedback": (
            "AI feedback is temporarily unavailable. "
            "The deterministic ATS analysis was completed."
        ),
        "strengths": [],
        "recommendations": [],
        "model": None,
    }


# --------------------------------------------------
# MAIN ATS ANALYZER
# --------------------------------------------------

def analyze_resume(
    resume_text: str,
    target_role: str,
    job_description: str = ""
) -> dict:

    resume_text = (resume_text or "").strip()
    target_role = (target_role or "").strip()
    job_description = (job_description or "").strip()

    if not resume_text:
        raise ValueError("Resume text is empty.")

    canonical_role = get_canonical_role(target_role)

    if not canonical_role:
        raise ValueError(
            f"Unsupported job role: {target_role}. "
            "Please select a supported role."
        )

    target_role = canonical_role

    # Run deterministic checks.
    parse_score, parse_issues = check_parseability(resume_text)

    section_score, found_sections, missing_sections = (
        check_sections(resume_text)
    )

    role_score, matched_skills, missing_skills = (
        check_role_alignment(resume_text, target_role)
    )

    jd_score, matched_jd, missing_jd = check_job_description(
        resume_text,
        job_description
    )

    achievement_score, achievement_issues = (
        check_achievements(resume_text)
    )

    readability_score, readability_issues = (
        check_readability(resume_text)
    )

    # Without a job description, redistribute its weight to role alignment.
    if job_description:
        weights = {
            "parseability": 20,
            "section_completeness": 20,
            "role_alignment": 30,
            "job_description_match": 15,
            "achievement_quality": 10,
            "readability": 5,
        }
    else:
        weights = {
            "parseability": 20,
            "section_completeness": 20,
            "role_alignment": 45,
            "job_description_match": 0,
            "achievement_quality": 10,
            "readability": 5,
        }

    scores = {
        "parseability": parse_score,
        "section_completeness": section_score,
        "role_alignment": role_score,
        "job_description_match": jd_score,
        "achievement_quality": achievement_score,
        "readability": readability_score,
    }

    overall_score = round(
        sum(
            scores[name] * weight / 100
            for name, weight in weights.items()
        ),
        2
    )

    issues = []

    issues.extend(parse_issues)

    if missing_sections:
        issues.append(
            "Consider adding these sections if relevant: "
            + ", ".join(missing_sections)
        )

    if missing_skills:
        issues.append(
            "Role-related skills not detected: "
            + ", ".join(missing_skills)
        )

    if job_description and missing_jd:
        issues.append(
            "Some job description keywords were not detected: "
            + ", ".join(missing_jd[:15])
        )

    issues.extend(achievement_issues)
    issues.extend(readability_issues)

    strengths = []

    if matched_skills:
        strengths.append(
            "Relevant role skills detected: "
            + ", ".join(matched_skills)
        )

    if found_sections:
        strengths.append(
            "Resume sections detected: "
            + ", ".join(found_sections)
        )

    if achievement_score >= 75:
        strengths.append(
            "The resume includes action-oriented descriptions and measurable details."
        )

    # Gemini supplies qualitative feedback only.
    ai_result = generate_ai_feedback(
        resume_text=resume_text,
        target_role=target_role,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        issues=issues,
    )

    combined_strengths = list(dict.fromkeys(
        strengths + ai_result["strengths"]
    ))

    recommendations = list(dict.fromkeys(
        issues + ai_result["recommendations"]
    ))

    return {
        "target_role": target_role,
        "overall_score": overall_score,
        "category_scores": {
            name: {
                "score": scores[name],
                "weight": weights[name],
            }
            for name in scores
        },
        "matched_keywords": list(dict.fromkeys(
            matched_skills + matched_jd
        )),
        "missing_keywords": list(dict.fromkeys(
            missing_skills + missing_jd
        )),
        "issues": issues,
        "strengths": combined_strengths,
        "recommendations": recommendations,
        "ai_feedback": ai_result["feedback"],
        "ai_model": ai_result["model"],
        "evaluation_method": (
            "Deterministic Python scoring + Gemini qualitative feedback"
        ),
        "job_description_provided": bool(job_description),
        "score_limitation": (
            "This is an estimated ATS-style compatibility score. "
            "It is not a score from an employer's proprietary ATS."
        ),
    }
