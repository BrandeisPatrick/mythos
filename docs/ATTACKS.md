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

### Trooper
- **skirrow** (A fighter that hardly moves, and its shot is five frames long and not seen; same strip as salvard.) Shooter that darts, H31, end 66. 0-10 the tail dips, the engine flares. 10-24 darts 2 m forward, low, banked 60 degrees. 24-28 levels out, muzzle flash at 25. 25-31 three bright tracers 1.4 m long fly one behind the other. H31 first one hits. 31-44 rolls away once, climbing sideways. 44-66 curves home nose first. Start of the shot (FROM) at the new place of the muzzle.
- **salvard** (Twin of skirrow, although it carries a box; the box is never used.) Shooter, H27, end 66. 0-10 the fans tilt, it rises .8 m and the box swings back under it. 10-20 the box swings forward. 20 lets go, the box tumbles once through a high arc. H27 lands corner first on him and bursts open. 27-34 the machine, now lighter, jumps up .5 m and rocks. 48-62 a new box is lowered out of the belly. Box as a bone of its own beside the root, so that it reaches the target.
- **bastigon** (A rail gun that goes off like a candle, with round white clouds.) Shooter, ace, H34, end 78. 0-8 aims. 8-16 digs its feet in. 16-30 the coils light up one after another to the muzzle. 32 a flat star 1.2 m wide at the muzzle and at once a line of light .18 m thick from the muzzle to the target, 6 frames. H34 hit. 32-34 the barrel jumps back .9 m, the hull rears 8 degrees and slides back .5 m, dust as torn ribbons behind the feet. 34-50 stands and smokes thinly. 50-78 the barrel comes out, it rolls back to its place.

### Tech
- **coilopter** (Hangs before the enemy like a boxer and fires needles into the floor.) Runner that passes by, H31, end 72. 0-10 nose down, rotors spin up. 10-22 swoops in a side curve. 22-36 passes 2.5 m before the enemy, side-on, both guns turned on him; six teal tracers from the muzzles to his chest, two at 25, 28 and H31. 36-48 pulls up steeply, bank 60 degrees. 48-72 comes home nose first.

### Shadow
- **origamune** (The pearl glows but never flies, the hit has no cause that can be seen.) Shooter, H37, end 72. 0-12 the neck goes back, the pearl swells and glows. 12-28 a wave of folds runs from the tail to the head. 28 the head strikes the pearl. 28-37 the pearl flies and draws a folded paper ribbon .5 m wide behind it. H37 the ribbon opens into six large red and white paper blades round him. 44-60 the pearl rolls back and the ribbon folds up. 60-72 rest.
- **chochinra** (A small kohakura: several little flames leave a lantern that stands.) Shooter, H33, end 66: it is a bellows. 0-16 folds to 45 % of its height and sucks in air, its light flares. 16-26 trembles. 26-29 springs to 130 %, mouth open. 27-33 ONE ghost flame of 1.1 m flies. H33 it wraps round him. 33-44 the lantern jumps back .5 m and swings on its handle. 44-66 rest.

### Norse
- **drakhavn** (Twin of verdorm; its ray begins behind the enemy and the sail hides everything.) Shooter, ace, H44, end 88. 0-16 bow up, the sails fill backwards, away from the eye, light grows in the hull. 16-34 rises on its hind legs. 34-42 the sails clap forward. 36 the northern light rolls out of the open hull as a curtain wave, 3 m wide and 1.2 m high, on to the enemy. H44 it breaks over him. 44-58 the sails swing through, the forelegs land. 58-88 settles like a ship. Way begins at about 3 m.
- **skaldvegg** (Hops like the wolf of its deck, which no walrus does.) Runner, H38, end 82. 0-14 heaves himself up, tusks high. 14-20 throws himself on his belly. 20-38 slides flat like a sled, snow left and right, the shields clatter. H38 the tusks jerk up 35 degrees under the enemy. 38-48 the slide ends in half a turn. 48-62 gets up on his flippers. 62-82 home. No hoop, no crown of ice.
- **vargrim** (Stands upright at the enemy like a post; no wolf in it.) Runner, ace, H36, end 78. 0-10 crouches, breath in the cold. 10-26 two flat strides of a gallop. 26-34 one long level leap, jaws open, the chain behind. H36 bites at chest height. 36-46 drags the head down and 40 degrees sideways, forepaws on him. 46-54 tears loose, rags of snow, the torn chain whips. 54-78 trots home.

