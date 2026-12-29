# Mythos Island implementation and test sequence

**Goal 5 since 28 December 2026: the match first.** In the owner's words: "No story let's build game play first like battle royal + tcg", and to the question whether a won duel gives a card or points to stake: points. So the [match of eight](island/PLAN.md) is built before any story: seven lands, computer rivals, points to stake, a space that gets smaller, the last one standing wins. The look is **anime sun**.

**The match is in the public game since 29 December 2026** (key "Match of eight" at home, `?match=1`; alone or with friends). How it is built: `game/royale.js`, `realm.js`, `match.js`, and `crew.js`, `room.js`, `crowd.js` for friends. `node tools/royale.mjs` plays a whole match alone, `node tools/room.mjs people=4` one with real browser pages. Below stands the plan it came from.

**The first trial.** Eight duelists with eight decks land on seven lands. By day one glides to a land, challenges somebody who stands there and stakes sparks; the winner takes them. By night the others have duelled too, and **the sea rises: one land goes under**, announced a day ahead. At zero sparks one is out. The last two meet on the Crown, the last dry place. The home land gives +300, there is no penalty land. All of this is a proposal to play, not a decision; open for the owner are the length of a match, the number of sparks, what pushes the duelists together, and whether life carries over between duels.

**Waiting.** The story, a realm for duelists, with its champions, its two possible hosts and its first chapter. Take only the kind of story of the early duel shows if it comes back: every name, person, place, object, scene and line is our own.

Branch `bp/confident-ride-y6ram9`. All measurements use game `56faf8b046de75238973c65363395824de8a8a2a`. The owner approved the [mode and build order](island/PLAN.md) on 26 December. The life display and buttons came first and are live. The later deferral sets the timing for the remaining work.

**Decided for the future.** Start with eight duelists including the player and all seven lands on three distinct playable islands. Tap a land and glide there in a genuine 3D world. Start with computer rivals, expand to sixteen duelists later, then add a friend. Keep the existing solo and friend duels. Each island’s geology should show which deck archetypes gain strength in each region. Keep this readable on a landscape phone.

**Creative direction.** Capture the feel of an early first-season island duel adventure through exploration, rival encounters and tactical use of terrain. Give Mythos original names, locations, people, cards, story and visual designs. Exclude recognisable characters, scenes, symbols and proper names borrowed from other works.

**Built privately.** A reproducible rules experiment, complete seven-land simulations and three whole-archipelago paintings with selectable areas and example occupants. **Still planned.** The 3D scene, navigation, playable encounters, stakes, final, Island save, real devices and a human beginner trial. No production cards, terrain numbers or Island assets have changed.

## Older steps for the match of eight duelists

Everything below was planned for the match. It helps wherever the story uses the same islands, rules or save. The stored paintings are archives.

1. **Rules tester.** Reproduce the two trials that passed the overall deck range below. Investigate Yokai against Bird, the second-seat advantage and the previously difficult matchups. The seven-land average passed twice. The matchup check is still open. Keep stakes disabled. Present any proposed change to bonuses, the original card mix, life, penalties, Crown or geological grouping separately before adopting it.
2. **Future appearance review.** The current link is a read-only archive. Once work resumes and the overall range is verified, prepare a fresh private comparison from the original `Mythos-island.html` and recheck each view and reply before showing it. Tap a picture, then a land to see its geology, example occupants and the decks that benefit. Compare A, B and C with that same land selected. Offer one appearance choice with the options A, B, C, none or later. Record the reply from the project chat against the exact image revision. None rejects the set. Later defers the choice. Both keep modelling on hold. A selected illustration settles appearance alone. It grants no approval for a layout, deck benefit or any other rule.
3. **Environment and camera workers wait for a visual pick.** Do not create the scene, a grey 3D blockout or a flat navigable substitute while waiting. The planning tables and the gallery are references. After a choice, build the continuous map first. Confirm its glide on a real phone before building the match. A visual preference cannot settle a balance issue.

## 1. Ground experiment and reproducibility

