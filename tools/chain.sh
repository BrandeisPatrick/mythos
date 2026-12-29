#!/bin/bash
# Every test before a release, two at a time, 5 to 10 minutes: tools/chain.sh
# Results in build/chain/*.log; the last line says GREEN or RED, only then tools/release.sh may follow.
cd "$(dirname "$0")/.."; L=build/chain; mkdir -p $L build/sheets build/look; rm -f $L/*.log
# A robot can find a page error after its last successful check.
node() {
  command timeout -k 10 900 node "$@"
  local rc=$?
  if ((rc == 0)); then
    echo ROBOT_EXIT_0
  elif ((rc == 124 || rc == 137)); then
    echo "FAILED out of time: $1"
  else
    echo "FAILED $1 exit $rc"
  fi
  return "$rc"
}
a() { node tools/touch.mjs w=844 h=390 > $L/touch_wide.log 2>&1; node tools/pair.mjs > $L/pair.log 2>&1; node tools/play.mjs duel w=1280 h=720 seed=7 decks=1 > $L/play_wide.log 2>&1; node tools/leave.mjs "[[1280,720,1],[390,844,2]]" > $L/leave.log 2>&1; node tools/hand.mjs size=852x393 notch=1 > $L/hand.log 2>&1; node tools/hand.mjs size=667x375 > $L/hand_small.log 2>&1; node tools/pages.mjs > $L/pages_wide.log 2>&1; node tools/phonetest.mjs > $L/phonetest.log 2>&1; }
# The version on the Home Screen needs the packed website. It runs alone at the end.
c() { node tools/site.mjs > $L/site.log 2>&1; for k in main swap half cut link away lost before stop; do node tools/home.mjs part=$k > $L/home_$k.log 2>&1; done; }
b() { node tools/touch.mjs w=390 h=844 > $L/touch_tall.log 2>&1; node tools/net.mjs > $L/net.log 2>&1; node tools/play.mjs duel w=390 h=844 seed=9 > $L/play_tall.log 2>&1; node tools/resume.mjs 1280 720 1 > $L/resume.log 2>&1; node tools/row.mjs size=844x390 out=build/chain/row > $L/row.log 2>&1; node tools/piles.mjs > $L/piles.log 2>&1; node tools/pages.mjs w=390 h=844 > $L/pages_tall.log 2>&1; node tools/pages.mjs look=0 > $L/pages_before.log 2>&1; node tools/drawer.mjs case=choice,none,big size=382x580,594x368,844x320 > $L/drawer.log 2>&1; }
d() { node tools/royale.mjs size=844x390 home=1 reload=1 > $L/match_wide.log 2>&1; node tools/royale.mjs size=390x844 deck=Fish home=1 > $L/match_tall.log 2>&1; }
npm test > $L/rules.log 2>&1; rules_rc=$?
# Keep the same tests and time limits on a machine with one software renderer.
if [[ "${MYTHOS_JOBS:-2}" == 1 ]]; then
  a
  b
else
  a & b & wait
fi
d
c
bad=0
for f in touch_tall:50 touch_wide:50 pair:12 net:17 play_wide:1 play_tall:1 resume:1 row:4 hand:5 hand_small:5 pages_wide:55 pages_tall:55 pages_before:55 phonetest:24 piles:1 home_main:11 home_swap:8 home_half:5 home_cut:5 home_link:3 home_away:6 home_lost:5 home_before:5 home_stop:5; do n=${f%%:*}; k=$(grep -c '^ok' $L/$n.log); if [ "$k" -ge "${f##*:}" ] && grep -qx ROBOT_EXIT_0 "$L/$n.log" && ! grep -qi 'fail\|error:' $L/$n.log; then echo "ok   $n $k"; else echo "BAD  $n $k of ${f##*:}: $(grep -i 'fail\|error' $L/$n.log | head -2)"; bad=1; fi; done
if grep -qx ROBOT_EXIT_0 "$L/leave.log" && [ "$(grep -c '^ok' "$L/leave.log")" -ge 36 ] && grep -q 'errors \[\]' $L/leave.log && ! grep -q false $L/leave.log; then echo "ok   leave"; else echo "BAD  leave: $(cat $L/leave.log)"; bad=1; fi
if grep -q ' 0 faults, errors 0' "$L/drawer.log" && grep -qx ROBOT_EXIT_0 "$L/drawer.log"; then echo "ok   drawer"; else echo "BAD  drawer: $(grep -m3 BAD $L/drawer.log)"; bad=1; fi
for n in match_wide match_tall; do if grep -q ' 0 faults, errors 0' "$L/$n.log" && grep -qx ROBOT_EXIT_0 "$L/$n.log"; then echo "ok   $n"; else echo "BAD  $n: $(grep -m3 'BAD\|STUCK\|FAILED' $L/$n.log)"; bad=1; fi; done
tests=$(awk '/^# tests / {print $3}' "$L/rules.log")
if [ "$rules_rc" -eq 0 ] && [ "$tests" -ge 451 ] && grep -qx "# pass $tests" "$L/rules.log" &&
   grep -qx '# fail 0' "$L/rules.log" && grep -qx '# cancelled 0' "$L/rules.log" &&
   grep -qx '# skipped 0' "$L/rules.log" && grep -qx '# todo 0' "$L/rules.log"; then
  echo "ok   rules $tests"
else
  echo "BAD  rules"; bad=1
fi
echo "$(git rev-parse --short HEAD) $([ $bad = 0 ] && echo GREEN || echo RED)" | tee $L/result; exit $bad
