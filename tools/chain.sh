#!/bin/bash
# Every test before a release, two at a time, 5 to 10 minutes: tools/chain.sh
# Results in build/chain/*.log; the last line says GREEN or RED, only then tools/release.sh may follow.
cd "$(dirname "$0")/.."; L=build/chain; mkdir -p $L build/sheets build/look; rm -f $L/*.log
node() { command timeout -k 10 900 node "$@"; local c=$?; [ $c -lt 124 ] || echo "FAILED out of time: $1"; return $c; } # a robot that hangs is a fault, not an hour of waiting
a() { node tools/touch.mjs w=844 h=390 > $L/touch_wide.log 2>&1; node tools/pair.mjs > $L/pair.log 2>&1; node tools/play.mjs duel w=1280 h=720 seed=7 decks=1 > $L/play_wide.log 2>&1; node tools/leave.mjs "[[1280,720,1],[390,844,2]]" > $L/leave.log 2>&1; node tools/hand.mjs size=852x393 notch=1 > $L/hand.log 2>&1; node tools/hand.mjs size=667x375 > $L/hand_small.log 2>&1; node tools/pages.mjs > $L/pages_wide.log 2>&1; }
b() { node tools/touch.mjs w=390 h=844 > $L/touch_tall.log 2>&1; node tools/net.mjs > $L/net.log 2>&1; node tools/play.mjs duel w=390 h=844 seed=9 > $L/play_tall.log 2>&1; node tools/resume.mjs 1280 720 1 > $L/resume.log 2>&1; node tools/row.mjs size=844x390 out=build/chain/row > $L/row.log 2>&1; node tools/pages.mjs w=390 h=844 > $L/pages_tall.log 2>&1; }
npm test > $L/rules.log 2>&1; a & b & wait; bad=0
for f in touch_tall:22 touch_wide:24 pair:12 net:17 play_wide:1 play_tall:1 resume:1 row:4 hand:5 hand_small:5 pages_wide:49 pages_tall:49; do n=${f%%:*}; k=$(grep -c '^ok' $L/$n.log); if [ "$k" -ge "${f##*:}" ] && ! grep -qi 'fail\|error:' $L/$n.log; then echo "ok   $n $k"; else echo "BAD  $n $k of ${f##*:}: $(grep -i 'fail\|error' $L/$n.log | head -2)"; bad=1; fi; done
if grep -q 'errors \[\]' $L/leave.log && ! grep -q false $L/leave.log; then echo "ok   leave"; else echo "BAD  leave: $(cat $L/leave.log)"; bad=1; fi
if grep -q '^# fail 0' $L/rules.log; then echo "ok   rules $(grep '^# pass' $L/rules.log)"; else echo "BAD  rules"; bad=1; fi
echo "$(git rev-parse --short HEAD) $([ $bad = 0 ] && echo GREEN || echo RED)" | tee $L/result; exit $bad
