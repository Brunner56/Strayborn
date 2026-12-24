#!/bin/bash
# ph.sh name cols width 'slot:item+slot:item ...' 'az,el|az,el' 'target' dist fov [pose]
S="";for t in $4; do e=$(echo "$t"|sed 's/+/","/g;s/:/":"/g'); for c in ${5//|/ }; do S="$S;\"p\":\"${9:-s}\",\"e\":{\"$e\"},\"c\":[$c,[$6],$7,$8]"; done; done
bash /tmp/w/par.sh $1 $2 $3 "${S:1}"
