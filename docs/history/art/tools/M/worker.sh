#!/bin/bash
# takes one line after another out of the queue until it is empty
cd /home/user/mythos/build/lab; q=build/art/work_M/queue; mkdir -p $q
while :; do f=$(ls $q/*.job 2>/dev/null | head -1); [ -z "$f" ] && break; mv $f $f.run; bash $f.run 2>&1 | grep -vE "render  |CUEW|cycles  " > ${f%.job}.out; mv ${f%.job}.out build/art/work_M/log_$(basename ${f%.job}).txt; rm -f $f.run; done
