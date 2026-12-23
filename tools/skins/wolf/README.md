# Wolf skin (`wolf_punk`)

Same idea as the fox pipeline one folder up; every measured number here belongs to the wolf (height 1.85 m, scripts in `/tmp/w`).

Order: `dec.mjs` (decode), `whi0.py` (raw buffers and maps), `simp.mjs` (330k triangles), `wcfg.py` (axes, scale, offset),
`hiscene.py` (bake source), `wlow.py`, `wcut.py` (cut the sculpted tail, patch the seat), `wrig.py` (skeleton and bone heat),
`wasm.py` (weights, new tail, chain links, flat shoulder yoke with cone studs), `chart.py`, `wbake.py c`, `wbake.py n`, `wao.py`,
`wpos.py` (body position of every texel), `wpost.sh` (repair and grade colours, export, copy into `src/models/wolf_punk/`).

- Run `wbake.py c` with nothing else open: it needs about 10 GB.
- Changes to weights or colours need only `wasm.py` and `wpost.sh`. Moving or adding vertices needs everything from `chart.py` on.
- `wfin.py` repaints bake misses texel by texel from the nearest point of the full sculpt, then grades by position on the body.
- Hand-built pieces are recognised in the game by vertex count (`parts` in the `GROOMS` entry): tail 6442 (fur), link 280 and stud 97 (metal).
  Change a count here and it must change there too.
