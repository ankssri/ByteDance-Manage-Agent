"""Demo 3 – Multi-agent sales lead screening: a lead agent coordinating 3 specialist sub-agents."""
import streamlit as st

from ma_client import ArkError, user_message
from ui_common import (demo_state, drive, ensure_agent, ensure_environment, new_session, page_header,
                       refresh_threads, render_log, render_outputs, render_session_stats, require_client,
                       reset_state, resources, short_id, start_turn, toolset, ui_user, model_id)

page_header(
    "Sales Lead Screening Team (Multi-Agent)", "🤝",
    "A **lead agent** manages three specialist **sub-agents**. The *Researcher* looks up each company on the web, "
    "the *Scorer* rates each company against your ideal customer profile, and the *Writer* drafts outreach emails "
    "for the best leads. The sub-agents work **in parallel threads** that share one sandbox, and the lead combines "
    "their results.",
    ["multiagent_20261001", "predefined sub-agents", "parallel threads", "agent.thread_message_* events",
     "GET /sessions/{id}/threads", "shared sandbox files"],
)
client = require_client()
S = demo_state("sales")
S["track_threads"] = True

ROLES = {
    "researcher": ("🔎 Researcher",
                   "You are a B2B company researcher. For the company you are given, use web_search and web_fetch to "
                   "find: what they do, industry, HQ & markets, approximate size (employees / revenue), recent news "
                   "(last 12 months), tech stack or AI initiatives, and likely pain points. Cite source URLs. "
                   "Return a compact structured profile (markdown bullets). Do not score the company.",
                   [toolset("always_allow")]),
    "scorer": ("📈 Scorer",
               "You are a lead-qualification analyst. Given company research profiles and an Ideal Customer Profile "
               "(ICP), score each company 0-100 for fit, assign tier A (>=75), B (50-74) or C (<50), and give a "
               "2-sentence rationale referencing concrete evidence. Be strict and consistent. Do not browse the web.",
               [toolset("always_allow", configs=[{"name": "web_search", "enabled": False},
                                                  {"name": "web_fetch", "enabled": False}])]),
    "writer": ("✍️ Writer",
               "You are an SDR copywriter. Given a company profile, its fit rationale and our product description, "
               "write a personalised cold email (subject + max 120 words) that references one specific, recent fact "
               "about the company and ends with a soft call to action. No hype, no buzzwords.",
               [toolset("always_allow", configs=[{"name": "web_search", "enabled": False},
                                                  {"name": "web_fetch", "enabled": False}])]),
}


def make_member(role: str, suffix: str):
    pretty, system, tools = ROLES[role]

    def build(model: str) -> dict:
        return {"name": f"{role}-{suffix}", "display_name": pretty, "description": f"Sales team {role}",
                "model": {"id": model}, "system": system, "tools": tools}
    return build


def make_lead(members: dict, suffix: str):
    r, s, w = (members[k]["name"] for k in ("researcher", "scorer", "writer"))
    system = f"""You are the Sales Development Lead. You coordinate a team of sub-agents:
- `{r}`: researches ONE company on the web per task
- `{s}`: scores companies against the ICP
- `{w}`: writes a personalised outreach email for ONE company per task

Process for the list of companies the user gives you:
1. Delegate research of EACH company to `{r}` as separate tasks so they run in parallel. Do not research yourself.
2. When all research is back, send all profiles plus the ICP to `{s}` for scoring.
3. For every tier A or B company, ask `{w}` for an outreach email (in parallel).
4. Write /mnt/session/outputs/lead_scores.csv with columns:
   company,score,tier,industry,hq,size,rationale
   and /mnt/session/outputs/lead_report.md with a ranked summary table, each company's profile highlights,
   and the outreach emails.
5. Reply in chat with a ranked markdown table (company, score, tier, one-line rationale) and next steps."""

    def build(model: str) -> dict:
        return {
            "name": f"sales-lead-{suffix}", "display_name": "🧭 Lead", "description": "Coordinates the sales team",
            "model": {"id": model}, "system": system, "tools": [toolset("always_allow")],
            "multiagent": {
                "type": "multiagent_20261001",
                "subagents": {
                    "type": "enabled",
                    "inline_agents": {"type": "disabled"},
                    "predefined_agents": [{"type": "agent", "id": m["id"], "version": m["version"]}
                                          for m in members.values()],
                },
            },
        }
    return build


def ensure_team() -> dict:
    """Create the 3 members first (the lead needs their ids + versions), then the lead."""
    res = resources()
    suffix = res.setdefault("sales_suffix", short_id())
    members = {role: ensure_agent(client, f"sales-{role}", make_member(role, suffix)) for role in ROLES}
    lead = ensure_agent(client, "sales-lead", make_lead(members, suffix))
    S["agent_labels"] = {m["name"]: ROLES[role][0] for role, m in members.items()}
    S["agent_labels"][lead["name"]] = "🧭 Lead"
    return lead


