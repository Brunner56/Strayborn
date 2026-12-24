# go.sh : kinds -> textures -> glb -> build
cd /tmp/w && v/bin/python rkind.py && v/bin/python rfin.py | tail -4 && v/bin/python rarm.py && v/bin/python rexport.py out/body.glb >exp.log 2>&1 && cp out/body.glb /home/user/Strayborn/src/models/rabbit_punk/ && cd /home/user/Strayborn/src && bash build.sh >/dev/null && echo built
