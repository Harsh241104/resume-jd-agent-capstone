$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
ollama pull qwen3:4b
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$python = ".\.venv\Scripts\python.exe"
if (!(Test-Path $python)) {
    python -m venv .venv
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
}
& $python -m pip install -e .
if ($LASTEXITCODE) { exit $LASTEXITCODE }
if (!(Test-Path .env)) { Copy-Item .env.example .env }
& $python -m streamlit run src/app.py
exit $LASTEXITCODE
