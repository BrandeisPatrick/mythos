# Attacks: the work list

From the review of 26 December 2026: 138 monsters filmed through the real camera against a small enemy, a huge one and nobody (`tools/fights.mjs`), every finding checked by a second reviewer. H is the frame of the blow, 30 frames a second. Take an entry out when it is done and filmed; delete the file when it is empty.

## Shared: the game itself

### 1. The blow meets the body, not the air and not the inside of the shield
Runners stop by a hand-written reach that is larger than their real tip (0.5 to 2.3 m short of a small enemy and of the crest) and go through the guard ring of a huge one. Shots end at half the shield. Measure the foremost point at the hit and stop there: in the body if he falls, on the shield if he holds. A clip's own rings, wreaths and bursts are moved to the same tip. All numbers here are worked out from the code and the films, none was run: film ten monsters against small, huge and nobody before the rest follows.

Where: tools/measure.mjs, inside the attack pose: look.tip = foremost row of the left view between 0.2 and 2 m height, no fx or glow, at least 2 pixels high (nose stays, it needs 45 % of the fullest column and misses lances, horns and beaks). game/world.js fight(): he falls or nobody is there: reach = max(tip*k - 0.1, inside); he holds: reach = max(tip*k + 0.9*shield, inside + 0.8*shield); the same 0.9 in the ratio of m.bend. Shooters: holds long = reach - 0.95*shield - keep, falls long = reach + 0.1 - keep. goal = end - dir*0.9*shield if he holds, his own middle if he falls. Expected tips to check the measuring against: markadder 2.8, ankylord 3.0, domelet 2.7, pipraptor 2.3, tytonelle 2.5, balaenor 2.7, rondivane 2.9, holdfast 1.9, hardknock 1.7, trileon 2.9, aurippos 2.4; carcharion and megalorn: nose.

Helps: all 83 runners, all 55 shooters, most: markadder, malleor, amphorax, selkarth, domelet, pipraptor, tytonelle, balaenor, snaptome, strixaspis, heliantheon, monopard, torquebull

### 2. After the blow it swings through instead of freezing
112 of 138 stand still for about 0.2 s right after the hit, because the time curve is slowest there. Let the clip run on fastest right after the blow and slow down later. The knots, which hold on, keep the old curve.

Where: game/motion.js shown(), last line: return H + L * (grabs ? u ** 1.22 : 1 - (1 - u) ** 1.35). curves() must hand over grabs(card) > 0. game/acts.js LATE gets smaller, since the curve now does part of its work: kondorath .14, pavorion .09, bombarque .05; the entries of kondorath and bombarque go away with their new clips.

Helps: all but the four knots, most: glacendra, stegorin, ankylord, kurohane, quickstep, skaldvegg, ashkarion, malleor

### 3. What flies is seen flying
Many first shots are in the air for only 0.02 to 0.10 s, so the enemy is hit by nothing. Give the flight about 0.24 s of real time before the blow and take the time from the wind up.

Where: game/acts.js new table LEAVES, seconds in the clip at which the first shot leaves: rimelda 1.10, frostvane 1.10, quartowl .97, rhincora 1.30, fluxara 1.03, kickstar 1.25, stylodrax .73, girasolde .95, kohakura 1.12, pavorion 1.28, papyrath 1.23, skvaldur .87, umbrelace 1.00, cinderin 1.23. The rebuilt shooters (cindermaw, blottle, arcanthe, folianix, overtime, chochinra, origamune, tesserax, skirrow, salvard, mantepher and the others) enter the release moment of their new clip. game/motion.js: curves() hands it over as c.R; in shown() for t < H: if (c.R) { const w = 0.24*speed, T = H - w; if (t >= T) return c.R + (H - c.R)*((t - T)/w)**1.1; return shown({ H: c.R, P: Math.min(P, c.R - 0.1), E }, t*c.R/T, speed*c.R/T); }

Helps: rimelda, frostvane, quartowl, rhincora, fluxara, kickstar, stylodrax, girasolde, kohakura, pavorion, papyrath, skvaldur, umbrelace, cinderin, all rebuilt shooters

### 4. Size and rank are felt in the time, and nobody sleeps first
Every blow falls after 0.85 s, whether a bun or a colossus strikes, and against somebody who defends some wait before they even begin. Small ones strike quickly, aces take their time, and the wind up begins with the tap.

