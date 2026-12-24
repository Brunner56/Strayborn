#!/bin/bash
# go.sh [nofin]: finish textures, export, build, restart my renderers (they and pfin.py together run out of memory)
cd /tmp/w; pkill -f "v/bin/python daemon.py"; sleep 1; rm -f q/c* /home/user/Strayborn/src/testcam*.html
[ "$1" = nofin ] || v/bin/python pfin.py 2>&1 | tail -1
v/bin/python pexport.py /home/user/Strayborn/src/models/panther_punk/body.glb 2>&1 | grep "button\|Finished\|rror:"
cd /home/user/Strayborn/src; bash build.sh >/dev/null; ls -l models/panther_punk/body.glb | cut -c20-; cd /tmp/w
for i in 1 2 3; do (setsid nohup v/bin/python daemon.py > daemon$i.log 2>&1 &); done
