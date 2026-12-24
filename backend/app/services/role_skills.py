import re


ROLE_SKILLS = {
    # DATA AND ANALYTICS
    "Data Analyst": [
        "Python", "SQL", "Excel", "Statistics",
        "Pandas", "NumPy", "Data Visualization",
        "Power BI", "Tableau", "Data Cleaning"
    ],

    "Data Scientist": [
        "Python", "SQL", "Statistics", "Machine Learning",
        "Deep Learning", "Pandas", "NumPy",
        "Scikit-learn", "Data Visualization"
    ],

    "Business Analyst": [
        "SQL", "Excel", "Statistics", "Power BI",
        "Data Visualization", "Business Analysis",
        "Requirements Analysis", "Communication"
    ],

    "Business Intelligence Analyst": [
        "SQL", "Excel", "Power BI", "Tableau",
        "Data Visualization", "Statistics", "Python",
        "Data Cleaning"
    ],

    "Data Engineer": [
        "Python", "SQL", "Data Structures", "ETL",
        "Data Warehousing", "Apache Spark",
        "Cloud Computing", "Docker", "Git"
    ],

    # SOFTWARE DEVELOPMENT
    "Software Developer": [
        "Python", "Java", "C++", "Data Structures",
        "Algorithms", "SQL", "OOP", "Git"
    ],

    "Python Developer": [
        "Python", "OOP", "Data Structures", "Algorithms",
        "SQL", "Git", "REST API", "FastAPI", "Django"
    ],

    "Java Developer": [
        "Java", "OOP", "Data Structures", "Algorithms",
        "SQL", "Spring Boot", "Git"
    ],

    "Backend Developer": [
        "Python", "SQL", "FastAPI", "Django",
        "REST API", "Git", "Docker", "PostgreSQL"
    ],

    "Frontend Developer": [
        "HTML", "CSS", "JavaScript", "React",
        "Responsive Design", "REST API", "Git"
    ],

    "Full Stack Developer": [
        "HTML", "CSS", "JavaScript", "React",
        "Python", "SQL", "REST API", "Git", "Docker"
    ],

    "C++ Developer": [
        "C++", "OOP", "Data Structures",
        "Algorithms", "Problem Solving", "Git"
    ],

    # ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING
    "AI/ML Engineer": [
        "Python", "SQL", "Machine Learning", "Deep Learning",
        "Scikit-learn", "TensorFlow", "PyTorch",
        "Pandas", "NumPy", "Docker", "Git"
    ],

    "Machine Learning Engineer": [
        "Python", "SQL", "Statistics", "Machine Learning",
        "Deep Learning", "Scikit-learn", "TensorFlow",
        "PyTorch", "NumPy", "Pandas", "Git", "Docker"
    ],

    "AI Engineer": [
        "Python", "Machine Learning", "Deep Learning",
        "PyTorch", "TensorFlow", "NLP",
        "Generative AI", "REST API", "Docker", "Git"
    ],

    "NLP Engineer": [
        "Python", "Machine Learning", "Deep Learning",
        "NLP", "Natural Language Processing",
        "PyTorch", "TensorFlow", "Transformers", "Git"
    ],

    "Computer Vision Engineer": [
        "Python", "Machine Learning", "Deep Learning",
        "Computer Vision", "OpenCV", "PyTorch",
        "TensorFlow", "NumPy", "Git"
    ],

    "Generative AI Engineer": [
        "Python", "Machine Learning", "Deep Learning",
        "Generative AI", "LLMs", "NLP",
        "Transformers", "REST API", "Vector Databases", "Git"
    ],

    # CLOUD AND INFRASTRUCTURE
    "Cloud Engineer": [
        "Cloud Computing", "AWS", "Linux",
        "Networking", "Docker", "Git",
        "Python", "Security Fundamentals"
    ],

    "AWS Cloud Engineer": [
        "AWS", "Cloud Computing", "Linux",
        "Networking", "Docker", "Python",
        "Security Fundamentals", "Git"
    ],

    "DevOps Engineer": [
        "Linux", "Git", "Docker", "Kubernetes",
        "CI/CD", "AWS", "Python",
        "Cloud Computing", "Networking"
    ],

    # CYBERSECURITY AND TESTING
    "Cybersecurity Analyst": [
        "Networking", "Linux", "Python",
        "Cybersecurity", "Security Fundamentals",
        "Operating Systems", "SQL"
    ],

    "QA Engineer": [
        "Software Testing", "Manual Testing",
        "Automation Testing", "Selenium",
        "Python", "SQL", "API Testing", "Git"
    ],

    # NETWORKING AND EMBEDDED SYSTEMS
    "Network Engineer": [
        "Networking", "TCP/IP", "Linux",
        "Network Security", "Operating Systems",
        "Troubleshooting", "Python"
    ],

    "IoT Developer": [
        "Python", "C", "Embedded Systems",
        "IoT", "Networking", "Microcontrollers",
        "Sensors", "MQTT", "Git"
    ],
}


ROLE_ALIASES = {
    "Data Analytics": "Data Analyst",
    "Data Analysis": "Data Analyst",
    "BI Analyst": "Business Intelligence Analyst",
    "Business Intelligence Developer": "Business Intelligence Analyst",
    "ML Engineer": "Machine Learning Engineer",
    "AI ML Engineer": "AI/ML Engineer",
    "Artificial Intelligence Engineer": "AI Engineer",
    "NLP Developer": "NLP Engineer",
    "Natural Language Processing Engineer": "NLP Engineer",
    "Computer Vision Developer": "Computer Vision Engineer",
    "Gen AI Engineer": "Generative AI Engineer",
    "Generative AI Developer": "Generative AI Engineer",
    "Fullstack Developer": "Full Stack Developer",
    "Full Stack Engineer": "Full Stack Developer",
    "Frontend Engineer": "Frontend Developer",
    "Front End Developer": "Frontend Developer",
    "Backend Engineer": "Backend Developer",
    "Back End Developer": "Backend Developer",
    "Java Software Developer": "Java Developer",
    "C++ Software Developer": "C++ Developer",
    "AWS Engineer": "AWS Cloud Engineer",
    "Cloud Computing Engineer": "Cloud Engineer",
    "DevOps Developer": "DevOps Engineer",
    "Cyber Security Analyst": "Cybersecurity Analyst",
    "Software Tester": "QA Engineer",
    "Quality Assurance Engineer": "QA Engineer",
    "Test Engineer": "QA Engineer",
    "Network Administrator": "Network Engineer",
    "IoT Engineer": "IoT Developer",
}


def normalize_role_name(role: str) -> str:
    """Normalize job titles for case-insensitive matching."""
    if not isinstance(role, str):
        return ""

    role = role.strip().lower()
    role = re.sub(r"[_-]+", " ", role)
    role = re.sub(r"\s+", " ", role)

    return role


def get_canonical_role(role: str) -> str:
    """Return the official role name or an empty string."""
    normalized = normalize_role_name(role)

    if not normalized:
        return ""

    for role_name in ROLE_SKILLS:
        if normalize_role_name(role_name) == normalized:
            return role_name

    for alias, canonical_role in ROLE_ALIASES.items():
        if normalize_role_name(alias) == normalized:
            return canonical_role

    return ""


def get_required_skills(role: str) -> list[str]:
    """Return required skills for a supported job role."""
    canonical_role = get_canonical_role(role)

    if not canonical_role:
        return []

    return ROLE_SKILLS[canonical_role].copy()


def get_supported_roles() -> list[str]:
    """Return all official job role names."""
    return list(ROLE_SKILLS.keys())
