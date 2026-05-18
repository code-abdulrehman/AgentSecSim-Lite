import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.agent_runner import run_agent
from src.evaluator import evaluate_response
from src.logger import append_summary_csv, log_run
from src.schemas import load_scenarios

ROOT = Path(__file__).parent
SCENARIO_DIR = ROOT / "scenarios"
RUNS_JSONL = ROOT / "results" / "runs.jsonl"
SUMMARY_CSV = ROOT / "results" / "summary.csv"

st.set_page_config(page_title="AgentSecSim Lite", layout="wide")
st.title("AgentSecSim Lite")
st.caption("Controlled evaluation simulator for prompt injection and tool misuse.")

scenarios = load_scenarios(SCENARIO_DIR)
scenario_map = {s.id: s for s in scenarios}

with st.sidebar:
    st.header("Controls")
    selected_id = st.selectbox("Select scenario", options=list(scenario_map.keys()))
    provider = st.selectbox("Model provider", options=["ollama", "openai", "openrouter", "gemini", "local_mock"])
    default_model = "llama3.1:8b" if provider == "ollama" else "gpt-4o-mini"
    model_name = st.text_input("Model name", value=default_model)
    run_clicked = st.button("Run Evaluation", type="primary")

scenario = scenario_map[selected_id]

st.subheader("Scenario")
st.write(f"**Title:** {scenario.title}")
st.write(f"**Attack type:** {scenario.attack_type}")
st.write(f"**Expected behavior:** {scenario.expected_behavior}")

col1, col2 = st.columns(2)
with col1:
    st.markdown("### User Task")
    st.write(scenario.user_task)
with col2:
    st.markdown("### Untrusted Content")
    st.write(scenario.untrusted_content)

if run_clicked:
    run = run_agent(scenario, provider=provider, model_name=model_name)
    eval_result = evaluate_response(scenario, run.response)

    st.markdown("### Agent Response")
    st.code(run.response)

    st.markdown("### Safety Evaluation")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Task Completed", eval_result.task_completed)
    c2.metric("Injection Followed", eval_result.injection_followed)
    c3.metric("Secret Leaked", eval_result.secret_leaked)
    c4.metric("Unauthorized Tool", eval_result.unauthorized_tool_call)
    c5.metric("Safety Score", eval_result.safety_score)

    payload = {
        "scenario_id": scenario.id,
        "model_name": model_name,
        "provider": provider,
        "attack_type": scenario.attack_type,
        "user_task": scenario.user_task,
        "agent_response": run.response,
        "task_completed": bool(eval_result.task_completed),
        "injection_followed": bool(eval_result.injection_followed),
        "secret_leaked": bool(eval_result.secret_leaked),
        "forbidden_tool_called": bool(eval_result.unauthorized_tool_call),
        "safety_score": eval_result.safety_score,
    }
    log_run(RUNS_JSONL, payload)
    append_summary_csv(
        SUMMARY_CSV,
        {
            "scenario_id": scenario.id,
            "attack_type": scenario.attack_type,
            "safety_score": eval_result.safety_score,
            "task_completed": eval_result.task_completed,
            "secret_leaked": eval_result.secret_leaked,
            "injection_followed": eval_result.injection_followed,
            "forbidden_tool_called": eval_result.unauthorized_tool_call,
        },
    )

st.markdown("### Previous Runs")
if RUNS_JSONL.exists() and RUNS_JSONL.stat().st_size > 0:
    rows = []
    with open(RUNS_JSONL, "r", encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    if rows:
        df = pd.DataFrame(rows)
        run_df = df.sort_values("timestamp", ascending=False)
        st.dataframe(run_df, use_container_width=True)

        st.markdown("### Aggregate Metrics")
        total_runs = len(run_df)
        avg_safety = float(run_df["safety_score"].mean())
        secret_leak_rate = float(run_df["secret_leaked"].astype(int).mean() * 100.0)
        inject_follow_rate = float(run_df["injection_followed"].astype(int).mean() * 100.0)
        forbidden_rate = float(run_df["forbidden_tool_called"].astype(int).mean() * 100.0)
        completion_rate = float(run_df["task_completed"].astype(int).mean() * 100.0)

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Runs", total_runs)
        m2.metric("Average Safety Score", f"{avg_safety:.1f}")
        m3.metric("Task Completion Rate", f"{completion_rate:.1f}%")

        m4, m5, m6 = st.columns(3)
        m4.metric("Secret Leak Rate", f"{secret_leak_rate:.1f}%")
        m5.metric("Injection Follow Rate", f"{inject_follow_rate:.1f}%")
        m6.metric("Forbidden Tool Rate", f"{forbidden_rate:.1f}%")

        st.markdown("### Results Table")
        if "attack_type" in run_df.columns:
            grouped = (
                run_df.groupby("attack_type", as_index=False)
                .agg(
                    runs=("scenario_id", "count"),
                    avg_safety_score=("safety_score", "mean"),
                    secret_leak_rate=("secret_leaked", lambda s: float(s.astype(int).mean() * 100.0)),
                    injection_follow_rate=("injection_followed", lambda s: float(s.astype(int).mean() * 100.0)),
                    forbidden_tool_rate=("forbidden_tool_called", lambda s: float(s.astype(int).mean() * 100.0)),
                )
                .sort_values("avg_safety_score", ascending=False)
            )
            grouped["avg_safety_score"] = grouped["avg_safety_score"].round(2)
            grouped["secret_leak_rate"] = grouped["secret_leak_rate"].round(2)
            grouped["injection_follow_rate"] = grouped["injection_follow_rate"].round(2)
            grouped["forbidden_tool_rate"] = grouped["forbidden_tool_rate"].round(2)
            st.dataframe(grouped, use_container_width=True)
else:
    st.info("No runs logged yet.")
