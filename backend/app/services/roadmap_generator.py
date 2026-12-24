from typing import List, Dict


# Skills are grouped by learning area so every supported role
# receives useful topics, even when a skill has no custom entry.
SKILL_CATEGORIES = {
    "programming": {
        "Python", "Java", "C", "C++", "OOP",
        "Data Structures", "Algorithms", "Problem Solving",
        "JavaScript",
    },
    "data": {
        "SQL", "Excel", "Pandas", "NumPy", "Data Cleaning",
        "Data Warehousing", "ETL", "Apache Spark",
        "PostgreSQL", "Statistics",
    },
    "analytics": {
        "Data Visualization", "Power BI", "Tableau",
        "Business Analysis", "Requirements Analysis",
        "Communication",
    },
    "machine_learning": {
        "Machine Learning", "Scikit-learn",
        "NLP", "Natural Language Processing",
        "Computer Vision", "OpenCV", "Transformers",
    },
    "deep_learning": {
        "Deep Learning", "TensorFlow", "PyTorch",
        "Generative AI", "LLMs", "Vector Databases",
    },
    "web": {
        "HTML", "CSS", "React", "Responsive Design",
        "REST API", "FastAPI", "Django", "Spring Boot",
    },
    "cloud": {
        "Cloud Computing", "AWS", "Docker",
        "Kubernetes", "CI/CD", "Git", "Linux",
    },
    "security": {
        "Cybersecurity", "Security Fundamentals",
        "Network Security",
    },
    "testing": {
        "Software Testing", "Manual Testing",
        "Automation Testing", "Selenium", "API Testing",
    },
    "networking": {
        "Networking", "TCP/IP", "Troubleshooting",
        "Operating Systems",
    },
    "embedded": {
        "Embedded Systems", "IoT", "Microcontrollers",
        "Sensors", "MQTT",
    },
}


CATEGORY_DETAILS = {
    "programming": {
        "estimated_days": 6,
        "topics": [
            "Core syntax and language fundamentals",
            "Variables, data types, conditions and loops",
            "Functions and modular programming",
            "Object-oriented programming concepts",
            "Error handling and debugging",
        ],
        "practice_task": "Build a small application using the skill and solve 10 related coding problems",
    },
    "data": {
        "estimated_days": 5,
        "topics": [
            "Core concepts and data types",
            "Data importing and manipulation",
            "Filtering, sorting and transformation",
            "Handling missing or inconsistent data",
            "Practical analysis and optimization",
        ],
        "practice_task": "Analyze a real dataset and document the cleaning and transformation steps",
    },
    "analytics": {
        "estimated_days": 5,
        "topics": [
            "Fundamental concepts and terminology",
            "Working with business datasets",
            "KPIs, metrics and analytical thinking",
            "Charts, reports and communicating insights",
            "Practical business case study",
        ],
        "practice_task": "Create a business analysis or interactive report using a sample dataset",
    },
    "machine_learning": {
        "estimated_days": 7,
        "topics": [
            "Fundamental concepts and terminology",
            "Data preparation and preprocessing",
            "Common algorithms and model architectures",
            "Training, validation and evaluation",
            "Practical model implementation",
        ],
        "practice_task": "Build and evaluate a small machine learning project",
    },
    "deep_learning": {
        "estimated_days": 8,
        "topics": [
            "Core concepts and architecture",
            "Tensors and data preparation",
            "Model building and training",
            "Loss functions and optimization",
            "Evaluation and practical implementation",
        ],
        "practice_task": "Build, train and evaluate a small neural-network application",
    },
    "web": {
        "estimated_days": 5,
        "topics": [
            "Core concepts and syntax",
            "Components, structure or page architecture",
            "State, events and user interaction",
            "Connecting to APIs and handling data",
            "Responsive design and debugging",
        ],
        "practice_task": "Build a responsive web application that consumes an API",
    },
    "cloud": {
        "estimated_days": 6,
        "topics": [
            "Core concepts and architecture",
            "Installation and environment setup",
            "Configuration and deployment",
            "Monitoring, security and troubleshooting",
            "Practical deployment workflow",
        ],
        "practice_task": "Deploy a small application and document its setup and configuration",
    },
    "security": {
        "estimated_days": 6,
        "topics": [
            "Security principles and terminology",
            "Common threats and vulnerabilities",
            "Authentication and access control",
            "Security tools and defensive practices",
            "Practical security assessment",
        ],
        "practice_task": "Perform a basic security assessment in a legal practice environment",
    },
    "testing": {
        "estimated_days": 5,
        "topics": [
            "Testing fundamentals and terminology",
            "Test cases and test plans",
            "Functional and regression testing",
            "Automation or API testing fundamentals",
            "Bug reporting and test documentation",
        ],
        "practice_task": "Create and execute test cases for a sample application",
    },
    "networking": {
        "estimated_days": 6,
        "topics": [
            "Network fundamentals and architecture",
            "Protocols and communication models",
            "Addressing, ports and routing",
            "Network configuration and troubleshooting",
            "Practical network exercises",
        ],
        "practice_task": "Create a small network lab and document common troubleshooting steps",
    },
    "embedded": {
        "estimated_days": 6,
        "topics": [
            "Embedded systems fundamentals",
            "Microcontrollers and hardware interfaces",
            "Sensors and data acquisition",
            "Communication protocols",
            "Testing and a practical device project",
        ],
        "practice_task": "Build a small sensor-based prototype and document its operation",
    },
    "general": {
        "estimated_days": 4,
        "topics": [
            "Fundamentals and key terminology",
            "Important concepts and common tools",
            "Practical applications",
            "Common problems and best practices",
            "Hands-on implementation",
        ],
        "practice_task": "Complete a small practical exercise and document what you learned",
    },
}


