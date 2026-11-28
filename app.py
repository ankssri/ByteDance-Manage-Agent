"""BytePlus ModelArk Managed Agents – demo hub.  Run:  streamlit run app.py"""
import streamlit as st

from ui_common import page_header, sidebar

page_header(
    "BytePlus Managed Agents – Demo Hub", "🤖",
    "**Managed Agents** let BytePlus run the whole agent loop for you in the cloud. "
    "You define an *agent* once (model, instructions, tools). Each task runs as a *session* "
    "inside its own private Linux *sandbox*, where the agent can run code, read and write files, "
    "and browse the web. Your app just sends a message and watches the live *event stream*.",
)
sidebar()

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