Obtain `Mythos-Island-lab.zip` from the owner's Library and unpack outside the game. Set `MYTHOS_ROOT` to the pinned game checkout as described in [the work index](../history/WORK_INDEX.md). Use Node 22, Git and Python 3. Keep the experimental code under `lab/`. The generator reads the commit and writes to `lab/work/terrain/`. It does not modify the checkout. Keep the original JSON and use new output labels. Run one simulation at a time. Reserve the renderer for browser checks and keep resource-heavy painting jobs separate.

```sh
cd lab
node island/build-rules.mjs
node --test tests/terrain*.test.mjs
python3 island/audit.py results/ridge.json results/ridgecheck.json
trial='Candy-sign-deny2+Trooper-smite-bolt+Dragon-sign-mirror+Topology-draw-field+Topology-draw-hush'
node island/balance.mjs --label=repeat1 --n=16 --seed=121 --workers=3 --life=7000 --weak=0 --try="$trial"
node island/balance.mjs --label=repeat2 --n=40 --seed=793 --workers=3 --life=7000 --weak=0 --try="$trial"
python3 island/audit.py results/repeat1.json results/repeat2.json
```

The stored reports already contain all individual groups. Start with the 15 rules tests and the Python audit if a long replay would occupy a shared machine. A worker count of one gives the same deals. File order, seed and deck order matter. Compare the saved `rows`, `summary`, `pairs`, settings, end counts and input hashes. Elapsed seconds vary. Leave failing rows visible. The runner can finish successfully while a balance gate is red.

### Evidence and limits

All 253 distinct pairings played both starting seats on each land. One repetition is 3,542 games. At 16 repetitions each deck played 4,928 games and each pair 224. At 40 each deck played 12,320 and each pair 560. A separate checker counts the group rows, wins and ending types and reconstructs both decisions using exact counts. The game itself checks its card ledger and rejects unresolved endings. A seat is a starting order, independent of the human-facing camera.

| Saved result | Setup | Games | Decks outside 45–55% | Pairs above 70% |
|---|---|---:|---:|---:|
| `usual` | Ordinary duel, 8,000 life, seed 121 | 35,420 | 2 | 7 |
| `short` | Same ordinary rules with only life at 4,000 | 35,420 | 11 | 19 |
| `proposal` | Original proposal, 4,000, home +300, prior land −300 | 56,672 | 12 | 19 |
| `home4000` | Drop only the penalty | 56,672 | 11 | 22 |
| `home7000` | 7,000, +300 only, three one-spell substitutions | 56,672 | 1 | 4 |
| `homes` | A different six-copy trial at 7,000 | 56,672 | 2 | 6 |
| `ridge` | Six swaps below, 7,000, +300 only, seed 121 | 56,672 | 0 | 1 |
| `ridgecheck` | Same trial with 40 repetitions, independent seed 793 | 141,680 | 0 | 1 |

These trials reuse deals for controlled comparisons. Do not pool them as independent draws. The totals describe the current computer, uniform opponents, starting seats and meeting places. A person choosing the easiest fight can see different results. The home column records the initial land even if a card later changes it. In a no-penalty trial the audit's historical weak column is neutral in play. The Crown is outside the seven-land matrix. A mean of 11.8 turns in each passing run is not a time estimate in minutes.

**The two trials passed the overall range and missed the matchup threshold.** In every matchup the experiment replaced the last two Melting Crowns in Cake with two Severed Words, one Star of Ruin in Trooper with Storm Needle, one Call of the Elder Wyrm in Dragon with Vengeful Mirror and two Vaults of Ages in Topology with Hallowed Ground and Bell of Silence. The other positions stayed in order. Topology otherwise has zero field cards. Preserve every original list. The program `island/tune.mjs` applies these experiments in memory. A 4,000-life start activates the cheap Norse threshold immediately, subject to the turn rule. Neither changing a deck nor simply cutting the length is harmless.

**Validation.** In `ridgecheck` Hero was lowest at 46.57% and Undead highest at 53.38%. All 23 descriptive 95% intervals fit inside the target on that run. The first seat won 47.00%. The normal solo entry gives the player first move. In `ridge` Trooper defeated Cake 157/224 times (70.09%). On the independent set Trooper beat Cake 382/560 (68.21%), Sports beat Dragon 384/560 (68.57%) and Yokai beat Bird 401/560 (71.61%). The last estimate spans about 67.74–75.18% at 95% without multiple-comparison adjustment. Confidence intervals do not waive the threshold.

