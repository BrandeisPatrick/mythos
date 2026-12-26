#!/bin/bash
# runs inside a slot: my jobs one after another, at most about ten minutes, then the slot is free for others again
cd /home/user/mythos/build/lab; Q=build/art/work_K; t0=$(date +%s)
while [ $(( $(date +%s) - t0 )) -lt 600 ]; do f=$(ls $Q/queue/*.sh 2>/dev/null | sort | head -1); if [ -z "$f" ]; then w=$((w+1)); [ $w -gt 6 ] && break; sleep 1; continue; fi; w=0
  n=$(basename $f .sh); mv $f $Q/done/$n.sh; s=$(date +%s); nice -n 5 bash $Q/done/$n.sh >> $Q/log/$n.log 2>&1 </dev/null; echo "exit $?" >> $Q/log/$n.log; echo "$n $(( $(date +%s) - s ))s" >> $Q/log/_all.txt; done
