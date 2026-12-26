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

### Puppet
Filmed against small, huge, nobody and on a crowded table. Before → after the repair.
- **gantodile** 6 → 8: rolled over alone while the prey stood; now it goes round with the jaws (great ones are only held).
- **matronyx** 6 → 8: the doors slammed in front of him; now he is between them.
- **springald** 7: reads by its violet arc; the box itself stays small and dark on the table.
- **umbrelace** 7: folding like an umbrella is hard to see from the table, the needles and threads tell it.
- **kernelith** 8: hauled up, light runs out, falls on him. Nothing changed.
- **maestrigon** 7 → 8: pulled, and he fell away; now the strings jerk him towards the hands.

### Fish
- **gobrilith** 8: the jaws shoot out of the face to the enemy.
- **malleor** 7: the hammer falls from above; at the blow his own body hides the head.
- **serrath** 8: two cuts of the saw, there and back.
- **carcharion** 8: a circle round its own place, then the bite.
- **rhincora** 6 → 8: the stars were small and pale against so big a shark; now twice the size and a wider swarm.
- **megalorn** 8: rears up, opens the great mouth, falls on him.

### Topology
- **torulon** 8, stands up as a wheel and jumps at him. **catenyx** 9, the free ring drops over him. **trefyrn** 8, unties itself and winds round him.
- **tetranyx** 7: a tumbling knot, the least clear of the six. **pentavyrn** 9, the star closes like a flower. **nodurath** 9, winds round and bites from above.

### Hero
- **masquerin** 7: the masks fly, then it stands with its arm out a little long. **galerin** 8, a whole turn with both fans.
- **cinderin** 7: clear, but one plain arrow. **murarin** 7, the shield as a ram. **lancerin** 7, a clean thrust. **aurorin** 8, the great sword with its light.

### Tech
- **medusync** 8, one stroke of the bell and the ray. **solenake** 7, coils up and strikes. **lodegar** 7, a saw blade that jumps in.
- **coilopter** 6 → 7: its shots were hairlines; now twice as thick, still over quickly.
- **fluxara** 9, three sickles of current. **polarion** 8, throws its feathers and calls them back.

### Bird
- **tytonelle** 8, grips and pushes off. **balaenor** 7, swings the great beak. **alcyrix** 7, a short dive, a little above small enemies.
- **rondivane** 6 → 8: one stiff wing stood up and did not seem to hit; now a whole roll through him with both wings, without the white line.
- **pavorion** 8, eight eyes fly. **kondorath** 8, stoops with the claws.

### Undead
- **taperling** 5 → 8: its jaw sits in the ruff, no bite can be seen; now it dives head first, the candle as a lance, and the flame flares up three times.

### Nine more decks
Starship, Trooper, Norse, Clockwork, Racer, Candy, Kitchen, Pixel, Sports, 26 December 2026, filmed again by somebody who had not built them: small, huge, nobody, and nine of them on a crowded table. 1 to 10. Below 7 was repaired at once.

- **Starship:** velocyne 9 (snaps its sickles shut on him); hangarde 8 (its fighters fly out, strike and land again); dawnkeel 8 (the whole ship is one gun); bombarque 8 (flies over him and drops three suns; the fire now stands on its foot (was 6)); vigilette 7 (shot through its own ring; the dart is twice as large now (was 6)); corvantis 7 (clear and calm, but a plain ray).
- **Trooper:** meteorn 9 (falls out of the sky onto his fist); skirrow 8 (darts, fires, rolls away); salvard 8 (throws its box); vexillor 8 (its light comes down as a pillar); arcwright 8 (coil by coil, then the arc); bastigon 8 (loads and rears).
- **Norse:** drakhavn 8 (both sails clap, the light rolls out); verdorm 8 (breath, and ice grows under him); vargrim 8 (gallops, bites, drags down); hrafnor 8 (dives beak first, pecks twice); skvaldur 7 (the tail throws one scale; it is small for a second); skaldvegg 7 (slides in, tusks up; the loose white crescents at his shoulders are gone (was 6)).
- **Clockwork:** cuculore 9 (the bird shoots out on its spring); tintamar 9 (the bell bursts open like a flower); tickit 7 (pecks twice, a little timid); clepsamir 7 (a jet of sand and a dial); campanorex 8 (the whole tower swings with its bell); pendulux 7 (leaps, and the weight comes down larger (was 6)).
- **Racer:** driftara 8 (drifts in and cuts with the rim); kartouche 8 (turns and burns him with its flames); torquebull 8 (swings round once more and rams); endurion 8 (light runs along the wings; the beams reach from ship to enemy now (was 6)); monopard 8 (a corkscrew that bores on through him (was 6)); quartermane 7 (lifts its nose and drops the bonnet on him; stands still early).
- **Candy:** slicerath 8 (a slice of cake bites, twice); krullor 8 (a saw that saws); macarella 8 (throws its storeys and gets them back); crostaceus 8 (the pie falls open over him); torteron 8 (sharp dark spikes of sugar run to him (was 6)); cupalier 7 (one blade of light; the tower itself moves little).
- **Kitchen:** cheddar 8 (throws its melted coat over him); patty 8 (skims in as a disc and flips); clubossus 8 (lands storey by storey); bun 7 (bites); burger 7 (heavy leap, simple); cheeseburger 7 (slaps with its cheese; from the front one hardly sees the cheese).
- **Pixel:** voxalier 9 (rides past and mows); pinxel 8 (the great claw comes down); gelbit 7 (a chest that chews); tesserax 7 (nine tiles close on him; small); rotorix 7 (talons down; seen from behind it is a thin line); draxelor 7 (one stream of fire, a gap before its mouth).
- **Sports:** hardknock 9 (two jabs, then up); overtime 9 (throws his star like a hammer); kickstar 8 (runs up, kicks, gets the ball back); skyhook 8 (really dunks); holdfast 7 (tackles from above, soft follow through); quickstep 7 (stays low through him now (was 6), but the smallest blow of the team).

Weakest that remain here: quickstep, pendulux, cheeseburger, skvaldur, corvantis.

## Already right

kickstar, trileon, krullor, clepsamir, rotorix, pinxel, tetranyx, papyrath, khepharon, verdorm, springald, cheddar, burger.
