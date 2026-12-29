#!/bin/bash
# ask.sh "<picture> settings" ...: thumbnails (or anything with w= spp= out=) into the queue
cd /home/user/mythos/build/lab; q=build/art/work_M/queue; mkdir -p $q; n=$(date +%s%N)
i=0; for a in "$@"; do i=$((i+1)); printf 'timeout 1500 /opt/blender-venv/bin/python build/art/work_M/film.py w=240 spp=14 out=thumb %s\n' "$a" > $q/${P:-5}_${n}_$i.job; done
flock -n $q/lock true 2>/dev/null && (flock -n $q/lock bash build/render/run.sh bash build/art/work_M/worker.sh > /dev/null 2>&1 &)
