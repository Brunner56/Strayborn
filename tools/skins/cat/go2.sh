# from kinds to the model in the game
set -e
cd /tmp/w;[ "$1" = k ] && v/bin/python ckind.py | tail -1
[ -n "$1" ] && v/bin/python cfin.py > cfin.log 2>&1
v/bin/python carm.py; v/bin/python cexport.py body_nohair.glb >/dev/null 2>&1; v/bin/python hput.py body_nohair.glb /home/user/Strayborn/src/models/cat_punk/body.glb|tail -1; cd /home/user/Strayborn/src; bash build.sh >/dev/null 2>&1; cat /tmp/w/cfin.log | grep -iE "error|under the"
