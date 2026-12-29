# Faults that cross the main work packages

Use `bp/confident-ride-y6ram9`, game `56faf8b046de75238973c65363395824de8a8a2a`. The [work index](../history/WORK_INDEX.md) separates the live Pages artifact from this game commit. [Open](../OPEN.md) holds the item-by-item inventory. Keep a report open until someone has reproduced it, fixed it if needed and checked the original path. These lanes are independent unless they touch the same files. One integrator owns the table, one the menu and one the asset index.

## Asked for by the owner, for later (28 December 2026)

- **Difficulty** of the computer rivals in the match of eight changes later. Easier, harder or a setting to choose was not said: ask first.
- **Upright phone:** the deck and the extra deck can lie better there. The sideways view comes first.

## Protect the saved duel before adding another mode

**Current risk.** `game/table.js` calls `peek`, `save`, `stored`, `fits`, `forget` and `restore` around `mythos-duel-7`. `mythos-left` records a deliberate return to Home. Starting another deck can replace the only unfinished game. A wrapped app can mirror the same mistake in its backup. A friend game is handled separately.

1. In a fresh disposable browser profile start Dragon, summon and return home. Note the cards, position, life and turn. Select Kitchen without starting, return and look for Continue. Then start Kitchen and repeat the trace. Keep the before and after saves private. Try a second tab with a different game, a private window and temporary storage refusal.
2. Propose a short, explicit choice before a replacement. Keep the old duel until the new one has a valid first snapshot. Preserve old saves and the current tab ownership check. Keep Island, tutorial, app backups and friend resume distinct. Reject unreadable data without overwriting a valid backup or awarding a result twice.
3. Add focused tests for a canceled replacement, a completed duel, two tabs, an interrupted payment and a stale version. Replay an old stacked card, a Clockwork counter and a pending question. Compare all identity and turn fields, then run the existing browser checks.

```sh
node tools/resume.mjs 1280 720 1
node tools/net.mjs
node tools/pair.mjs
```

**Next review.** Show the owner the single decision at the moment of starting the second game. Require working Continue and no silent loss through the normal Home path. This change is planned. Testers must never use someone's only real save to demonstrate the fault.

## Separate ordinary duel balance from the Island trial

**Reproduced.** The historic 70 deals per seat, seed 77, gave Trooper 110 wins over Cake and Sports 101 over Dragon in 140 duels per pairing. Fire from Orbit removed Marchipane in 86 duels, Star of Ruin in 41 and Bastigon’s shot in nine. These can overlap. Sports summoned Overtime in 108 games and won 92 of those. Those are observations, not proof that any single card causes the imbalance.

An independent ordinary-duel control used the private runner, 8,000 life, seed 121 and different seed enumeration. Among 35,420 games Dragon won 43.86% overall and Hero 44.48%. Sports won 110 of 140 against Dragon and Trooper 101 of 140 against Cake. Dino against Dragon, Puppet against Dragon, Yokai against Hero, Sports against Hero and Trooper against Hero also exceeded 70% in that sample. Report the seed, seat and deck order. One run is a signal to investigate. Never promise every deck is always within an old range.

A rules worker can reproduce the historic ordinary pairs. Leave [Island](ISLAND.md) and its private trial files for the future. Schedule CPU-heavy simulations separately from browser tests.

```sh
node tools/balance.mjs n=70 seed=77 pairs=Trooper-Candy,Sports-Dragon
node tools/balance.mjs n=70 seed=77
```

Keep the historical options for reproduction. For a new live-only roster use the tool's `now` option and report the roster. Hold the AI constant. Replay the same deals with one card changed at a time, then test an independent seed and both seats across **all** 253 pairs. Collect turns, ace appearance, defeat reason, first-seat advantage and uncertainty. Do not give any deck a hidden opponent-specific handicap. Keep every private Island swap out of normal play. Show a side-by-side difficult deal and the cost of the proposed intervention before adopting it. Stakes wait for the unfair pairings to be addressed.

## Check memory, sound and the crowded table

**Known estimate.** The ten-large-monster case used about 212–221 MB of textures on middle and 264–271 MB on strong, above the 200 and 250 MB guidance. These are texture estimates. Process memory, GPU use, battery and real frame times require actual hardware. Start from [Performance](../PERFORMANCE.md) and [Devices](DEVICES.md).

```sh
node --test game/tier.test.js
node tools/tiers.mjs
node tools/cost.mjs n=0 load=1 cpu=4
for tier in weak middle strong
do
  node tools/cost.mjs n=10 tier="$tier" decks=Topology,Garden heavy=1 fight=1
done
```

- **Rendering worker.** Keep identical viewport, processor simulation and lineups for before and after. Log triangles, drawn calls, texture allocation, passes and peak effects. Check `game/read.js`, `game/tier.js` and disposal in `game/world.js`. Try unloading invisible landscape resources before reducing monster detail. Revisit the five over-budget battlegrounds in Open. Check first load, rapid deck changes, three consecutive duels, interrupted backgrounding and graphics context loss. Do not hide a regression by forcing a lower graphics tier.
- **Rules presentation worker.** Review each outdated physical monument in [Open](../OPEN.md#the-table) beside its present rule in [Stories](../STORIES.md). Check the Clockwork face and Norse stones upright. Capture the Puppet strings, Bell shadow and a face-down ritual offering. Test the rival animation, defence, skipping and friend view. Propose updated objects as stills before a final rebuild. The counter stays on the object.
- **Listening worker.** Start with `game/sound.js` and the existing sounds. On the same device record the gesture required to start audio, hit timing, level, mute, route change and recovery after a call. Check entrance, counter, strike and end with a real listener. Report only what the listener heard. No new music, recordings or paid service are required.

## Keep other owner decisions separate

1. **Grounds.** `docs/grounds/` contains 25 historical sheets. Use the 23 active deck pictures and `arena.jpg`. Pixel uses `arcade.jpg`. Keep `puppy.jpg` archived. Present each current ground beside its previous view at phone size, including a crowded and an empty board. Keep the owner’s unanswered preference open. Terrain choice for Island cannot approve these pictures.
2. **Card text and relics.** Inspect Order Up!, the six old ritual images, places showing earlier arenas and the five long effects in [Open](../OPEN.md#cards-and-pictures). Pair the current effect with the proposed wording. Check long names at thumb size and verify the rule using a real turn. Follow the separate [picture decision](../history/ART.md).
3. **New decks.** Review `blender/decks/_NEW.md` and `blender/decks/new/`. Count the actual families before using a historical heading. Show the sixteen proposals with their existing stills, one choice at a time. Revisit Sealed, Fiend, Colossus, Hollow and Locks as documented. Wait for a selection before a production family. Keep the retired roster in `tools/rest.txt` and preserve every original.
4. **Infrastructure.** The working branch and website already function together. Do nothing to `main`, pull request 1, other branches, signing, external publication or paid resources without separate explicit authorization. A decision about an illustration, device, screen or Island appearance does not change this.

Give each follow-up a reproduction, actual evidence, an owner if assigned, a before and after view when visible and a clear acceptance result. Run the [whole release procedure](../history/WORK_INDEX.md) before shipping any permitted improvement.
