# Field check on real phones

**Still unverified.** A real newcomer, three consecutive iPhone duels, a listener and two independent phones using the public Friend service are missing. The simulated checks in [Controls](../history/CONTROLS.md) are the baseline. Keep the browser results separate from [native app testing](APPS.md) and the [future lesson](TUTORIAL.md).

**First word from a real phone, 28 December 2026.** The owner opened the private match of eight on an iPhone, inside an app: the picture is good, no word yet on speed, heat or a whole match. Sideways the deck and the extra deck were not to be seen. Simulated sizes had not shown it, because they left out the bars that an app or browser puts around the page. Test every screen with 60 to 90 px less height as well.

## Before the session

- Use [Play](https://brandeispatrick.github.io/mythos/) in the phone's ordinary browser, without query switches. Reference release on `bp/confident-ride-y6ram9` is game `516d0074886116ab4e35e4c17d93f2c2c3b364b1`, Pages `c5258b1ccafba1f9ee1c14da8aa9eae0289e2ac4`. The address can advance. From a [checkout](../history/WORK_INDEX.md) containing that game commit, the coordinator can run the following before testing.

```sh
bash tools/online.sh 516d0074886116ab4e35e4c17d93f2c2c3b364b1
git rev-parse refs/remotes/origin/gh-pages
```

- Check for `LIVE` and the expected Pages revision. This samples the served files. Reload both browsers before starting. If the site changed, identify and log the actual release or mark it unknown. Never label those results as the earlier build.
- Use a disposable browser profile with storage enabled and no valued save. Only one solo duel is kept. Starting another can replace it silently. Leave **Graphics → Auto** for the baseline. Prefer an iPhone running Safari and another physical phone, for example Android Chrome. Use an existing connection and note any missing coverage.
- Copy the form below into a local note. Keep it offline. The game itself needs internet for this check. Friend uses the PeerJS meeting service. Add no tracking. Keep names, addresses, room links, codes, QR images, private hands and browser storage out of the report.

## Give the newcomer the first turn

Show Home sideways before any demonstration. Ask the player to play Kitchen. Observe silently and note the first hesitation, wrong tap and time to the first successful move. Afterward ask one question at a time about whose turn it was, where their life was and what Cook would spend. If missed, offer a separate guided try. Check whether they can find a missing ingredient, cancel without paying, then complete a legal call once. Try Dragon next and see whether they can use Bond unaided. Separate a missing opportunity from a misunderstood control. Record the smallest hint that helped.

## One phone

0. Before the duels below run `?phonetest` once on each phone and paste its line into the note. It measures speed, heat and crashes by itself in 12 minutes. [How to read it](../PERFORMANCE.md).
1. On iPhone finish three solo duels in succession without restarting the browser. Try Kitchen, Dragon and Puppet. Note duration, heat, stalls and sound at the first and last fight of each. During play switch to another app, return and listen for lost or repeated sound. Watch whether a blow, sound and life change agree. If a local profiler is available, compare frame rate and peak memory during a busy turn in duels one and three. Record the number of figures on the table and what the profiler measures.
2. At a settled turn note life, turn, visible board, hand count and last **Menu → Log** event. Reload the same tab and compare. Then choose **Menu → Leave duel**, switch decks on Home without starting another duel, return to the saved deck and tap **Continue**. Verify the same state and one subsequent action. Finish and check that the completed duel no longer resumes.
3. Rotate upright and back. Choose **Stay upright** if asked. Try two quick taps on different cards as the fan closes, near both cutout edges. Check the second card selected, life, controls and safe edges. In extra games check that the Clockwork hour and all four Norse stones can be read upright.
4. With Puppet after turn one, drag each attack-ready Umbrelace and Matronyx to the rival's portrait. Try both orientations with an empty opposing row and again with an ordinary defender. With no interference expect one direct strike on the empty row and no direct strike through the defender. Note responses or unusual effects separately. Leave any of the eight cases you could not reach open.

### A phone that folds

The page in the browser, in points, bars showing. Test all four, and sideways first: open sideways 951 × 585, closed sideways 594 × 368, open upright 669 × 867, closed upright 382 × 580. Two windows side by side are 385 wide each. One point is three dots wide.

- Opening or closing sends two or three sizes in a row, one of them odd. Wait until the size rests, then draw. A reload is not expected.
- The free edges differ from side to side: read each inset by itself.
- The open screen may turn although an app asks for one direction. Do not count on a locked direction there.
- Open and close it once at Home, once in the hand and once during a fight. Life, hand, table and turn must stay, and nothing may be cut off.

## Two phones

1. A selects a deck on Home, taps **Friend** and shares the real invitation privately with B via **Share**, **Copy link** or the QR image. B opens it in the browser, chooses a deck and taps **Duel**. Keep both games on screen. In a second room reverse hosts. The new guest chooses a deck first, taps **Friend**, dismisses any system share sheet and taps **I have a code**. Enter the new host's five characters and tap **Join**. Try a different existing network if available. Two tabs or `?net=local` cannot verify the public route.
2. Play through both turns. Each sees their own seat below. Compare player, life, public board, hand counts and last public event by deck after each move. Private previews and cancellation spend nothing. If offered, try **Use** or **Pass** and a legal call with a full row. Confirm one payment and one outcome on both screens.
3. At a settled turn put B in the background for about 20 seconds, return and compare. Separately interrupt B's connection briefly, reconnect, then reload the same tab after recovery. Keep A open. Time each recovery and play one more move after each. A missed or duplicated move fails. Record any waiting or error text. A new room does not count as a resume.
4. Finish. Check **Victory** and **Defeat** agree. One taps **Rematch** and waits for the other. Verify a fresh shared duel. In it try **Leave duel → Stay**, then **Leave duel → Leave** and verify the other phone is told.

## Local note to copy

```md
Date / run ID / game SHA / Pages SHA / verification
A and B separately — phone model / OS / browser version / network type / notch
Orientation / graphics / reduced motion / sound / first use or guided
Case | deck vs rival | turn | steps | expected | observed | pass / fail / blocked / untried
Newcomer | first move time | confusion | hint | Cook | Dragon transfer
Solo 1 / 2 / 3 | minutes | heat | stalls | sound | reload / Continue | cleared
Phone controls | fan | rotation | clock | stones | eight Puppet cases
Friend | host | link / code | reply / call | wait text | recovery seconds | result / rematch / leave
Performance | measurement method | frames/s | memory and units | or unmeasured
Issue | smallest reproduction | severity | next check | retest build / result
```

**Follow through.** Report divergence, lost state, unintended payment or a crash with the last agreed turn and reproduction. Route those to the rules, save or network owner. Retest from the same seats and swap. Send first-use and targeting problems to the controls owner for a before and after retest. For heat or stutter, compare the same scene on Low after the Auto run and restore Auto. The [texture budgets](../PERFORMANCE.md) cover textures alone. Keep whole-process memory separate and unavailable readings unmeasured. Close only reproduced, corrected and retested faults in [Open](../OPEN.md).
