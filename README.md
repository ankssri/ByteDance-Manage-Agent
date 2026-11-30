# BytePlus ModelArk Managed Agents – Streamlit demos

Five demos of **BytePlus ModelArk Managed Agents**, in one Streamlit app. Each demo shows a different part of
the platform. You start a task in the browser and watch the agent work live.

## ▶ Watch the 76-second explainer

<a href="docs/managed-agents-explainer.mp4"><img src="docs/managed-agents-explainer-poster.jpg" width="640" alt="Managed Agents explainer video — click to play"></a>

**[▶ docs/managed-agents-explainer.mp4](docs/managed-agents-explainer.mp4)** (1920×1080, 60 fps, 76 s, no audio)

It follows Jess at Northbrew, who needs a launch ad by Friday. The video uses the **AI Video Studio** demo as the
example, with the real keyframe and `final.mp4` from the live run. It then covers the managed **harness**
(sandbox, tools, live events, approvals, custom tools, compaction), **background tasks**, **sub-agents**
(10 threads in one session), and **memory with Dream**.

It's built as HTML and GSAP motion graphics, rendered with HyperFrames; the source is in [`explainer/`](explainer/). A timed voice-over script is in [`explainer/voiceover-script.md`](explainer/voiceover-script.md).
To re-render, run `npm install`, then `python3 render_chunks.py`. The script renders in ≤ 9 s chunks and
checks each one, because long HyperFrames renders came out vertically squashed on the test Mac.

## What is a Managed Agent? (the 1-minute version)

With a normal model API, *your* code runs the agent loop: call the model, run the tool it asks for, send the
result back, and repeat. With **Managed Agents**, BytePlus runs that loop in the cloud and gives every task its
own private Linux **sandbox**, where the agent can run Python and bash, read and write files, and browse the web.

| Concept | What it is | API |
|---|---|---|
| **Agent** | A saved, versioned definition: model, system prompt, tools, skills, sub-agents | `POST /agents` |
| **Environment** | Sandbox settings: network access, pre-installed packages | `POST /environments` |
| **Session** | One run of an agent inside an environment, with files and memory attached | `POST /sessions` |
| **Events** | Messages in and out of a session, streamed live with Server-Sent Events | `POST/GET /sessions/{id}/events`, `GET …/events/stream` |

A turn ends when the session sends `session.status_idle` with `stop_reason.type = "end_turn"`. If the stop
reason is `requires_action`, the agent is waiting for **you**: either an approval (`user.tool_confirmation`) or
the result of a custom tool that your app runs (`user.custom_tool_result`).

## The five demos

| # | Demo | Business story | Platform features shown | Live result |
|---|---|---|---|---|
| 1 | **📊 Data Analyst** | Upload a CSV and get charts plus a written report | Files API upload, file mounted into the sandbox, Python in the sandbox, `/mnt/session/outputs` deliverables, live event stream, follow-up turns | <a href="results/1_data_analyst/sesn-20261128154824-2wl1mkr9ub/outputs/report.md"><img src="results/thumbs/analyst_chart.jpg" width="200" alt="monthly revenue chart"></a><br>[report.md](results/1_data_analyst/sesn-20261128154824-2wl1mkr9ub/outputs/report.md) · [4 charts](results/1_data_analyst/sesn-20261128154824-2wl1mkr9ub/outputs/) · [transcript](results/1_data_analyst/sesn-20261128154824-2wl1mkr9ub/transcript.md) |
| 2 | **🔎 Research with Approval** | A web research brief with human-in-the-loop control | `web_search` / `web_fetch`, `permission_policy: always_ask`, Allow / Deny with a reason, `user.interrupt`, steering messages while the agent runs | [research_brief.md](results/2_research_with_approval/sesn-20261128155153-qesgwoo2tx/outputs/research_brief.md) – 6 countries, sourced<br>[transcript](results/2_research_with_approval/sesn-20261128155153-qesgwoo2tx/transcript.md) (shows the ✋ approval) |
| 3 | **🤝 Sales Lead Team** | Screen companies against your ICP and draft outreach emails | Multi-agent (`multiagent_20261001`): a lead agent plus three predefined sub-agents running in parallel threads, with a live team tree | [lead_scores.csv](results/3_sales_lead_team/sesn-20261128155659-9lohaaptl8/outputs/lead_scores.csv) · [lead_report.md](results/3_sales_lead_team/sesn-20261128155659-9lohaaptl8/outputs/lead_report.md)<br>[threads.json](results/3_sales_lead_team/sesn-20261128155659-9lohaaptl8/threads.json) (10 agent threads) · [transcript](results/3_sales_lead_team/sesn-20261128155659-9lohaaptl8/transcript.md) |
| 4 | **🧠 IT Helpdesk with Memory** | A support agent that uses company systems and remembers each employee | **Custom tools** run by this app (a fake ticketing system), **memory stores** shared across sessions, **Dream** memory consolidation | Memory [before](results/4_it_helpdesk_memory/memory_before_dream_0xy6y6/) → [after Dream](results/4_it_helpdesk_memory/memory_after_dream_jasf9u/)<br>[session 1](results/4_it_helpdesk_memory/sesn-20261128160517-bbp2kct70b/transcript.md) · [session 2 (recall)](results/4_it_helpdesk_memory/sesn-20261128160647-ruk5pxxr4e/transcript.md) |
| 5 | **🎬 AI Video Studio** | Turn a short brief into a finished short video | Seedance Managed Agent (`base_agent: ultra_vision_agent_preview`), `agent_toolset_multimodal_20260825` (`video_generate`, `image_generate`, `compose_video`), background tool tasks, video deliverables | <a href="results/5_ai_video_studio/sesn-20261128181821-j05s525gr5/outputs/final.mp4"><img src="results/thumbs/video_keyframe.jpg" width="120" alt="Northbrew keyframe – click for final.mp4"></a><br>[▶ final.mp4](results/5_ai_video_studio/sesn-20261128181821-j05s525gr5/outputs/final.mp4) · [storyboard](results/5_ai_video_studio/sesn-20261128181821-j05s525gr5/outputs/storyboard.md) · [transcript](results/5_ai_video_studio/sesn-20261128181821-j05s525gr5/transcript.md) |