Where: game/acts.js beat(card): runners level 1-2 .68, 3-4 .76, 5-6 .88, 7-8 1.00; shooters up to 4 .82, 5-6 .90, 7-8 1.00; knots unchanged. game/world.js fight(): lower limit of speed 1 for aces, else 1.15; time of the run Math.min(hit*0.62, { small: .42, medium: .5, ace: .6 }[m.rank]); wait = def ? Math.max(0, G.guard[0] + 0.1 - info.hit) : 0 (the shield only has to stand at the blow, not to be half over); the defender goes back to idle after Math.max(((G?.seconds ?? 1) - (G ? info.hit + wait - late : 0))/speed - 0.3, 0.2).

Helps: slicerath, krullor, serrath, pinxel, gantodile, crostaceus, hardknock, quickstep, springald, gobrilith, matronyx, all aces

### 5. Eye and runner go home together, nose first
Some are pulled home while they still strike, others stand about at the enemy after they are done, and flyers and racers slide home backwards. One rest for body and camera, then the way home; whoever flies or drives turns towards home for the first half of it.

Where: game/world.js fight(): rest_ = { small: .35, medium: .4, ace: .55 }[m.rank] + (lost ? .15 : 0); after the hit m.mixer.timeScale = clamp((info.seconds - info.hit)/(rest_ + .7), .9, 1.9); walk home after rest_ + .2; camera pause(rest_); home(): go(seat, 1.8), after(0.3, back). Knots keep their long ending. walk(): fade m.bend and m.hug out over 0.45 s with the clip instead of null at once (an ice crown jumped back to the shooter). Racers, starships, birds and whatever acts.js calls hovers yaw towards home for the first half and swing round on their seat.

Helps: too early now: kartouche, quartermane, driftara, torquebull, monopard, pendulux, tickit, too late now: quickstep, hardknock, holdfast, skyhook, catafalco, krullor, crostaceus, voxalier, heliantheon, aurorin, shizuren, gantodile, matronyx, kernelith, rimelda (crown)

### 6. One calm lean and no shaking
The camera leans twice and the second lean arrives after the blow; then the picture shakes. One lean towards the meeting place, at rest when the blow falls, no shake at all. The lean itself stays as it is wanted.

Where: game/world.js fight(), camera block: if (melee) c = lean_(...from_, block(m, A.at.clone().lerp(stand, t ? 0.65 : 0.4))); go(c, 2.2) for everybody; drop the second lean; leave out the angle 0.74 (shooters without an enemy only +-0.56); take out cam.shake in the calm branch, in the returned blow and in walk(), and m.jolt / t.jolt. docs/LESSONS.md: correct the line that says the eye leans in 0.36 s before the blow.

Helps: all 138, most the runners and the shooters without an enemy

### 7. The rival's crest is nearer, faces us and really breaks
Without an enemy the blow goes far away into a small disc seen from the edge, which simply vanishes. Bring it nearer when the row is empty, turn it half to the eye and let it break into pieces that carry its picture.

Where: game/world.js fight(): end for the empty case = field[1 - a[0]].some(Boolean) ? BACK + 1.6 : ROW + 1.8. guard()/crest(): turned half way to the eye, k_ 1.25 for shooters. New crack(): one mesh of 16 pieces cut from the disc with its picture on them, 0.75 s, thrown in the direction of the blow and falling to the floor; only 6 splinters besides. No second effect on top.

Helps: all 138 in the case without an enemy, most the 55 shooters

### 8. Whoever stands in the way fades
Neighbours stand before or right behind the fight and cover the blow or are taken for a part of the attacker.

Where: game/world.js fight(), s.away: test the attacker at stand and at stand + dir*look.body*k, and take the meeting place as high as the enemy; divide the overlap by the smaller picture. Behind him: fade above 0.2 (not the direct neighbour i === 1 unless he stands in the ring or the meeting place). In front of him: fade when the lower edge cuts more than 12 % of him, or when he shares more than 0.12 with a fighter at full width (wings). For shooters add blocks at 1/3 and 2/3 of the way of the shot.

Helps: drakhavn, dravenna, voxalier, megalorn, catafalco, salvard, kondorath, all shooters with a long way

### 9. Head room for leapers
The highest moment of some attacks is cut off at the top of the picture. The lean has to know the highest point of the clip.

Where: tools/measure.mjs: look.high = highest row of the body until the hit (knots: until the end). Seen so far: clubossus 5.93, ashkarion 5.44, arcanthe 5.36, pentavyrn 5.29, hrafnor 4.17, cheeseburger 3.67, balaenor 3.16, alcyrix 2.78, rondivane 2.74, strixaspis 2.58. game/world.js lean_: when high > 1.15*tall, take the point setY(high*k*1.1 + 0.35) into the picture. Measure again after the rebuilds.

