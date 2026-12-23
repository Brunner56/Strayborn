# Meerkat skin (`meerkat_punk`, "Desert Rat")

The wolf pipeline (`../wolf`, same `/tmp/w` working folder). Scripts missing here are the wolf's, used unchanged:
`dec.mjs`, `simp.mjs`, `whi0.py`, `hiscene.py`, `wlow.py`, `chart.py`, `wao.py`, `rend.py`, `vv.py`. Height 1.70 m.

Order: the wolf's up to `wlow.py`, then `mcut.py` (flattens the sculpted whiskers, finds the tail), copy `body.npz` to `body0.npz`,
`mpit.py` (cuts the sleeves free of the jacket), `wrig.py`, `wasm.py`, `chart.py`, `wbake.py c`, `wbake.py n`, `wao.py`, `wpos.py`, `wpost.sh`.
`joints.txt` holds the elbow and wrist joints for `wasm.py`.

What is different, and worth reusing:
- **`mpit.py`**: the generator fuses sleeves to the jacket's side down to the elbow, so a raised arm dragged a torn web of jacket with it.
  This slits the join along its crease (`CR`, measured points), lines both sides, and `wasm.py` then gives the sleeve to the arm and the side to the body.
  `wasm.py` also irons the deep pleat at the armpit and `wfin.py` paints the lining as plain leather.
- **Wrists** (`wasm.py`): a glove cuff that stands off the wrist must turn with it, by distance along the arm only, or the gap tears.
- **Crown** (`wasm.py`): sculpted tufts stab through hats. They are melted down, and `crest` in `GROOMS` grows real hair there.
- **Prints** on the shirt and back are carved in the sculpt. Bakes use the carved shape (`heat2b.npz`), the game mesh is pressed flat (`heat2.npz`).
- **Jacket colour**: the stage light turns raw tan to rust, so `wfin.py` takes a third of the colour out.
- `GROOMS` options added for this skin: `cloth`, `wool` (sheepskin grows short wool), `sleeve`, `crest`, `tailw`, `jl`. All are explained in `src/groom.js`.
