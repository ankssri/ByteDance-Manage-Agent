# Storyboard — BytePlus ModelArk Managed Agents explainer

**Format:** 16:9 (1920×1080, 60 fps) · **style:** linear-minimal (dark, neon accents) · **mode:** motion graphics only
**Length: 76 s.** Many features (the AI Video Studio flow plus harness, background tasks, sub-agents, memory and Dream), so the 65–90 s range applies. Kept toward the short end.
**Audio:** none. Background music is off in your skill settings, so each scene's line appears **on screen** as large kinetic text instead of a voice-over.

## Timeline

| # | Time | Frame | What happens on screen | On-screen line |
|---|---|---|---|---|
| 1 | 0–5 s | **BRIEF** | A brief card types itself in. A "Friday" deadline chip pulses. | "Maya needs a launch ad for Northbrew. By Friday." |
| 2 | 5–12 s | **GLUE** | The brief is buried under falling "DIY plumbing" chips: agent loop, sandbox, file storage, retries, polling, state, memory. | "Building an agent usually means building everything around the model." |
| 3 | 12–20 s | **MANAGED** | The chips collapse into one card. A 4-box diagram lights up: Agent → Environment → Session → Events. | "BytePlus ModelArk Managed Agents runs the whole loop for you." |
| 4 | 20–36 s | **STUDIO** | App window: brief → `storyboard.md` → `GenImage` (**the real Northbrew keyframe appears**) → `GenVideo` task *running → succeeded* → `ViewMedia` check ✓ → **the real `final.mp4` plays**. | "One brief in. Storyboard, Seedream keyframe, Seedance clip — checked and delivered." |
| 5 | 36–44 s | **HARNESS** | The agent card is ringed by 6 modules that light up in turn: Sandbox · Tools · Live events · ✋ Approvals · Custom tools · Context compaction. | "The harness is built in: a sandbox, tools, live events, approvals, and your own tools." |
| 6 | 44–51 s | **BACKGROUND** | The video task row goes queued → running → succeeded while the event stream keeps ticking beside it. | "Slow jobs run as background tasks. The agent keeps working while Seedance renders." |
| 7 | 51–59 s | **TEAM** | A lead node fans out 4 Researchers in parallel, then a Scorer, then 4 Writers. A counter climbs to **10 threads** (real Demo 3 numbers). | "Need a team? A lead agent fans out sub-agents — 10 threads, one session." |
| 8 | 59–68 s | **REMEMBER** | Session 1 writes `brand.md`; session 2 recalls it. A Dream merges 3 scattered notes into 1 clean profile. | "Memory carries across sessions. Dream tidies it while you're away." |
| 9 | 68–70 s | **LATER** | A thin line draws, with "FRIDAY" in mono caps. | *silent: a pause so the features land* |
| 10 | 70–76 s | **SHIP** | The `final.mp4` thumbnail gets a ✓ shipped mark, then the wordmark and GitHub link appear. | "Maya ships Friday. Build yours on BytePlus ModelArk." |

Story arc: hook (BRIEF) → tension (GLUE) → reveal (MANAGED) → magic (STUDIO, HARNESS, BACKGROUND, TEAM, REMEMBER; 48 s, 63% of the video) → breather (LATER) → promise (SHIP).

## The canon (kept consistent in every frame)

- **Protagonist:** Maya, growth marketer at Northbrew, who needs a 9:16 launch ad by Friday.
- **The brief:** "A 9:16 ad for Northbrew cold brew — rooftop at sunrise". This is the visual echo: it appears in frames 1, 2, 4, 8 and 9 in the same mono-font card.
- **The agent:** Seedance Managed Agent (`ultra_vision_agent_preview`).
- **The keyframe:** `keyframe_shot1.png`, the real image from the live run.
- **The result:** `final.mp4` · 1080×1920 · 5 s, the real clip from the live run. A second echo, in frames 4, 6 and 10.
- **The memory note:** `brand.md` (matte black can · NORTHBREW wordmark · sunrise light).

## What drives the story forward

Each scene is triggered by the previous one's result: the brief starts the run, the storyboard leads to the keyframe, the keyframe to the clip, and the clip to the check and delivery. The later feature scenes all hang off the same agent card and the same `final.mp4`, so the video stays one story instead of a feature list.

## What's locked

- Real assets used: `results/5_ai_video_studio/.../keyframe_shot1.png` and `final.mp4` from your repo.
- Facts shown are only things the live runs actually did: 10 threads, a 5-second clip, the Dream merge, the ✋ approval.
- Output: `~/Downloads/managed-agents-explainer.mp4`, plus a copy in the repo at `docs/managed-agents-explainer.mp4` with a link in the README (after you approve the result).

## Cost estimate

| Item | Cost |
|---|---|
| Seedance presenter (A-roll) | none (motion-graphics mode) |
| Background music | none (disabled) |
| HyperFrames render | free (runs on this Mac, ~5–15 min at 60 fps) |
| **Total** | **$0** |

## Verifier

`verify.py --mode pre`: **0 severe, 0 warnings.**
