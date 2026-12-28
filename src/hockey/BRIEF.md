# Dangle: shared brief for the three agents (round 2)

Round 1 rebuilt the arms (two-bone IK), the rigid flexing stick and the stride/stop, and all three were merged. Round 2 is refinement: raise the quality of what is there, don't rebuild it. Read the current code before changing it.

After round 1 Neil said: "Now it's too hard" (goalie eased, now fine), "As a left hand shot my left elbow looks weird" (fixed by dropping the elbow down and back: keep that), and "it's not as smooth as it used to be" (fixed by cutting CPU work: do NOT give it back). His last message: "Keep refining."

First-person hockey penalty-shot game. Three.js r160 (UMD `T`), toon + ink-outline look, played on a phone in portrait. One page: `index.html` (all code) plus sculpted meshes `gloves.js`, `legs.js`, `goalie.js`, `body.js` (base64, built by sculpt*.py). You work ONLY in your own folder (a git worktree of the game). Commit your work there on your branch. Do not publish anything, do not touch other folders, do not use web pages or accounts.

## What the owner (Neil) has said, in order of weight
- Hands, grip and body "still seem kinda not human". Arms must be short and thick, never long and skinny. He likes to see the skates a bit, but not long legs/shins.
- "Proper sideways hockey stop". Never slow down on the approach to the net: constant speed until the shot.
- The puck moves loosely, not glued to the stick. Toe drag must be possible. Blade square to the goalie on the shot, rolling/angled while stickhandling. The stick is one rigid piece (blade + shaft); never let the blade hinge at the heel.
- No sound. No "toe drag" text. No arena spotlights. Plain system font apart from the logo.
- Smoothness matters as much as looks: no pops, no jitter, cheap per-frame JS.
- He judges only from the first-person view on a phone. Judge from there, not from a side view.

## Layout of index.html (search for these)
- `poseStick`, `paintStick`: stick mesh + printed texture. `sleeve`, `skin`: arm cloth. `sculpted`, `inked`: mesh helpers. `poseLeg`: leg.
- `sp(o,key,target,w,dt)`: critically damped spring; keeps velocity in `o['_'+key]` (cleared by `reset()`).
- `dangle(dt)` / `hands(h,X)`: puck + blade physics (240 Hz substeps). States: push, catch, hold, drag. `S.ox/S.oy` blade, `S.px/S.pf` puck, `S.sd/S.side/S.face` which side of the puck the blade is on, `S.td` toe-drag amount.
- `step(raw)`: game step, goalie brain, shot flight, the stop (`BR`, `END`, `S.sk0`, `S.stopX`, `S.br`, `S.skid`, `S.by`).
- `setGlove(g,sleeve,on,shaft,back,side,elbow,shoulder)`: puts one glove on the shaft. `poseGear(dt)`: solves the rig in left-shot space (mirrored for right): stick line, hands, sleeves, then skates/legs.
- `poseCam()`: camera at eye height 1.76, pitch about -.49.
- Coordinates: -z is up the ice toward the goalie, x right, y up, metres. `S.bx,S.bz` = body.

## Ownership (keep edits inside your area so the three branches merge)
- HANDS agent: `setGlove`, `sleeve`, `skin`, glove meshes (`sculpt3.py` -> `gloves.js`), the two `setGlove(...)` calls and glove/elbow/shoulder targets in `poseGear`, `GS`.
- STICK agent: `dangle`, `hands`, `tapped`, `shoot` wind-up, `poseStick`, `paintStick`, puck pose, and the stick-line block of `poseGear` (from "One rigid stick" to `poseStick(hos,dir,sx)`), `S.yw/S.reach` springs.
- SKATING agent: the legs/skates block of `poseGear`, `poseLeg`, `legs.js` (`sculpt_legs.py`), the hockey-stop block of `step`, `spray`/`puff` use, stride timing, and body motion in `poseCam` (bob, sway, lean, stop).
- Nobody changes the goalie brain (`sell`, `solid`, the goalie part of `step`) or difficulty, the UI, crowd, or rink. If you need something in another area, write it in your report instead.
- Keep the existing code style (prettier, 150 columns, single quotes). Small local edits, no wholesale reformatting.

## Tools (run from your folder; all render headless with software GL, so they are slow; the box has 2 cores shared by three agents)
- `python3 film.py index.html out.png GESTURE HAND STEP N` filmstrip in the true game view. GESTURE: drag slow side snap shot back. HAND 1 left shot, -1 right shot. STEP frames between pictures (60 fps).
- `python3 grz.py index.html out.png HAND`: 4 big close-ups of the hands. `python3 bl.py index.html out.png`: blade/shaft angles + pictures.
- `python3 glv.py`: turntable of one glove on a shaft (reads g1.html: copy index.html to g1.html first).
- `python3 stopv.py`, `python3 endv.py index.html out.png`: the stop and the end-of-play view.
- `python3 trace2.py index.html`: puck/blade numbers. `python3 meet.py`: blade-puck gap. `python3 jerk.py index.html`: frame-to-frame jumps of every part (lower is smoother).
- Checks before you finish: `python3 uitest.py`, `python3 sanity.py`, `python3 blue.py`, `python3 odds.py index.html` (scoring odds must stay close to baseline: toe drag first try 50-65%, mixing it up 20-28%, repeats low; run it on the base first, it is noisy), `python3 hitch.py`.
- `python3 rushf.py index.html out.png HAND GAP PRE EVERY N`: films a whole shot and stop full screen (example: 1 4.5 1 8 16). `python3 pen.py index.html`: blade through puck, rigidity, accidental drags. `python3 hv.py`: 12-pose hand sheet. `python3 wr.py`: wrist and elbow angles.
- `python3 phone.py 5 v39.html index.html`: script time per frame with the processor slowed to phone speed. v39.html is the version you start from. Your version must not be slower than it (compare in one run, repeat if noisy). This is a hard limit.
- Always wrap runs in `timeout` (each under 300 s). Look at your pictures with the Read tool. Iterate several rounds: change, film, look critically, fix.
- Phone cost matters: keep added triangles small and avoid per-frame allocations you don't need.
