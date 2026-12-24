#!/bin/bash
# go.sh [nofin]: finish textures, export, build, restart my renderers (they and pfin.py together run out of memory)
cd /tmp/w; rm -f go.done; pkill -f "v/bin/python daemon.py"; sleep 1; rm -f q/c* /home/user/Strayborn/src/testcam*.html go.done
[ "$1" = nofin ] || v/bin/python pfin.py > pfin.log 2>&1 || { tail -3 pfin.log; echo PFIN FAILED; touch go.done; exit 1; }
v/bin/python pexport.py /home/user/Strayborn/src/models/raccoon_punk/body.glb 2>&1 | grep "button\|Finished\|rror:"
cd /home/user/Strayborn/src; bash build.sh >/dev/null; ls -l models/raccoon_punk/body.glb | cut -c20-; cd /tmp/w
for i in 1 2 3; do (setsid nohup v/bin/python daemon.py > daemon$i.log 2>&1 </dev/null &); done; touch go.done