Helps: clubossus, ashkarion, arcanthe, pentavyrn, hrafnor, balaenor, alcyrix, skyhook, strixaspis, ankylord, folianix, kondorath

### 10. The soft shadow lies under the body
The shadow stays where the root stands while the clip carries the body metres ahead, so runners and flyers float beside their own shadow.

Where: game/world.js spots(): x and z from m.heart(), size and strength smaller with the height of the heart above its height at rest.

Helps: all runners and flyers, most: hushby, rondivane, kartouche, strixaspis, bun, balaenor, alcyrix

### 11. Only long thin rays are drawn out, rings and lights stay round
When the way is stretched to the target, everything on it is stretched: round waves become eggs and lights are torn off the body.

Where: game/world.js bendable(): a bone counts as a ray only if long > 1.6*k and it is at least 3 times as long as wide across the shot, and never fx_ring, fx_wave, fx_pool, fx_well, fx_pillar; everything else is only moved. game/acts.js FROM (where the way begins): medusync about 1.6, fluxara about 1.8, drakhavn about 3; hangarde and skirrow by their new clips. Remember for all new clips: only bones fx_* and bones beside the root are carried to the target; what leaves the body must be such a bone.

Helps: medusync, fluxara, drakhavn, hangarde, solenake, mantepher, frostvane, rhincora, endurion, corvantis

### 12. The beaten one falls according to the blow, and lands
Everybody is thrown up and back in the same way and dissolves in the air. A blow from above presses him down, one from below throws him up, one from the side sideways, and he touches the ground before he goes.

Where: game/acts.js new table force: down malleor aurippos trileon amanitor catafalco crostaceus kurohane gelbit pinxel skyhook sarakappa meteorn clubossus burger ankylord strixaspis kondorath tesserax foliander salvard; up hardknock tricerion skaldvegg; side glacendra serrath stegorin shizuren voxalier driftara akridos kartouche rondivane velocyne cheeseburger; hold gobrilith carcharion megalorn snaptome markadder regnath slicerath obsequia vargrim amphorax matronyx selkarth; else push. game/world.js hurl()/leave(): push (.9 + .8*might) m, .55 high; down .25 m, squeezed, on the ground after .16 s; up .6 m far and 1.4 high; side turned 50 degrees away from the eye, 1.1 m; hold .18 s at the mouth, then .5 m. 40 % of the tilt within 0.06 s; the clip fall starts only when he lands (about 0.38 s later) and rotation.x goes back to 0 in the last quarter; those without the clip end at -1.35. A little dust at the touch, no second ring and no sparks. Knots: he sinks inside the ring and does not stand up again. docs/LESSONS.md: the line about hurl at 1.3 is outdated.

Helps: all 138 when the enemy falls

### 13. Whoever holds gives way, and the shield answers
A defender who holds stands as if nothing happened. He is pushed back a little and comes back slowly, the shield swells, the attacker rebounds.

Where: game/world.js fight(): push back (0.25 + 0.65*might) * { small: 1.2, medium: 1, ace: .8 }[t.rank] m, quick out, back in .75 s, lean back 2 to 7 degrees; t.shed = -0.18*sin for .3 s (the shield swells); new clang(): one upright ring half turned to the eye at 0.9*shield, no floor ring; the runner rebounds .3*k m; remove the jump t.root.position.copy(B.at). Knots: the enemy is squeezed and throws the coil off at +0.3 s.

Helps: all 138 when the enemy holds, most the runners against huge ones and the four knots

### 14. The short stop shows the hit
The stop begins before anything touches, and a white flash covers it. Stop just after the touch, only the bodies, while what flies flies on. No flash, a thin rim of light on the one who is hit.

Where: game/world.js step(), fight(), dress(): the stop starts .05 s after the touch; during it splinters and vfx run on with wall*0.6; length for runners .03 + .11*might, shooters .02 + .05*might, +.03 if he holds. No uFlash on blows; new uHit: thin rim light in the attacker's colour, out in .25 s.

Helps: all 138

### 15. Strength and direction of the attacker are seen
Every blow throws the same white splinters, sparks and double rings, straight up, whoever strikes. One number for the strength, the direction of the blow for everything that flies, and much less of it.

