#!/bin/bash
# go.sh <log> "<picture> settings" ... : waits for its turn, in the background
cd /home/user/mythos/build/lab; l=build/art/work_M/$1.log; shift; rm -f $l.done; (bash build/render/run.sh build/art/work_M/th.sh "$@" > $l 2>&1; touch $l.done) &
