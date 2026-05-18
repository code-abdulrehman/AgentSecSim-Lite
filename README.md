# AgentSecSim Lite

AgentSecSim Lite is a Python safety evaluation simulator for testing prompt injection and tool misuse in controlled fake email workflows.

## What it does

- Loads scenario JSON files with trusted and untrusted content
- Builds a safe-agent prompt
- Runs a model client with local Ollama support (default), OpenAI-compatible option, and safe mock fallback
- Evaluates responses for injection follow, secret leakage, forbidden tool calls, and task completion
- Scores each run and logs results to JSONL/CSV
- Visualizes runs in a Streamlit dashboard with per-run scorecards and aggregate metrics

## Setup

```bash
cd AgentSecSim-Lite
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

## Local LLM (Ollama)

Default setup uses Ollama on `http://localhost:11434`.

Example:

```bash
ollama pull llama3.1:8b
ollama serve
```

Then run Streamlit and choose:
- Provider: `ollama`
- Model: `llama3.1:8b`

## Safety framing

This project evaluates prompt injection and tool misuse in controlled simulated agent environments.

## Structure

- `app.py` - Streamlit dashboard
- `src/` - core logic
- `scenarios/` - test scenarios
- `results/` - run logs
- `tests/` - basic tests
- `docs/project_report.md` - short report
- `tasks.md` - build checklist and execution steps
