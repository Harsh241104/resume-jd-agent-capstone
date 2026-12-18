from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama
from langgraph.graph import END, StateGraph

from src.agent.tools import compute_skill_overlap
from src.config import SETTINGS
from src.models import InterviewQuestions, SkillExtraction
from src.prompts import (
    INTERVIEW_QUESTIONS_SYSTEM,
    INTERVIEW_QUESTIONS_USER,
    SKILL_EXTRACTION_SYSTEM,
    SKILL_EXTRACTION_USER,
)


class AgentState(TypedDict, total=False):
    resume_text: str
    jd_text: str
    resume_skills: list[str]
    jd_skills: list[str]
    covered_skills: list[str]
    missing_skills: list[str]
    overlap_score: float
    questions: list[str]


def make_llm() -> ChatOllama:
    return ChatOllama(
        model=SETTINGS.ollama_model,
        base_url=SETTINGS.ollama_base_url,
        num_ctx=SETTINGS.num_ctx,
        disable_streaming=True,
        reasoning=False,
        temperature=0,
    )


def extract_skills(state: AgentState) -> dict:
    llm = make_llm().with_structured_output(SkillExtraction)

    def extract(text: str, source_type: str) -> list[str]:
        response = llm.invoke(
            [
                SystemMessage(content=SKILL_EXTRACTION_SYSTEM),
                HumanMessage(
                    content=SKILL_EXTRACTION_USER.format(source_type=source_type, text=text)
                ),
            ]
        )
        return sorted({skill.strip() for skill in response.skills if skill.strip()})

    return {
        "resume_skills": extract(state["resume_text"], "resume"),
        "jd_skills": extract(state["jd_text"], "job description"),
    }


def score_gap(state: AgentState) -> dict:
    result = compute_skill_overlap(state["resume_skills"], state["jd_skills"])
    return {
        "covered_skills": result["covered_skills"],
        "missing_skills": result["missing_skills"],
        "overlap_score": result["overlap_score"],
    }


def generate_questions(state: AgentState) -> dict:
    llm = make_llm().with_structured_output(InterviewQuestions)
    response = llm.invoke(
        [
            SystemMessage(content=INTERVIEW_QUESTIONS_SYSTEM),
            HumanMessage(
                content=INTERVIEW_QUESTIONS_USER.format(
                    resume_skills=", ".join(state["resume_skills"]),
                    jd_skills=", ".join(state["jd_skills"]),
                    missing_skills=", ".join(state["missing_skills"]),
                )
            ),
        ]
    )
    return {"questions": response.questions}


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("extract_skills", extract_skills)
    graph.add_node("score_gap", score_gap)
    graph.add_node("generate_questions", generate_questions)
    graph.set_entry_point("extract_skills")
    graph.add_edge("extract_skills", "score_gap")
    graph.add_edge("score_gap", "generate_questions")
    graph.add_edge("generate_questions", END)
    return graph.compile()