**Next rules test.** First hold these inputs fixed and repeat the three pairs with new seeds. Inspect replayed attack, removal, response and ace timing before changing the rules. Use `ops/pair-study/probe.mjs` from the kit root. Extend its diagnostic tags for Yokai and Bird before using tag counts as explanations. Play both seats, compare paired deals with one small change at a time, then rerun every deck and land on held-out seeds. Include a separate neutral Crown matrix, two home decks meeting, and travel policies that favour home or vulnerable opponents. Split the results by seat, card usage and initial land. Show the owner the actual tactical difference and any proposed setting before adoption. Require the overall gate and resolve unequal pairings before stakes. The ordinary game stays unchanged.

## 2. Visual review and land mapping

A is a wet volcanic ridge and sunlit stone after a storm. B is a bright painted harbour world of paths, sails and stepped villages. C is a moonlit fossil and pearl landscape. Each painting shows the same three islands, seven landmarks and a neutral Crown over water. The panel shows eight example duelists. Dragon and Dino share Ember Peak. Plant, Egypt, Puppet, Kitchen, Pixel and Shark occupy the next six lands. This is one illustration of occupancy. Reviews of the earlier interactive hosted and saved files exercised 21 land taps and four reply paths in each of eleven viewport sizes. These tests check the artwork and links only.

**Proposed clockwise layout.** The number after each deck is its observed win percentage starting at home in `ridgecheck`. It is evidence that the intended home advantage is observable in this trial. It is not a guaranteed result or a separate boost for the island.

| Island | Land and visual cue | Favoured decks and observed home results |
|---|---|---|
| Basalt formed by lava | Ember Peak, split crater and a hot seam | Dragon 55.7, Dino 55.9, Topology 53.9 |
| Same volcanic ridge | Wild Grove, sheltered ash forest under one immense root arch | Plant 57.7, Yokai 58.0, Bird 52.7 |
| Eroded limestone | Sun Ruins, a gold arch on the high shelf | Egypt 60.0, Greek 57.4, Clockwork 56.8 |
| Same pale plateau | Night Hollow, violet floor and sea cave below the shelf | Undead 62.7, Puppet 53.8, Magician 58.5 |
| Glacial granite and fjord | Fairground, a sheltered terrace and striped tent | Cake 58.5, Kitchen 58.4, Sports 56.7 |
| Same granite shelves | Neon City, elevated rails and three unequal spires | Racer 57.3, Pixel 58.2, Tech 55.7, Hero 53.6 |
| Same granite headland | Storm Coast, open water and one curled breaker | Shark 59.5, Norse 56.0, Starship 56.2, Trooper 53.0 |

Use `Garden`, `Shadow`, `Myth`, `Candy` and `Fish` for Plant, Yokai, Greek, Cake and Shark. Pixel uses the `arcade` environment and an internal alias. Store one stable land identifier for each of the 23 decks. Exactly one land supplies a benefit. Crossing a channel grants nothing extra. The neutral Crown has no home and opens only for the final. The experiment lets a home card change the Crown temporarily. Keep that assumption explicit for review.

## 3. Build the chosen 3D map after selection

