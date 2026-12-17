# Lessons from episode 1 (Falkirk Wheel): fast path for every next episode

Read this before starting a new episode. It turns episode 1's trial and error into defaults.
Goal: a new episode in one pass. Write the script, build it, run one draft scan, render the master once, then deliver.

## USER FEEDBACK ON EPISODE 1 (2026-12-17), highest priority
"Voice too low, music not good, video slow and boring. The reference channels are rewatchable."
- **Audio, voice first (fixed in the template `sound.py`):** compress the voice and set it to −16 dBFS RMS; the music bed sits −18 dB under the voice and ducks another −8 dB
  while anyone speaks; SFX −14 dB; master −14 LUFS / TP −1.5 (`make.py` sound stage). Check: mix RMS during speech minus RMS in gaps ≥ 10 dB.
  Ep1 measured 1.9 dB before the fix (music ≈ voice) and 11.5 dB after. master_v4 = v3 video + the fixed mix.
- **Music style:** a light, simple, upbeat comedy bed (plucks/marimba + soft kick/clap, steady 110-125 bpm, one catchy 4-bar motif).
  No drones, no heavy brass and no tin whistle over speech. Changes come only on story turns (stop-time before the punchline, a hit on the reveal).
- **Pace:** ep1 felt slow at ~170 wpm with 0.3-1 s pauses between lines. Target **200-230 wpm**, Kokoro speed ~1.15-1.2 (check clarity),
  pauses ≤ 0.15 s except ONE 0.4-0.6 s beat before the punchline. Length 40-48 s.
- **Energy:** a beat change every 1-1.5 s (a new subject, gag, expression or fast camera move). More gags: 3-5 escalating jokes, not one.
  Characters act every second (idle, reactions, slapstick). Use rule-world / power hooks (research/viral-patterns.md) in the first sentence.

## STAGE GATES (user rule, 2026-12-17): never start a build directly
1. **Gate 1, topics:** pitch 5 fresh topics using `templates/plan.md`, recommend one, and STOP for the user's choice.
2. **Gate 2, plan:** write the full plan (script with word count, cast, set list with positions, beat/camera table, sound plan, metadata) and STOP for approval.
3. **Build:** after approval run `make.py new → pre → draft scan`.
4. **Gate 3, 10-second preview:** render the first 10 s at full quality with audio (`python director.py 1440 ../delivery/preview_v1.mp4 0 10`), send it in chat and STOP for approval.
5. **Final:** only after the preview is approved run `final`. Videos are delivered in chat, never pushed to GitHub.
Why: planning on paper is cheap, while re-renders and re-builds burn credits and hours. Every decision must be settled before the first render.

## 0. Machine + tools (already installed; do not reinstall)
- Laptop: i5-8365U, 8 GB RAM, Intel UHD 620 (OpenGL 3.3 OK), Windows 11. Use Git Bash paths `/c/xampp/htdocs/One Take/...`.
- Render/bpy venv: `/c/xampp/htdocs/One Take/.venv/Scripts/python` (Python 3.11, bpy 4.5.3, numpy 1.26, moderngl, Pillow).
- TTS venv: `/c/xampp/htdocs/One Take/.venv-tts/Scripts/python` with kokoro-onnx. Models are in `/c/xampp/htdocs/One Take/models/` (`kokoro-v1.0.onnx`, `voices-v1.0.bin`).
- Voices (approved by the user): narrator = 0.62 × am_michael + 0.38 × am_puck at speed 1.07. Characters: bm_george 1.02 (older Scottish/British man), bf_emma 0.96 (woman). Other voices: am_*, af_*, bm_*, bf_*.
- No ElevenLabs key. Do not use paid services without the user's OK.
- ffmpeg is on PATH. Write `-ss 0.6`, not `-ss .6`; ffmpeg rejects a leading dot.
- Episode 1's master renders in about 10–18 min (3192 frames at 1440×2560). The camera bake takes 10 s.

