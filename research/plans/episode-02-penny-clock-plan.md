# Episode 2 plan: "In This Town, ONE PENNY Controls Time 🪙" (Gate 2, waiting for the user's approval)

Format: one continuous camera · 1440×2560 · 60 fps · target 44-47 s · ~158 spoken words at ~215 wpm · voice-first mix at −14 LUFS.
Style: viral rule-world skeleton (research/viral-patterns.md) + a real sourced fact as the loophole. Applies all the episode 1 feedback rules.

## 1. Brief
- **Question:** how do you fix a giant clock that is a few seconds off?
- **Wrong guesses (gags):** whack the gears / push the pendulum / oil everything.
- **Real answer:** add or remove old pennies on the pendulum. Each penny makes the clock gain 0.4 s per day (two-fifths of a second in 24 h).
- **Sources:**
  - UK Parliament, "Great Clock adjustments": each penny changes the rate by 0.4 s/day; the clock is kept accurate to under 1 s.
  - UK Parliament, "Great Clock facts": adding one penny makes it gain two-fifths of a second in 24 h.
  - Wornandwound history: pre-decimal pennies, ~0.4 s/day.
- **Our math:** 10 pennies = 4 s/day; ×365 = 1,460 s ≈ 24 minutes a year.
- **Fiction note:** the town, the boy, the bakery, the bus and oiling the clock to slow it are invented comedy. The penny method and the 0.4 s figure are real
  (the Great Clock of Elizabeth Tower, whose bell is "Big Ben"). Our tower is an original design, not a replica.

## 2. Script (narration = first-person boy; one line by Grandpa)
Captions are one word each; `{0.4|zero point four}` is spoken as words and shown as the number.
| # | Speaker | Line | Words |
|---|---|---|---|
| 1 | N | In this town, one penny decides what time it is. | 10 |
| 2 | N | You see, everything runs on the big tower clock. | 9 |
| 3 | N | When it bongs, the baker opens, the bus leaves, | 9 |
| 4 | N | and Grandpa falls asleep. Instantly. | 5 |
| 5 | N | But me? I'm late. Four seconds late. Every single day. | 10 |
| 6 | N | Just enough to miss the bus. | 6 |
| 7 | N | So last Tuesday, I climbed the tower. | 7 |
| 8 | N | I whacked the gears. Bong! Nothing. | 6 |
| 9 | N | I pushed the pendulum. It pushed back. | 7 |
| 10 | N | I oiled everything. Big mistake. The whole town was late. | 10 |
| 11 | N | Then I saw it. A tiny stack of old pennies, right on the pendulum. | 14 |
| 12 | N | That's how they really fix Big Ben's clock in London. | 10 |
| 13 | N | Every penny you add makes the clock gain {0.4\|zero point four} seconds a day. | 14 |
| 14 | N | I needed four seconds. Ten pennies. Problem solved! | 8 |
| 15 | N | Except… it's four seconds every day. | 6 |
| 16 | N | One year later, the whole town is twenty-four minutes early. | 10 |
| 17 | N | The bus leaves before the driver. The baker sells tomorrow's bread. | 11 |
| 18 | N | Everyone's early… except Grandpa. | 4 |
| 19 | GRANDPA | Five more minutes. | 3 |
**Total ≈ 159 spoken words.** Pauses ≤ 0.15 s, except a 0.5 s beat before line 18 (the music stops).

## 3. Cast (lock: the same look in every frame)
- **HERO "me" (new, ~10-year-old boy):** ~0.72× adult height with a bigger head ratio. Messy brown hair with a front swoop, **orange hoodie with a white clock-icon print**, blue jeans, red sneakers.
  Expressions: determined, sheepish, shock, panic, smug, proud, deadpan, sweat. Carries a wrench, then an oil can, then pennies.
- **GRANDPA = Angus (existing rig):** same tartan cap and ginger-grey beard (beard tinted greyer), cardigan instead of the jumper. Asleep on a bench; snore bubble.
- **BAKER = Nell (existing rig):** white apron + baker hat over the teal top, same glasses and curls.
- **BUS DRIVER (variant of the Nell rig):** short dark hair, navy driver cap + uniform. Appears only in the ending gag (running after his own bus).
Output: hero turnaround + expression sheet (new), and an updated Angus/Nell costume sheet.

## 4. Set (one connected world, metres, Y-up)
- **Town square (ground y=0):**
  - **Clock tower** at (0,0,0), base 8×8, height 46 m. The clock face is 7 m wide at y≈34 on its +Z side. Gothic-ish but original: a cream stone with gold trim and a green roof.
  - **Bakery** at (−9,0,10): striped awning, a door that opens, a bread shelf, an "OPEN" sign that flips.
  - **Bus stop + bus** on a road at x=+9, running along Z. The bus is 10 m long with folding doors.
  - **Bench** with Grandpa at (4,0,12). Lamp posts, trees, a cobbled ground and pigeons (a moving background element).
- **Inside the tower:**
  - **Spiral stair** core x∈[−2.5,2.5] from y 0→30, so the camera can rise along the shaft.
  - **Clock room** at y 30-38: the back of the glowing dial (numerals reversed), a giant gear train (reuse the `toothed()` gears from ep1), and the drive rod to the hands.
  - **Pendulum shaft** below the clock room, y 18-30: a 4 m+ pendulum rod with a big bob and a small **penny ledge** halfway down (a stack of pennies is the hero object).
  - A small window in the clock room looks over the town.