Where: game/world.js: might = clamp((m.card.atk - 500)/2700, 0, 1), used for pieces, stop, throw and light. sparks() only for the elements spark, bolt, glow, light and fire (8 + 14*might). shatter() once, 10 + 12*might, in the colour of the enemy, on the circle of his guard. ring() only for blows of the kind down and only if the clip brings none of its own, 1.1 + 1.3*might, .5 s. One wave without an enemy. game/vfx.js strike(m, p, dir, force): use dir (today it is not used at all): what flies goes on in the direction when he falls and comes back when he holds; its own material n 26 to 44 by strength.

Helps: all 138

### 16. The right material at the hit
Lightning from the sky for every machine, teal columns of fire for every ghost, brown smoke on marble and wood, and white sickles beside every car do the work that the body should do. The kits' own hit effects must follow the same rule as the game's.

Where: game/vfx.js strike(): bolt never from the sky (drop the line with V(0, 8, 0)), instead small sparks on the metal at the touch; arcwright only its own golden arc. fire: no pointed drops hanging in the air, life .15 to .3 s, half as many for great ones, on the body of the one who is hit. charge() stops when the leap or the shot begins. soul: the column at 40 % height and transparent, none for obsequia, hushby and umbrisse. OWN: shizuren 'ink'; no dust or smoke for Myth and Puppet, chips of their own stone and wood instead. Kits: blender/decks/racer.py blow() (line 1097) without fx_arc and fx_arc2, smoke as torn ribbons; blender/decks/norse.py blow() (line 857) without the ring and with ice blades only where ice strikes; blender/decks/trooper.py puff() from round clouds to torn ribbons; also undead.py ring_() and starship and tech bursts without their second ring.

Helps: Tech deck, Undead deck, Racer deck, Trooper deck, Norse deck, Myth deck, dravenna, ashkarion, cindermaw, meteorn, bastigon, shizuren, arcwright

### 17. Shooters throw their body into the shot
Most shooters stand like a lamp while something leaves them. The game leans every one of them back, into the shot and back again.

Where: game/world.js fight() for !melee, through push()/after() in game/motion.js: push -dir .7 at hit*.3, +dir 1.4 at hit - .24, -dir .8 at the blow; for the tilt Math.max(soft, .75) during the attack, at most .13 rad, except for those that hang (hung). Not for tesserax, origamune and others whose new clip leans by itself: a flag still in acts.js.

Helps: all 55 shooters, most: papyrath, fluxara, endurion, corvantis, girasolde, polarion, vexillor, kickstar, draxelor

### 18. No hop for those who stride, roll, slide or coil
The game adds the same little jump to every runner. Dinosaurs, wagons, horses and coils hop like toys.

Where: game/acts.js: leap(card) instead of only hovers: 0 for Dino, Tech, Racer, quickstep, skaldvegg, vargrim, heliantheon, amphorax, krullor, selkarth, catafalco, gobrilith, matronyx; 0.35 only for real leapers whose clip does not leap itself; game/world.js uses it for the height of the run.

Helps: Dino deck, Tech deck, quickstep, skaldvegg, vargrim, heliantheon, amphorax, krullor, selkarth, catafalco

## New attack clips

### Undead
- **obsequia** (Stands like a statue while a column burns somewhere else; in the strip it cannot be told from foliander.) All beats in frames of the clip, 30 a second; H is the blow. Shooter, H38, end 84. 0-12 lifts the staff high with both hands, the window in it turns and glows. 12-26 turns the staff over, foot forward. 26-30 rams its foot into the floor, the whole body lunges .25 m with it. 28-36 a teal crack runs over the floor to the enemy. H38 six great ribs, higher than he is, rise round HIM (middle on his feet) and close like a hand. 38-46 she twists the staff a quarter and pulls down, the ribs squeeze. 46-58 they sink into the ground. 58-84 home. No column of flame.
- **foliander** (Stands dead with its closed cover to us, the attack happens without it; twin of obsequia.) Shooter, H35, end 81. 0-8 leans back and the cover swings open sideways, half to the eye. 8-20 a line of light runs from the pages over the floor. 20-30 the pages flutter and two huge leaves unfold from the floor left and right of the enemy. H35 they clap shut on him, and in the same picture the book itself claps shut and hops. 35-45 hold. 45-60 the leaves fold flat into the ground. 60-81 home.
- **hushby** (The arms fall at the very moment of the boo and a column of flame does the rest.) Runner, H28, end 66. 0-10 shrinks to .8 and hides its eyes behind its hands. 10-22 floats over. 22-26 dips. H28 the arms shoot up and the sheet flares to 1.7 times its height and 1.9 times its width within 3 frames, mouth wide. 28-36 flutters large. 36-46 goes flat like a balloon that loses its air. 46-66 bobs home. No column, no ring.

