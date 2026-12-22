# Skin pipeline: one Tripo model to a rigged game skin

Runs without a desktop Blender: `pip install bpy numpy scipy pillow` in a Python 3.13 venv at `/tmp/w/v`, scripts in `/tmp/w`
(the scripts use that path). Built for `fox_punk`; numbers such as joint positions, seat panel and face boxes are measured on that model.

1. Decode the Tripo GLB to plain buffers (gltf-transform, `dl/plain.glb`) and save its maps as `hi_basecolor.png`, `hi_rm.png`, `hi_normal.png`.
2. `pre.sh`: weld and simplify to 330k triangles (`simp.mjs`), scale to 1.7 m (`low.py`), bone-heat weights on a voxel proxy (`heat.py`),
   transfer weights (`wts.py`), rebuild the tail as a closed tube and the seat and belt behind it (`tail.py`).
3. `chart.py`: new texture layout. `bake.py`: bake the source detail onto it at 4K (about 2 minutes).
4. `panel.py` holds the shape and painted surface of the belt behind the tail; `all.sh` runs everything from `tail.py` on.
   `post.sh`: smooth sculpted spikes off the face (`face.py`), repair bake misses from source vertex colours and neutralise the mauve cast (`fin.py`),
   export (`export.py`), copy into `src/models/fox_punk/` and build.
5. Measure a new `GROOMS` entry (groom.js) and `OPEN`/`HEM` (glb.js).

`daemon.py` and `shot.sh` take close-ups in the real renderer from any camera, pose and dye.
