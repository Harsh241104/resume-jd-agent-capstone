def normalize_skills(skills: list[str]) -> list[str]:
    normalized: dict[str, str] = {}
    for skill in skills:
        cleaned = " ".join(skill.strip().split())
        key = cleaned.casefold()
        if cleaned and key not in normalized:
            normalized[key] = cleaned
    return list(normalized.values())


def compute_skill_overlap(resume_skills: list[str], jd_skills: list[str]) -> dict:
    """Compute deterministic skill overlap and missing skills."""
    resume = normalize_skills(resume_skills)
    jd = normalize_skills(jd_skills)
    resume_keys = {skill.casefold() for skill in resume}
    covered = [skill for skill in jd if skill.casefold() in resume_keys]
    covered_keys = {skill.casefold() for skill in covered}
    missing = [skill for skill in jd if skill.casefold() not in covered_keys]
    overlap_score = round(len(covered) / len(jd), 4) if jd else 0.0
    return {
        "covered_skills": covered,
        "missing_skills": missing,
        "overlap_score": overlap_score,
    }