### Trooper
- **skirrow** (A fighter that hardly moves, and its shot is five frames long and not seen; same strip as salvard.) Shooter that darts, H31, end 66. 0-10 the tail dips, the engine flares. 10-24 darts 2 m forward, low, banked 60 degrees. 24-28 levels out, muzzle flash at 25. 25-31 three bright tracers 1.4 m long fly one behind the other. H31 first one hits. 31-44 rolls away once, climbing sideways. 44-66 curves home nose first. Start of the shot (FROM) at the new place of the muzzle.
- **salvard** (Twin of skirrow, although it carries a box; the box is never used.) Shooter, H27, end 66. 0-10 the fans tilt, it rises .8 m and the box swings back under it. 10-20 the box swings forward. 20 lets go, the box tumbles once through a high arc. H27 lands corner first on him and bursts open. 27-34 the machine, now lighter, jumps up .5 m and rocks. 48-62 a new box is lowered out of the belly. Box as a bone of its own beside the root, so that it reaches the target.
- **bastigon** (A rail gun that goes off like a candle, with round white clouds.) Shooter, ace, H34, end 78. 0-8 aims. 8-16 digs its feet in. 16-30 the coils light up one after another to the muzzle. 32 a flat star 1.2 m wide at the muzzle and at once a line of light .18 m thick from the muzzle to the target, 6 frames. H34 hit. 32-34 the barrel jumps back .9 m, the hull rears 8 degrees and slides back .5 m, dust as torn ribbons behind the feet. 34-50 stands and smokes thinly. 50-78 the barrel comes out, it rolls back to its place.

### Tech
- **coilopter** (Hangs before the enemy like a boxer and fires needles into the floor.) Runner that passes by, H31, end 72. 0-10 nose down, rotors spin up. 10-22 swoops in a side curve. 22-36 passes 2.5 m before the enemy, side-on, both guns turned on him; six teal tracers from the muzzles to his chest, two at 25, 28 and H31. 36-48 pulls up steeply, bank 60 degrees. 48-72 comes home nose first.

### Starship
- **bombarque** (A bomber that never flies over anybody; three dark specks slide out in front of it.) Becomes a runner, reach about 1, high over the enemy; drop its LATE; model a little larger. H35, end 74. 0-10 climbs to 3 m, bays closed. 10-30 flies level until it is above the enemy, bays open at 24 and glow. Three suns fall at 29, 32 and 35. H35 the first bursts upwards in torn ribbons of fire, 38 the second, 41 the third behind him. 41-55 flies on, banks, the bays are dark now. 55-74 comes home round the side.
- **hangarde** (Its fighters are ten dots large and their rays are torn off by the stretching.) Shooter, ace, H35, end 96. Fighters 2.5 times as large (.7 m). 0-8 the catapult light runs along the deck. 8 and 14 each fighter is thrown off, and the hull dips each time. 14-28 they curve out left and right. 28-35 they dive and cross over him, three short tracers each, under 1.6 m long so that they stay with their fighter. H35 hit. 35-50 they pull up past him. 50-84 they come home round the sides and land one after the other, the hull dips again. 84-96 rest.
- **dawnkeel** (The flagship rolls like the scout and has the thinnest ray of the fleet.) Shooter, ace, H35, end 88. No rolling at all. 0-16 rises heavily .5 m, nose up 8 degrees. 16-30 light runs from the engines along the spine to the needle. 30 the nose sinks to level. 33 one great ray .45 m thick leaves. H35 until 46 it stands on him. Meanwhile the ship is pushed back .6 m, nose up 6 degrees. 46-60 the engines catch it. 60-88 sinks back.
- **vigilette** (Same bank and same ray as its sisters, the broken ring round it does nothing.) Shooter, H31, end 66. 0-10 the dart slides back in its broken ring, like an arrow on a bow. 10-24 the ring spins ever faster and its gap lights up. 24-27 the dart shoots .9 m forward through the ring and spits a dart of light 1.2 m long, 4 to 6 frames in the air. H31 hit. 31-44 the ring runs out, the dart springs back, the ship tips 10 degrees back. 44-66 rest. No bank.
- **velocyne** (An interceptor that stands still and fires the same ray as the others.) Becomes a runner, H31, end 66. 0-8 drops back, the sickle wings open 35 degrees. 8-28 flies a low fast curve. H31 the sickles snap shut across him in passing, two short lines of light at the edges. 31-38 flies on 1.5 m. 38-48 pulls up, bank 70 degrees. 48-66 home nose first. After this only corvantis has bank and ray.

