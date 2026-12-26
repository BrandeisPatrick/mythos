#!/bin/bash
# add.sh name "command"   puts a command into my queue
cd /home/user/mythos/build/lab/build/art/work_K; i=$(( $(cat .n 2>/dev/null || echo 100) + 1 )); echo $i > .n; echo "$2" > queue/${i}_$1.sh; echo queued ${i}_$1
