"""
Export the results of demo runs to a local `results/` folder:

    results/<demo>/<session_id>/
        transcript.md   – readable conversation: user inputs, agent replies, tool calls (results truncated)
        session.json    – session summary (status, usage, agent, timing)
        threads.json    – sub-agent threads (multi-agent sessions only)
        tasks.json      – background tasks (video generation)
        outputs/…       – files the agent delivered in /mnt/session/outputs
    results/4_it_helpdesk/memory_*/…  – memory store contents (before / after Dream)

Presigned download URLs (time-limited, signed links) are removed from everything written, so the export is
safe to publish. The API key is never written.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from ma_client import ManagedAgentsClient

DEMO_BY_AGENT_PREFIX = [
    ("demo-data-analyst", "1_data_analyst"),
    ("demo-researcher", "2_research_with_approval"),
    ("sales-lead", "3_sales_lead_team"),
    ("demo-helpdesk", "4_it_helpdesk_memory"),
    ("demo-video-studio", "5_ai_video_studio"),
]

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.(?:com|org|net)\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE = re.compile(r"\+\d{2}[ -]?\d{3,4}[ -]?\d{3,4}(?:[ -]?\d{3,4})?")
_SIGNED_URL = re.compile(r"https?://[^\s\"'<>)]+\?[^\s\"'<>)]*(?:Signature|X-Tos|X-Amz|Expires|signature)[^\s\"'<>)]*")


def redact(obj: Any) -> Any:
    """Remove presigned URLs and `download_url` fields recursively."""
    if isinstance(obj, dict):
        return {k: ("<removed>" if k == "download_url" else redact(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [redact(v) for v in obj]
    if isinstance(obj, str):
        # signed links first, then contact details the model may have invented (e-mails at real
        # domains, phone numbers); obviously fake example.com addresses are kept
        obj = _SIGNED_URL.sub("<presigned URL removed>", obj)
        return _PHONE.sub("[phone]", _EMAIL.sub("[email]", obj))
    return obj


def _text(x: Any) -> str:
    if x is None:
        return ""
    if isinstance(x, str):
        return x
    if isinstance(x, list):
        return "\n".join(t for t in (_text(i) for i in x) if t)
    if isinstance(x, dict):
        for k in ("text", "content"):
            if k in x:
                return _text(x[k])
    return ""


def _short(s: str, n: int = 400) -> str:
    s = s.strip()
    return s if len(s) <= n else s[:n] + f"… *(+{len(s) - n} chars)*"


def transcript_md(events: list[dict], title: str, thread_names: dict[str, str]) -> str:
    out = [f"# {title}\n"]
    main_threads = {tid for tid, name in thread_names.items() if name.endswith("(main)")}
    for ev in events:
        t = ev.get("type", "")
        tid = ev.get("session_thread_id")
        who = ""
        if tid and tid in thread_names and tid not in main_threads:
            who = f" · {thread_names[tid]}"
        if t == "user.message":
            out.append(f"\n## 👤 User input\n\n{_text(ev.get('content'))}\n")
        elif t == "agent.message":
            out.append(f"\n## 🤖 Agent{who}\n\n{_text(ev.get('content'))}\n")
        elif t in ("agent.tool_use", "agent.mcp_tool_use", "agent.custom_tool_use"):
            inp = json.dumps(ev.get("input"), ensure_ascii=False)
            kind = "custom tool (run by the app)" if t == "agent.custom_tool_use" else "tool"
            out.append(f"- 🔧 **{ev.get('name')}**{who} ({kind}): `{_short(inp, 300)}`")
        elif t in ("agent.tool_result", "agent.mcp_tool_result"):
            res = _text(ev.get("content"))
            if res:
                out.append(f"  - {'❌' if ev.get('is_error') else '↳'} {_short(res, 300).replace(chr(10), ' ')}")
        elif t == "user.tool_confirmation":
            out.append(f"- ✋ **Human decision:** `{ev.get('result')}`"
                       + (f" – {ev.get('deny_message')}" if ev.get("deny_message") else ""))
        elif t == "user.custom_tool_result":
            out.append(f"  - 🛠️ app returned: `{_short(_text(ev.get('content')), 300)}`")
        elif t == "user.interrupt":
            out.append("- ⏹️ **User interrupted the agent**")
        elif t == "session.thread_created":
            out.append(f"- 🧵 sub-agent thread started: **{ev.get('agent_name')}**")
        elif t == "session.error":
            err = ev.get("error") or {}
            out.append(f"- ⚠️ session error: {err.get('code') or err.get('type')}: {err.get('message')}")
    return redact("\n".join(out)) + "\n"


def _demo_for(agent_name: str) -> str:
    for prefix, demo in DEMO_BY_AGENT_PREFIX:
        if agent_name.startswith(prefix):
            return demo
    return "other"


def export_session(client: ManagedAgentsClient, session_id: str, root: Path, log) -> dict:
    sess = client.get_session(session_id)
    agent_ref = sess.get("agent") or {}
    agent_id = agent_ref.get("id") if isinstance(agent_ref, dict) else agent_ref
    agent = client.get_agent(agent_id) if agent_id else {}
    demo = _demo_for(agent.get("name", ""))
    folder = root / demo / session_id
    (folder / "outputs").mkdir(parents=True, exist_ok=True)
    title = sess.get("title") or session_id

    threads = []
    try:
        threads = client.list_threads(session_id)
    except Exception:
        pass
    names = {}
    for th in threads:
        nm = th.get("agent_name") or "agent"
        names[th.get("id")] = nm + (" (main)" if not th.get("parent_thread_id") else "")

    events = list(client.iter_events(session_id))
    (folder / "transcript.md").write_text(transcript_md(events, title, names), encoding="utf-8")
    summary = {
        "session_id": session_id, "title": title, "status": sess.get("status"),
        "agent": {"id": agent_id, "name": agent.get("name"), "base_agent": agent.get("base_agent"),
                  "model": agent.get("model")},
        "usage": sess.get("usage"), "stats": sess.get("stats"),
        "created_at": sess.get("created_at"), "events": len(events),
        "input_files": [r for r in sess.get("resources") or [] if r.get("type") == "file"],
    }
    (folder / "session.json").write_text(json.dumps(redact(summary), indent=2, ensure_ascii=False), encoding="utf-8")
    if len(threads) > 1:
        (folder / "threads.json").write_text(json.dumps(redact(threads), indent=2, ensure_ascii=False), encoding="utf-8")
    try:
        tasks = client.list_tasks(session_id)
        if tasks:
            detailed = [client.get_task(session_id, t["task_id"]) for t in tasks]
            (folder / "tasks.json").write_text(json.dumps(redact(detailed), indent=2, ensure_ascii=False),
                                               encoding="utf-8")
    except Exception:
        pass

    # newest copy of each output file
    latest: dict[str, dict] = {}
    for f in sorted(client.list_session_outputs(session_id), key=lambda f: f.get("created_at") or 0):
        latest[(f.get("filename") or f.get("id")).split("/")[-1]] = f
    saved = []
    for name, f in latest.items():
        try:
            data = client.download_file(f)
            if name.endswith((".md", ".txt", ".csv", ".json")):  # scrub text deliverables too
                data = redact(data.decode("utf-8", "replace")).encode("utf-8")
            (folder / "outputs" / name).write_bytes(data)
            saved.append((name, len(data)))
        except Exception as e:
            log(f"  could not download {name}: {e}")
    log(f"{demo}/{session_id}: {len(events)} events, {len(saved)} output files")
    return {"demo": demo, "session_id": session_id, "title": title, "folder": folder, "outputs": saved,
            "usage": sess.get("usage") or {}}


def export_memory(client: ManagedAgentsClient, store_id: str, folder: Path) -> int:
    folder.mkdir(parents=True, exist_ok=True)
    n = 0
    for m in client.list_memories(store_id):
        if m.get("type", "memory") != "memory":
            continue
        full = client.get_memory(store_id, m["id"])
        path = folder / full.get("path", m.get("path", f"/{m['id']}.md")).lstrip("/")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(full.get("content", ""), encoding="utf-8")
        n += 1
    return n


def write_index(root: Path, results: list[dict], memory_notes: list[str]) -> None:
    lines = ["# Live run results", "",
             "Inputs, transcripts and deliverables from live runs of the demos against the BytePlus ModelArk "
             "Managed Agents API. Each session folder has `transcript.md` (what was asked, what the agent did "
             "and said), `session.json` (usage/cost data) and `outputs/` (files the agent produced).", ""]
    by_demo: dict[str, list[dict]] = {}
    for r in results:
        by_demo.setdefault(r["demo"], []).append(r)
    for demo in sorted(by_demo):
        lines.append(f"## {demo.replace('_', ' ', 1).replace('_', ' ')}")
        for r in by_demo[demo]:
            rel = r["folder"].relative_to(root)
            u = r["usage"]
            lines.append(f"- **{r['title']}** – [`{rel}/transcript.md`]({rel}/transcript.md) · "
                         f"{u.get('input_tokens', 0):,} input / {u.get('output_tokens', 0):,} output tokens")
            for name, size in r["outputs"]:
                lines.append(f"  - [`outputs/{name}`]({rel}/outputs/{name}) ({size / 1024:,.0f} KB)")
        lines.append("")
    if memory_notes:
        lines += ["## Memory stores (Demo 4)", ""] + memory_notes + [""]
    (root / "README.md").write_text("\n".join(lines), encoding="utf-8")


def discover(client: ManagedAgentsClient, log=print) -> tuple[list[str], dict[str, str]]:
    """Find demo sessions and helpdesk memory stores by name, without relying on browser state."""
    sids: list[str] = []
    for a in client.list_agents():
        name = a.get("name") or ""
        if _demo_for(name) == "other":
            continue
        try:
            found = [s["id"] for s in client.list_agent_sessions(a["id"], limit=50)]
        except Exception as e:
            log(f"{name}: could not list sessions – {e}")
            continue
        log(f"agent {name}: {len(found)} session(s)")
        sids += found
    stores = {}
    try:
        for ms in client.list_memory_stores():
            name = ms.get("name") or ""
            if name.startswith("helpdesk-"):
                stores[("after_dream_" if "-dreamed-" in name else "before_dream_") + ms["id"][-6:]] = ms["id"]
    except Exception as e:
        log(f"could not list memory stores – {e}")
    return sids, stores


def export_all(client: ManagedAgentsClient, session_ids: list[str], root: Path,
               memory_stores: dict[str, str] | None = None, log=print) -> list[dict]:
    root.mkdir(parents=True, exist_ok=True)
    results = []
    for sid in dict.fromkeys(session_ids):
        try:
            results.append(export_session(client, sid, root, log))
        except Exception as e:
            import traceback
            tb = traceback.extract_tb(e.__traceback__)[-1]
            log(f"{sid}: export failed – {e!r} at line {tb.lineno}: {tb.line}")
    notes = []
    for label, store_id in (memory_stores or {}).items():
        if not store_id:
            continue
        try:
            folder = root / "4_it_helpdesk_memory" / f"memory_{label}"
            n = export_memory(client, store_id, folder)
            notes.append(f"- **{label.replace('_', ' ')}** – {n} notes in "
                         f"[`4_it_helpdesk_memory/memory_{label}/`](4_it_helpdesk_memory/memory_{label}/)")
            log(f"memory {label}: {n} notes")
        except Exception as e:
            log(f"memory {label}: export failed – {e}")
    write_index(root, results, notes)
    return results