### Candy
- **macarella** (The tower stands and two small discs fly that nobody sees; the tower itself is the best weapon it has.) Shooter, H42, end 76. 0-12 squashes. 12-30 winds up against itself like a whip, the storeys one after another. 30, 33 and 36 the three top storeys shoot off in full size, spinning, slightly tilted (fx copies, the storeys themselves hidden), 12 frames in the air. H42, 45 and 48 they hit. 50-66 they bounce up, sail back and drop, plop, plop, plop, on the tower, which squashes each time.
- **cupalier** (Twin of torteron: a cake that throws a row of spikes out of the ground while it stands.) Shooter, H39, end 84. 0-14 turns its cut slice to the enemy while the tiers rise one by one. 14-30 squashes, the cut opens 25 degrees wider and light grows inside. 30 the light flows out as one flat fan-shaped blade of strawberry and gold, bright core, seen flying to 39. H39 it cuts through him. 39-52 the cake is thrown back .35 m and tips 12 degrees, the cherry jumps. 52-84 wobbles to rest. No shards.

### Shadow
- **origamune** (The pearl glows but never flies, the hit has no cause that can be seen.) Shooter, H37, end 72. 0-12 the neck goes back, the pearl swells and glows. 12-28 a wave of folds runs from the tail to the head. 28 the head strikes the pearl. 28-37 the pearl flies and draws a folded paper ribbon .5 m wide behind it. H37 the ribbon opens into six large red and white paper blades round him. 44-60 the pearl rolls back and the ribbon folds up. 60-72 rest.
- **chochinra** (A small kohakura: several little flames leave a lantern that stands.) Shooter, H33, end 66: it is a bellows. 0-16 folds to 45 % of its height and sucks in air, its light flares. 16-26 trembles. 26-29 springs to 130 %, mouth open. 27-33 ONE ghost flame of 1.1 m flies. H33 it wraps round him. 33-44 the lantern jumps back .5 m and swings on its handle. 44-66 rest.

### Magician
- **blottle** (Dark specks on a dark table; the wave of ink that the monster is made of does nothing.) Shooter, H34, end 72. 0-14 the bottle tips back, the wave draws up to 1.3 of its height with the nib on its crest. 14-26 curls over. 26-34 breaks: a roller of light violet ink with cream foam, 1 m high, runs along the floor. H34 slaps against him and the nib stabs from the crest; splash and a stain. 34-46 the bottle swings back empty. 46-72 the ink is drawn back into the bottle.
- **arcanthe** (A colossal book that lies flat and throws a puff; twin of quartowl.) Shooter, ace, H40, end 78. 0-14 rises and opens upright as a V of 70 degrees, back to us half turned, the chasm between the pages shines. 14-28 two moons of .7 m rise out of it and circle the book. 31-40 they fly left and right round to him. H40 they meet on him as an eclipse with a golden rim, and in the same picture the book snaps shut. 40-44 hold. 44-60 the moons roll back into the pages. 60-78 sinks.
- **folianix** (The bird never leaves its page and its stars are specks.) Shooter, ace, H40, end 78. 0-12 crouches on the atlas. 12-26 beats up 1.4 m above it, wings high, while the stars of the atlas light up and rise with it. 26-32 hangs. 32-36 one sharp beat downwards. 34-46 seven stars of .4 m with golden trails fall slanting from above, H40 the first, the rest at every second frame. 46-62 glides down. 62-78 folds itself onto the page.

### Pixel
- **tesserax** (Nothing flies at all; a ring opens at the enemy while the tiles stay where they are.) Shooter, H39, end 70. 0-14 the nine tiles leave the hand and form three by three before him. 14-26 they slide like a puzzle until the picture is whole and lights up. 28 push of the palm with a step of .5 m, row after row flies, tiles .45 m, 11 frames. H39 they build a wall on the enemy and slam shut on him. 39-42 hold. 42-62 they return and click onto the hand again. 62-70 rest. The flying tiles as fx copies.

