# Rabbit skin (`rabbit_punk`, "Patchwork Riot")

First female body. Same `/tmp/w` working folder as the bear; height 1.85 m to the crown (the ears come on top). Scripts missing here are used
unchanged from `../wolf`, `../meerkat` and `../bear`.

Order: the wolf's up to `wlow.py`, then `rcut.py` (removes the generator's thick whiskers), `rpit.py` (cuts the sleeves free under the arms, closes pinholes),
`rrig.py`, `rasm.py` (weights), `rchart.py`, the bakes, `trm.py`, `rkind.py`, `rfin.py`, `rarm.py`, `rexport.py`.
For a change to materials only, `go.sh` is enough. No new bake is needed while the vertices stay the same.

New here, and worth reusing for the cat:
- **`_KIND` 8 and 9** (`rkind.py`): 8 is leather that never takes the jacket colour (gloves, belt, boots, knee patches, choker), 9 is blonde hair of the head.
- **Hair of the head** (`mane` in `GROOMS`, groom.js): where it is parted and how long the locks are. The strands lie close, with little curl, and take no fur dye.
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
