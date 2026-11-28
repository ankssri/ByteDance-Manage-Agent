"""Demo 5 – AI Video Studio: a Seedance Managed Agent plans a storyboard, generates keyframes (Seedream)
and video clips (Seedance) as background tasks, then composes the final video."""
import json

import streamlit as st

from ma_client import TOOLSET, ArkError, user_message
from ui_common import (demo_state, drive, ensure_agent, ensure_environment, new_session, page_header, render_log,
                       render_outputs, render_session_stats, require_client, reset_state, short_id, start_turn,
                       ui_user)

page_header(
    "AI Video Studio (Seedance Managed Agent)", "🎬",
    "Describe a short video and a **Seedance Managed Agent** produces it. It writes a storyboard, can draw "
    "keyframe images with **Seedream**, generates each shot with **Seedance** as a *background task*, and joins "
    "the clips into one final video. The right-hand panel shows every generation task as it runs.",
    ["base_agent: ultra_vision_agent_preview", "agent_toolset_multimodal_20260825",
     "video_generate / image_generate / compose_video", "background tool tasks (GET /sessions/{id}/tasks)",
     "reasoning_effort: high (required)", "product image mounted as a file"],
)
client = require_client()
S = demo_state("video")

# Defaults taken from a Seedance Managed Agent created in the ModelArk console (read via GET /agents/{id}).
DEFAULTS = {
    "brain": "deepseek-v4-1-flash-economy-261017",
    "video": {"name": "dreamina-seedance-2-5", "id": "ep-m-20260807134811-gh789", "version": "260628"},
    "image": {"name": "dola-seedream-5-0-pro", "id": "ep-m-20260708210141-l6jl4", "version": "260628"},
}
MULTIMODAL_TOOLSET = "agent_toolset_multimodal_20260825"

SYSTEM = """You are a creative director and video producer working in a sandbox with media-generation tools.
You turn a short brief into a finished short video.

Workflow (follow it exactly, and keep the user's budget):
1. Write a concise storyboard to /mnt/session/outputs/storyboard.md: title, target audience, and for EACH shot:
   duration, camera, subject/action, lighting/mood, and the exact generation prompt you will use.
   Generate EXACTLY the number of shots the user asks for – never more (video generation is expensive).
2. If keyframes are requested, use image_generate once per shot to create a keyframe in the requested aspect
   ratio, and use it as the reference image for that shot's video.
3. Use video_generate once per shot with the requested aspect ratio and duration. Write rich, specific prompts
   (subject, action, camera move, lighting, style). If the user supplied a product image, keep the product's
   look consistent with it.
4. If there is more than one shot, use compose_video to join the clips in order into one final video.
5. Make sure every deliverable (keyframes, clips and the final video) is saved in /mnt/session/outputs/ –
   name the final video final.mp4 (or final_<n>.mp4 for revisions). Copy files there if a tool saved them elsewhere.
6. Reply with a short summary: the storyboard in a table, and the list of files produced.
Do not regenerate a shot unless the user asks for it."""

PRESETS = {
    "Cold-brew coffee ad": "A 9:16 social ad for 'Northbrew', a premium cold-brew coffee in a matte black can. "
                           "Morning city rooftop, condensation on the can, warm sunrise light, energetic but calm.",
    "Running-shoe launch": "Launch teaser for a neon-green running shoe. Close-up of the shoe hitting a wet track at "
                           "night, slow-motion splash, stadium lights, ends on the shoe in a hero pose.",
    "Travel app promo": "A dreamy promo for a Southeast Asia travel app: a traveller opens the app on a phone, then "
                        "cut to a turquoise beach in Palawan at golden hour, gentle drone pull-back.",
    "Explainer intro": "Opening shot for an AI explainer video: abstract glowing data particles forming the words "
                       "'Managed Agents', clean dark background, cinematic.",
    "Custom…": "",
}


def model_cfg(prefix: str, d: dict) -> dict:
    c1, c2, c3 = st.columns([1.2, 1.5, 0.8])
    return {"name": c1.text_input(f"{prefix} model name", d["name"], key=f"{prefix}_n"),
            "id": c2.text_input(f"{prefix} model ID / endpoint", d["id"], key=f"{prefix}_i"),
            "version": c3.text_input(f"{prefix} version", d["version"], key=f"{prefix}_v")}


