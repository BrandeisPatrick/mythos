# Check Mythos on real phones

**Physical testing is still pending.** This checklist covers the [Unity web player](https://brandeispatrick.github.io/mythos/unity/) and [personal art gallery](https://brandeispatrick.github.io/mythos/art/). Keep each phone’s observations separate from [simulated touch checks](../DESIGN-CHECKS.md) and [native build](../../unity/README.md) results.

## Set up

- [ ] Record the date, phone model, OS, browser, network type and [published revision](https://brandeispatrick.github.io/mythos/revision.txt). Mark the revision unknown if you cannot verify it. Repeat with Safari on iPhone and Chrome on Android where available.
- [ ] Use a fresh browser profile with storage enabled and no valued saves or gallery choices. Open [Play](https://brandeispatrick.github.io/mythos/) in landscape. Confirm it reaches the Unity player. Check the ivory lobby, deck name and crest, champion, matching stripe on **Duel** and separate **Change rival** control.
- [ ] Keep browser bars visible for one pass. Rotate to portrait, check the turn prompt, then return to landscape. Repeat with the notch on the opposite side. Check both deck piles, life totals, hand and turn controls near the edges. On a foldable, open and close it in the lobby and during a turn. Check that the same hand and turn return.

An iPhone test of the earlier game on December 28, 2026 found that browser bars could hide both piles. Recheck with 60–90 fewer pixels of usable height when possible.

## Observe a first turn

- [ ] Before demonstrating anything, ask a newcomer to play Kitchen. Record the first hesitation, wrong tap and time to the first legal move. Ask whose turn it is, where their life total appears and what **Cook** would spend. Record any hint needed and whether the ingredients were actually available.
- [ ] Offer **Practice → First duel** separately. Check that the player can summon, attack and return **Home**. In **Practice → All 23 decks**, select Kitchen and tap **Practice**. Can they use Cook unaided?

## Change decks and cards

- [ ] With Dragon equipped, open **Decks**. Swipe, tap the front and edge of a printed box and try both arrows. Preview Kitchen. Its box should rise below the 3D ace while the check stays on Dragon. **Back** leaves Dragon equipped. Reopen through **Your deck**, select Kitchen, tap **Use Kitchen** and verify the lobby changes. **Decks → Done** should return home.
- [ ] On a slow connection, switch decks while the previous champion is loading. Wait until downloads finish. Confirm that the champion, name, box and summon method still match.
- [ ] Use **Change rival** to choose a different opponent. Confirm that your deck stays put. Open **Collection**, inspect a card and its copy count, then return to **Decks → Edit cards**.
- [ ] Remove one Main card. Check the warning and locked save action. Add a legal replacement. Check the Main and Extra totals, undo and redo, then name the copy and tap **Save & equip**. Reopen after a reload. Check the new counts and the unchanged **Starter** under **Builds**. Try **Reset → Back → Discard** and verify the saved copy survives.

## Play, save and resume

- [ ] With only the upper hand visible, identify a monster, spell and trap from their outlines. Select the outermost cards, hold to read, drag a monster to a free zone and cancel on empty table space. Check that the selected card stays visible until it lands and that the creature rises from the same spot.
- [ ] In Shark practice, set Oathbound Blade. Check the card back on the table, inspect it, switch targets and tap above the short shark to dismiss. Use the spell on one ally. Check that only that ally gains 700 ATK and the set card leaves.
- [ ] In Kitchen practice, set the Bun, then use Cook to make Clubossus. Compare the spell and all five ingredients with the cost. Attack, activate Everything in Its Place and split the dish. Count five ingredients. Repeat on a slow connection.
- [ ] Try a set defender. Keep the name and model hidden until the flip. Check the sequence of the turn, brace, hit and fall. Compare the life change and the result caption with the log. Verify that a mirrored deck identifies the opposing side as Rival.

- [ ] Play three quick duels in succession without restarting the browser. Try Kitchen, Dragon and Puppet. Check both decks in the matchup. Tap neighboring cards quickly, inspect the raised card, close it and try **Extra → Hand**. Check that the inspector follows the intended tap and hides unknown opposing cards.
- [ ] During one duel, wait for your turn with no pending choice. Record turn number, life totals, hand count, visible field and last event in **Log**. Close the log and choose **Menu → Save and leave**. Open the [direct Unity link](https://brandeispatrick.github.io/mythos/unity/) in the same browser. Choose **New duel → Keep save**.
- [ ] While that duel is saved, try **Practice → Dragon**. Activate **Bond**, choose **Glacendra**, tap a material twice and test **Back** and **Cancel**. Nothing should be spent. Repeat with Rimelda and Frostvane, swap the duplicate rider and check the hand numbers. Only **Summon Glacendra** should spend the spell and chosen copies. Choose **Menu → Leave practice**.
- [ ] Tap **Resume**, compare the recorded turn and make one more move. Finish the duel, check **Duel log** against the result and return **Home**. **Duel** should replace **Resume**.
- [ ] Switch apps and return during play. Check hit timing, life changes and audio. Try **Sound** and **Muted** on Home. Compare warmth, stalls and touch response in the first and third duels. Record frame rate, memory and battery use only when measured, with the method.

## Explore the island

- [ ] On a phone, let the introductory thumbstick disappear. Tap the left side once, then drag. Only the drag should move the traveler. Release, wait one second and drag again. Switch to a keyboard, walk with WASD and arrow keys, then open Help with H. Check that the stick stays hidden until the next drag.
- [ ] Tap **?** for labels. Hide them on open ground. Move through the Fairground with a rival in reach. Pick up the ticket on the left and choose **Find baker**. Check that the bread icon stays in place on the map. Follow it to the station, exchange the ticket once and reload. Confirm the bun is there, the ticket is gone and the crossed swords on the right still start a duel.

- [ ] While Neon City is safe, choose **Map → Duel station**. Follow the path to Market Street. Check both camera distances against the shop doors, couriers and crossing. Switch rival, challenge, leave, reload and resume. Look for the same street markings, bystanders and both duelists. Compare another encounter on a slope or bridge with a regular Duel in its own arena.

- [ ] With a quick duel saved, choose **Island → Enter the island**. Tap open ground, try **Zoom**, then use **Map → Sights → Frostwatch → Follow**. Check that the route, player and rival names remain visible near trees, cliffs and screen edges.
- [ ] Compare the blue safe area and gold forecast before and after a tide change. Record the day, survivors and position. Choose **Save & exit**, reload and select **Continue story**. Check the same run resumes. Return home and use **Resume** to check the separate quick duel.

## Review the art

- [ ] Return with a browser that reviewed an earlier build. Reopen an old card and a trap, check the arched and notched frames, and verify the recorded choices and notes before changing any. The gallery revision changes its file URLs independently of the illustration IDs.

- [ ] Open **Gallery**. Try both orientations. Use **Browse** to find a deck, enlarge a painting and tap **Switch art**. Zooming should leave the review count unchanged. Step through cards quickly. Choices should stay unavailable until both paintings for the named card load.
- [ ] Choose **Earlier art**, **Approved art** and **Redraw** on three different cards using **Next unreviewed**. Check the first pick explains local saving. Add a test note. Reload and verify the picks, note and count under **My choices**. Return to **Collection** and verify the game still uses the approved art.
- [ ] In **My choices**, use **Export choices**. In another test profile, **Import** the JSON, inspect the proposed changes and cancel. Import it again and confirm **Import choices**. Check the three picks, note and any unrelated review. Check **CSV** separately as a report. Keep files local.

## Record each run

```text
Date / revision / device / OS / browser or native build / network
Orientation / visible size / browser bars / first use or guided
Case | deck and rival | turn or card | steps | expected | observed
Status | pass / fail / blocked / untried
Duel 1 / 2 / 3 | minutes | heat | stalls | audio | performance measurements
Issue | smallest reproduction | severity | retest revision and result
```

Keep personal information, private hands and browser storage out of the report. Flag crashes, lost saves, unintended payments and choices recorded for the wrong card. Retest the same steps on the affected device before closing a finding.
