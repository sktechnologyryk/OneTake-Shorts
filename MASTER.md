# OneTake Shorts · Portable production brief

Use in Claude, Codex, Muse or Antigravity. When only this text is available, follow the same checks manually and ask for the project files only when needed. In the full project, asset and script links below are relative to onetake-shorts/.

## Start a fresh episode

Read onetake-shorts/SKILL.md and its production reference. Make the next OneTake Shorts episode. Choose a fresh, verified topic that has not appeared in our series. Start with the story, cast, expressions, environment and a timed storyboard. Then build and verify a 1440 x 2560, 60 fps Blender Short with one uninterrupted camera, close framing, real parallax, a new score, expressive American male narration and synced captions. Use the Mail Express pilot for quality and pacing. Create a new world, action and ending. Use only authorized services and voices. Keep the files local and give me the exact output paths.

# OneTake Shorts

Read the user's brief first. Answer the creator in concise Hinglish by default. The audience hears English. For a full episode, deliver the video and sources. If asked only for a topic, storyboard or revision, stay within that scope.

## Pick the story

For a new episode, read the shared project's episodes directory and prior topics. With no topic given, find three unfamiliar, visually demonstrable mechanisms. Choose one with an immediate visual question, credible evidence, a clear physical explanation and a satisfying reversal. Avoid reusing the same explanation under a different title. Check the optional series brief and the local topic history. Reserve the choice with scripts/episode.py from the shared project root. Resume the existing directory for revisions.

Consult the creator's references for rhythm, facial acting and framing. Create a fresh script, characters, sound and shot design. Do not republish a reference clip, impersonate the narrator or reuse the channel identity. Check specific claims against reliable primary or technical sources. Record links and the exact claim each supports. Separate the invented host's joke from documented events.

## Design before animating

1. Write a 45–58 second story by default. Begin with the physical puzzle already in motion. Let a character make a prediction. Demonstrate why it fails, follow the cause through space and pay off the first image. Use a length suited to the actual take.
2. Before rendering, produce a labeled turnaround, facial expression sheet, environment sheet, prop scale and storyboard with time, narration, action, camera position, focus and sound. Use the same approved clothing, silhouette, proportions, markings and prop colors in the working scene. Compare against the sheets in side-by-side test frames. See assets/look.jpg for the series treatment.
3. Read references/production.md for camera, timing, sound and review. Build one connected world in Blender, one moving perspective camera, no cuts. Keep faces and the mechanism large. Use depth and foreground passes to reveal the world. Keep the action readable during rapid moves. No Higgsfield.
4. Use the approved Casey voice if available and authorized for this episode, or the requested expressive young adult American male voice. Match the timing of the recorded take. Prior episode credits and account access do not grant new spending permission. Never place credentials in this skill, prompts, files or logs.
5. Use scripts/camera.py on an episode-specific CSV to bake the path in a working copy, or implement the same invariants in the episode renderer. Keep visible motion physical and the same camera throughout. If the full kit includes Example, use its camera, shader and 3D rig as a production reference. Its train, faces, narration, timings and ending belong to that first episode.
6. Deliver a native vertical 1440 × 2560, 60 fps H.264 MP4 with AAC mix, editable packed .blend, source code where custom rendering is used, SRT, narration, music, sheets, storyboard and verification notes. Check with scripts/check.py and watch the result. Provide absolute paths and clickable links. Label drafts clearly if dependencies or authorization are missing. Do not publish without a separate request.

If a host can only read text, deliver the brief, verified script, storyboard and a precise handoff for a Blender-capable host. Never report a render without an actual checked file.

# Directing one continuous shot

## Editorial map

In the first two seconds, fill the screen with the unexpected action. Spend roughly the next eight seconds on a human reaction and a testable prediction. Follow a single object or force from the outside in. Pause the music just before the reveal. Show the outcome before explaining the last word. End on a visual answer that returns to the opening shape. Vary the order if the proof needs it. The film should still make sense muted.

