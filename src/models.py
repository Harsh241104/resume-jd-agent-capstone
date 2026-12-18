from pydantic import BaseModel, Field


class SkillExtraction(BaseModel):
    skills: list[str] = Field(default_factory=list)


class InterviewQuestions(BaseModel):
    questions: list[str] = Field(default_factory=list)


class GapResult(BaseModel):
    resume_skills: list[str]
    jd_skills: list[str]
    covered_skills: list[str]
    missing_skills: list[str]
    overlap_score: float
    questions: list[str]
