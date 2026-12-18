import json
from pathlib import Path
from time import perf_counter

from src.agent.graph import build_graph
from src.config import SETTINGS
from src.models import GapResult


def main():
    folder = Path(__file__).parent
    cases = json.loads((folder / "dataset.json").read_text())
    assert len({(c["resume_text"], c["jd_text"]) for c in cases}) == len(cases)
    graph = build_graph()
    rows = []
    for case in cases:
        start = perf_counter()
        row = dict(id=case["id"], expected=case["expected_overlap"], passed=False)
        try:
            result = GapResult.model_validate(graph.invoke({
                k: case[k] for k in ("resume_text", "jd_text")
            }))
            row.update(result.model_dump())
            row["passed"] = (abs(result.overlap_score - row["expected"]) <= 0.15
                             and len(result.questions) == 5 and all(q.strip() for q in result.questions))
        except Exception as exc:
            row["error"] = type(exc).__name__
        row["seconds"] = round(perf_counter() - start, 2)
        rows.append(row)
        print(row["id"], row.get("overlap_score", row.get("error")), row["passed"], row["seconds"], flush=True)
        report = dict(model=SETTINGS.ollama_model, passed=sum(r["passed"] for r in rows),
                      completed=len(rows), total=len(cases), results=rows)
        (folder / "results.json").write_text(json.dumps(report, indent=2))
    print(f"Pass rate: {report['passed']}/{len(rows)} ({report['passed']/len(rows):.0%})")


if __name__ == "__main__":
    main()
