#!/bin/bash
# Every test before a release, one browser at a time: tools/chain.sh
# Results in build/chain/*.log; the last line says GREEN or RED, only then tools/release.sh may follow.
cd "$(dirname "$0")/.."; L=build/chain; mkdir -p $L build/sheets build/look; rm -f $L/*.log $L/result
head=$(git rev-parse HEAD) || exit 1
[[ -z $(git status --porcelain) ]] || { echo "Commit changes before testing a release."; exit 1; }
# A robot can find a page error after its last successful check.
run_robot() {
  if [[ -n "${MYTHOS_GATE:-}" ]]; then "$MYTHOS_GATE" || return 1; fi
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
check() {
  local log=$1 script=$2
  shift 2
  echo "Testing $log"
  run_robot "tools/$script.mjs" "$@" > "$L/$log.log" 2>&1
}
landscape() {
  check touch_wide touch w=844 h=390
  check pair pair
  check play_wide play duel w=1280 h=720 seed=7 decks=1
  check leave leave "[[1280,720,1],[844,390,2]]"
  check hand hand size=852x393 notch=1
  check hand_small hand size=667x375
  check pages_wide pages
  check phonetest phonetest
}
tablet() {
  check touch_tablet touch w=1024 h=768
  check net net
  check play_phone play duel w=844 h=390 seed=9
  check resume resume 1280 720 1
  check row row size=844x390 out=build/chain/row
  check piles piles
  check pages_tablet pages w=1024 h=768
  check pages_before pages look=0
  check drawer drawer case=choice,none,big size=716x382,594x368,844x320
}
island() {
  check match_wide royale size=844x390 home=1 reload=1
  check match_tablet royale size=1024x768 deck=Fish home=1
}

npm test > "$L/rules.log" 2>&1
rules_rc=$?
if [[ "${MYTHOS_JOBS:-1}" == 1 ]]; then
  landscape
  tablet
else
  landscape & tablet & wait
fi
island
check site site
for part in main swap half cut link away lost before stop; do
  check "home_$part" home "part=$part"
done

bad=0
for f in touch_tablet:50 touch_wide:50 pair:12 net:17 play_wide:1 play_phone:1 resume:1 row:4 hand:5 hand_small:5 pages_wide:55 pages_tablet:55 pages_before:55 phonetest:24 piles:1 home_main:11 home_swap:8 home_half:5 home_cut:5 home_link:3 home_away:6 home_lost:5 home_before:5 home_stop:5; do n=${f%%:*}; k=$(grep -c '^ok' $L/$n.log); if [ "$k" -ge "${f##*:}" ] && grep -qx ROBOT_EXIT_0 "$L/$n.log" && ! grep -qi 'fail\|error:' $L/$n.log; then echo "ok   $n $k"; else echo "BAD  $n $k of ${f##*:}: $(grep -i 'fail\|error' $L/$n.log | head -2)"; bad=1; fi; done
if grep -qx ROBOT_EXIT_0 "$L/leave.log" && [ "$(grep -c '^ok' "$L/leave.log")" -ge 36 ] && grep -q 'errors \[\]' $L/leave.log && ! grep -q false $L/leave.log; then echo "ok   leave"; else echo "BAD  leave: $(cat $L/leave.log)"; bad=1; fi
if grep -q ' 0 faults, errors 0' "$L/drawer.log" && grep -qx ROBOT_EXIT_0 "$L/drawer.log"; then echo "ok   drawer"; else echo "BAD  drawer: $(grep -m3 BAD $L/drawer.log)"; bad=1; fi
for n in match_wide match_tablet; do if grep -q ' 0 faults, errors 0' "$L/$n.log" && grep -qx ROBOT_EXIT_0 "$L/$n.log"; then echo "ok   $n"; else echo "BAD  $n: $(grep -m3 'BAD\|STUCK\|FAILED' $L/$n.log)"; bad=1; fi; done
tests=$(awk '/^# tests / {print $3}' "$L/rules.log")
if [ "$rules_rc" -eq 0 ] && [ "$tests" -ge 510 ] && grep -qx "# pass $tests" "$L/rules.log" &&
   grep -qx '# fail 0' "$L/rules.log" && grep -qx '# cancelled 0' "$L/rules.log" &&
   grep -qx '# skipped 0' "$L/rules.log" && grep -qx '# todo 0' "$L/rules.log"; then
  echo "ok   rules $tests"
else
  echo "BAD  rules"; bad=1
fi
if [[ "$head" != "$(git rev-parse HEAD)" || -n $(git status --porcelain) ]] || ! grep -qx ROBOT_EXIT_0 "$L/site.log"; then
  echo "BAD  packed site or checkout changed"
  bad=1
fi
echo "$head $([ $bad = 0 ] && echo GREEN || echo RED)" | tee $L/result; exit $bad
