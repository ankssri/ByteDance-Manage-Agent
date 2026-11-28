"""Demo 4 – IT helpdesk agent: custom tools into *your* systems + persistent memory + Dream."""
import pandas as pd
import streamlit as st

from helpdesk_backend import CUSTOM_TOOLS, SERVICE_STATUS, handle_tool, load_tickets, reset_tickets
from ma_client import DREAM_TERMINAL, ArkError, user_message
from ui_common import (demo_state, drive, ensure_agent, ensure_environment, model_id, new_session, page_header,
                       render_log, render_session_stats, require_client, reset_state, short_id, start_turn,
                       toolset, ui_note, ui_user)

page_header(
    "IT Helpdesk Agent with Memory", "🧠",
    "A support agent for employees. It connects to **your company's own ticketing system** through *custom tools*: "
    "the agent asks, and this app runs the function and sends back the result. It also keeps a **memory store** "
    "for each employee, so a brand-new session tomorrow still knows their laptop, their preferences and their "
    "past issues. A **Dream** job can later tidy and merge those memories.",
    ["custom tools (agent.custom_tool_use → user.custom_tool_result)", "memory_store resource (read_write)",
     "memory CRUD API", "new session, same memory", "Dream consolidation"],
)
client = require_client()
S = demo_state("helpdesk")
hd = st.session_state.setdefault("helpdesk", {"store_id": "", "past_sessions": [], "dream_id": "", "dream": None})

SYSTEM = """You are "Ava", the friendly IT helpdesk agent for Example Corp employees.

Memory: a persistent memory store about the employee is attached to this session. Use your memory tools
(memory_tree, memory_read, memory_write) to access it.
- At the START of every conversation, read the memory notes first so you already know the employee's devices,
  preferences and history. Greet them in a way that shows you remember (briefly).
- Whenever you learn a durable fact (device model & OS, apps used, location / working pattern, communication
  preferences, recurring issues and what fixed them), save or update a small, focused markdown note in the memory
  store, e.g. profile.md, devices.md, issues/vpn.md. Never store passwords, tokens or other secrets.
- Do all memory writes BEFORE your final reply, and send your reply only once (do not repeat it after saving).

Tools from the company IT systems (custom tools, executed by the helpdesk app):
- check_service_status: check for known outages BEFORE troubleshooting network/app problems.
- get_ticket_history: see the employee's previous tickets.
- create_ticket: open a ticket when the problem needs IT staff, or when the employee asks.
Always tell the employee the ticket id you created.

Style: concise, step-by-step, plain language. Ask one clarifying question at a time."""


def build_agent(model: str) -> dict:
    tools = [toolset("always_allow", configs=[{"name": "web_search", "enabled": False},
                                               {"name": "web_fetch", "enabled": False}])] + CUSTOM_TOOLS
    return {"name": f"demo-helpdesk-{short_id()}", "description": "IT helpdesk with memory and ticketing tools",
            "model": {"id": model}, "system": SYSTEM, "tools": tools}


# ------------------------------------------------------------------ setup bar
with st.container(border=True):
    c1, c2, c3 = st.columns([1.2, 1.4, 2.4])
    hd.setdefault("emp", "Alex Tan")
    hd.setdefault("email", "alex.tan@example.com")
    emp = c1.text_input("Employee name", hd["emp"]) or "Employee"
    email = c2.text_input("Employee email", hd["email"])
    hd["emp"], hd["email"] = emp, email
    with c3:
        if hd["store_id"]:
            st.markdown(f"**Memory store:** `{hd['store_id']}`")
            st.caption("Copy this ID to reuse the same memory later, even after restarting the app.")
            if st.button("Use a different memory store", disabled=S["running"]):
                hd.update(store_id="", past_sessions=[], dream_id="", dream=None)
                reset_state("helpdesk")
                st.rerun()
        else:
            cc1, cc2 = st.columns([1, 1])
            if cc1.button(f"➕ Create memory store for {emp}", type="primary"):
                try:
                    ms = client.create_memory_store(
                        f"helpdesk-{emp.lower().replace(' ', '-')}-{short_id()}",
                        f"IT helpdesk memory about employee {emp} ({email}): devices, preferences, past issues.")
                    hd["store_id"] = ms["id"]
                    st.rerun()
                except ArkError as e:
                    st.error(f"HTTP {e.status}: {e.message}")
            existing = cc2.text_input("…or paste an existing store ID", placeholder="memstore-…")
            if existing.strip():
                hd["store_id"] = existing.strip()
                st.rerun()

