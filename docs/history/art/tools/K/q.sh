#!/bin/bash
# My own queue: queue/NNN_name.sh in order, each one job in a slot of the common run.sh; log in log/<name>.log
cd /home/user/mythos/build/lab; Q=build/art/work_K
while :; do f=$(ls $Q/queue/*.sh 2>/dev/null | sort | head -1); if [ -z "$f" ]; then sleep 1; continue; fi
  n=$(basename $f .sh); mv $f $Q/done/$n.sh; bash build/render/run.sh bash -c "s=\$(date +%s); nice -n 5 bash $Q/done/$n.sh >> $Q/log/$n.log 2>&1 </dev/null; echo \"$n \$(( \$(date +%s) - s ))s\" >> $Q/log/_all.txt" </dev/null; done
