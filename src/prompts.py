SKILL_EXTRACTION_SYSTEM = """Extract concise technical and professional skills from the supplied text.
Return only skills that are explicitly supported. Normalize synonyms (for example,
"JS" to "JavaScript") and remove duplicates."""

SKILL_EXTRACTION_USER = """Extract skills from this {source_type}:

{text}

Return a JSON object with a "skills" array."""

INTERVIEW_QUESTIONS_SYSTEM = """Create practical interview preparation questions for a candidate.
Prioritize missing JD skills, then weak or unclear resume skills.
Do not invent candidate experience."""

INTERVIEW_QUESTIONS_USER = """Create 5 targeted interview questions.

Resume skills: {resume_skills}
JD skills: {jd_skills}
Missing skills: {missing_skills}

Return a JSON object with a "questions" array containing short strings."""
