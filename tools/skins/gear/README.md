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

## Body gear, paint and effects

`BODY` in `snap.js` holds gloves, wristbands, gauntlets, boots, collars, chains, belt, cape and tail bands. They use more grids from `headfit.py`:
`bd` (neck and trunk), `fa` and `hd` (forearm and hand), `ft` (feet) and `tl`/`tw` (the tail's line and bones).
Vertex code 7 is a googly eye (drawn in the shader, `pupils` in gfx2.js swings the pupils).

War paint, scars, fur tips and jacket back prints have no shapes: they are drawn in the skin and hair shaders (`MARKG`/`MARKP` in gfx.js), placed from
the eyes in `GROOMS`, so a new skin gets them for free. `art` in `GROOMS` is where the back patch sits: centre x and y, how far forward it may reach, half width.
The four prints are `src/backart/*.webp` (made by `tools/skins/outfits/ba.py`, `cutart.py` and `patch.py`).
Eye trails, foot smoke and streak sparks are `aura()` in gfx2.js. To see them in a still, give a `daemon.py` shot `"n":14`.

## Hats on a skull of another shape
The hats were drawn for the fox and wolf: a narrow oval between tall ears. On a broad, boxy head they stop at the first touch and perch on top. Give such a skin an entry in `WIDE` (snap.js): its own size, height over the eyes, lean and tilt. The hat then also swells over the corners of the skull and is only cut open round the ears (`ears`). Check every hat from the front, both sides and the back: the band should sit on the brow, with no bald line under the back edge.
Glasses use the distance between the eyes (`aviator`), so wide-set eyes get wider frames that wrap closer.
