#!/bin/bash
# Two built Mac players duel over the local relay and the two sides are compared:
#   bash unity/Prototype/tools/friends.sh OUT "switches of the host" "switches of the guest" [CUT]
# The switches are those of -friend, see FriendDuel.cs, for example "-deck Dragon -auto -fast". CUT breaks lines: "1:20:15" the guest's line after 20 seconds for 15 seconds,
# several with commas. Pictures, logs and moves-N.txt lie in OUT/host and OUT/guest afterwards. It needs windows: without them the game never leaves the opening of the table.
cd "$(dirname "$0")/../../.." || exit 1
out="$1"; port="${PORT:-8795}"; app="unity/builds/Prototype/Mac/Mythos Prototype.app/Contents/MacOS/Mythos Prototype"; mkdir -p "$out/host" "$out/guest"; out="$(cd "$out" && pwd)"
node server/room/local.mjs --port "$port" --test & relay=$!
trap 'kill $relay $one $two 2>/dev/null' EXIT; sleep 1
how=(-screen-fullscreen 0 -screen-width 1280 -screen-height 720 -relay "ws://127.0.0.1:$port/room")
"$app" "${how[@]}" -logFile "$out/host/log.txt" -out "$out/host" -friend host $2 & one=$!
for _ in $(seq 90); do code=$(sed -n 's/^FRIEND LINE Waiting \([A-Z0-9]*\).*/\1/p' "$out/host/log.txt" 2>/dev/null | head -1); [ -n "$code" ] && break; sleep 1; done
[ -n "$code" ] || { echo "no code"; exit 1; }
"$app" "${how[@]}" -logFile "$out/guest/log.txt" -out "$out/guest" -friend "${CODE:-$code}" $3 & two=$!
began=$(date +%s)
for cut in ${4//,/ }; do IFS=: read -r seat at long <<< "$cut"; while [ $(($(date +%s) - began)) -lt "$at" ]; do sleep .2; done; echo "CUT seat $seat for $long s: $(curl -s "http://127.0.0.1:$port/test/cut?code=$code&seat=$seat&for=$long")"; done
( sleep "${LIMIT:-900}"; kill $one $two 2>/dev/null ) & late=$!; wait $one $two; kill $late 2>/dev/null
for side in host guest; do echo "-- $side"; grep -E "^FRIEND|^[A-Za-z.]+Exception:" "$out/$side/log.txt"; done
for f in "$out"/host/moves-*.txt; do [ -e "$f" ] || continue; g="$out/guest/$(basename "$f")"; if cmp -s "$f" "$g"; then echo "SAME $(basename "$f"): $(wc -l < "$f") lines, $(tail -2 "$f" | tr '\n' ' ')"; else echo "DIFFERENT $(basename "$f")"; fi; done
