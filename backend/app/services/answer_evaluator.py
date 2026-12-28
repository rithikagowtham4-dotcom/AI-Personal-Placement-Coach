
import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from fastapi import HTTPException
from google import genai
from google.genai import types, errors
import time
from pydantic import BaseModel, Field


# Load .env from the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(dotenv_path=ENV_FILE)

# Primary model followed by two verified alternatives.
from backend.app.services.gemini_config import MODEL_CANDIDATES, REQUEST_TIMEOUT_MS


class AnswerEvaluation(BaseModel):
    score: float = Field(ge=0, le=100)
    feedback: str
    matched_keywords: List[str]
    missing_keywords: List[str]
    strengths: List[str]
    improvements: List[str]
    suggested_answer: str


def evaluate_answer(
    submitted_answer: str,
    expected_answer: str,
    question: str = "",
    skill: str = ""
) -> dict:

    submitted_answer = (submitted_answer or "").strip()
    expected_answer = (expected_answer or "").strip()
    question = (question or "").strip()
    skill = (skill or "").strip()

    if not submitted_answer:
        raise HTTPException(
            status_code=400,
            detail="Please submit an answer before evaluation."
        )

    if not expected_answer:
        raise HTTPException(
            status_code=400,
            detail="Expected answer is not available."
        )

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Gemini API key is not configured."
        )

    prompt = f"""
You are a strict but fair technical interview evaluator
for students and entry-level job candidates.

QUESTION:
{question if question else "Not provided"}

SKILL / TOPIC:
{skill if skill else "Not provided"}

REFERENCE ANSWER:
{expected_answer}

STUDENT ANSWER:
{submitted_answer}

EVALUATION RULES:

1. Evaluate conceptual understanding, not exact word matching.
2. Accept technically correct paraphrases.
3. Do not penalize simple English or minor grammar mistakes.
4. A short answer can receive a high score if correct.
5. Do not demand every detail in the reference answer.
6. Penalize incorrect technical claims and contradictions.
7. Do not give high scores merely for technical keywords.
8. Do not invent mistakes or missing concepts.
9. Give partial credit when the answer is correct but incomplete.
10. Give very low scores for irrelevant or fundamentally incorrect answers.

SCORING:

90-100: Correct and sufficiently explained.
80-89: Correct understanding with minor omissions.
65-79: Partially correct with important gaps.
35-64: Limited understanding.
1-34: Mostly incorrect or very weak.
0: No meaningful answer.

IMPORTANT:
- Judge against the actual question.
- Accept alternative technically correct explanations.
- matched_keywords must contain concepts demonstrated correctly.
- missing_keywords must contain only important missing or incorrect concepts.
- Give specific feedback.
- Provide a concise suggested answer.
- Return a score between 0 and 100.
"""

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=REQUEST_TIMEOUT_MS
        )
    )

    errors = []

    attempts = (
        [MODEL_CANDIDATES[0]] * 2
        + MODEL_CANDIDATES[1:]
    )

    for index, model_name in enumerate(attempts):
        try:
            print(f"Trying Gemini model: {model_name}")

            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=AnswerEvaluation,
                    temperature=0.2
                )
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            result = AnswerEvaluation.model_validate_json(
                response.text
            )

            score = round(
                max(0.0, min(100.0, result.score)), 2
            )

            print(f"Evaluation successful using: {model_name}")

            return {
                "score": score,
                "feedback": result.feedback,
                "matched_keywords": result.matched_keywords,
                "missing_keywords": result.missing_keywords,
                "strengths": result.strengths,
                "improvements": result.improvements,
                "suggested_answer": result.suggested_answer,
                "evaluation_method": "Gemini AI",
                "model": model_name
            }

        except errors.APIError as exc:
            print(
                f"Gemini API failure: model={model_name}, "
                f"status={exc.code}"
            )

            if exc.code not in (429, 500, 503, 504):
                break

            if index == 0 and len(attempts) > 1:
                time.sleep(2)

        except ValueError as exc:
            print(
                f"Gemini response validation failed: "
                f"{model_name}: {exc}"
            )

    print("All Gemini models failed.")

    raise HTTPException(
        status_code=503,
        detail=(
            "AI evaluation is temporarily unavailable. "
            "All configured Gemini models failed. "
            "Please try again later."
        )
    )