### Fish
- **gobrilith** (A goblin shark that looks at the sky and bites like carcharion; its own famous jaw is never used.) Runner that stops 1.6 m farther back, H26, end 64. 0-10 head low and level. 10-20 glides in slowly. 20-23 stops dead. 23-26 the jaws shoot out of the face 1.3 m, 1.6 times their size, on a pink arm with white teeth, at chest height. H26 shut. 26-34 they pull him .6 m towards it. 34-44 they slide back in and it shakes its head. 44-64 home.

### Puppet
- **matronyx** (An iron maiden whose doors close on nothing before they reach anybody.) Runner, ace, H26, end 76. 0-12 the doors swing wide open towards the enemy, spikes and violet light are seen. 12-22 swings in on her strings like a pendulum, open. 22-26 goes over him. H26 the doors slam round him. 26-40 shakes twice. 40-50 opens and he falls out. 50-76 swings home. Against a huge one the doors clap on his shield and spring back.

### Myth
- **strixaspis** (Its stone glides along by itself while the owl flutters above it.) Runner, H30, end 78. 0-10 wings up, the claws grip the stone. 10-22 carries it up to 2.2 m with two heavy beats. 22-27 swings forward and lets go at 27. H30 the stone crashes corner first on him, splinters of marble. 30-40 the owl bounces up .5 m. 44-60 lands on the stone and grips it. 60-78 carries it home. No arc.
- **heliantheon** (Twin of aurippos: rears and hops though it is a chariot with a wheel.) Runner, ace, H31, end 82. 0-10 the wheel turns back half a turn, the horses pull at the reins. 10-28 they gallop and the wheel rolls true to the ground, a band of light behind it. H31 drives into him chest-high, the base tips 15 degrees. 31-42 drives on .8 m. 42-56 the wheel spins out. 56-82 home. No wreath, no hop.
- **amphorax** (Stamps on the floor two metres before the enemy.) Runner, H27, end 74. 0-8 the arms are drawn in, a harmless jar. 8-22 glides over on the tips of its arms. 22-27 four arms shoot out 2.6 m, level. H27 they wrap round him. 27-36 pull him to the jar, its mouth nods over him and water gushes out there. 40-54 lets go, the arms spring back. 54-74 home. Against a huge one they wrap round the shield and are thrown off.

### Bird
- **kondorath** (The ace of the birds stands and fans small pink sickles.) Becomes a runner, ace, H44, end 84; drop its LATE and its wave in acts.js. 0-14 two beats, up to 2.2 m. 14-30 half a circle on wide wings. 30-44 folds the wings and stoops, claws forward. H44 both claws hit, the wings break open wide behind it, dust as torn ribbons. 44-54 presses him down. 54-60 pushes off. 60-84 glides home, nose first.
- **rondivane** (A swallow that stops at the enemy and flutters backwards; two sickles do the cutting.) Runner, H29, end 72. 0-10 up to 1 m. 10-20 drops to .6 m. 20-29 flies level, rolled 80 degrees, one wing as the blade. H29 the wing goes through him. 29-38 flies on 1.6 m past him and climbs. 38-58 wide curve home, nose first. 58-72 folds. A thin line of air at the wing tip only.

### Sports
- **skyhook** (A dunker who never dunks: the ball is pushed from the chest.) Runner, H36, end 104. 0-14 two strides, dribbling. 14-26 takes off, knee up, the ball on a straight arm over the head. 26-32 hangs at the top. 32-36 slams it down from above. H36 on the enemy. 36-48 the ball bounces up, he lands astride. 48-60 catches it. 60-104 dribbles home. The crescent of light follows the hand.
- **overtime** (The ace of the team repeats the kick of kickstar with a trophy in its hand.) Shooter, ace, H57, end 124: a hammer throw with the cup. 0-14 lifts it, the seven stars run into it. 14-46 two turns, ever faster, the cup at arm's length, the cape streaming. 48 the star flies out of the cup. H57 hit. 57-72 half a turn on, he stops heavily on one foot. 72-90 lifts the cup. 90-124 rest. No brown dust. Enter 1.60 as its release.

