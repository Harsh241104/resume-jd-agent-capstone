import json
from pathlib import Path

from fastmcp import FastMCP

from src.agent.tools import compute_skill_overlap as compute_overlap


mcp = FastMCP("resume-jd-tools")


@mcp.tool
def compute_skill_overlap(resume_skills: list[str], jd_skills: list[str]) -> dict:
    """Compute deterministic skill overlap and missing skills."""
    return compute_overlap(resume_skills, jd_skills)


@mcp.tool
def save_prep_sheet(prep_sheet: dict) -> str:
    """Save a prep sheet JSON file and return its path."""
    output_dir = Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "prep_sheet.json"
    path.write_text(json.dumps(prep_sheet, indent=2), encoding="utf-8")
    return str(path)


if __name__ == "__main__":
    mcp.run(transport="stdio")