## 1. Start from episode 1's code, not the Example
Copy `episodes/why-a-giant-wheel-.../scene/` into the new episode and replace the world:
- Reuse unchanged: `engine.py` (water shader `cc.w<-2.5`, `art==3` lit textures, daytime sky, 60000 instances), `director.py`, `voice.py`, `subs.py`, `sound.py` (structure), `sheets.py`, `env_sheet.py`, `boardsheet.py`, `project.py`, `test_world.py`, `art.py` (mouth set).
- `actors.py` has 2 reusable rigs with 10 expressions and 14 acts. For new characters, change hair, clothes and colours, not the rig.
- Replace for the new topic: `world.py` (set + mechanism), `flight.py` (choreography + camera nodes + `frame()`), `lines.json`, `brief.json`, and the sound cue times in `sound.py`.

## 2. Order of work (cheapest first)
0. Prefer the one-command pipeline in §2a; the steps below are what it runs.
1. Gate 1 + Gate 2 (templates/plan.md) approved by the user → `brief.json`, check `research/competitors.md` used list, reserve with `scripts/episode.py`.
2. `lines.json` → `voice.py` → `words.json` gives the real timings. Time everything (camera nodes, sound cues, actions) from words.json, never guesses.
3. `world.py`. Check it with `test_world.py` (6 fixed views, 360 px wide). Fix the geometry before any camera work.
4. `sheets.py` + `env_sheet.py` → art sheets (render from the film rig = automatic consistency).
5. `flight.py` camera. Preview with `python flight.py STEP START END` (216 px contact sheet; 0.25 s step for the whole film, 0.1 s step for problem spots).
6. **Draft scan before the master**: render a low-res draft (`python director.py 360 ../delivery/_draft.mp4`; much faster than full res), then run
   `python onetake-shorts/scripts/scan.py ../delivery/_draft.mp4 --fps 20 --sheet ../boards/_scan.jpg`
   and fix every flagged range longer than ~0.12 s, or any flagged range during dialogue or a reveal.
7. `sound.py` → `mixed_raw.wav` → two-pass loudnorm → `mixed.wav`. The target is −15 LUFS with true peak ≤ −1 dB; the voice ducks the music by about 5–6 dB.
8. Master render once: `python director.py 1440 ../delivery/master_v1.mp4` (background). Then `check.py`, `scan.py`, a contact sheet every 2 s, and `boardsheet.py`.
9. `project.py` (.blend) after the render finishes. Do not run it during a render: 8 GB of RAM is not enough for both.

## 2a. ONE-COMMAND PIPELINE (use this; measured times on this laptop)
```
python onetake-shorts/scripts/make.py new "Topic title" --mechanism some-mechanism   # reserve + copy template
#   ...rewrite brief.json, scene/lines.json, world.py, flight.py, sound.py cue times, art.py props, boardsheet.py beats, project.py OUT name
python onetake-shorts/scripts/make.py episodes/<slug> pre          # voice+art+sheets+env+sound(loudnorm)+subs  ~1.5 min
python onetake-shorts/scripts/make.py episodes/<slug> draft scan   # 360px draft ~3.5 min + glitch scan 7 s
#   fix flagged ranges in flight.py, repeat draft scan until only <=0.1 s wipes remain
python onetake-shorts/scripts/make.py episodes/<slug> final        # master ~10-18 min, check, scan, storyboard, .blend
```
A 360 px draft scan finds exactly the same glitches as the full master (verified on episode 1). Never render the full master before the draft scan is clean.
Run `final` in the background. Commit + push after `pre`, after a clean scan, and after `final` (`git add -f` for the master mp4).

