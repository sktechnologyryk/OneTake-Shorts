# Episode plan (fill this in COMPLETELY and get the user's approval BEFORE any build/render)

## Gate 1: Topic pitch (stop for the user's choice)
Pitch 5 fresh topics. Check each against `research/competitors.md` (used list), the episodes/ folder and the banned plots in `research/viral-patterns.md`.
For each topic give:
1. Title (Shorts style, one CAPS word or emoji allowed)
2. Hook: the exact first sentence (an absurd, concrete situation, no greeting)
3. Wrong guess → the real mechanism, in one line each
4. The visual proof the camera can show in one take (what moves on screen)
5. The comedy reversal / flip ending, in one line
6. Sources (2 reliable links) + the exact claims they support
7. Set + cast (reuse Angus/Nell, or say why a new character is needed)
8. Build difficulty for our engine: Easy / Medium / Hard, with the reason (a new world costs the most time)
Then recommend ONE, explain why in one line, and STOP.

## Gate 2: Full plan for the chosen topic (stop for the user's approval)
- [ ] `brief.json`: question, wrong guess, sources, fiction note
- [ ] Script `lines.json`: 160-195 words (45-55 s at 190-215 wpm), word count stated, hook = sentence 1, 7-beat skeleton
- [ ] Cast: who appears, outfit/colour lock, the expressions needed per beat
- [ ] Set: a list of every structure/prop with rough size and position (x/y/z). Mark the walls/obstacles the camera must avoid
- [ ] Beat table: time range | line | action | camera move (eye → target) | focus | SFX/music cue
- [ ] Camera path sketch: one continuous route, with no move from a close-up behind a wall to a wide shot (lessons §3)
- [ ] Sound plan: music sections, 5-10 synced SFX, the silence before the punchline
- [ ] YouTube title/description/hashtags draft
- [ ] Time estimate: build hours + render (~25 min machine time)
The user approves or edits → only then `make.py new` → pre → draft scan → final, without stopping again unless a check fails.