def build_agent_fn(brain: str, video: dict, image: dict):
    def build(_sidebar_model: str) -> dict:
        tool = lambda name, **extra: {"name": name, "enabled": True,  # noqa: E731
                                      "permission_policy": {"type": "always_allow"}, **extra}
        return {
            "name": f"demo-video-studio-{short_id()}",
            "description": "Storyboard → Seedream keyframes → Seedance clips → composed video",
            "base_agent": "ultra_vision_agent_preview",  # = 'Seedance Managed Agent' in the console
            "model": {"id": brain, "reasoning_effort": "high"},  # Seedance agents only accept 'high'
            "system": SYSTEM,
            "tools": [
                {"type": TOOLSET, "default_config": {"enabled": True, "permission_policy": {"type": "always_allow"}},
                 "configs": [{"name": "web_search", "enabled": False}]},
                {"type": MULTIMODAL_TOOLSET,
                 "default_config": {"enabled": False, "permission_policy": {"type": "always_allow"}},
                 # Same tool set as a console-created Seedance agent. The API rejects the toolset unless
                 # visual_search is enabled ("visual_search must be enabled in agent_toolset_multimodal_20260825").
                 "configs": [tool("video_generate", models=[video]), tool("image_generate", models=[image]),
                             tool("visual_search"), tool("compose_video"), tool("general_search"),
                             tool("todo_write")]},
            ],
        }
    return build


# ------------------------------------------------------------------ task panel helpers
TASK_ICON = {"queued": "⏳", "running": "🌀", "succeeded": "✅", "failed": "❌", "cancelled": "🚫", "unknown": "❔"}


def media_urls(obj, found=None) -> list[str]:
    """Collect http(s) URLs of videos/images anywhere inside a task result (field names are not documented)."""
    found = [] if found is None else found
    if isinstance(obj, dict):
        for v in obj.values():
            media_urls(v, found)
    elif isinstance(obj, list):
        for v in obj:
            media_urls(v, found)
    elif isinstance(obj, str) and obj.startswith(("http://", "https://")):
        low = obj.lower().split("?")[0]
        if low.endswith((".mp4", ".mov", ".webm", ".png", ".jpg", ".jpeg", ".webp")) or "video" in low:
            if obj not in found:
                found.append(obj)
    return found


def refresh_tasks(S_: dict) -> None:
    try:
        tasks = client.list_tasks(S_["session_id"])
    except Exception:
        return
    details = S_["extra"].setdefault("task_details", {})
    for t in tasks:
        tid = t.get("task_id")
        if t.get("state") in ("succeeded", "failed", "cancelled") and tid not in details:
            try:
                details[tid] = client.get_task(S_["session_id"], tid)
            except Exception:
                pass
    S_["extra"]["tasks"] = tasks


def render_tasks(S_: dict, ph=None) -> None:
    box = ph.container() if ph is not None else st.container()
    with box:
        tasks = S_["extra"].get("tasks") or []
        if not tasks:
            st.caption("No generation tasks yet. They appear when the agent calls video_generate.")
            return
        details = S_["extra"].get("task_details", {})
        for t in tasks:
            tool = (t.get("tool") or {}).get("name", "tool")
            st.markdown(f"{TASK_ICON.get(t.get('state'), '•')} **{tool}** · `{t.get('state')}`")
            if t.get("summary"):
                st.caption(t["summary"][:160])
            d = details.get(t.get("task_id"))
            if d:
                if d.get("error_message"):
                    st.caption(f"⚠️ {d.get('error_code', '')} {d['error_message'][:200]}")
                for u in media_urls(d.get("result")):
                    if u.lower().split("?")[0].endswith((".png", ".jpg", ".jpeg", ".webp")):
                        st.image(u, width="stretch")
                    else:
                        st.video(u)
                with st.expander("raw task result"):
                    st.json(d, expanded=False)