if not hd["store_id"]:
    st.info("Create (or paste) a memory store for the employee to begin.")
    st.stop()


def start_conversation() -> None:
    env_id = ensure_environment(client)
    agent = ensure_agent(client, "helpdesk", build_agent)
    new_session(client, S, agent, env_id, f"Helpdesk – {emp}",
                [{"type": "memory_store", "memory_store_id": hd["store_id"], "access": "read_write",
                  "instructions": f"Long-term IT helpdesk memory about {emp} ({email}). Read it at the start of "
                                  "every conversation. Keep notes small and topical (.md files); update instead "
                                  "of duplicating. Never store secrets."}])
    hd["past_sessions"].append(S["session_id"])


# chat box (pinned to the bottom of the page)
if not S["running"] and not S["pending"]:
    q = st.chat_input(f"Message as {emp}, e.g. 'My VPN keeps disconnecting when I work from home'")
    if q:
        first = not S["session_id"]
        if first:
            try:
                with st.spinner("Starting a new helpdesk session with the memory store attached…"):
                    start_conversation()
            except ArkError as e:
                st.error(f"HTTP {e.status} from `{e.method} {e.path}`: {e.message}")
                st.stop()
        text = f"[Employee: {emp} <{email}>]\n\n{q}" if first else q
        start_turn(S, [user_message(text)], [ui_user(q)])

tab_chat, tab_mem, tab_tix, tab_dream = st.tabs(["💬 Helpdesk chat", "🧠 Memory store", "🎫 Ticketing system (your app)",
                                                  "🌙 Dream (consolidate memory)"])

# ------------------------------------------------------------------ chat
with tab_chat:
    c1, c2 = st.columns([4, 1.3])
    c1.caption(f"Sessions so far with this memory store: **{len(hd['past_sessions'])}**. Start a new conversation to "
               "see the agent remember across sessions.")
    if c2.button("🌅 New conversation (new session)", disabled=S["running"] or not S["session_id"]):
        reset_state("helpdesk")
        st.rerun()
    render_session_stats(S)
    if not S["session_id"]:
        st.markdown("_Say hi below. Try: “My VPN keeps dropping again”, “I need access to the ERP finance module”, "
                    "or “The printer on level 3 isn't working”. Then start a **new conversation** and say "
                    "“Hi, it's me again” to see the memory at work._")
    render_log(S)
    drive(client, S, custom_tool_handler=handle_tool)

# ------------------------------------------------------------------ memory
with tab_mem:
    st.caption("This is what the agent remembers. It reads and writes these notes itself; you can also edit them "
               "through the memory API.")
    b1, b2 = st.columns([1, 3])
    if b1.button("🔄 Refresh"):
        st.rerun()
    if b2.button("🌱 Seed an example profile note"):
        try:
            client.create_memory(hd["store_id"], "/profile.md",
                                 f"# {emp}\n- Email: {email}\n- Laptop: MacBook Pro 14\" (M3, 2024), macOS 15\n"
                                 "- Works remotely from Singapore on Mondays and Fridays\n"
                                 "- Prefers short step-by-step instructions with screenshots\n")
            st.success("Added /profile.md")
        except ArkError as e:
            st.error(f"HTTP {e.status}: {e.message}")
    try:
        mems = [m for m in client.list_memories(hd["store_id"]) if m.get("type", "memory") == "memory"]
    except ArkError as e:
        mems = []
        st.error(f"Could not list memories: HTTP {e.status} {e.message}")
    if not mems:
        st.info("The memory store is empty. Chat with the agent – it will start writing notes.")
    for m in mems:
        with st.expander(f"📝 {m.get('path')}"):
            try:
                full = client.get_memory(hd["store_id"], m["id"])
                st.markdown(full.get("content", ""))
            except ArkError as e:
                st.caption(f"HTTP {e.status}: {e.message}")
            if st.button("🗑️ Delete", key=f"del_{m['id']}"):
                client.delete_memory(hd["store_id"], m["id"])
                st.rerun()
    with st.form("add_mem", clear_on_submit=True):
        st.markdown("**Add a memory manually**")
        p = st.text_input("Path (must end in .md or .txt)", "/preferences.md")
        content = st.text_area("Content (markdown)", height=90)
        if st.form_submit_button("Save") and content.strip():
            path = p.strip() if p.strip().startswith("/") else "/" + p.strip()
            if not path.endswith((".md", ".txt")):
                st.error("Memory paths must end in .md or .txt, e.g. /preferences.md")
            else:
                try:
                    client.create_memory(hd["store_id"], path, content)
                    st.rerun()
                except ArkError as e:
                    st.error(f"HTTP {e.status}: {e.message}")

