"""Demo 2 – Research agent with human-in-the-loop approval of sensitive tool calls."""
import streamlit as st

from ma_client import ArkError, user_message
from ui_common import (demo_state, drive, ensure_agent, ensure_environment, new_session, page_header,
                       render_log, render_outputs, render_pending_approvals, render_session_stats,
                       require_client, reset_state, short_id, start_turn, toolset, ui_user)

page_header(
    "Research Agent with Human Approval", "🔎",
    "The agent researches a topic on the live web and writes a sourced brief. You decide which tools are "
    "**sensitive**. When the agent wants to use one of them, it **pauses**, and you choose *Allow* or *Deny* here. "
    "You can also interrupt it at any time, or send a message while it works to steer it.",
    ["web_search / web_fetch tools", "permission_policy: always_ask", "stop_reason: requires_action",
     "user.tool_confirmation (allow / deny + reason)", "user.interrupt", "messages queued while running"],
)
client = require_client()
S = demo_state("research")

SYSTEM = """You are a meticulous market & technology research analyst.
Use web_search to find sources. Search snippets are NOT enough: before writing, you MUST open and read at least
two of the most relevant pages with web_fetch (one URL per web_fetch call), preferring primary and recent sources
such as government sites, company filings and official announcements.
Every factual claim in your final brief must cite a source as a markdown link. If you cannot verify something, say so.
If a tool call is denied by the user, respect it, adapt your plan, and continue with other sources.

Deliverable – write /mnt/session/outputs/research_brief.md containing:
# <Title>
## Executive summary (5 bullets)
## Key findings (with citations)
## Key players / options (markdown table)
## Risks & open questions
## Sources (numbered list of links)
Then reply in chat with the executive summary and the path of the brief."""

TOOLS = ["web_search", "web_fetch", "bash", "write"]
TOOL_HELP = {"web_search": "searching the web", "web_fetch": "opening a web page",
             "bash": "running shell commands", "write": "writing files"}
EXAMPLES = [
    "Competitive landscape of EV battery makers in Southeast Asia in 2026",
    "Current state of open-weight LLMs for enterprise on-prem deployment: leading models, licenses, hardware needs",
    "How are Indonesian e-commerce companies using AI for customer service? Notable vendors and case studies",
    "Pros and cons of vector databases vs Postgres pgvector for RAG at 10M documents",
]


def agent_builder(ask_tools: list[str]):
    def build(model: str) -> dict:
        configs = [{"name": t, "enabled": True, "permission_policy": {"type": "always_ask"}} for t in ask_tools]
        return {"name": f"demo-researcher-{short_id()}", "description": "Web research with approval gates",
                "model": {"id": model}, "system": SYSTEM, "tools": [toolset("always_allow", configs=configs)]}
    return build


if not S["session_id"]:
    ex = st.selectbox("Example topics", ["(type your own)"] + EXAMPLES)
    topic = st.text_area("Research topic", value="" if ex.startswith("(") else ex, height=80)
    depth = st.radio("Depth", ["Quick (≈5 sources)", "Standard (≈10 sources)", "Deep (15+ sources)"],
                     index=0, horizontal=True)
    ask = st.multiselect("Tools that need your approval before each use", TOOLS, default=["web_fetch"],
                         format_func=lambda t: f"{t} – {TOOL_HELP[t]}")
    st.caption("Tip: keep `web_fetch` selected to see the pause & approve flow. All other tools run automatically.")
    if st.button("🚀 Start research", type="primary", disabled=not topic.strip()):
        try:
            with st.spinner("Creating agent (with your approval policy) and session…"):
                env_id = ensure_environment(client)
                agent = ensure_agent(client, "researcher:" + ",".join(sorted(ask)), agent_builder(sorted(ask)))
                new_session(client, S, agent, env_id, f"Research – {topic[:60]}")
        except ArkError as e:
            st.error(f"HTTP {e.status} from `{e.method} {e.path}`: {e.message}")
            st.stop()
        S["extra"]["ask"] = ask
        msg = f"Research topic: {topic}\nDepth: {depth}."
        start_turn(S, [user_message(msg)], [ui_user(topic, f"Depth: {depth} · approval needed for: "
                                                    f"{', '.join(ask) or 'nothing'}")])
else:
    c1, c2 = st.columns([4, 1])
    c1.caption(f"Approval required for: **{', '.join(S['extra'].get('ask') or []) or 'nothing'}**"
               + (" · auto-approve is ON" if S["auto_allow"] else ""))
    if c2.button("🆕 New research", disabled=S["running"]):
        reset_state("research")
        st.rerun()
    render_session_stats(S)

# The chat box is created before drive() so it stays usable while the agent is running
# (st.chat_input is always pinned to the bottom of the page).
if S["session_id"] and not S["pending"]:
    placeholder = ("Steer the agent while it works, e.g. 'Focus on Indonesia only'" if S["running"]
                   else "Ask a follow-up, e.g. 'Add a section on pricing'")
    q = st.chat_input(placeholder)
    if q:
        start_turn(S, [user_message(q)], [ui_user(q, "sent while the agent was running" if S["running"] else "")])

render_log(S)
render_pending_approvals(S)
drive(client, S)
render_outputs(client, S, "📦 Research brief")
