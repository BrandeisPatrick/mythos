# Fit of the 32 monster studies

**Private geometry test, 27 December 2026.** The game revision was `56faf8b046de75238973c65363395824de8a8a2a` on `bp/confident-ride-y6ram9`. The [roster review](REVIEW.md) covers all 23 decks. This closer test covers the 16 proposed redesigns in 12 decks. All 32 alternatives are static meshes. Keep the originals. The owner picks a shape before any final build or rig.

## What changed when we filled the other slots

All **192** checks against the earlier middle-slot neighbours agreed. The two neighbours in those pictures left room for every draft. With other neighbours, slots and angles, **7 of 32** drafts stayed clear in every check. Those are both versions of Skyhook, Meteorn and Skvaldur, plus Krullor 1. Clearance alone cannot tell us whether a design looks right.

The scan read the actual 72 game models in these decks and the 32 private study files. It kept each original pivot, including hover height, at 0.65 seconds into idle. It used the game's scale, spacing and turn for both seats and for attack and defence. The defence check turns a still figure. The animated guard, attacks, entrances and mixtures of two different new drafts remain untested.

For each figure, use all five other members of its deck, the eight ways two adjacent spaces can be ordered, both seats and all four combinations of the two stances. This gives **320 cases** per version. Repeat with a second copy of the same version for **64 more**. Some combinations may never occur in a legal duel. The counts measure room at the table. They cannot predict how often a player will see a collision.

Each entry is the number of contacts with **a deckmate / a second copy**. A contact means triangles meet in three dimensions. Overlapping boxes, outlines and shadows alone do not count. The test can miss a small closed object completely inside another. A number in the last column counts deckmate cases where each draft made contact and the current figure did not.

| Deck | Figure | Today | Draft 1 | Draft 2 | New in 1 / 2 |
|---|---|---:|---:|---:|---:|
| Dino | Domelet A | 12 / 4 | 10 / 0 | 10 / 0 | 3 / 4 |
| Sports | Skyhook B | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Trooper | Skirrow A | 22 / 6 | 6 / 0 | 16 / 2 | 0 / 2 |
| Trooper | Meteorn B | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Racer | Quartermane B | 5 / 2 | 10 / 6 | 7 / 4 | 5 / 2 |
| Plant | Amanitor A | 9 / 0 | 6 / 0 | 5 / 0 | 1 / 0 |
| Plant | Sylvagrand C | 47 / 26 | 35 / 22 | 34 / 32 | 7 / 7 |
| Shark | Gobrilith A | 38 / 2 | 13 / 0 | 18 / 0 | 2 / 6 |
| Norse | Skvaldur A | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Starship | Vigilette A | 28 / 8 | 12 / 0 | 13 / 0 | 4 / 8 |
| Starship | Hangarde B | 8 / 0 | 12 / 0 | 7 / 2 | 4 / 0 |
| Yokai | Sarakappa A | 5 / 0 | 5 / 0 | 1 / 0 | 0 / 0 |
| Topology | Torulon A | 65 / 0 | 16 / 0 | 10 / 0 | 0 / 2 |
| Cake | Krullor A | 1 / 0 | 0 / 0 | 1 / 0 | 0 / 0 |
| Puppet | Gantodile B | 38 / 0 | 38 / 8 | 32 / 14 | 2 / 1 |
| Puppet | Springald B | 25 / 0 | 26 / 0 | 31 / 0 | 6 / 7 |
| **Total** | **16** | **303 / 48** | **189 / 36** | **185 / 54** | **34 / 39** |

Of the 303 contacts with a different figure, the subject faced for attack in 136 and defence in 167. The corresponding counts are 72 and 117 for draft 1, 69 and 116 for draft 2. Fewer contacts overall can hide new failures. In particular, both Quartermanes and both Springalds make more contacts than today.

## Readability and framing

Across the 32 drafts no vertices left the frame in 1,280 landscape projections at 844 × 390 and 1024 × 768. At 390 × 844, 15 of 640 projections clipped. Sylvagrand 1 and 2 lost edges in five and six views. Gantodile 1 and 2 lost edges in two views each. Today's 16 subjects lost edges in nine upright views, three on Domelet, five on Sylvagrand and one on Gantodile. The upright camera assumed an outside monster wide enough to use the full table and no back cards. Other layouts can move it.

A neighbour can hide a figure even when the two meshes are clear. On the landscape phone, put Megalorn in the middle and Gobrilith in defence just to its right, both on the near side. Megalorn covered 24.7% of today's Gobrilith and 47.7% or 47.9% of the drafts. Check the mouth and eyes before tightening the fins again. The report measures the share of the projected body hidden by one neighbour at a time. It also compares the area shared by each draft and original with their combined silhouette. This measures a change of proportions. Judge identity and taste by eye. Overlays and animation need their own checks.