# ------------------------------------------------------------------ tickets
with tab_tix:
    st.caption("This fake ticketing system lives in **this app** (data/tickets.json). The agent cannot reach it "
               "directly: it calls the custom tools, and the app runs them and returns the result.")
    st.dataframe(pd.DataFrame(load_tickets()), width="stretch", hide_index=True)
    st.markdown("**Service status board** (returned by `check_service_status`)")
    st.dataframe(pd.DataFrame([{"service": k, "status": v[0], "detail": v[1]} for k, v in SERVICE_STATUS.items()]),
                 width="stretch", hide_index=True)
    if st.button("Reset tickets to demo data"):
        reset_tickets()
        st.rerun()

# ------------------------------------------------------------------ dream
DEFAULT_DREAM = f"""Organization goal: a clean, reliable IT-support profile of employee {emp} for future helpdesk sessions.
Retention scope: devices and OS versions, software used, working location/pattern, communication preferences, recurring issues with their root cause and the fix that worked, open tickets.
Exclusion scope: small talk, one-off troubleshooting steps that did not work, secrets, passwords, tokens, and personal data unrelated to IT support.
Conflict handling: prefer the most recent information; keep older facts only if still relevant and mark them as historical.
Output structure: /profile.md (who, devices, preferences), /issues/<topic>.md (one file per recurring issue), /open-items.md."""

with tab_dream:
    st.markdown("A **Dream** is a background job. It reads the current memory store plus past sessions, then writes a "
                "**new**, consolidated memory store: duplicates merged, outdated facts archived, structure cleaned. "
                "The original store is left untouched.")
    sessions = st.multiselect("Sessions to learn from (at least one)", hd["past_sessions"], default=hd["past_sessions"])
    if not hd["past_sessions"]:
        st.caption("A Dream needs the memory store **and** at least one past session. Chat with the agent first.")
    instr = st.text_area("Instructions", DEFAULT_DREAM, height=190, max_chars=4096)
    c1, c2 = st.columns(2)
    if c1.button("🌙 Start Dream", type="primary", disabled=S["running"] or not sessions):
        try:
            d = client.create_dream(model=model_id(), instructions=instr, memory_store_id=hd["store_id"],
                                    session_ids=sessions, output_name=f"helpdesk-{emp.lower().replace(' ', '-')}-dreamed-{short_id()}",
                                    output_description=f"Consolidated IT helpdesk memory for {emp}")
            hd["dream_id"], hd["dream"] = d["id"], d
        except ArkError as e:
            st.error(f"HTTP {e.status}: {e.message}")
    if hd["dream_id"] and c2.button("🔄 Check Dream status"):
        try:
            hd["dream"] = client.get_dream(hd["dream_id"])
        except ArkError as e:
            st.error(f"HTTP {e.status}: {e.message}")
    d = hd.get("dream")
    if d:
        status = d.get("status")
        icon = {"pending": "⏳", "running": "🌀", "completed": "✅", "failed": "❌", "canceled": "🚫"}.get(status, "•")
        st.markdown(f"**Dream `{d.get('id')}`** – {icon} `{status}`"
                    + (f" · runtime {round(d['running_time'])}s" if d.get("running_time") else ""))
        if status not in DREAM_TERMINAL:
            st.caption("Dreams can take several minutes. Click *Check Dream status* again later.")
        if d.get("error"):
            st.error(f"{d['error'].get('type')}: {d['error'].get('message')}")
        out_id = next((o.get("memory_store_id") for o in d.get("outputs") or [] if o.get("type") == "memory_store"), None)
        if status == "completed" and out_id:
            st.success(f"Consolidated memory store: `{out_id}`")
            try:
                for m in client.list_memories(out_id):
                    if m.get("type", "memory") == "memory":
                        with st.expander(f"📝 {m.get('path')}"):
                            st.markdown(client.get_memory(out_id, m["id"]).get("content", ""))
            except ArkError as e:
                st.caption(f"HTTP {e.status}: {e.message}")
            if st.button("➡️ Use the consolidated store for new conversations"):
                hd["store_id"] = out_id
                reset_state("helpdesk")
                S = demo_state("helpdesk")
                S["log"].append(ui_note(f"Now using consolidated memory store {out_id}.", "success"))
                st.rerun()
