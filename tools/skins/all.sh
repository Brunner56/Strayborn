cd /tmp/w; P=v/bin/python; $P tail.py 2>&1 | grep -E 'verts|Err|line'; $P chart.py | grep 'uv use'; $P bake.py > bake.log 2>&1; bash post.sh; echo ALLDONE