STATUS_ICON = {"running": "🟢", "idle": "⚪", "rescheduling": "🟡", "terminated": "🔴", "archived": "📦"}


def render_team(S_: dict, ph=None) -> None:
    box = ph.container() if ph is not None else st.container()
    with box:
        threads = S_["thread_list"]
        if not threads:
            st.caption("No threads yet – they appear as the lead delegates work.")
            return
        children: dict = {}
        for th in threads:
            children.setdefault(th.get("parent_thread_id"), []).append(th)

        def walk(parent, depth):
            for th in children.get(parent, []):
                name = th.get("agent_name") or th.get("name") or "agent"
                label = S_["agent_labels"].get(name, name)
                st.markdown(f"{'&nbsp;' * 6 * depth}{'↳ ' if depth else ''}{STATUS_ICON.get(th.get('status'), '⚫')} "
                            f"**{label}** · `{th.get('status', '?')}`", unsafe_allow_html=True)
                walk(th.get("id"), depth + 1)
        walk(None, 0)
        orphans = [th for th in threads if th.get("parent_thread_id") and
                   th.get("parent_thread_id") not in {t.get("id") for t in threads}]
        for th in orphans:
            st.markdown(f"↳ {STATUS_ICON.get(th.get('status'), '⚫')} **{th.get('agent_name', 'agent')}**")


DEFAULT_PRODUCT = ("BytePlus ModelArk – an enterprise AI platform offering LLM, image & video generation APIs and "
                   "Managed Agents with pay-as-you-go pricing, data residency in Southeast Asia, and SLAs.")
DEFAULT_ICP = ("Digital-first companies in Southeast Asia with 500+ employees, high customer-interaction volume "
               "(e-commerce, travel, fintech, gaming, media), visible AI/automation initiatives, and an in-house "
               "engineering team.")
DEFAULT_COMPANIES = "Traveloka\nCarousell\nGCash"

if not S["session_id"]:
    c1, c2 = st.columns(2)
    product = c1.text_area("What we sell", DEFAULT_PRODUCT, height=120)
    icp = c2.text_area("Ideal customer profile (ICP)", DEFAULT_ICP, height=120)
    companies = st.text_area("Companies to screen (one per line, 2–6 recommended)", DEFAULT_COMPANIES, height=120)
    names = [c.strip() for c in companies.splitlines() if c.strip()]
    if st.button(f"🚀 Screen {len(names)} companies", type="primary", disabled=not names):
        try:
            with st.status("Assembling the team…", expanded=True) as s:
                env_id = ensure_environment(client)
                s.write("Creating Researcher, Scorer and Writer sub-agents")
                lead = ensure_team()
                s.write("Creating the Lead agent with `multiagent_20261001` and the 3 predefined members")
                new_session(client, S, lead, env_id, f"Lead screening – {', '.join(names)[:60]}")
                s.update(label="Team ready", state="complete")
        except ArkError as e:
            st.error(f"HTTP {e.status} from `{e.method} {e.path}`: {e.message}")
            if "multiagent" in str(e.body).lower():
                st.info("Multi-agent may not be enabled for this model/account yet. Try another model in the sidebar.")
            st.stop()
        msg = (f"Our product: {product}\n\nICP: {icp}\n\nCompanies to screen:\n" +
               "\n".join(f"- {n}" for n in names))
        start_turn(S, [user_message(msg)], [ui_user("Screen these companies: " + ", ".join(names),
                                                    f"Model: {model_id()}")])
else:
    c1, c2 = st.columns([4, 1])
    if c2.button("🆕 New screening", disabled=S["running"]):
        reset_state("sales")
        st.rerun()
    render_session_stats(S)

if S["session_id"]:
    left, right = st.columns([2.3, 1])
    with right:
        st.markdown("#### 👥 Team threads")
        team_ph = st.empty()
        render_team(S, team_ph)
        if not S["running"] and st.button("🔄 Refresh threads"):
            refresh_threads(client, S)
            st.rerun()
    with left:
        st.markdown("#### Activity feed")
        render_log(S)
        drive(client, S, on_threads=lambda s: render_team(s, team_ph))
    render_outputs(client, S, "📦 Scored leads & report")
    if not S["running"]:
        q = st.chat_input("Follow up, e.g. 'Add Shopee and Xendit to the list' or 'Rewrite the emails in Bahasa'")
        if q:
            start_turn(S, [user_message(q)], [ui_user(q)])
