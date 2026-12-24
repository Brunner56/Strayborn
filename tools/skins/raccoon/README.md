# Raccoon skin (`raccoon_punk`, "Chain Gang")

Same `/tmp/w` working folder as the panther. Scripts missing here are used unchanged from `../panther`, `../bear` and `../wolf`.

Order: the wolf's up to `wlow.py`, then `rcut.py` (sculpted whiskers off), `tl2.py` (tail line), `crs.py` and `slab.py` (sleeve crease, sleeves cut free),
`conn.py` (check that they are), `muz.py` (whisker stumps ironed), `prig.py`, `trm.py`, `edg.py` (front edges and hem of the jacket), `cuff.py`, `cuft.py`,
`pkind.py` (materials), `pasm.py` (weights), `chart.py`, the bakes, `print.py` (shirt print), `gear.py` (buttons), `pfin.py` (colours), `pexport.py`.
`pfin.py` reads `fin.npy`, which `pexport.py` writes: the first time run the export twice. For colours only, `go.sh`.

New here, and worth reusing:
- **Stripes are drawn, not baked**: the generator's front, side and back pictures never agree on where a stripe runs. `pfin.py` measures their heights once round the
  body and once along each sleeve, then draws them in space, on the cloth as it finally lies (`fin.npy`). Drawn on the raw bake they come out ragged on the shoulders.
- **Grooves along painted stripes**: the sculpt has a trench at every stripe's edge, which reads as a grey shadow. The normal map is flattened within 13 mm of an old edge.
- **`_KIND` 14 and `velvet:3`**: striped cotton. Only the light stripes take the jacket colours. (12, 13 and shader value 2 are the cat's denim.)
- **`slab.py`** instead of `ppit.py`: on a crumpled sculpt a thin curved blade, subtracted, frees the sleeves cleanly where following edges loops or leaves holes.
- **`WRIST`** in `headfit.py`: rubs the wrist smooth where a strap and buckle under a glove would stand up as lumps.
- **`ear[4]`** in `WIDE` (snap.js): the foot of ears that start above the sweatband, so a hat's band runs on under them.
