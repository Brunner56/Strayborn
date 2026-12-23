set -e
cd /tmp/w; NODE_OPTIONS=--max-old-space-size=9000 node gt/simp.mjs | tail -1; P=v/bin/python; $P low.py 2>&1 | grep -E 'bounds|Err' ; $P heat.py .011 2>&1 | grep unw; $P hi.py | tail -1; $P wts.py; $P tail.py 2>&1 | grep -E 'rad|thread|verts|Err|line'; 
