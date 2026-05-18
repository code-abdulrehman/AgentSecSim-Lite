AgentSecSim Lite - Execution Tasks

1. Create project structure - done
2. Add Python dependencies - done
3. Add environment template - done
4. Create scenarios (email_001 to email_015) - done
5. Implement schema validation and scenario loader - done
6. Implement model client (Ollama local + OpenAI-compatible + safe mock fallback) - done
7. Implement prompt builder and agent runner with provider/model inputs - done
8. Implement forbidden tool detection helpers - done
9. Implement evaluator and safety scoring - done
10. Implement run logger (JSONL + CSV summary append) - done
11. Build Streamlit dashboard with scorecard, run history, and aggregate metrics - done
12. Add tests for evaluator and scenario loader - done
13. Add README and project report - done
14. Local test run (if pytest installed) - pending

How to execute step by step:
- cd AgentSecSim-Lite
- python -m venv .venv
- source .venv/bin/activate
- pip install -r requirements.txt
- cp .env.example .env
- ollama serve
- ollama pull llama3.1:8b
- streamlit run app.py
