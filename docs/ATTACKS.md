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
- *Who closes round his enemy* comes nearer than his tip (`INTO`), *who runs on through him* does not stop (`THROUGH`), both in metres of the model. A shield stops them all the same.
- *Runners* are lifted 0.35 m on their way only if their clip does not leap itself; who must stay level stands in `LEVEL`.
- *Head room* comes from the measuring (`look.high`), the soft shadow follows the heart of the body.

### Still open: the kits
Done with the next build of these decks, as it needs new files: smoke of the Troopers (`puff()` in `blender/decks/trooper.py`) and the Racers as torn ribbons instead of round clouds; ice blades of the Norse (`blow()` in `blender/decks/norse.py`) only where ice strikes. What the game mutes today (sickles of the Racers, ring of the Norse, second rings of Undead, Starship and Tech) may then leave the kits.

## Second look
48 attacks judged by somebody who did not make them (small, huge, nobody; one of each deck on a crowded table). 1 to 10, after the repairs; 7 is good, 9 is as good as the great card duels.

| Deck | |
|---|---|
| Magician | **quartowl** 8 a fan of pages · **arcanthe** 8 two moons meet on him · **folianix** 8 falling stars · **snaptome** 8 bites and shakes · **blottle** 7 a roller of ink, soon gone · **markadder** 7 a quick bite, small beside a huge one |
| Egypt | **khepharon** 9 the pyramid opens and shines · **selkarth** 9 holds and stings · **mantepher** 8 throws its sickle light · **papyrath** 8 signs and sand · **akridos** 7 the scale strikes, reads slowly · **khepsol** 7 the sun grinds, the push is weak |
| Myth | **trileon** 9 leaps and lands on him · **stylodrax** 8 one golden breath · **strixaspis** 8 drops its stone · **aurippos** 7 hooves out of the block · **amphorax** 7 (was 6) now its arms close round him · **heliantheon** 7 (was 5) now it drives on through him |
| Dragon | **cindermaw** 9 the floor tears open · **frostvane** 9 one stream of ice · **ashkarion** 8 a great cut from the air · **rimelda** 8 arrow and ice · **glacendra** 7 long wind-up, pale spear · **dravenna** 7 a plain thrust |
| Garden | **snaptrix** 9 a second trap shuts · **verdantis** 8 roots run to him · **nepelikar** 8 acid jet and jug · **girasolde** 8 spits seeds · **amanitor** 7 mushrooms under the staff · **sylvagrand** 7 the whirl of petals is dark and small from afar |
| Dino | **regnath** 9 bites and shakes · **ankylord** 8 the club · **stegorin** 8 the tail · **tricerion** 8 horns up · **pipraptor** 8 leaps with the claws · **domelet** 7 the bump is short |
| Undead | **obsequia** 9 a cage of ribs · **catafalco** 9 strikes with the coffin · **foliander** 8 folds him into a page · **umbrisse** 8 souls lift him out of the hole · **hushby** 8 grows and swallows · **taperling** 7 hops on him |
| Shadow | **kohakura** 8 tails and fox fires · **origamune** 8 throws its pearl · **shizuren** 8 one clean cut · **sarakappa** 7 a wave with a fork · **kurohane** 7 staff and gust · **chochinra** 7 a bellows of flame |

Weakest that remain: heliantheon (stands stiff while it drives), dravenna, sylvagrand, khepsol, domelet.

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

## Already right

kickstar, trileon, krullor, clepsamir, rotorix, pinxel, tetranyx, papyrath, khepharon, verdorm, springald, cheddar, burger.