## 3. Camera rules that cost us re-renders (check these in the node list BEFORE rendering)
- Interpolate in **eye/target space** (already in `build_path`). Per-parameter yaw/d/h interpolation swings the camera through geometry.
- **Moving characters vs anchored nodes:** when a character moves between two nodes (steps, points, turns), add a middle node that pulls back (d ≥ 3, raised h). Episode 1 had the camera inside Angus's cap at 3.8 s.
- **Never move straight from a close-up behind a counter, desk or wall to a far wide shot.** First hold or ease the close-up for 0.2 s, then go out the open side. Know every wall's x/z extent (write them as comments in world.py) and keep the straight line between consecutive eyes clear of them. This bug appeared twice: the button at 36 s and Nell's exit at 47 s.
- **The big reveal line must show the thing.** "The whole wheel turns!" first showed an aqueduct wall. Reveals are 3/4 front views from far enough out to see the whole mechanism. Check this beat at a 0.1 s step.
- Rotating parts (wheel arms) sweep through foreground cameras. A 0.1 s wipe is fine as a transition. A longer one must be moved.
- Motion-blurred whip pans of ≤ 0.15 s across ground or walls are OK; anything longer reads as a glitch.
- Characters stay big: a close-up is d 1.7–2.4 and a two-shot is d 3–4.

## 4. Look/character lessons
- Mouths are texture panels. An open-mouth teeth shape must be a chord inside the ellipse, not a rectangle.
- Brows must sit below the hat brim (brows y .19, cap raised) or the acting disappears.
- Hair = ≥ 80 balls + one cap ball over the skull (no bald gaps).
- The engine has **no transparency**: steam or smoke made of white balls is solid. Never put steam in front of a face; use 2–3 small puffs, away from heads.
- Opaque thin rings for gears, not solid discs (a disc blocks the action behind it).
- Water hulls/props must sit below the water plane or they poke through. Check in `test_world.py`.

## 5. Sound lessons
- `add()` pan: use `min(1, 1 - pan)` / `min(1, 1 + pan)`.
- Leave 0.5–1 s of real silence before the punchline line. This works well.
- Loudnorm in two passes with `linear=true`. Measure the first pass, then feed the measured values into the second.

## 5a. Viral-format rules we ADOPT (from research/viral-patterns.md; their claims, not verified by us)
- **Hook:** sentence 1 is the absurd, concrete situation: no greeting, no setup, never explained. Ours: "This guy just rolled a grand piano onto his boat…"
  For a fiction/what-if episode use "In this town, …" / "In this world, …" (never "city/country").
- **Skeleton for our explainers:** absurd claim/bet → wrong guess ("should tip… right?") → "Nope. Watch the X." proof ladder (3 beats, each a visible reversal)
  → the fact as a loophole line → a present-tense flip button. No like/subscribe line in the script.
- **Pace:** ep1 ran 149 words / 52.6 s ≈ 170 wpm. Story channels run 230-305 wpm. For explainers aim at **190-215 wpm** (45-55 s ≈ 160-195 words). Do not speed the TTS past what is clear; cut words instead.
- **Visual change every 0.2-0.5 s, a beat change every 1-1.5 s.** In a one-take this means a camera move, focus subject or action change on every clause, not a cut.
- **Idle on every character, every frame:** breathing bob, a blink every 2-4 s, gaze shifts. No pose frozen for > 0.5 s; reaction holds ≤ 0.6 s with the camera still pushing.
- **Anticipation → action → overshoot → settle** on every big action; a scale pop on transformations.
- **Every set has a moving background element** (water ripple, clouds, flags, crowd, steam). **Every prop shown is used.**
- **First frame:** one big face or the key object within 1.5 s. Whoever the narration names is on screen.
- **Captions:** already match the majority spec (1 word, Poppins ExtraBold, white + black stroke, hard shadow, pop-in, ~70% height). Optional upgrades: lowercase,
  +15% size on ≤ 1 key word per 5 s, drop the caption in silences > 0.4 s.
- **Audio levels vs voice:** music −21 dB (−8 dB more under speech), ambience −32 dB, SFX −17 dB (soft −20, impact peak −14 for ≤ 0.3 s), one SFX per action,
  no whoosh on every move, SFX panned to the screen side. Final −14 to −15 LUFS, TP ≤ −1.5. The voice must be clear at phone volume.

