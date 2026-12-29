#!/bin/bash
for i in $(seq 55); do [ -f /home/user/mythos/build/lab/build/art/work_M/$1.log.done ] && break; sleep 1; done; grep -E "^OK|scene|Error|error|File .*work_M|line" /home/user/mythos/build/lab/build/art/work_M/$1.log | tail -${2:-30}
