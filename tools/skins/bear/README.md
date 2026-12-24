# Bear skin (`bear_punk`, "Road Hog")

The wolf and meerkat pipeline (same `/tmp/w` working folder). Height 1.80 m. Scripts missing here are used unchanged:
`wcut.py`, `whi0.py`, `wlow.py`, `chart.py`, `wao.py`, `hiscene.py`, `rend.py`, `vv.py` from `../wolf`; `wbake.py`, `wpos.py`, `mcut.py` from `../meerkat`.

Order: the wolf's up to `wlow.py`, then `bpit.py` (cuts the sleeves free), `brig.py`, `basm.py` (weights, `joints.txt`), `chart.py`, the bakes, `wao.py`,
`wpos.py`, `bkind.py`, `bfin.py`, `barm.py`, `bexport.py`. `trm.npz` is the generator's own metal and roughness, averaged per vertex.
For a change to weights or materials only, `bkind.py`, `bfin.py`, `barm.py` and `bexport.py` are enough.

What is different, and worth reusing:
- **`_KIND`** (`bkind.py`, saved in the GLB): what every vertex is. 0 cloth, 1 coat, 2 fleece, 3 leather (takes the jacket colours), 4 metal, 5 lining, 6 short finger fur, 7 leather in shade (armhole edges).
  The game then no longer guesses fur and leather from height and colour. The generator's roughness is what tells chain from denim.
- **`bseam.py`**: where the vest stops and the flannel starts. Colour cannot tell a black check from black leather, which left ragged black patches when the vest
  was dyed pale. This floods from both sides and meets in the crease. Always check dyes with the palest colour (`jc6`).
- **Vest shoulder** (`bexport.py`): black slivers when an arm is up are not shadows but a crumpled shoulder. Give a vest less of the arm's turn (`shk` in `BROAD`),
  move its weight from arm to shoulder and iron it lightly (3 mm at most).
- **Build** (`BROAD` in glb.js): wider arm roots, shorter legs, lower hips and a bigger grip for this body on the game's own skeleton.
- **`barm.py`** and `_SEAM`: the armhole edge of a sleeveless jacket. One smooth line, saved as each point's distance from it, so a dye does not end in triangle teeth.
  The strip the fold hid is painted on from the cloth beside it, and `bexport.py` presses the crumbs out of the fold. Check it with an arm up (`"p":"g"`, seen from 230 and 290 degrees).
