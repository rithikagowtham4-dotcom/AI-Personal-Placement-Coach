import json
from pathlib import Path

from backend.app.database.connection import Base, engine, SessionLocal
from backend.app.models.practice_question import PracticeQuestion


def normalize(value):
    return value.strip().casefold()


def main():
    json_path = Path(__file__).resolve().parent / "question_bank.json"

    with json_path.open("r", encoding="utf-8-sig") as file:
        questions = json.load(file)

    PracticeQuestion.__table__.create(bind=engine, checkfirst=True)

    db = SessionLocal()

    try:
        existing_rows = db.query(
            PracticeQuestion.skill,
            PracticeQuestion.question
        ).all()

        existing = {
            (normalize(skill), normalize(question))
            for skill, question in existing_rows
        }

        added = 0
        skipped = 0

        for item in questions:
            key = (
                normalize(item["skill"]),
                normalize(item["question"])
            )

            if key in existing:
                skipped += 1
                continue

            db.add(
                PracticeQuestion(
                    skill=item["skill"],
                    question=item["question"],
                    question_type=item["question_type"],
                    difficulty=item["difficulty"],
                    expected_answer=item["expected_answer"],
                    explanation=item["explanation"]
                )
            )

            existing.add(key)
            added += 1

        db.commit()

        print("Question-bank import completed.")
        print(f"New questions added: {added}")
        print(f"Existing questions skipped: {skipped}")
        print(f"Total questions: {db.query(PracticeQuestion).count()}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
