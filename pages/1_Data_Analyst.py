"""Demo 1 – Data Analyst: upload a dataset, the agent analyses it with Python in its sandbox."""
from pathlib import Path

import streamlit as st

from ma_client import ArkError, user_message
from ui_common import (drive, ensure_agent, ensure_environment, new_session, page_header, render_log,
                       render_outputs, render_session_stats, require_client, reset_state, short_id,
                       start_turn, toolset, ui_user, demo_state)

page_header(
    "Data Analyst Agent", "📊",
    "Upload a CSV or Excel file and describe what you want to know. The agent gets its **own Linux sandbox** with "
    "Python, writes and runs analysis code there, draws charts, and saves a report. Every step it takes is "
    "streamed to this page live.",
    ["Files API upload", "file mounted at /mnt/session/uploads", "bash + Python in sandbox",
     "/mnt/session/outputs artifacts", "SSE event stream", "follow-up turns in the same session"],
)
client = require_client()
S = demo_state("analyst")

SYSTEM = """You are a senior data analyst working inside a Linux sandbox.
Python 3 with pandas, matplotlib and seaborn is available (pip install anything else you need).

How you work:
1. Inspect the dataset first (shape, columns, dtypes, missing values) before drawing conclusions.
2. Clean the data where needed and state any assumptions.
3. Answer the user's question with real numbers computed from the data – never invent figures.
4. Create 2-4 clear, well-labelled charts and save them as PNG files in /mnt/session/outputs/.
5. Write a concise report to /mnt/session/outputs/report.md with: Executive summary, Key findings
   (with numbers), Charts (refer to the PNG file names), Recommendations, and Method & assumptions.
6. Finish with a short chat reply summarising the top findings in markdown (bullets + a small table).

Input files under /mnt/session/uploads/ are read-only. Only files in /mnt/session/outputs/ are delivered to the user."""

PRESETS = {
    "Executive overview": "Give me an executive overview of this sales data: overall revenue and margin trends by month, "
                          "best and worst regions and categories, and the 3 most important insights for management.",
    "Discount effectiveness": "Do discounts actually increase revenue and margin? Compare orders with and without discount "
                              "by channel and category, and recommend a discount policy.",
    "Seasonality & forecast": "Analyse seasonality (monthly and weekday) and produce a simple 3-month revenue forecast "
                              "with a chart. Explain the method in plain language.",
    "Customer & ratings": "How do new vs returning customers differ in basket size, revenue and rating? "
                          "Which categories have the lowest ratings and what should we do?",
    "Custom question…": "",
}
SAMPLE = Path(__file__).resolve().parent.parent / "sample_data" / "retail_sales_2025.csv"


def build_agent(model: str) -> dict:
    return {"name": f"demo-data-analyst-{short_id()}", "description": "Analyses uploaded datasets with Python",
            "model": {"id": model}, "system": SYSTEM, "tools": [toolset("always_allow")]}


if not S["session_id"]:
    st.subheader("1 · Choose your data")
    up = st.file_uploader("Upload CSV / Excel / JSON", type=["csv", "xlsx", "xls", "json"])
    if up is None:
        st.caption(f"No file uploaded – the sample dataset **{SAMPLE.name}** (8.8k retail orders, 2025) will be used.")
        with st.expander("Preview sample data"):
            import pandas as pd
            st.dataframe(pd.read_csv(SAMPLE).head(20), width="stretch")
    st.subheader("2 · What should the agent find out?")
    preset = st.selectbox("Task", list(PRESETS))
    task = st.text_area("Instructions", value=PRESETS[preset], height=110)
    if st.button("🚀 Start analysis", type="primary", disabled=not task.strip()):
        name, data = (up.name, up.getvalue()) if up else (SAMPLE.name, SAMPLE.read_bytes())
        try:
            with st.status("Setting up…", expanded=True) as s:
                s.write("Creating / reusing sandbox environment")
                env_id = ensure_environment(client)
                s.write("Creating / reusing the analyst agent")
                agent = ensure_agent(client, "analyst", build_agent)
                s.write(f"Uploading `{name}` via the Files API")
                f = client.upload_file(name, data, up.type if up and up.type else "text/csv")
                s.write("Starting a session with the file mounted")
                new_session(client, S, agent, env_id, f"Data analysis – {name}",
                            [{"type": "file", "file_id": f["id"], "mount_path": f"data/{name}"}])
                s.update(label="Ready – the agent is starting", state="complete")
        except ArkError as e:
            st.error(f"HTTP {e.status} from `{e.method} {e.path}`: {e.message}")
            st.stop()
        msg = (f"The dataset is mounted at /mnt/session/uploads/data/{name}\n\nTask: {task}\n\n"
               "Save the charts (PNG) and report.md into /mnt/session/outputs/.")
        start_turn(S, [user_message(msg)], [ui_user(task, f"📎 {name} mounted at /mnt/session/uploads/data/{name}")])
else:
    c1, c2 = st.columns([4, 1])
    c1.caption("Ask follow-up questions below – the agent keeps its files and Python state in the same session.")
    if c2.button("🆕 New analysis", disabled=S["running"]):
        reset_state("analyst")
        st.rerun()
    render_session_stats(S)

render_log(S)
drive(client, S)
render_outputs(client, S)

if S["session_id"] and not S["running"]:
    q = st.chat_input("Ask a follow-up, e.g. 'Break the North region down by channel and add a chart'")
    if q:
        start_turn(S, [user_message(q + "\n\n(Save any new charts/files to /mnt/session/outputs/.)")], [ui_user(q)])
