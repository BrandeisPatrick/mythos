#!/bin/bash
# My list of jobs, one after the other. Every single job waits for its own slot at build/render/run.sh, so the others get their turn in between.
#   bash q2.sh add <name> <command ...>   |   bash q2.sh work   (in the background; ends when the list is empty)
d=$(dirname "$(readlink -f "$0")"); mkdir -p $d/jobs2 $d/done $d/log; cd /home/user/mythos/build/lab
if [ "$1" = add ]; then n=$(date +%s%N | cut -c1-14)_$2; shift 2; echo "$*" > $d/jobs2/.$n; mv $d/jobs2/.$n $d/jobs2/$n; echo $n; exit; fi
exec 8>$d/.worker2; flock -n 8 || exit 0
while j=$(ls $d/jobs2 | head -1); [ -n "$j" ]; do bash build/render/run.sh bash $d/jobs2/$j > $d/log/$j.log 2>&1 8>&-; mv $d/jobs2/$j $d/done/; done