SKILL_PREREQUISITES = {
    "Pandas": ["NumPy"],
    "Scikit-learn": ["NumPy", "Pandas"],
    "Machine Learning": ["Python", "Statistics"],
    "Deep Learning": ["Python", "Machine Learning"],
    "TensorFlow": ["Deep Learning"],
    "PyTorch": ["Deep Learning"],
    "NLP": ["Python", "Machine Learning"],
    "Natural Language Processing": ["Python", "Machine Learning"],
    "Computer Vision": ["Python", "Machine Learning"],
    "OpenCV": ["Python", "NumPy"],
    "Transformers": ["Deep Learning", "NLP"],
    "Generative AI": ["Python", "Deep Learning"],
    "LLMs": ["Generative AI", "NLP"],
    "Vector Databases": ["Python", "SQL"],
    "React": ["JavaScript", "HTML", "CSS"],
    "FastAPI": ["Python", "REST API"],
    "Django": ["Python", "REST API"],
    "Spring Boot": ["Java"],
    "Docker": ["Git"],
    "Kubernetes": ["Docker"],
    "CI/CD": ["Git"],
    "Selenium": ["Software Testing"],
    "Automation Testing": ["Software Testing"],
    "Power BI": ["Excel", "SQL"],
    "Tableau": ["SQL"],
    "Apache Spark": ["Python", "SQL"],
}


def get_skill_category(skill: str) -> str:
    for category, skills in SKILL_CATEGORIES.items():
        if skill in skills:
            return category
    return "general"


def get_skill_details(skill: str) -> Dict:
    category = get_skill_category(skill)
    base = CATEGORY_DETAILS[category]

    return {
        "estimated_days": base["estimated_days"],
        "prerequisites": SKILL_PREREQUISITES.get(skill, []).copy(),
        "topics": base["topics"].copy(),
        "practice_task": base["practice_task"],
    }


def generate_reason(skill: str, priority: str) -> str:
    if priority == "High":
        return (
            f"{skill} is a core skill for your selected role "
            "and should be one of your first learning priorities."
        )

    if priority == "Medium":
        return (
            f"{skill} is an important supporting skill for your "
            "selected role. Learn it after your core skills."
        )

    return (
        f"{skill} can strengthen your preparation for the selected "
        "role. Add it after completing higher-priority skills."
    )



def generate_roadmap(
    prioritized_missing_skills: List[Dict]
) -> Dict:
    roadmap = []

    priority_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3,
    }

    # Build the roadmap items.
    for index, item in enumerate(prioritized_missing_skills):
        skill = item["skill"]
        priority = item.get("priority", "Low")
        details = get_skill_details(skill)

        roadmap.append({
            "skill": skill,
            "priority": priority,
            "reason": generate_reason(skill, priority),
            "estimated_days": details["estimated_days"],
            "prerequisites": details["prerequisites"],
            "topics": details["topics"],
            "practice_task": details["practice_task"],
            "_role_order": index,
        })

    # Map normalized skill names to roadmap items.
    skill_lookup = {
        item["skill"].strip().casefold(): item
        for item in roadmap
    }

    ordered_roadmap = []
    completed_skills = set()
    remaining_skills = roadmap.copy()

    # Dependency-aware ordering.
    while remaining_skills:
        available_skills = []

        for item in remaining_skills:
            prerequisites = item["prerequisites"]

            # Only enforce dependencies that are also
            # present in the missing-skills roadmap.
            roadmap_prerequisites = [
                prerequisite.strip().casefold()
                for prerequisite in prerequisites
                if prerequisite.strip().casefold() in skill_lookup
            ]

            if all(
                prerequisite in completed_skills
                for prerequisite in roadmap_prerequisites
            ):
                available_skills.append(item)

        # Detect circular dependencies.
        if not available_skills:
            blocked_skills = [
                item["skill"] for item in remaining_skills
            ]

            raise ValueError(
                "Circular or unresolved roadmap dependencies: "
                + ", ".join(blocked_skills)
            )

        # Among currently available skills, preserve priority
        # and original role order.
        available_skills.sort(
            key=lambda item: (
                priority_order.get(item["priority"], 99),
                item["_role_order"],
            )
        )

        selected_skill = available_skills[0]

        ordered_roadmap.append(selected_skill)

        completed_skills.add(
            selected_skill["skill"].strip().casefold()
        )

        remaining_skills.remove(selected_skill)

    # Assign final roadmap order.
    for index, item in enumerate(ordered_roadmap, start=1):
        item["order"] = index
        del item["_role_order"]

    total_days = sum(
        item["estimated_days"]
        for item in ordered_roadmap
    )

    return {
        "roadmap": ordered_roadmap,
        "total_estimated_days": total_days,
    }