### Egypt
- **selkarth** (The tail rolls itself into a ring and the sting ends behind its own claws.) Runner, H30, end 64. 0-8 low, claws wide. 8-16 runs. 16-24 the claws close on him, the tail opens straight up and back, 2.6 m high. 24-30 it whips over the back with a key on every frame, the bulb last, never bent more than 200 degrees in all. H30 the sting is 1 m before the claws at 1.1 m height, in the body. 30-36 the bulb pumps light twice. 36-44 the tail springs up. 44-64 home. No waves on the floor.
- **mantepher** (Has two great blades and never cuts; only thin little rings fly.) Shooter, H42, end 76. 0-14 prays and rears back. 14-30 spreads the arms, within 1.8 m width. 30-34 cuts from left to right, 36-40 from right to left; each cut sends an upright black crescent with a burning gold edge, 1.8 m tall. H42 they cross on him as an X. 40-50 the arms follow through to the floor, the body dips. 50-56 hold low. 56-76 folds up again. The small sun, rings and waves go.

### Norse
- **drakhavn** (Twin of verdorm; its ray begins behind the enemy and the sail hides everything.) Shooter, ace, H44, end 88. 0-16 bow up, the sails fill backwards, away from the eye, light grows in the hull. 16-34 rises on its hind legs. 34-42 the sails clap forward. 36 the northern light rolls out of the open hull as a curtain wave, 3 m wide and 1.2 m high, on to the enemy. H44 it breaks over him. 44-58 the sails swing through, the forelegs land. 58-88 settles like a ship. Way begins at about 3 m.
- **skaldvegg** (Hops like the wolf of its deck, which no walrus does.) Runner, H38, end 82. 0-14 heaves himself up, tusks high. 14-20 throws himself on his belly. 20-38 slides flat like a sled, snow left and right, the shields clatter. H38 the tusks jerk up 35 degrees under the enemy. 38-48 the slide ends in half a turn. 48-62 gets up on his flippers. 62-82 home. No hoop, no crown of ice.
- **vargrim** (Stands upright at the enemy like a post; no wolf in it.) Runner, ace, H36, end 78. 0-10 crouches, breath in the cold. 10-26 two flat strides of a gallop. 26-34 one long level leap, jaws open, the chain behind. H36 bites at chest height. 36-46 drags the head down and 40 degrees sideways, forepaws on him. 46-54 tears loose, rags of snow, the torn chain whips. 54-78 trots home.

### Dragon
- **cindermaw** (Twin of frostvane, with fire that is a row of dots.) Shooter, H38, end 78. 0-16 rears, claws high, the crack in the chest glows, wings up and not sideways. 28-32 slams both claws down. 32-38 a zigzag crack of lava with rising slabs runs to the enemy. H38 slabs and lava break up under him, 1.5 times his height, and the head thrusts forward and roars. 38-50 the body rebounds. 50-66 the slabs cool and sink. 66-78 rest.

### Garden
- **sylvagrand** (Twin of verdantis: something comes out of the ground while the dragon looks on.) Shooter, ace, H42, end 92. 0-16 rears, the rose wings up and back. 16-34 petals come loose and spiral round it. 30-34 one great beat forward and up. 34-42 forty large petals and eight thorns fly as a spiral tunnel 1.4 m wide. H42 neck and jaws are thrown forward and the whirl goes round him twice and tears. 54-70 the petals fall slowly. 70-92 settles. Nothing out of the ground.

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

### Racer
- **kartouche** (Twin of quartermane: drives up and stops nose first.) Runner, H36, end 68. 0-26 the weaving stays, it is his. 26-36 swings to a yaw of 70 degrees so that the broad side leads. H36 the flank slaps him, sparks along the hull. 36-44 shoots on 1.6 m. 44-68 half a circle home, nose first.

### Kitchen
- **cheeseburger** (The whole kitchen shares one jump (decks/diner.py, the attack with 70 frames).) Runner, H29, end 70. 0-10 squashes. 10-22 comes low over the floor, already turning. 22-34 spins on the spot before him, the corners of the cheese fly out to 1.7 of their width and slap him at 25, H29 and 33. 34-44 the cheese wraps itself round the bun again. 44-70 wobbles home. No jump, so burger alone keeps the leap.
- **patty** (The same jump as bun and burger.) Runner, H28, end 68. 0-8 stands up on its edge and spins. 8-28 skims flat over the floor as a hot disc in a side curve, a ribbon of steam behind. H28 the edge hits him. 28-40 ricochets up and flips twice. 40-52 lands grill side down and sizzles. 52-68 slides home.

## Smaller changes

