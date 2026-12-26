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

### Tech
- **coilopter** (Hangs before the enemy like a boxer and fires needles into the floor.) Runner that passes by, H31, end 72. 0-10 nose down, rotors spin up. 10-22 swoops in a side curve. 22-36 passes 2.5 m before the enemy, side-on, both guns turned on him; six teal tracers from the muzzles to his chest, two at 25, 28 and H31. 36-48 pulls up steeply, bank 60 degrees. 48-72 comes home nose first.

### Fish
- **gobrilith** (A goblin shark that looks at the sky and bites like carcharion; its own famous jaw is never used.) Runner that stops 1.6 m farther back, H26, end 64. 0-10 head low and level. 10-20 glides in slowly. 20-23 stops dead. 23-26 the jaws shoot out of the face 1.3 m, 1.6 times their size, on a pink arm with white teeth, at chest height. H26 shut. 26-34 they pull him .6 m towards it. 34-44 they slide back in and it shakes its head. 44-64 home.

### Puppet
- **matronyx** (An iron maiden whose doors close on nothing before they reach anybody.) Runner, ace, H26, end 76. 0-12 the doors swing wide open towards the enemy, spikes and violet light are seen. 12-22 swings in on her strings like a pendulum, open. 22-26 goes over him. H26 the doors slam round him. 26-40 shakes twice. 40-50 opens and he falls out. 50-76 swings home. Against a huge one the doors clap on his shield and spring back.

### Bird
- **kondorath** (The ace of the birds stands and fans small pink sickles.) Becomes a runner, ace, H44, end 84; drop its LATE and its wave in acts.js. 0-14 two beats, up to 2.2 m. 14-30 half a circle on wide wings. 30-44 folds the wings and stoops, claws forward. H44 both claws hit, the wings break open wide behind it, dust as torn ribbons. 44-54 presses him down. 54-60 pushes off. 60-84 glides home, nose first.
- **rondivane** (A swallow that stops at the enemy and flutters backwards; two sickles do the cutting.) Runner, H29, end 72. 0-10 up to 1 m. 10-20 drops to .6 m. 20-29 flies level, rolled 80 degrees, one wing as the blade. H29 the wing goes through him. 29-38 flies on 1.6 m past him and climbs. 38-58 wide curve home, nose first. 58-72 folds. A thin line of air at the wing tip only.

## Smaller changes

### Fish
- **malleor** The hammer lands on the enemy, not before him: burst at the hammer head; kind of fall: down.
- **serrath** The saw passes through him; the second cut 5 frames after the first; path of the saw brighter.
- **carcharion** One short circle or a beat of the tail before the bite; the mouth turned half to the eye; bigger shake of the head.
- **rhincora** The beam comes from the open mouth (raise the head); a stream of stars instead of a white laser; the body follows after it.
- **megalorn** Turned so that the open whirlpool faces the eye at 0.6 to 0.75 s; stops with its teeth at the guard ring.

### Tech
- **medusync** Its rings travel with the ray and are gone by H+6; the arms jerk back at the shot.
- **solenake** The coil stays on the ground, the neck stretches 1.2 m more, light runs up the coil into the bite.
- **lodegar** Blade low into the enemy; discs smaller and only where it cuts.
- **fluxara** The tail hangs and whips, the front lifts; waves 2.5 times as wide and stronger, starting between the lobes and gone by H+6.
- **polarion** The swords stop on the target; the body throws itself forward (hips -.45) and recoils; he calls them back with open arms.

### Bird
- **tytonelle** Tip 2.5; pushes off after the grip; rings smaller.
- **balaenor** Tip 2.7; the beak itself is on the enemy at H.
- **alcyrix** Lower climb, beak forward at 1.2 m on him, rings short; flies level and never lies on its belly.
- **pavorion** The wheel tilted to the eye; seven to nine eyes, 2.5 times as large, leave the feathers one after another; the crest shakes.

### Puppet
- **gantodile** The jaws open so that it is seen; bites and rolls over once with him.
- **umbrelace** Closes like a spear and snaps open at the shot; needles 2.5 times as large on violet threads.
- **kernelith** The weight falls on him from above; its sand or light runs; it swings out on its strings.
- **maestrigon** Strings thicker, they take hold of the enemy and jerk him; both hands pull back at H.

## Second look

Nine decks, 26 December 2026, filmed again by somebody who had not built them: small, huge, nobody, and nine of them on a crowded table. 1 to 10. Below 7 was repaired at once.

- **Starship:** velocyne 9 (snaps its sickles shut on him); hangarde 8 (its fighters fly out, strike and land again); dawnkeel 8 (the whole ship is one gun); bombarque 8 (flies over him and drops three suns; the fire now stands on its foot (was 6)); vigilette 7 (shot through its own ring; the dart is twice as large now (was 6)); corvantis 7 (clear and calm, but a plain ray).
- **Trooper:** meteorn 9 (falls out of the sky onto his fist); skirrow 8 (darts, fires, rolls away); salvard 8 (throws its box); vexillor 8 (its light comes down as a pillar); arcwright 8 (coil by coil, then the arc); bastigon 8 (loads and rears).
- **Norse:** drakhavn 8 (both sails clap, the light rolls out); verdorm 8 (breath, and ice grows under him); vargrim 8 (gallops, bites, drags down); hrafnor 8 (dives beak first, pecks twice); skvaldur 7 (the tail throws one scale; it is small for a second); skaldvegg 7 (slides in, tusks up; the loose white crescents at his shoulders are gone (was 6)).
- **Clockwork:** cuculore 9 (the bird shoots out on its spring); tintamar 9 (the bell bursts open like a flower); tickit 7 (pecks twice, a little timid); clepsamir 7 (a jet of sand and a dial); campanorex 7 (one sees the bell ring; the rings are thin for an ace); pendulux 7 (leaps, and the weight comes down larger (was 6)).
- **Racer:** driftara 8 (drifts in and cuts with the rim); kartouche 8 (turns and burns him with its flames); torquebull 8 (swings round once more and rams); endurion 8 (light runs along the wings; the beams reach from ship to enemy now (was 6)); monopard 8 (a corkscrew that bores on through him (was 6)); quartermane 7 (lifts its nose and drops the bonnet on him; stands still early).
- **Candy:** slicerath 8 (a slice of cake bites, twice); krullor 8 (a saw that saws); macarella 8 (throws its storeys and gets them back); crostaceus 8 (the pie falls open over him); torteron 8 (sharp dark spikes of sugar run to him (was 6)); cupalier 7 (one blade of light; the tower itself moves little).
- **Kitchen:** cheddar 8 (throws its melted coat over him); patty 8 (skims in as a disc and flips); clubossus 8 (lands storey by storey); bun 7 (bites); burger 7 (heavy leap, simple); cheeseburger 7 (slaps with its cheese; from the front one hardly sees the cheese).
- **Pixel:** voxalier 9 (rides past and mows); pinxel 8 (the great claw comes down); gelbit 7 (a chest that chews); tesserax 7 (nine tiles close on him; small); rotorix 7 (talons down; seen from behind it is a thin line); draxelor 7 (one stream of fire, a gap before its mouth).
- **Sports:** hardknock 9 (two jabs, then up); overtime 9 (throws his star like a hammer); kickstar 8 (runs up, kicks, gets the ball back); skyhook 8 (really dunks); holdfast 7 (tackles from above, soft follow through); quickstep 7 (stays low through him now (was 6), but the smallest blow of the team).

## Already right

kickstar, trileon, krullor, clepsamir, rotorix, pinxel, tetranyx, papyrath, khepharon, verdorm, springald, cheddar, burger.