- Obstacles the camera must avoid: the tower walls (keep the camera inside the stair core or outside the walls ≥1 m), the bus body, and the bakery awning.
- **Moving background everywhere:** pigeons, flag on the tower, clouds, ticking hands, swinging pendulum, steam from the bakery.

## 5. Beat & camera table (one take; times are estimates, final times come from words.json)
| Time | Line | Action | Camera (continuous) | Sound |
|---|---|---|---|---|
| 0.0-2.4 | 1 | **First frame: one giant penny** fills the screen, spinning, then it lands on a stack | ECU on the penny → fast pull up and back | tick-tock starts the beat; coin "ting" |
| 2.4-4.6 | 2 | reveal the tower and clock face over the town | rising pull-back to the clock face | BONG (signature) |
| 4.6-6.6 | 3 | the baker flips OPEN; the bus doors close and it drives off | whip down to the bakery → pan to the bus | door bell, bus hiss |
| 6.6-8.0 | 4 | Grandpa drops asleep mid-sentence | push in on Grandpa | snore + comic "bonk" |
| 8.0-11.0 | 5 | the hero sprints in, skids… | whip to the hero running, side-tracking | running steps, music hit |
| 11.0-12.6 | 6 | the bus doors shut on his face | hold close on his squished face | door slam, sad trombone-style synth (short) |
| 12.6-14.6 | 7 | he storms into the tower | follow him into the door → up the spiral stair (camera rises inside the core) | fast steps ladder |
| 14.6-16.4 | 8 | wrench whack on a gear, CLANG, nothing moves | arrive in the clock room, medium on the gears | clang + bong |
| 16.4-18.2 | 9 | pushes the pendulum, it swings back and knocks him over | low angle, the pendulum swings toward the lens | whoosh + boing |
| 18.2-21.0 | 10 | oil can splurt; the clock slows; through the window the town is late (bus stuck, baker yawning) | quick push to the window and back | squelch, music slows down (tape-stop) |
| 21.0-24.4 | 11 | he spots the penny stack on the pendulum | swoop down the pendulum rod to the ledge, ECU on the pennies | sparkle sting |
| 24.4-26.6 | 12 | caption "BIG BEN, LONDON" fact card style (in-world: a brass plaque on the wall) | glide to the plaque | music picks back up |
| 26.6-30.2 | 13 | a penny drops on the stack; the second hand visibly jumps ahead | ECU coin drop → tilt up to the hand | coin ting + tick jump |
| 30.2-32.6 | 14 | counter 1→10 as he drops coins rapidly; proud pose | orbit around the hero and the pendulum | 10 rising coin pings |
| 32.6-34.2 | 15 | uh-oh face | push to his face | record scratch |
| 34.2-37.6 | 16 | **time-lapse:** the hands spin, the sun races, a calendar sign flips; the camera exits the clock face to the town | push out through the dial into the sky | fast ticking + whoosh |
| 37.6-41.4 | 17 | the bus drives off while the driver runs behind; the baker hands out bread labelled "TOMORROW" | swoop down the street past the bus to the bakery | engine, comic run |
| 41.4-43.0 | 18 | everyone stares at the bench | land on Grandpa, still asleep | **music stops** (0.5 s silence) |
| 43.0-45.5 | 19 | Grandpa, eyes closed: "Five more minutes." Bong | close on Grandpa; a final slow push | snore, final BONG + 2-note tag |

## 6. Sound plan (voice first)
- **Voice:** Kokoro. Narrator = a young-sounding US male (am_puck-led blend, speed ~1.18; I'll test clarity). Grandpa = bm_george (as Angus).
- **Music:** an original light comedy bed at 120 bpm, built AROUND a tick-tock (woodblock) + marimba motif + soft kick/clap. Tape-stop at the oil gag,
  a stop-time before the ending, and a 2-note tag at the end. −18 dB under the voice, −8 dB more while speaking.
- **SFX (one per action):** penny ting ×12, big BONG ×4, bus hiss/door slam, snore, running steps, wrench clang, pendulum whoosh+boing, oil squelch, sparkle, time-lapse whoosh.
- Check: speech-vs-gap level ≥ 10 dB, −14 LUFS, TP ≤ −1.5.

## 7. YouTube metadata (draft)
- **Title:** In This Town, ONE PENNY Controls Time 🪙
- **Description:** In this town everything runs on the tower clock… so being 4 seconds late is a problem. Real fact: London's Great Clock (Big Ben's tower) is
  fine-tuned with old pennies on its pendulum; each one makes it gain about 0.4 seconds a day. The town and characters are made up for fun. Sources: UK Parliament.
- **Hashtags:** #Shorts #BigBen #Physics #Animation #FunFacts #Comedy #HowItWorks #London #Clock #STEM

## 8. Build checklist + estimate
1. `make.py new` → write `world.py` (town + tower interior), the hero rig + 2 costume variants in `actors.py`, `flight.py` (choreography + camera), `lines.json`, the new `sound.py` score/SFX cues.
2. `pre` (~1.5 min) → review sheets + voice timing.
3. `draft scan` (~3.5 min) → fix camera flags → repeat until clean.
4. `final` (~12-18 min in the background) → check, scan, storyboard, .blend → push to GitHub.
Risk spots for the camera: the spiral-stair rise (keep it inside the core) and the push out through the clock face (make the dial pass-through at that moment).
The new hero rig is the biggest new piece of work; everything else reuses ep1 systems.
