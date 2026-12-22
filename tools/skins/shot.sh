#!/bin/bash
# shot.sh out.png '<json fields>'
rm -f $1.done; echo "{\"out\":\"$1\",$2}" > /tmp/w/q/tmp; mv /tmp/w/q/tmp /tmp/w/q/$(date +%s%N).json
for i in $(seq 1 330); do [ -f $1.done ] && break; sleep .5; done; cat $1.done; echo