A strong new topic has two visually different states. A good episode brief specifies the question, the wrong guess, what changes on screen, where the camera travels and what the viewer learns. Search before committing to factual details. Keep an evidence log. The historical mail train bet was fictional. Never carry its gag over as a fact.

## Art and performance

Draw the front, three-quarter, side and back of each recurring character. Choose two permanent identifiers, such as a distinctive curl and a striped apron. Keep them visible across poses. Draw curiosity, concern, effort, surprise and relief. Define a physical scale reference, palette, shadow direction, layered background and foreground landmarks. Warm amber practicals and cool shadows worked in the pilot. Use a palette motivated by the new place.

Build the actual set with depth, dimensional props, articulated bodies, moving eyes, changing expressions and believable weight transfer. Approved illustrated textures on curved meshes are acceptable for this series. Animate real contact, overlap and follow-through. Avoid flat image warping. A face must not change identity on a turn. Track where every prop is before, during and after a handoff. Shoot an early side-by-side with the sheets.

## Camera path

Work in metres and seconds. Plan a close face, moving detail, spatial reveal, mechanism, reaction and payoff. Preserve the connecting motion between each pair. Use a lens move only when paired with meaningful physical travel. During a fast move, place the next target near the previous target's screen location, clear foreground geometry and ease the last stretch. Briefly hold a readable contact pose. Give a fast arc a small roll and unwind it on arrival. Avoid a permanent shake.

For the Blender helper the CSV is Z-up and uses a target XYZ, horizontal orbit radius, yaw in degrees, height above target, vertical field of view and bank in degrees. At yaw zero the camera is on the negative Y side. Unwrap a turn through north as 350, 360, 370. Time starts at zero. The final timestamp sets the duration. Use the sample only to learn the format. Replace every position with the actual new set. The older Example/flight.py uses Y-up coordinates and a separate conversion.

In Blender's Python console on a disposable copy of the episode scene run the following with your real file locations.

```python
import runpy
rig = runpy.run_path(r"D:/project/onetake-shorts/scripts/camera.py")
rig["bake"](r"D:/project/episodes/my-topic/path.csv")
```

The helper adds a new camera, sets vertical render dimensions and selects it as active. Remove obsolete cameras from the delivery copy after confirming they are unused. Avoid camera-bound timeline markers and video strips that override the scene. Scrub each rail pass or doorway crossing at single-frame resolution. Verify foreground clearances in both the viewport and the encoded preview.

## Sound and captions

Write in short English clauses. Direct a curious smile in the setup, quickening urgency in the demonstration, a held breath just before the answer and a dry last reaction. Use a permitted voice. Read timing from the audio and leave breaths intact. Tie objects to distinct sounds. Build a new motif for the episode, change its orchestration near the payoff and duck it under narration. For the pilot, plucked strings, bassoon, a brief rest and a brass accent worked. Target roughly −14 to −16 LUFS integrated with true peak below −1 dBTP. Listen on a phone.

Use white bold Poppins with a dark outline and mild entry emphasis. Place the active word around 70% down the frame and lift it if it blocks the mechanism. Derive the SRT from the same timed words. Check punctuation, names, number formatting and subtitle bounds.

## Command line and review

Run from a shared workspace with Python 3.10 or later and FFmpeg on PATH. Replace the example topic with one supported by research.

```text
python onetake-shorts/scripts/episode.py "How a music box plays a tune" --mechanism pinned-cylinder
python onetake-shorts/scripts/check.py episodes/how-a-music-box-plays-a-tune/master.mp4
```

Check the content independently of technical metadata. Compare the opening, every change in gaze, the fastest turn, hand contacts, the reveal and last frame against the board. Listen with the display hidden. Then watch muted. Correct unreadable inserts, wall collisions, disappearing props, duplicate faces and caption drift. Reopen the packed project. Confirm exactly one active delivery camera and no cuts. Explain any custom finishing outside Blender.
