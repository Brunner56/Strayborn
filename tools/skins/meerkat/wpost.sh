cd /tmp/w; v/bin/python wfin.py && v/bin/python wexport.py /tmp/w/meer.glb 2>&1 | grep -E 'Finished|Error'; ls -la meer.glb; cp meer.glb ../Strayborn/src/models/meerkat_punk/body.glb
