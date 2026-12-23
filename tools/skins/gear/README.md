# Snap-on gear for the skins

Gear lives in `src/snap.js` (shapes), `src/kit.js` (`WEAR.top/eyes/pads/ring/iris` = the items, `FEAT` = how each is earned) and
`src/gfx2.js` (`snapOn` puts it on, `trim` cuts back hairs that would poke through).
Each piece is sculpted against `HEADFIT`, a distance grid of the bare head, so one design fits every skin.
`HEADFIT.<skin>.sh` holds the same for the two clothed shoulders, mirrored so +x points outward (shoulder pads).

**A new skin needs its head measured once:**
1. Serve `src/` and open `test.html` with this inserted before `pieces.push({name,...upload(m,gloss` (glb.js):
   `(self.DUMP??={})[set]={m,names:P.names,rest,hair:gr&&gr.hair.slice(0)};`
2. Show each skin once, then run `dump.js` in the page and save what it returns as `dump.json`.
3. Add the skin's eyes, nose and head turn to `E` in `headfit.py` and run `python3 headfit.py dump.json ../../../src/headfit.js`.
   The dump must hold every skin, because the file is rewritten whole.

**A new piece:** add a function to `PIECE` in `snap.js` that returns meshes in the head's frame (origin between the eyes, +z forward).
Use `F.sd` (distance to skin), `F.hit` and `F.lift` to lay things on the head. Colours are `metal()`, `hard()` or `leather()`.
`sheet` makes cloth or leather from a grid of points, `cotton` gives it the printed pattern (drawn in the skin shader), and `hat` makes a hat the ears cut their own holes in.
Bones are the model's joints (`JT`), so a piece can follow the jaw, an ear or an arm.
Check front, both sides, back, below, and the vocals pose. Test: `python3 gear_test.py`.
