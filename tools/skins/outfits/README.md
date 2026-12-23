# Whole outfits on a skin

An outfit is a second model holding only the body from the neck down. The game draws the head, tail and hands of the animal's punk skin with it (`OUTFIT` in
`src/glb.js`), so faces, fur, hats and gloves all keep working. Each point carries `_KIND`: 0 cloth, 1 coat, 2 fleece trim, 3 leather, 4 metal, 5 inside.

Source models (Tripo, multiview, about 70 credits each) and their input views: `/mnt/project-files/strayborn-outfits/<animal>_<outfit>/`.
The scripts expect to live in `/tmp/sk`, with one folder per outfit (`fs ws fv wv ft wt` = fox/wolf santa, vest, trench; `ms mv mt` = meerkat) and a Python 3.13 venv `b/`
with bpy, numpy, scipy, pillow and numba. Node needs `@gltf-transform/core`, `draco3dgltf`, `meshoptimizer`.

1. `prep.sh fs fox` unpacks the model, lines it up with the skeleton, draws an overview and brings it to 360k triangles.
2. Add the outfit to `cfg.py` (collar line, chin, wrist height, where metal is).
3. `cut.py` takes head and hands off and slides each sleeve so it ends at the skin's own wrist. `cutview.py` shows the result.
4. `heat.py`, then `bind.py`: bones, materials, cloth torn between arm and jacket is cut and closed, coat tails hang from hips and thighs.
   `wview.py` paints the bones, so a hem that follows an arm shows at once.
5. `chart.py`, then `bake.py`: writes `src/models/<animal>_<outfit>/body.glb`. A `grade_<set>.py` can change colours or print on the cloth.
   Bake one at a time: each takes about 5 GB.

Then add the outfit to `WEAR.skin` in `src/kit.js`; `off` lists the gear it leaves no room for.

## Lessons from the meerkat
- `art/` holds the picture steps before Tripo: draw the design (`oemb.py`, `ogen.py`), take the tail off (`tail.py`), clean the page (`clean.py`), four equal views (`mkj.py`).
- `posev.py out.png mv` lifts both arms and shows the armpits in seconds. Do this before any bake.
- `pit`, `pitn`, `iron` in `cfg.py` smooth the bones and cloth under the arm. Keep the ironing off the elbow, or the bake picks up the arm inside the sleeve.
- `level` and `tuck` draw the sleeve end straight and run a thin sleeve into the glove. `bare` in `OUTFIT` (glb.js) then drops the wrist fur and levels the glove's top edge.
- `denim`, `olive`, `tee`, `buckle`, `grey` say which cloth is not leather or metal. Check with the kinds colours before baking.
- The band name and scorpion on the vest: `scorp_ink.png` and `logo_ink.png` in the vest's project folder go in `/tmp/ai`.
