from backend.app.services.role_skills import get_required_skills


def classify_skill_priority(
    skill: str,
    target_role: str = ""
) -> str:
    """
    Prioritize skills according to their position in the selected
    role's ordered skill requirements.
    """
    role_skills = get_required_skills(target_role)

    normalized_skill = skill.strip().lower()

    for index, required_skill in enumerate(role_skills):
        if required_skill.strip().lower() == normalized_skill:
            if index < 4:
                return "High"
            if index < 8:
                return "Medium"
            return "Low"

    return "Low"


def calculate_skill_gap(
    resume_skills: list[str],
    target_role: str
) -> dict:

    required_skills = get_required_skills(target_role)

    resume_skill_set = {
        skill.strip().lower()
        for skill in resume_skills
        if isinstance(skill, str)
    }

    matched_skills = []
    missing_skills = []

    for skill in required_skills:
        if skill.strip().lower() in resume_skill_set:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    total_required = len(required_skills)
    total_matched = len(matched_skills)

    if total_required == 0:
        skill_match_percentage = 0
    else:
        skill_match_percentage = round(
            (total_matched / total_required) * 100,
            2
        )

    skill_gap_percentage = round(
        100 - skill_match_percentage,
        2
    )

    prioritized_missing_skills = [
        {
            "skill": skill,
            "priority": classify_skill_priority(
                skill,
                target_role
            ),
        }
        for skill in missing_skills
    ]

    return {
        "target_role": target_role,
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "prioritized_missing_skills": prioritized_missing_skills,
        "skill_match_percentage": skill_match_percentage,
        "skill_gap_percentage": skill_gap_percentage,
    }
