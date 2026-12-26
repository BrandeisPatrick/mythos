# Attacks: the work list

From the review of 26 December 2026: 138 monsters filmed through the real camera against a small enemy, a huge one and nobody (`tools/fights.mjs`), every finding checked by a second reviewer. H is the frame of the blow, 30 frames a second. Take an entry out when it is done and filmed; delete the file when it is empty.

## Shared: the game itself

**Done, so new clips can count on it** (numbers of the list below stay as they were):
- *Reach is measured.* `node tools/measure.mjs <slug>` finds the foremost point of the body at the hit (`look.tip`, between knees and head, without light and without anything on a bone `fx_*`). The game stops the runner so that this point is in the enemy, on his shield, or on the crest. `reach` in a monster's script no longer matters, except for the knots.
- *What bursts ahead of that point is drawn back to it.* Rings and lights keep their shape; only a long thin `fx_*` ray (three times as long as wide) is stretched to the target.
- *The curve:* the clip runs on fastest right after the blow. Do not add a hold after H, it is visible now.
- *The flight:* enter the moment the shot leaves in `LEAVES` (`game/acts.js`, one row per monster); it is then 0.24 s in the air. Without a row it flies as long as the clip gives it. Where it leaves the body goes into `FROM`: up to there nothing is stretched. Only bones `fx_*` and bones beside the root are carried to the target, so what leaves the body must be such a bone.
- *The beat:* runners strike 0.68 / 0.76 / 0.88 / 1.00 s after the tap (level 1-2 / 3-4 / 5-6 / 7-8), shooters 0.82 / 0.82 / 0.90 / 1.00.
- *After the blow* the clip has about 1.05 s (small) to 1.25 s (ace) to its end, 0.15 s more if the enemy falls, and is played 0.9 to 1.9 times as fast to fit.

- *At the blow the game adds little:* the attacker's own material flying on in the direction of the blow (`game/vfx.js`), a ring on the shield that holds, pieces of the crest. Metal throws sparks, marble chips, wood splinters, fire licks for a quarter of a second. Leave such things out of the clip, or enter what doubles in `mutes` (`game/acts.js`).
- *How the beaten one falls* follows the blow: enter a new clip in `FORCE` (down, up, side, hold; everybody else pushes).
- *Shooters* are leaned back, into the shot and back again by the game. A clip that throws the body itself: enter it in `LEANS`.
- *Runners* are lifted 0.35 m on their way only if their clip does not leap itself; who must stay level stands in `LEVEL`.
- *Head room* comes from the measuring (`look.high`), the soft shadow follows the heart of the body.

### Still open: the kits
Done with the next build of these decks, as it needs new files: smoke of the Troopers (`puff()` in `blender/decks/trooper.py`) and the Racers as torn ribbons instead of round clouds; ice blades of the Norse (`blow()` in `blender/decks/norse.py`) only where ice strikes. What the game mutes today (sickles of the Racers, ring of the Norse, second rings of Undead, Starship and Tech) may then leave the kits.

## New attack clips

### Bird
- **kondorath** (The ace of the birds stands and fans small pink sickles.) Becomes a runner, ace, H44, end 84; drop its LATE and its wave in acts.js. 0-14 two beats, up to 2.2 m. 14-30 half a circle on wide wings. 30-44 folds the wings and stoops, claws forward. H44 both claws hit, the wings break open wide behind it, dust as torn ribbons. 44-54 presses him down. 54-60 pushes off. 60-84 glides home, nose first.
- **rondivane** (A swallow that stops at the enemy and flutters backwards; two sickles do the cutting.) Runner, H29, end 72. 0-10 up to 1 m. 10-20 drops to .6 m. 20-29 flies level, rolled 80 degrees, one wing as the blade. H29 the wing goes through him. 29-38 flies on 1.6 m past him and climbs. 38-58 wide curve home, nose first. 58-72 folds. A thin line of air at the wing tip only.

## Smaller changes

### Bird
- **tytonelle** Tip 2.5; pushes off after the grip; rings smaller.
- **balaenor** Tip 2.7; the beak itself is on the enemy at H.
- **alcyrix** Lower climb, beak forward at 1.2 m on him, rings short; flies level and never lies on its belly.
- **pavorion** The wheel tilted to the eye; seven to nine eyes, 2.5 times as large, leave the feathers one after another; the crest shakes.

## Second look

### Puppet
Filmed against small, huge, nobody and on a crowded table. Before → after the repair.
- **gantodile** 6 → 8: rolled over alone while the prey stood; now it goes round with the jaws (great ones are only held).
- **matronyx** 6 → 8: the doors slammed in front of him; now he is between them.
- **springald** 7: reads by its violet arc; the box itself stays small and dark on the table.
- **umbrelace** 7: folding like an umbrella is hard to see from the table, the needles and threads tell it.
- **kernelith** 8: hauled up, light runs out, falls on him. Nothing changed.
- **maestrigon** 7 → 8: pulled, and he fell away; now the strings jerk him towards the hands.

## Already right

kickstar, trileon, krullor, clepsamir, rotorix, pinxel, tetranyx, papyrath, khepharon, verdorm, springald, cheddar, burger.
