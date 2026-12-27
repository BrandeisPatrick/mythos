# Duel controls and calling the ace

**Live and verified in browsers.** Branch `bp/confident-ride-y6ram9`. Game `56faf8b046de75238973c65363395824de8a8a2a`. Website `b5f4d907638e1ce69ca36b61b5aaffe24182561f`. Start from [Play](../../PLAY.md), [Style](../../STYLE.md) and the current code. [The design and drawings](../duel/PLAN.md) predate the implementation. The archived duel patch was applied once on a side copy. The integrated version supersedes it. Do not apply it again.

## Boundary of the current controls

Keep the four live ways to call the ace and their current controls for testing. [Topic 12](style/DUEL.md) separates the four conceptual references from this implementation. The owner wants original Mythos names and presentation in a future redesign. No new labels, art, symbols, wording or mechanics are approved.

Before a future implementation, map each existing cost and cancellation to a plain-language intent. Prepare original alternatives privately using the deck stories. Check independence from outside branding, art and distinctive rule text. Show the owner before changing the flow. Reuse the payment, preview, cancellation, save and two-seat checks below after approval. Keep the live version until the replacement passes them.

## What the player should see

- Life belongs to a player. The heart and number stay beside their face. The lit face and the shape of the right-hand button show the turn. A possible loss shows the forecast. After a blow only one number travels to the life display.
- Touch a calling spell to see its possible results. Touch a result to see its exact price. A bright piece is available. Touch a missing piece to see where it comes from. Opening a card, changing a preview or backing out spends nothing. The named action is the commitment.
- The waiting pile can contain several forms. A matching pair, an offering, a stack and an exact sum are different rules. Keep the wording of each deck. A spell belongs to the cost only when that deck uses one.
- No overlays on targets. Keep the one soft placement ring, prices beside the choice and the active stat visible. Give the rival a chance to respond without revealing their hand. Keep the reminder before wasting an attack separate from Cancel.

## Files and responsibility

| Work | Read and change together | Essential check |
|---|---|---|
| Legal moves and payment | `game/rules.js`, especially `recipe`, `calls` and move validation. Read `game/effects.js` and `game/points.js` for exceptions. | A full field can still make room through a legal payment. A hidden machine or token cannot serve as an exposed Tech base. Preserve the attack lock after a change. |
| Table and touch | `game/table.js`, especially `tappedCard`, `trade`, `discardFor`, `shownCost`, `serve`, `parts`, `findPiece`, `recipeNote`, `fan`, `tapMine` and `tapRival`. Read `game/why.js` and `index.html`. | Recheck the exact preview before paying. The second tap must still hit the same card when a fan closes. |
| Presentation | `game/table.css`, `game/quiet.css`, `game/skin.css`, `game/world.js`, `viewer/print.js` and `viewer/icons.css`. | Life, active values, pending response and the two fighters stay readable at both seats and sizes. The Clockwork preview must restore the physical clock on cancel. |
| Continuity and friends | `game/table.js` save, restore, invitation and rematch paths, `game/net.js`, `game/lobby.js`. | Check matching protocol 37 peers, incompatible peer rejection, resume and rematch. Preserve card identities and the move order. |

## Evidence already obtained

Both the candidate and the clean release commit finished the full chain GREEN. All 409 rule tests passed. Browser checks recorded 50 touch and 54 page checks per orientation, 12 pair and 22 network checks, both play directions, two resume checks, four row cases, five checks at each hand size and 36 leave cases. The extended pass checked all 23 decks on both 844 × 390 and 390 × 844. Separate touch and keyboard checks used Dragon, Kitchen, Topology, Hero, Clockwork, Shark, Greek and Racer at those sizes plus 667 × 375 and 1280 × 720.

