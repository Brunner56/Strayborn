cd /tmp/w; v/bin/python wfin.py && v/bin/python wexport.py /tmp/w/wolf.glb 2>&1 | grep -E 'Finished|Error'; ls -la wolf.glb; cp wolf.glb /home/user/Strayborn/src/models/wolf_punk/body.glb
