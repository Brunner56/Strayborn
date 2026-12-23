# prep.sh dir animal : raw.glb -> game.npz, simplified mesh, overview
cd /tmp/sk; (cd js && node dec.mjs ../$1/raw.glb ../$1/plain.glb >/dev/null); python3 load.py $1 >/dev/null; python3 ov.py $1 $2; rm -f $1/plain.glb; python3 weld.py $1; node simp.mjs $1 360000