## Reversible fitting trials

The second pass checked 315 combinations of figure, scale and angle in memory. It reproduced all 18,432 original comparisons, then checked 267 extra placements across the same 384 cases each. It kept the game's size as the upper limit. Trials also used 95% and, except for the ace, 90%. They tried facing 0.10 or 0.20 radians more forward or 0.10 more sideways. The far attack angle stayed fixed. The near turn kept the width limit and the forward fallback for long bodies.

**Five further drafts** avoided contact in all 384 cases and stayed in frame in all 60 projections per figure at the settings below. Where several settings cleared, the table keeps the largest and then the smallest turn change. The last column gives the median of the projected area ratios against today's figure in the same places. Size and facing are proposals only. No files in the game or the draft set changed.

| Figure | Draft | Scale | Turn | Median area |
|---|---|---:|---|---:|
| Skirrow | 1 · Pebble scout | 95% | Same | 76.7% |
| Skirrow | 2 · Crescent skimmer | 90% | Same | 82.8% |
| Quartermane | 2 · Twin sails | 90% | 0.20 radians more forward | 93.1% |
| Hangarde | 2 · Sheltered hangar | 95% | Same | 115.3% |
| Sarakappa | 2 · Tucked breaker | 90% | Same | 66.8% |

We checked all 1,920 adjusted pairings again for what each neighbour hides. Dawnkeel still hides 45% of Hangarde 2 when both attack faces are showing in the last two near slots on a landscape phone. Check the fighters on the deck in that view. The other four proposals lost at most 11.9% of their silhouette to a neighbour. Check that Sarakappa's eyes and dish remain legible at the smaller size.

The other 20 drafts still have open cases. Redesign the parts that cross the boundary before shrinking the whole family. For example, Torulon 2 at 95% and 0.10 radians more sideways still touched neighbours four times. Keep Sylvagrand large. All tried sizes and turns of both flower shapes still clipped upright. Try changing the petals or pulling the upright camera back at the edge.

## Parallel work after a pick

1. **Plant and Puppet.** Give the flower wings room beside Snaptrix and Amanitor while keeping the ace large. Inspect the two ends of the row. Check Gantodile and Springald beside Maestrigon and check its strings. Include an upright phone.
2. **Racer, Starship and Shark.** Check the brake blades beside Kartouche and Monopard, drives beside Dawnkeel and the carrier beside Velocyne. Test the shark from both seats with Megalorn on either side. Look for occlusion as well as contact.
3. **Dino, Trooper, Topology, Yokai and Cake.** Keep the babies small and round. Check Domelet against Pipraptor and Stegorin, Skirrow against Bastigon, Torulon against Nodurath and Pentavyrn, Sarakappa against Kohakura and Krullor against Marchipane. Keep Skyhook, Meteorn and Skvaldur available for a visual decision.
4. **Assembly by one integrator.** Bring together the picked figures and any separately approved size choices. The tests above put one new subject beside today's figures. Recheck changed pairs together, particularly the two Plant, Trooper, Starship and Puppet figures. A new rig or size can change the measured dimensions and the game's automatic turn.

**Solo acceptance.** One person can take those groups in order. Keep every favourite available. Rebuild the measurements after any change, repeat the full spacing scan and inspect every new contact. Check the footprint, joins, textures, role and legibility from both seats. After rigging a selected figure, inspect idle, defence, entrance and attacks against small, large and absent opponents through the real camera. Start from Home, call it in a duel, save, resume and finish on a sideways phone. Check upright too. Keep trial files private. Run the full chain on the clean release commit and preserve the separate owner approval for artwork.

## Repeat from the private handoff kit

Use a matching shallow checkout with Node 22 and `npm ci`. In the unpacked private kit set `MYTHOS_ROOT` to that checkout. Run these in order from the kit root.

```sh
node ops/slot-coverage/replay.mjs --verify
node ops/slot-coverage/replay.mjs --unit
node ops/slot-coverage/replay.mjs --sample
node ops/slot-coverage/replay.mjs --full
```

The kit needs its original folder structure, including `ops/roster.json`, `lab/lineup/`, `lab/work/models/review.json` and `lab/work/models/stills/`. The launcher compares the files and runs fresh checks in a new directory. Keep the original checks together. Under `ops/slot-coverage/out/` read `overview.csv`, `changes.csv`, `contacts.csv`, `clipped.csv` and `visibility.csv`. The raw files number seats 0 and 1, near and far, and zones 0–4 from each player's left. The `trials/` directory contains each tested setting with the individual cases.