1. **Scene owner.** Use the selected painting as reference. Make real, separately shaped meshes for the three geological masses, a continuous water surface and an arena on piers. Retain open channels between all islands. Separate the seven land meshes or hit volumes with stable IDs. Give each a grounded spot for up to three visible rivals. Place the Crown off the travel targets in the centre. Use original forms and painted surface detail. Avoid borrowed characters, icons, live menu backgrounds and any flat board pretending to be terrain.
2. **Budget owner.** Start with the budgets in [Performance](../PERFORMANCE.md). The **whole map** shares 60,000 triangles. A proposed split is 14,000 for the ridge, 12,000 for limestone, 16,000 for granite, 6,000 for water and Crown and 12,000 for characters, props and headroom. Count the combined visible draw. Reuse the tier, lighting and load infrastructure in `game/tier.js`, `game/read.js` and `game/world.js`. Check texture allocation and drawing passes as well as triangles. Unload and dispose of the map before loading a battleground. Rebuild from state when returning. Prove memory plateaus after three exchanges and a graphics context loss on each tier.
3. **Navigation owner.** Use a perspective camera and raycasting against visible terrain. A single tap chooses a destination. Keep north stable and glide through space with a gentle start and stop. Keep the old shore in view until the next shore is recognizable. Avoid crossing through the arch or Crown. Test the three sea edges Grove to Ruins, Hollow to Fairground, Coast to Peak and their reverses, all land routes, and longer crossings. Respect reduced motion. Do not add cuts, shakes, flashes, target badges or arrows. Let players see the selected ground and local advantage without reading a paragraph.
4. **Interaction tester.** Exercise all 42 directed routes, same-place taps, repeated input, edge taps, an interrupted glide, a resize and backgrounding mid-flight. Test 568 × 320, 844 × 390, tablet, desktop and upright plus a real landscape phone. Check approximately 48 CSS pixels of separate tap room per land as a prototype target. Verify perspective, parallax, occlusion, arrival height and usable exits. Show an uninterrupted glide along a slope and another across water at phone scale. Stop if the location looks like a menu or players cannot associate the terrain with a deck.

## 4. Ground integration, match and continuation

**Ground implementation.** The private generator modifies a copy of `game/rules.js` and uses `lab/island/terrain.js`. Treat that generator as a test adapter. Integrate a normal optional module after the choices are settled, with unchanged default construction. Ordinary duels keep 8,000 life and both field slots. For Island store the meeting place, active field and settings in deterministic state. A canceled field card keeps the previous one. A successful replacement sends the previous card to its owner's grave exactly once. Breaking the active card restores the meeting place, never the replaced card. Both halves recompute attack and defence immediately. No stacked bonus if both are local.

**Table integration.** One owner coordinates `game/table.js`, `game/world.js` and `viewer/look.js`. Check `place_`, `life`, `world.toll`, `runes_`, `seenSide` and the world’s `stain` logic. Resolve actual ground, independent of which player owns a field card. Use the correct life denominator in counters. Preview changed numbers and a soft light on the favoured half. The current ordinary field wording assumes one beneficiary. Give the trial an accurate short description for both. Check before and after a response, a destroyed card, interrupted animation, restore and a finish during the effect.

**Match owner after scene and balance.** Implement a deterministic run with seed, revision, phase, eight distinct deck IDs, places, sparks, encounter, outcome and final qualifiers. Each begins with two in-game sparks. A challenge stakes one or two within both holdings. The winner takes that stake. Verify 16 total sparks before the final, none negative, no eliminated entrant fighting, one settlement per encounter and a deterministic rule for simultaneous qualifications. Simulate other rival moves and duels between player encounters. Verify reachable opponents, no dead end and a terminating run. The first two to five play one final at the Crown. Before coding ambiguous cases, show a worked example of a tie, a stranded last entrant or an unavailable stake and set the rule explicitly. Do not add the later wild land or semifinals.

**Save owner.** Coordinate with [save isolation](BACKLOG.md). Preserve `mythos-duel-7`. The private JSON test copies sides within one running duel. A full restore must also round-trip seed and random state, decks, active field, original ground, pending replies, first seat, paid card IDs, rival locations, stakes and qualifier order. Log encounter identity before settlement. Resume before and after every stake, at a response, after winning, before arrival and during a final. Retrying reload or switching tabs must never award sparks twice. A broken new save must leave the original duel intact.

## 5. Acceptance and later versions

Launch through normal Home and the new Island entry. A beginner must be able to pick a deck, find its home, glide to another island, see why a number changed, choose a rival, finish, leave, continue and understand the Crown. Measure minutes per duel and complete run. Check heat and memory on real phones with [the field form](DEVICES.md). Recheck ordinary Dragon, Kitchen, saved solo and a friend link on the same build. Keep the exact results, approved choices, browser logs and full [GREEN release procedure](../history/WORK_INDEX.md). A passing gallery never authorizes shipping the prototype.

Only after the small game works should sixteen players, the spreading wild land, six nights and two knockout rounds be added. Add a friend later with separately versioned match synchronization, rejoin, fair hidden information and tested real devices.
