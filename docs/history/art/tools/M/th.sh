#!/bin/bash
# thumbnails, one after the other:  th.sh "<picture> settings" ...
cd /home/user/mythos/build/lab
for a in "$@"; do eval timeout 400 /opt/blender-venv/bin/python build/art/work_M/film.py w=240 spp=14 out=thumb $a 2>&1 | grep -vE "render  |CUEW|cycles  " ; done
