#!/bin/bash
# Heavy work (browser, Blender) goes through here: at most three at once on this small machine, first come first served. Take the slot for ONE job, not for a whole queue: bash tools/slot.sh <command ...>   bash tools/slot.sh <command …>
case "$*" in *node*|*npm*) ;; *) renice -n 12 $$ >/dev/null 2>&1 ;; esac # pictures step back, tests go first
d="$(cd "$(dirname "$0")/.." && pwd)/build/slot"; mkdir -p "$d/wait"; t="$d/wait/$(date +%s%N)_$$"; : > "$t"; trap 'rm -f "$t"' EXIT
while :; do for w in $(ls "$d/wait"); do kill -0 "${w##*_}" 2>/dev/null || rm -f "$d/wait/$w"; done
  if [ "$(ls "$d/wait" | head -1)" = "$(basename "$t")" ]; then for n in 1 2 3; do exec 9>"$d/slot$n"; if flock -n 9; then rm -f "$t"; "$@"; exit $?; fi; done; fi; sleep 1; done
