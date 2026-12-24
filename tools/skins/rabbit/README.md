# Rabbit skin (`rabbit_punk`, "Patchwork Riot")

First female body. Same `/tmp/w` working folder as the bear; height 1.85 m to the crown (the ears come on top). Scripts missing here are used
unchanged from `../wolf`, `../meerkat` and `../bear`.

Order: the wolf's up to `wlow.py`, then `rcut.py` (removes the generator's thick whiskers), `rpit.py` (cuts the sleeves free under the arms, closes pinholes),
`rrig.py`, `rasm.py` (weights), `rchart.py`, the bakes, `trm.py`, `rkind.py`, `rfin.py`, `rarm.py`, `rexport.py`.
For a change to materials only, `go.sh` is enough. No new bake is needed while the vertices stay the same.

New here, and worth reusing for the cat:
- **`_KIND` 8 and 9** (`rkind.py`): 8 is leather that never takes the jacket colour (gloves, belt, boots, knee patches, choker), 9 is blonde hair of the head.
- **Long hair** (Alex's request: soft, layered, platinum). Fur strands, however long, look like straw on a head of hair. So the model file carries its own long
  strands: about 9,700 curves from the parting to the tips, traced over the generator's sculpted locks. Order, after `go.sh`: `hf1.py` (cuts the hair out of the
  full source model), `hf2.py` (which way it runs: along the ridges, away from the parting `PART`), `hf3.py` (traces and tidies the strands), `hput.py in.glb out.glb`
  (stores them in the GLB as `extras.hair`; keep the GLB without strands, `body_nohair.glb`, as the input). `hprev.py` draws a quick preview.
  In the game they are drawn by `locks` in gfx2.js (shader `VSL`/`FSL` in gfx.js), cut at the edge of hats and masks by `locksTrim`, and swung by `swing`.
  Per skin, `GROOMS` needs `hc` (root and tip colour) and `swing`. For the cat: mark her hair as `_KIND` 9, set `PART`, run the four scripts.
- `hf4.py` (after hf3, before hput) adds the short mohawk from the bangs to the nape: 64 tapered locks along the line `LN`. Its strands carry an odd
  random number in the file: they rock at the tips instead of hanging, and `locksTrim` in gfx2.js leaves them out inside a hat. `hprev2.py` draws a preview.
- `_KIND` -1 (set by `hput.py`) is coat at the edge of the hair, where no strand runs.
- `mane` in `GROOMS` is still needed for hair without strands, and as the switch for hair of the head.
- **Face** (`GROOMS`): `lash` grows eyelashes along the upper lids, `pup` widens the pupils, `side` draws in the outer half of the iris (eyes round the side
  of the head smear without it), `noseC` is a pink nose.
- **Coat**: `nk` keeps the throat short so a choker shows, `earL` and `earY` keep long or folded ears short-haired, `fing` the fingers, `pom` is a pom-pom tail.
- **Build** (`BROAD` in glb.js): a negative `sw` roots the arms closer in, `my` is the height of the mouth, so the microphone meets it.
- **Gear** (snap.js): `WIDE` with a tall ear box lets long ears come up through every hat; `SLIM` seats the spiked collar and dog tags on a thin neck;
  `side` in `SKULL` stops the bone mask before hair that hangs beside the face; `LOWEAR` places the ear rings.
- Ears have their own bones (`ear.L`, `ear.R`), and the pom-pom hangs on `tail.0`. Tail bands are off for her (`NOTAIL` in kit.js).
- **`rpatch.py`** (used by `rfin.py`): small prints and patches come out of the generator as smudges that can read as something else (one looked like a
  hate symbol). Zoom in on every one, and paint a clean print over it on the patch's own plane.
- The generator's own metal map marks bright leather as metal. If a chain or cuff glows white on stage, look there first (`rkind.py`, `Km`).
