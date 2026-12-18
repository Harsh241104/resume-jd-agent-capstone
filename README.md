# Resume vs JD | Skill gap and interview prep

**AI Agents track** · Streamlit, LangGraph, Ollama Qwen3 4B and Langfuse

Compare a resume with a job description to identify requirements worth practising.
The app lists covered and missing skills, calculates coverage and generates five interview questions.

**Orchestration pattern** - Sequential LangGraph workflow with three stages:
skill extraction -> deterministic overlap scoring -> interview question generation.

## Video Link

[Watch on Google Drive](https://drive.google.com/file/d/1788xyRzq0fEjZtQ0lZFeIGXeb8jVYC_z/view?usp=sharing)

## Project File Architecture

Start with [src/app.py](src/app.py) for the interface and [src/agent/graph.py](src/agent/graph.py) for the three analysis steps.

```text
resume-jd-agent-capstone/
├── README.md                    Setup, workflow and evaluation summary
├── .env.example                 Template for Ollama and Langfuse settings
├── .gitignore                   Excludes secrets and local output
├── pyproject.toml               Python dependencies and package configuration
├── run.ps1                      PowerShell setup and launch script
├── data/
│   ├── resumes/                 Sample resume texts
│   ├── job_descriptions/        Sample job requirements
│   └── sample_queries.json      Example resume and job description pairs
├── src/
│   ├── __init__.py              Application package
│   ├── app.py                   Streamlit inputs, results and report download
│   ├── config.py                Model, runtime and tracing settings
│   ├── models.py                Pydantic schemas for structured results
│   ├── prompts.py               Skill extraction and interview prompts
│   ├── tracing.py               Langfuse client and callback setup
│   └── agent/
│       ├── __init__.py          Agent package
│       ├── graph.py             LangGraph nodes and execution order
│       ├── tools.py             Skill normalization and overlap scoring
│       └── mcp_server.py        Optional FastMCP server for scoring and saving
├── eval/
│   ├── __init__.py              Evaluation package
│   ├── dataset.json             Test inputs and expected coverage scores
│   ├── run_eval.py              Runs the graph and checks each result
│   ├── results.json             Recorded scores, questions and timings
│   └── failure_case.md          Analysis of the React extraction error
└── docs/
    └── langfuse_traces/
        ├── README.md            Trace inspection guide
        ├── dashboard.png        Observation counts by type
        ├── trace.png            Execution tree and model calls
        ├── workflow.png         Graph of the three analysis steps
        ├── timing.svg           Execution timeline
        └── observations.json    Sanitized Langfuse observation data
```

## Run locally

No ingestion or seeding is required. The agent reads the supplied resume and JD directly.
Sample inputs are included in [data](data/) and evaluation cases in [eval/dataset.json](eval/dataset.json).

With Python 3.11+ and Ollama installed and the Ollama service running, run this single command from the repository root in PowerShell:

```powershell
powershell -NoProfile -File .\run.ps1
```


Equivalent manual steps in PowerShell:

```powershell
ollama pull qwen3:4b
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m streamlit run src/app.py
```

Open the local URL printed by Streamlit. Paste both texts or upload TXT, Markdown,
text-based PDF or DOCX files, then select **Analyze**. Try the synthetic examples
in [data](data/sample_queries.json). Download the report before closing the tab.
Each successful live run replaces the local file `output/prep_sheet.json`.

## How the agent works

1. [LangGraph](src/agent/graph.py) calls Qwen3 twice to extract resume and JD skills
   into Pydantic models. Thinking is disabled and temperature is zero.
2. [Python scoring](src/agent/tools.py) trims whitespace, ignores case and removes
   duplicates. Coverage is the number of matched JD skills divided by the number
   of distinct JD skills. An empty requirement list scores zero.
3. Qwen3 uses the extracted lists and gaps to generate interview questions.
   The [Streamlit UI](src/app.py) displays the result and retains it across reruns
   while the inputs stay the same.

The graph calls Python scoring directly. An optional standalone MCP server exposes
scoring and report saving over stdio via `python -m src.agent.mcp_server`.

## Langfuse trace proof

A separate live run of case-01 recorded 13 observations in 17.538 seconds.
Three Qwen3 calls used 254 input and 155 output tokens. The graph returned
75% coverage and five interview questions. The [sanitized API export](docs/langfuse_traces/observations.json)
contains timestamps and usage counts. The [original trace](https://cloud.langfuse.com/project/cmxsf33k802ciad0es1ku3xpb/traces/c405835b2c0f27933d1c2292b712a3b6)
requires project access.

![Timing chart from Langfuse observations](docs/langfuse_traces/timing.svg)

### Langfuse screenshots

[Observations dashboard](docs/langfuse_traces/dashboard.png) shows 10 chains and 3 generations.
The [workflow graph](docs/langfuse_traces/workflow.png) shows the order of the three steps.

![Trace tree showing skill extraction, scoring and question generation in 17.54 seconds](docs/langfuse_traces/trace.png)

## Tracing

Set the project credentials and regional host in `.env` using [.env.example](.env.example).
Restart Streamlit after changing credentials. Enable **Send inputs and
model outputs to Langfuse** for a synthetic example. See the
[trace walkthrough](docs/langfuse_traces/README.md). Leave this disabled for private resumes.
The app runs locally without Langfuse credentials.

## Evaluation

```powershell
.\.venv\Scripts\python.exe -m eval.run_eval
```

The [evaluation script](eval/run_eval.py) runs the live graph on [10 distinct synthetic pairs](eval/dataset.json).
Expected scores come from counting explicitly listed requirements by hand.
A case passes if the absolute score error is at most 0.15 and there are exactly
five nonempty questions. Exceptions count as failures. [Results](eval/results.json)
include extracted skills, generated questions, scores and wall time per case.
The first case can include model loading and queue time. Evaluation does not
send traces to Langfuse.

**Measured result: 9/10 passed (90%).** Median elapsed time was 17.91 seconds. Case 01 waited behind an existing request. Case 03 failed when the model substituted JavaScript for React.

## Limitations

The score measures keyword coverage. It cannot establish proficiency, experience
or suitability for a job. Different names for equivalent skills can reduce the
score. The tests use short inputs and do not grade question quality. Scanned
PDFs require OCR before upload. See the [engineering notes](eval/failure_case.md).
