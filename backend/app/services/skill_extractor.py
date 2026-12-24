import re


KNOWN_SKILLS = [
    "Python",
    "C",
    "C++",
    "Java",
    "SQL",
    "FastAPI",
    "Django",
    "REST API",
    "Machine Learning",
    "Deep Learning",
    "Artificial Intelligence",
    "Data Science",
    "Data Visualization",
    "Statistics",
    "Pandas",
    "NumPy",
    "Scikit-learn",
    "TensorFlow",
    "PyTorch",
    "Docker",
    "Git",
    "Excel",
    "Power BI",
    "Tableau",
    "OOP",
    "Data Structures",
    "Algorithms",
]


def extract_skills(text: str) -> list[str]:
    """
    Extract known technical skills from resume text.
    """

    if not text:
        return []

    text_lower = text.lower()

    found_skills = []

    for skill in KNOWN_SKILLS:
        pattern = re.escape(skill.lower())

        if re.search(rf"(?<!\w){pattern}(?!\w)", text_lower):
            found_skills.append(skill)

    return found_skills