### Dino
- **ankylord** (The same sweep as stegorin, only mirrored, although it carries a club.) Runner, H38, end 82. 0-12 turns his back. 12-26 the hind legs stretch and the club rises to 3 m. 26-32 hangs. 32-38 falls straight down, a key on every frame, the forelegs leave the ground. H38 on the enemy. 38-46 the club bounces .5 m, a crack in the ground, the body jolts. 46-82 turns back and walks home.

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

### Sports
- **holdfast** Gloves at chest height, deeper coil before the push.
- **quickstep** Rebound and two small steps after the ram; the streaks end at the hit; the side step of her defence .3 m instead of .8 m.
- **hardknock** Runs first, then jabs at arm's length at 20 and 23, uppercut at 30; the crescent sits on the fist.

### Myth
- **aurippos** Wings back over the block at 28-32 so that the hooves are seen; one beat of the wings as follow through.
- **stylodrax** Tail above the floor, wings back; the breath one continuous golden stream while the neck sweeps.

### Dino
- **stegorin** The tail swings on through 70 degrees after the hit; the wind up curls the body to the side.
- **domelet** Tip 2.7; rebounds .4 m and shakes its head; dust as torn ribbons.
- **pipraptor** Tip 2.3; the slash lies before the claws, not beside them; lands where the prey stood.
- **tricerion** Comes in level and throws the head up only from H on; kind of fall: up.
- **regnath** Neck lower against small ones; the shake twice as large; the tail stays long and level behind.

### Shadow
- **sarakappa** The game's water rings off for it; its own small wave softer and lower.
- **shizuren** A drawing of the sword that is seen; the crescent level along the blade; ink instead of soot.
- **kurohane** The staff goes on down to the floor by 33 and bounces; no cream ribbon.
- **kohakura** The tails whip at H, not .3 s later.


### Topology
- **torulon** Its rolling is seen: marks on the ring, a spark that turns with it, fewer degrees a second.
- **catenyx** The ring rounder and lower; it really closes round him.
- **trefyrn** Soft curves where the line leaves the body (longer bridge); no step in the line against huge ones; the light starts in time when nobody is there.
- **pentavyrn** The points lean in and close; the head comes down and bites; the star travels along the line while it opens.
- **nodurath** The crowned head rises above the coil and bites at the crush; the rest of the knot tidier; a spark runs on the line.

### Trooper
- **vexillor** The beam goes up brighter, then comes down as one straight pillar through the enemy, or on the shield if he holds.
- **arcwright** The rings climb the coil in the wind up; the arcs jagged and changing; no other lightning.
- **meteorn** The hammer lands on him; the helmet is free in the wind up; engines burn while it drops, legs brace; torn dust.

### Bird
- **tytonelle** Tip 2.5; pushes off after the grip; rings smaller.
- **balaenor** Tip 2.7; the beak itself is on the enemy at H.
- **alcyrix** Lower climb, beak forward at 1.2 m on him, rings short; flies level and never lies on its belly.
- **pavorion** The wheel tilted to the eye; seven to nine eyes, 2.5 times as large, leave the feathers one after another; the crest shakes.

### Norse
- **skvaldur** Cone 2.5 times as large with a trail; the whole body hops and the tail whips; ice only as splinters.
- **hrafnor** Dives beak first with half folded wings; no hoop, no crown of ice, black feathers instead.

### Puppet
- **gantodile** The jaws open so that it is seen; bites and rolls over once with him.
- **umbrelace** Closes like a spear and snaps open at the shot; needles 2.5 times as large on violet threads.
- **kernelith** The weight falls on him from above; its sand or light runs; it swings out on its strings.
- **maestrigon** Strings thicker, they take hold of the enemy and jerk him; both hands pull back at H.

### Hero
- **masquerin** Masks and blades 1.6 times as large and on the enemy at H; today they still hang before him at 0.90 to 1.20 s.
- **galerin** The gust as one wide crescent from the fan; a second half turn of the body after the cut.
- **cinderin** Fire arrow twice as large with a trail of flame; string arm snaps back, bow recoils, the cloak blows.
- **murarin** The shield hits him flat at chest height (today above him) and he steps through.
- **lancerin** Lance lower: through the chest instead of over the head; then pulls it out.
- **aurorin** The arc lies on the way of the blade and is gone by H+4; the sword lands on him and is lifted again.

## Already right

kickstar, trileon, krullor, clepsamir, rotorix, pinxel, tetranyx, papyrath, khepharon, verdorm, springald, cheddar, burger.