## Setup

```bash
cd managed-agent-demos
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then, in the browser:

1. Paste your **ModelArk API key** in the sidebar. It is kept only in this browser session's memory and is
   never written to disk or into the code. You can also set `ARK_API_KEY` as an environment variable to
   pre-fill the box.
2. Choose a **model** that is activated for Managed Agents in your ModelArk project, or enter a custom model
   or endpoint ID.
3. Click **Test key**, then open a demo from the left menu.

Before you start, make sure the **Managed Agents** service and the model you picked are activated in the
ModelArk console (region `ap-southeast-1`).

### What gets created in your account

The first time you run a demo in a browser session, the app creates:

- one shared cloud environment (unrestricted network, with pandas, matplotlib and seaborn pre-installed);
- the agents that demo needs (Demo 3 creates four);
- one session per task.

Click **Clean up** in the sidebar to delete these sessions, agents and the environment. Memory stores from
Demo 4 are **not** deleted, because they are meant to persist. Copy the store ID shown on the page to reuse it
later.

## Testing without an API key (mock server)

`mock_server.py` imitates the API with scripted events. It returns no real AI answers, but it exercises every
UI path: streaming, approvals, interrupts, custom tools, sub-agent threads, output files, memory and Dream.

```bash
python mock_server.py
```

```bash
ARK_API_KEY=mock ARK_BASE_URL=http://127.0.0.1:8787/api/v3 streamlit run app.py
```

## Files

| File | Purpose |
|---|---|
| `app.py` | Home page, plus an inspector that shows any agent's saved settings or a session's events and tasks |
| `pages/1_Data_Analyst.py` … `pages/5_AI_Video_Studio.py` | The five demos |
| `ma_client.py` | Small REST and SSE client for the Managed Agents API (no SDK needed) |
| `ui_common.py` | Shared UI: sidebar, live turn driver, event rendering, approvals, output files |
| `helpdesk_backend.py` | Fake ticketing system plus the custom-tool definitions for Demo 4 |
| `sample_data/retail_sales_2025.csv` | Sample dataset for Demo 1 (8.8k orders) |
| `mock_server.py` | Offline mock of the API, for UI testing |

## How the live streaming works (for developers)

`ManagedAgentsClient.turn_events()` follows the pattern the docs recommend:

1. Open `GET /sessions/{id}/events/stream` and wait for the `: ready` comment.
2. Only then `POST` the user events, so no events are missed.
3. Yield events until the caller sees `session.status_idle`.
4. If the stream drops, or stays silent for 30 seconds, reconnect and replay the stored history from
   `GET /sessions/{id}/events`. The UI removes duplicates by event `id`.

If the Streamlit page reruns in the middle of a turn (for example, because you clicked a button), the next
run reattaches to the session and catches up from the history.

## API details checked against the reference docs

The request and response formats were checked against the API reference pages for agents, environments,
sessions, events, threads, files, memory stores and Dreams. Some details are easy to get wrong:

- **Files API pagination is different** from the agent APIs. It uses `after=<last_id>` and `has_more`,
  while sessions, events, threads and memories use `page` and `next_page`. The file name field is `filename`,
  and `created_at` is a Unix timestamp in seconds.
- **Downloads** go through the file's presigned `download_url`, which is valid for 24 hours. There is no
  `/files/{id}/content` endpoint, so the app re-reads `GET /files/{id}` to get a fresh URL when needed.
- **Approvals and custom tools:** `tool_use_id` and `custom_tool_use_id` are the event `id` values listed in
  `stop_reason.event_ids`.
- **Dream** requires *both* inputs: one memory store and 1–100 session IDs. `model` is a plain string.
- **Memory paths** must start with `/` and end with `.md` or `.txt`. Listing without `depth` returns a flat
  list of every memory.
- **Environment names** may use only lowercase letters, digits, `.`, `_` and `-` (3–64 characters).
- **Deleting an environment** fails while any of its sessions still exist, so *Clean up* deletes sessions
  first. It interrupts any session that is still running before deleting it.

## Live test results (model `dola-seed-2-1-turbo-260628`)

The inputs, full transcripts and every file the agents produced are in **[`results/`](results/README.md)**. They were exported with the app's *📥 Export results* button. Signed download links and invented contact details are removed.

All four demos were run end to end against the real API (`ap-southeast`):

| Demo | What happened | Rough cost |
|---|---|---|
| 1 · Data Analyst | Mounted the CSV, ran pandas, produced 4 charts and `report.md` | ~90k input / 8k output tokens, ~2.5 min |
| 2 · Research | Searched and wrote a sourced brief. On a follow-up, the agent paused for `web_fetch` approval and resumed after *Allow* | ~280k input tokens over 2 turns |
| 3 · Sales Team | The lead ran 4 Researchers in parallel, then 1 Scorer and 4 Writers (10 threads), and wrote a CSV and report | ~1M input / 44k output tokens, ~7.5 min, the most expensive demo |
| 4 · Helpdesk | Both custom tools ran in the app. The agent wrote 3 memory notes, a new session recalled them, and a Dream consolidated them in ~2 min | small |

What the live run showed:

- **Memory is accessed through memory tools** (`memory_tree`, `memory_read`, `memory_write`), with paths like
  `/memstore-<id>/profile.md`, not through a sandbox folder. The helpdesk instructions say so.
- **Live web tools nest their inputs in lists**, for example `web_fetch` →
  `{"fetch_request_list": [{"url": …}]}`. The UI labels look inside lists.
- **The agent may skip `web_fetch`** when search snippets are enough. The research prompt now requires it to open
  at least two sources, so the approval step reliably appears in the demo.
- Turn endings, approvals (`user.tool_confirmation`) and custom-tool results (`user.custom_tool_result`) all
  work as implemented.

**Tip for live presentations:** in Demo 3, screen 2–3 companies to keep it under ~5 minutes.

## Seedance Managed Agent (Demo 5): what is not in the public docs

The console's "Seedance Managed Agent" type is not documented in the API reference. These settings were read
from a console-created agent with the app's **Inspect agent** tool (`GET /agents/{id}`) and then confirmed by a
live run:

```json
{
  "base_agent": "ultra_vision_agent_preview",
  "model": {"id": "deepseek-v4-1-flash-economy-261017", "reasoning_effort": "high"},
  "tools": [
    {"type": "agent_toolset_20260916", "...": "the normal bash/read/write tools"},
    {"type": "agent_toolset_multimodal_20260825",
     "default_config": {"enabled": false, "permission_policy": {"type": "always_allow"}},
     "configs": [
       {"name": "video_generate", "enabled": true,
        "models": [{"name": "dreamina-seedance-2-5", "id": "ep-m-20260807134811-gh789", "version": "260628"}]},
       {"name": "image_generate", "enabled": true,
        "models": [{"name": "dola-seedream-5-0-pro", "id": "ep-m-20260708210141-l6jl4", "version": "260628"}]},
       {"name": "visual_search", "enabled": true},
       {"name": "compose_video", "enabled": true},
       {"name": "general_search", "enabled": true},
       {"name": "todo_write", "enabled": true}
     ]}
  ]
}
```

Findings from the live run:

- **`visual_search` must be enabled.** Without it the API returns
  `400 "visual_search" must be enabled in "agent_toolset_multimodal_20260825"`.
- **`reasoning_effort` must be `high`** for this agent type.
- **Tool names in events differ from the config names.** The event stream shows `GenImage`, `GenVideo`,
  `ViewMedia`, `Bash` and `Write`.
- The agent **checks its own output.** It opens the keyframe and the clip with `ViewMedia` before continuing.
- `video_generate` runs as a **background task**. `GET /sessions/{id}/tasks` shows `running` →
  `succeeded`, and the task result contains a playable video URL on BytePlus storage.
- Measured cost for 1 shot (5 s, 9:16, with keyframe): ~232k input / 5k output tokens, ~6.5 min,
  1 Seedream image and 1 Seedance clip. The output was 1080×1920 with audio.

Turn on **Show raw events** in the sidebar's *Advanced* section to see every event as JSON. This makes
mismatches easy to spot.