The release changed 15 code files. The entire staged and published file sets matched, 942 files each. All 901 game assets were identical to the preceding website. The authenticated review offers 13 pairs of before and after views. The following public-link checks started from Home in fresh 844 × 390 touch contexts with no test query. Each made the first summon by touch, reloaded, restored the same seed, deck names and turn, accelerated the remaining play, cleared the finished save and returned Home. These are observations of particular deals, never an expected score for the next game.

| Human seat controlled by the test | First move | Opponent | Observed ending |
|---|---|---|---|
| Dragon | Summon Dravenna | Kitchen | Defeat on turn 12, 0 against 8,000 |
| Kitchen | Summon Golden Bun | Sports | Victory on turn 13, 6,500 against 0 |

Four first-time AI reviewers tried the controls. A real newcomer has yet to play. Software graphics and simulated touches cannot establish frame rate, heat, comfort or real-world connection reliability.

## Next work in parallel

1. **Observe first use.** Give a new player a phone held sideways. Start on Home with no coaching. Let them choose Kitchen. Observe whether they can find their life, identify the turn, preview Cook, locate the missing ingredient, cancel and later complete a call. Repeat Dragon to see if the lesson transfers. Record the first wrong tap and any wording they needed. Keep identifying details out of the repository.
2. **Exercise borderline payments.** One rules worker owns `game/rules.js` and the affected tests. Reproduce the case in `game/payments.test.js`, `game/answers.test.js`, `game/fusion.test.js`, `game/makes.test.js` or `game/why.test.js` first. Count all cards, including attached, hidden and extra cards. Check both seats, a blocked move and a canceled preview. Check restore or replay from immediately before a payment. Use the underlying rules for the preview and final move.
3. **Verify devices separately.** One tester runs three consecutive duels, backgrounds and reopens the game, tries the notched edge and tests dragging Umbrelace and Matronyx to the rival portrait with and without a defender. A second tester joins by code on an independent phone. Try a reply, a full-field call, a dropped connection, resume and rematch. Verify both peers agree without exposing private choices. Disclose any device that was unavailable.
4. **Protect existing saves.** Before changing the lobby or adding a new mode, reproduce the single-slot overwrite in a disposable profile. Test continuing a different deck from Home. Design a visible choice before replacement. Save isolation for Island stays in its deferred plan. App file backup alone mirrors the same slot. Keep this work separate from payment changes.
5. **Integrate once.** One worker owns `game/table.js`. Submit reproductions and focused patches to that worker. Run the focused checks below, inspect the actual screenshots, then the [full release procedure](README.md). If the rules or replay format change, coordinate the network version with all app kits before sharing.

## Reproduce from the repository root

```sh
npm test
node tools/touch.mjs w=844 h=390
node tools/touch.mjs w=390 h=844
node tools/hand.mjs size=852x393 notch=1
node tools/hand.mjs size=667x375
node tools/pair.mjs
node tools/net.mjs
node tools/resume.mjs 1280 720 1
decks=Hero,Kitchen,Topology,Dragon,Fish,Candy,Tech,Pixel,Myth,Garden,Puppet,Norse,Trooper,Magician,Undead,Bird,Egypt,Dino,Racer,Sports,Starship,Shadow,Clockwork
MYTHOS_JOBS=1 node tools/row.mjs deck="$decks" size=844x390,390x844 out=build/all-calls
```

Expect 46 completed deck and orientation checks in the last run. Look at a blocked call and a successful return in each family. The row check covers the preview. Run [the two-orientation Clockwork check](CLOCKWORK.md) to verify payment. Start at seven, preview a three-hour gear, cancel back to seven and confirm Wind to reach ten. Exactly one card must be spent. A screenshot alone does not prove that. On shared software rendering use one graphics worker. Diagnose the model, slot and graphics context before rerunning a timeout. Keep the deadlines and all checks intact.

**Next visual review.** Show the owner a before and after clip of the first real hesitation and the repaired flow at the same screen size. Keep the current version if a change adds steps or hides the payment. Unapproved art, model choices and app work stay out of the release.