### Dragon
- **dravenna** Push the lance on .3 m after the hit, then pull it out by H+12; fewer flames, so that horse and lance are seen.
- **rimelda** Arrow twice as large with a cold trail; the string arm snaps back, the bow dips; the ice crown stands under the enemy only.
- **frostvane** Breath as one closed cold stream, a wide cone instead of pieces; rises .8 m on two beats; wings within 1.8 m so they do not cover the enemy.
- **glacendra** Glaive .6 m lower for the level sweep, the turn carried 60 degrees further, less turning of the body before the strike.
- **ashkarion** Sword point down and in at rest and at the end; the arc gone by H+4; smaller crack in the floor.

### Magician
- **quartowl** Pages 1.8 times as large, five at once in a fan; the owl hops higher with the throw.
- **markadder** Stop at a reach of 2.8, its own effects .7 m nearer, snaps back by H+6 like a snake.
- **snaptome** Reach about 3.1 so that the jaws of the book close on him; shake him 20 degrees twice.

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

### Undead
- **taperling** Skull 25 degrees less far back, so that face, candle and bite are seen.
- **umbrisse** The drops fall UPWARDS (keys reversed, 1.8 times as large), no column of flame; she swings back after the tilt.
- **catafalco** Two heavy steps with the coffin held in both hands, lifts it and slams it on the enemy; light as torn mist, not a cube; the lid claps shut.

### Garden
- **girasolde** Five seeds of sun, 2.5 times as large, with trails; a small sun opens at the hit.
- **amanitor** The mushrooms at the enemy wear his own red caps, so the cause is seen.
- **nepelikar** Acid as one thick jet with a splash; then a pitcher as high as the enemy closes round him from the ground; the bird gulps.
- **snaptrix** Seed twice as large with a trail; the second trap has a stem out of the ground, bites and shakes, and its own head follows the movement.
- **verdantis** Shoots brighter and larger, running to the enemy one after another from 30 to 42; the head tosses up when the blades break out.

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

### Candy
- **crostaceus** The window is seen in the wind up; falls on after the hit, one bounce, caramel spreads under the tart.
- **slicerath** Crouches earlier; holds longer with him in the jaws and shakes him so that it is seen.
- **torteron** Spikes run row by row to the enemy, the last one under him and 1.6 times as large; second push of the body at H with a roar.

### Clockwork
- **pendulux** The weight swings through and past the enemy instead of stopping on him.
- **tickit** The near wing goes back at the hit so that the beak is seen; pecks higher against huge ones.
- **cuculore** The bird stops at the target, pecks, and is pulled back in.
- **tintamar** The shards stay before the shield and do not go through it.
- **campanorex** The roof lifts so that the bell is seen swinging; the rings start in the belfry, thicker, all landed by H; drop its wave in acts.js, no second kind of ring.

### Pixel
- **gelbit** The lid snaps at .8 m height on enemy or crest and chews so that it is seen; no grey flicker.
- **voxalier** Line of the leap beside the neighbour; the arc of the scythe goes through the enemy; no lilac flash; turns home in a curve.
- **draxelor** The fire flows from the mouth as one stream of cubes, not as single blocks beside it.

### Racer
- **driftara** Its effects on the side of the enemy; the rim touches him in the drift.
- **quartermane** The wheelie comes down with the front on him; the fan opens wide at the hit; rebounds.
- **monopard** Stabs through (y -2.35 at H+8) and jerks out again; no sickles.
- **endurion** Loads first, light along the wings; kicks back .4 m; the beams follow to the body; no sickles.
- **torquebull** Needle at chest height, goes in and is pulled out; no sickles, no cotton clouds.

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

### Starship
- **corvantis** One bank only, then the broadside: both barrels 3 frames apart before H, thicker rays, a kick after each.

### Bird
- **tytonelle** Tip 2.5; pushes off after the grip; rings smaller.
- **balaenor** Tip 2.7; the beak itself is on the enemy at H.
- **alcyrix** Lower climb, beak forward at 1.2 m on him, rings short; flies level and never lies on its belly.
- **pavorion** The wheel tilted to the eye; seven to nine eyes, 2.5 times as large, leave the feathers one after another; the crest shakes.

### Egypt
- **khepsol** The sun rolls and grinds on the enemy, then he pushes it on .4 m.
- **akridos** The sun swings on the side near to us and overhead in a bigger arc; today the pillar hides the strike.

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

### Kitchen
- **bun** The lid claps shut like a mouth on him at H instead of only landing.
- **clubossus** Its storeys part in the air and thud down on him one after another at H, H+3 and H+6.

## Already right

kickstar, trileon, krullor, clepsamir, rotorix, pinxel, tetranyx, papyrath, khepharon, verdorm, springald, cheddar, burger.
