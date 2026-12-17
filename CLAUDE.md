# OneTake Shorts: START HERE (any Claude, any machine)

## Owner rules (always)
- Talk to the owner in **Hinglish**. All video content (script, captions, titles) is in **English**.
- **Stage gates, never skip:** Gate 1 pitch 5 topics → stop for the choice. Gate 2 full plan (`onetake-shorts/templates/plan.md`) → stop for approval.
  Gate 3: render a **10-second preview** (full quality, with audio) → send it in chat → stop for approval. Only then render the full video.
- **Voice first:** the voice must be loud and clear, the music light and low (see "USER FEEDBACK" in `onetake-shorts/references/lessons.md`). Fast, rewatchable pacing.
- **GitHub = the reusable kit only:** code, guides, templates, research, plans and design sheets. **Never push videos, .blend files or audio renders**:
  deliver those in chat. Push every new technique, rig, script or fix so another Claude can continue with one click.
- Never publish anywhere without the owner's permission. Never use paid credits or expose keys without permission.

## Read in this order
1. `onetake-shorts/references/lessons.md`: the fast path, every pitfall we hit, camera/audio/pace rules, the owner's feedback.
2. `research/viral-patterns.md` + `research/competitors.md`: hooks, the 7-beat story, pace, caption and audio specs, used topics.
3. `research/pitches/` + `research/plans/`: what was pitched and approved. `episodes/<slug>/`: the source code of each made episode.

## Run it
```
python onetake-shorts/scripts/make.py new "Title" --mechanism slug   # copies the proven scene template
python onetake-shorts/scripts/make.py episodes/<slug> pre            # voice, art, sheets, sound, subs
python onetake-shorts/scripts/make.py episodes/<slug> cam            # camera collision check, NO render (~20 s), fix until clean
python onetake-shorts/scripts/make.py episodes/<slug> draft scan     # 360 px draft + auto glitch scan
python onetake-shorts/scripts/make.py episodes/<slug> final          # 1440x2560 60 fps master, checks, storyboard, .blend
```
Setup on a new Windows machine (paths are relative to the folder ABOVE this repo):
- `../.venv`: Python 3.11 with `bpy==4.5.3 numpy==1.26.4 moderngl==5.13.0 Pillow`
- `../.venv-tts`: Python 3.12 with `kokoro-onnx soundfile`
- `../models/`: `kokoro-v1.0.onnx` + `voices-v1.0.bin` from the GitHub release `thewh1teagle/kokoro-onnx` (model-files-v1.0)
- ffmpeg on PATH. Overrides: env vars `ONETAKE_PY`, `ONETAKE_TTS_PY`, `ONETAKE_MODELS`.

---

# OneTake Shorts for Claude

For OneTake episode requests, use [the shared skill](onetake-shorts/SKILL.md) and [production guide](onetake-shorts/references/production.md) from this project. If imports are unavailable, read MASTER.md as one portable brief. Treat sample media as references. Use the same episodes/ directory across hosts. Do not change an existing episode when starting a fresh topic.

## New episode prompt

Read onetake-shorts/SKILL.md and its production reference. Make the next OneTake Shorts episode. Choose a fresh, verified topic that has not appeared in our series. Start with the story, cast, expressions, environment and a timed storyboard. Then build and verify a 1440 x 2560, 60 fps Blender Short with one uninterrupted camera, close framing, real parallax, a new score, expressive American male narration and synced captions. Use the Mail Express pilot for quality and pacing. Create a new world, action and ending. Use only authorized services and voices. Keep the files local and give me the exact output paths.

## Revisions

Resume the requested episode. Preserve accepted materials, timing and deliverables unless the change calls for a revision. Save changes in a new version. Report the actual output path, what was verified and any unfinished items.