## 5b. Where their format CONFLICTS with OneTake (keep ours)
- They cut every 1-1.5 s; **OneTake is one continuous camera.** Get the same energy through camera speed changes, whip-pans, foreground wipes and new subjects entering.
- They use block/R6 avatars; OneTake uses its own rounded rigs (Angus, Nell). Their visual bible applies only if the user asks for a block-avatar series.
- They render 1080×1920 at 30 fps; **OneTake delivers 1440×2560 at 60 fps.**
- They wait for an ElevenLabs upload; we use approved local Kokoro unless the user supplies ElevenLabs audio.

## 6. Git / delivery
- Repo: https://github.com/sktechnologyryk/OneTake-Shorts (main). Git LFS tracks mp4/wav/blend/ttf. Commit + push at every milestone.
- `.gitignore` ignores `episodes/*/delivery/*.mp4`, so the final master needs `git add -f`. Never `git add -A` while a render is writing an mp4.
- Keep earlier versions (v1, v2 …) locally. Push only the final master.
- Deliver: MP4, packed .blend, scene/*.py, art sheets, storyboard.md/jpg, voice.wav, music.wav, sfx.wav, mixed.wav, captions.srt, words.srt, youtube.md. Never publish without the user's OK.

## 7. Token/time budget for next episodes
- Do not re-read the kit every time. Read this file, `research/competitors.md` (used topics), and episode 1's scene code only where it changes.
- Use contact sheets rather than single frames. Use scan.py rather than eyeballing every frame.
- Use one full-res render. If scan.py and a 2 s contact sheet are clean, deliver.


## Episode 2 additions (Penny Clock)
- **Word alignment (voice.py):** at fast pace (200+ wpm) the old aligner snapped punctuation to the LONGEST gaps and crammed words together.
  It now snaps each break to the gap nearest its phoneme-weighted expected time, and keeps the cuts monotonic. Check: no word may start <0.06 s after the previous one.
- **Beat times from words:** in flight.py use `W(word, n, after=)` (word start times from words.json). Common words repeat ("late.", "seconds", "Grandpa"), so pass `after=`.
- **Whip pans:** when the camera turns more than ~120° between two nodes, the interpolated target passes right next to the eye, and you get a flat close-up frame.
  Add a middle node with the target at a sensible distance (keep eye-to-target distance at 2 m or more).
- **Flying through a solid object (clock dial):** don't pop it on and off. Animate it as a door that swings open while the camera passes (hinged at one edge).
- **New cast rigs:** `actors.py` supports variants: G (grandpa costume on the Angus rig), K (baker on the Nell rig), D (bus driver), H (kid hero, 0.7 body scale, 1.22× head).
  New actions: run, sit, sleep, whack, oil, drop, flop, face, bread, flip, wave; props: wrench, oil, coin.
- **Gate 3 preview:** `python director.py 1440 ../delivery/preview_v1.mp4 0 10` takes ~2 min. Run scan.py on it before sending.

- **CAMERA CHECK FIRST (biggest time/credit saver):** after writing or editing camera nodes, run `make.py episodes/<slug> cam` (camcheck.py, ~20 s, no rendering).
  It lists INSIDE (eye in an object), GRAZE (eye < 0.18 m from an object) and NEAR (target < 1 m: a whip-pan flat frame) ranges, with the object type.
  Fix everything except intended prop close-ups, re-run until clean, and only THEN render a draft. Do not loop on contact sheets and drafts to find collisions;
  use contact sheets only to judge framing and story (is the face visible, is the gag readable).
- **Framing rules learned on ep2:** check the actor's yaw before placing a "face" camera (the hero faced away from the gears by mistake → back-of-head shots).
  Keep props (crates, posts, shelters) out of the run and push lines. Big dark interiors need lamps and wall detail, or the scanner flags them as flat.
  When the camera exits through a dial or window, aim at something with detail (houses), not the sky.
