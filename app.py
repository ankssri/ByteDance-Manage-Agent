"""BytePlus ModelArk Managed Agents – demo hub.  Run:  streamlit run app.py"""
import streamlit as st

from ma_client import ArkError
from ui_common import page_header, sidebar

page_header(
    "BytePlus Managed Agents – Demo Hub", "🤖",
    "**Managed Agents** let BytePlus run the whole agent loop for you in the cloud. "
    "You define an *agent* once (model, instructions, tools). Each task runs as a *session* "
    "inside its own private Linux *sandbox*, where the agent can run code, read and write files, "
    "and browse the web. Your app just sends a message and watches the live *event stream*.",
)
client = sidebar()

st.markdown("### Pick a demo from the left menu")
demos = [
    ("📊 1 · Data Analyst", "Upload a CSV and ask a question. The agent writes and runs Python in its sandbox, "
     "creates charts, and writes a report you can download.",
     "File upload & mount · sandbox code execution · output files · live event stream"),
    ("🔎 2 · Research with Approval", "The agent researches a topic on the web. Actions you mark as sensitive pause the "
     "agent until you click Allow or Deny. You can also interrupt it and redirect it.",
     "web_search / web_fetch · tool permission policy (always_ask) · tool confirmation · interrupt"),
    ("🤝 3 · Sales Lead Team", "A lead agent hands work to three helper agents (researcher, scorer, writer) "
     "that work in parallel, then combines their results into a scored lead list.",
     "Multi-agent (multiagent_20261001) · predefined sub-agents · threads"),
    ("🧠 4 · IT Helpdesk with Memory", "A support agent that calls your app's own ticketing tools and remembers each "
     "employee across sessions. A 'Dream' job can clean up and merge its memories.",
     "Custom tools · persistent memory stores · Dream memory consolidation"),
    ("🎬 5 · AI Video Studio", "A Seedance Managed Agent turns a short brief into a video: storyboard, Seedream "
     "keyframes, Seedance clips generated as background tasks, and a composed final video.",
     "base_agent ultra_vision_agent_preview · multimodal toolset · video_generate / image_generate · background tasks"),
]
for title, what, feats in demos:
    with st.container(border=True):
        st.markdown(f"#### {title}")
        st.markdown(what)
        st.caption(feats)

with st.expander("How the pieces fit together"):
    st.markdown(
        """
1. **Agent** – a saved, versioned definition: model, system prompt, tools, skills, sub-agents.
   (`POST /agents`)
2. **Environment** – sandbox settings: network access, pre-installed packages. (`POST /environments`)
3. **Session** – one run of an agent inside an environment; it can have files or memory stores attached.
   (`POST /sessions`)
4. **Events** – your app opens a live stream (`GET /sessions/{id}/events/stream`), sends a
   `user.message` (`POST /sessions/{id}/events`), and receives `agent.message`, `agent.tool_use`,
   `agent.tool_result`, … until `session.status_idle` with `stop_reason = end_turn`.
5. If the agent needs you (an approval, or a custom tool your app must run), the session pauses with
   `stop_reason = requires_action`. Your app answers with `user.tool_confirmation` or `user.custom_tool_result`.

Each demo creates its agents and one shared environment the first time you use it in this browser
session. Use **Clean up** in the sidebar to delete them afterwards.
"""
    )

# ---------------------------------------------------------------- inspector
st.markdown("### 🔍 Inspect an agent or session")
st.caption("Read the exact saved configuration of any agent (e.g. one created in the console), or the events and "
           "background tasks of a session. Useful for learning how console-only features are configured.")
if client is None:
    st.info("Enter your API key in the sidebar to use the inspector.")
else:
    tab_a, tab_s = st.tabs(["Agent", "Session"])
    with tab_a:
        agent_id = st.text_input("Agent ID", placeholder="agent-…", key="insp_agent")
        if st.button("Inspect agent", disabled=not agent_id.strip()):
            try:
                st.json(client.get_agent(agent_id.strip()))
                sessions = client.list_agent_sessions(agent_id.strip())
                st.markdown(f"**Sessions of this agent:** {len(sessions)}")
                for s in sessions:
                    st.code(f"{s.get('id')}  ·  {s.get('status')}  ·  {s.get('title', '')}", language=None)
            except ArkError as e:
                st.error(f"HTTP {e.status}: {e.message}")
            except Exception as e:  # network / TLS problems
                st.error(f"Error ({type(e).__name__}): {str(e)[:200]}. If this is a network/TLS error, check your VPN and retry.")
    with tab_s:
        sid = st.text_input("Session ID", placeholder="sesn-…", key="insp_session")
        types = st.text_input("Only these event types (comma-separated, optional)",
                              placeholder="agent.tool_use, agent.tool_result", key="insp_types")
        if st.button("Inspect session", disabled=not sid.strip()):
            try:
                st.markdown("**Session**")
                st.json(client.get_session(sid.strip()), expanded=False)
                tasks = client.list_tasks(sid.strip())
                st.markdown(f"**Background tasks:** {len(tasks)}")
                for t in tasks:
                    with st.expander(f"{t.get('tool', {}).get('name', '?')} · {t.get('state')} · {t.get('task_id')}"):
                        st.json(client.get_task(sid.strip(), t["task_id"]))
                wanted = {x.strip() for x in types.split(",") if x.strip()}
                events = [e for e in client.iter_events(sid.strip()) if not wanted or e.get("type") in wanted]
                st.markdown(f"**Events:** {len(events)}")
                for e in events:
                    with st.expander(e.get("type", "?")):
                        st.json(e)
            except ArkError as e:
                st.error(f"HTTP {e.status}: {e.message}")
            except Exception as e:  # network / TLS problems
                st.error(f"Error ({type(e).__name__}): {str(e)[:200]}. If this is a network/TLS error, check your VPN and retry.")

# ---------------------------------------------------------------- export
st.markdown("### 📥 Export results")
st.caption("Finds the demo agents (by name) on your account and saves the inputs, transcripts and output "
           "files of all their sessions, plus the helpdesk memory stores, to the local `results/` folder (signed download links are removed; the API key is never written).")
if client is not None and st.button("Export results to results/"):
    from pathlib import Path

    from export_results import discover, export_all

    logs: list[str] = []
    with st.spinner("Finding demo agents, sessions and memory stores…"):
        sids, stores = discover(client, log=logs.append)
    with st.spinner(f"Exporting {len(set(sids))} session(s) and {len(stores)} memory store(s)…"):
        out = export_all(client, sids, Path(__file__).resolve().parent / "results", stores, log=logs.append)
    st.success(f"Exported {len(out)} session(s) to results/")
    st.code("\n".join(logs) or "(nothing to export)", language=None)