# ------------------------------------------------------------------ setup form
if not S["session_id"]:
    preset = st.selectbox("Start from an example", list(PRESETS))
    brief = st.text_area("Video brief", PRESETS[preset], height=110)
    c1, c2, c3, c4 = st.columns(4)
    aspect = c1.selectbox("Aspect ratio", ["9:16", "16:9", "1:1"])
    shots = c2.slider("Shots", 1, 4, 1, help="Each shot = one Seedance generation. Start with 1 to keep cost low.")
    secs = c3.selectbox("Seconds per shot", [5, 8, 10], index=0)
    keyframes = c4.toggle("Seedream keyframes", value=True, help="Generate a keyframe image per shot first")
    product = st.file_uploader("Optional product / reference image", type=["png", "jpg", "jpeg", "webp"])
    st.caption(f"This run will request **{shots} video generation(s)** of ~{secs}s"
               + (f" and **{shots} image generation(s)**" if keyframes else "")
               + ". Video generation is billed per clip and cannot be stopped once started.")
    with st.expander("Advanced: models (defaults copied from a console-created Seedance agent)"):
        brain = st.text_input("Agent 'brain' model (plans & writes prompts)", DEFAULTS["brain"])
        video = model_cfg("Video", DEFAULTS["video"])
        image = model_cfg("Image", DEFAULTS["image"])

    if st.button("🎬 Produce video", type="primary", disabled=not brief.strip()):
        try:
            with st.status("Setting up the studio…", expanded=True) as s:
                env_id = ensure_environment(client)
                key = "video:" + json.dumps([brain, video, image], sort_keys=True)
                s.write("Creating a Seedance Managed Agent (`ultra_vision_agent_preview`) with the multimodal toolset")
                agent = ensure_agent(client, key, build_agent_fn(brain, video, image))
                resources, note = [], ""
                if product is not None:
                    s.write(f"Uploading reference image `{product.name}`")
                    f = client.upload_file(product.name, product.getvalue(), product.type or "image/png")
                    resources = [{"type": "file", "file_id": f["id"], "mount_path": f"refs/{product.name}"}]
                    note = f"\nReference/product image: /mnt/session/uploads/refs/{product.name}"
                s.write("Starting a session")
                new_session(client, S, agent, env_id, f"Video – {brief[:50]}", resources)
                s.update(label="Studio ready", state="complete")
        except ArkError as e:
            st.error(f"HTTP {e.status} from `{e.method} {e.path}`: {e.message}")
            if e.status in (400, 403):
                st.info("Check in *Advanced* that the brain model and the Seedance/Seedream endpoints are "
                        "available to your account (they are copied from a console-created Seedance agent).")
            st.stop()
        msg = (f"Brief: {brief}\n\nAspect ratio: {aspect}\nNumber of shots: {shots} (exactly)\n"
               f"Seconds per shot: {secs}\nKeyframes with image_generate: {'yes' if keyframes else 'no'}{note}")
        start_turn(S, [user_message(msg)],
                   [ui_user(brief, f"{shots} shot(s) · {secs}s each · {aspect}"
                                   + (" · keyframes" if keyframes else "") + (f" · 📎 {product.name}" if product else ""))])
else:
    c1, c2 = st.columns([4, 1])
    c1.caption("Ask for changes below, e.g. *“make shot 1 more dramatic and regenerate only that shot”*.")
    if c2.button("🆕 New video", disabled=S["running"]):
        reset_state("video")
        st.rerun()
    render_session_stats(S)

if S["session_id"]:
    if not S["running"]:
        q = st.chat_input("Request a revision (each regenerated shot is billed again)")
        if q:
            start_turn(S, [user_message(q)], [ui_user(q)])
    left, right = st.columns([2.2, 1])
    with right:
        st.markdown("#### 🎞️ Generation tasks")
        task_ph = st.empty()
        if not S["running"]:
            refresh_tasks(S)
        render_tasks(S, task_ph)
        if not S["running"] and st.button("🔄 Refresh tasks"):
            st.rerun()
    with left:
        st.markdown("#### Activity")
        render_log(S)
        drive(client, S, on_tick=lambda s: (refresh_tasks(s), render_tasks(s, task_ph)))
    render_outputs(client, S, "🎬 Deliverables")
