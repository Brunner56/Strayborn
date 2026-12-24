# Panther skin (`panther_punk`, "Velvet")

Same `/tmp/w` working folder as the bear and wolf; height 1.85 m. Scripts missing here are used unchanged from `../wolf` and `../bear`.

Order: the wolf's up to `wlow.py`, then `pcut.py` (whiskers flattened, tail line), `crs.py` and `ppit.py` (find the sleeve crease, cut the sleeves free under
the arms and line them), `links.py` (hip chains that ended in mid-air), `hiscene.py`, `trm.py`, `prig.py`, `pkind.py` (materials), `pasm.py` (weights),
`chart.py`, the bakes, `gm.py` and `gear2.py` (modelled buttons, necklace, fang), `pfin.py` (colours), `pexport.py`.
For a change to materials or colours only, `go.sh` is enough: `pfin.py` and three open renderers together run out of memory, so it stops them first.

New here, and worth reusing:
- **`_KIND` 10 and 11**: velvet, and velvet deep in an armpit. Together with `velvet:1` in `GROOMS` the shader gives it a pile, and only the velvet takes the
  jacket colours: the braid stays black and the buttons metal. The rest of the shader is unchanged for skins without it.
- **`gear2.py`**: small metal parts come out of the generator melted. It presses the lump flat, models a clean button, chain or pendant in its place, and gives it
  a free square of the picture, so no new bake is needed. `pfin.py` paints over what was there. Do this for any skin with buttons or a necklace.
- **Braid** (`pfin.py`): its painted edge is ragged. The mask is evened out in space, not on the picture, so it runs true across the cuts of the atlas.
- **`whisk`** in `GROOMS`: real whiskers, for any cat. **`black`**: a black coat, which the fur dyes have to lift, or white comes out grey.
- **Black fur**: grade it to about 3 to 40% grey with a little blue. Neutral grey turns brown under the warm stage lights.
- **`tailk`**: the coat of the tail is combed along it. `TIP` in `headfit.py` marks the end of a tail that curls back up.
- **Hands** (`FING`, `PAW`, `EVEN` in `headfit.py`): stop each finger's line at the pad, not at the claw. A line that slants towards the claw turns the
  bones of the skeleton gloves off the back of the hand. `../gear/hv.py` draws the lines over the hand.
- **`NECK.open`**: chains stay in front of the edges of an open jacket.
- **`par.sh`** splits test pictures over three renderers (`daemon.py`); `ph.sh` shows a list of gear from a list of angles.
- **Armpits** (`pexport.py`): lift an arm in every pose (vocals, and standing with `"tm":16.5`, when the panther waves). Patchy weights below the arm stand up as
  crumbs, so they are smoothed; the lining's normals are turned down towards the fold, or light and dark meet there in a row of teeth.
- **Buttons**: `pexport.py` prints every button that had cloth over its rim and presses that cloth down. `GOOG` in snap.js seats the googly eyes.
