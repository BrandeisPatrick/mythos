# Sports: animals made of sports gear

**One idea:** a glove, a ball, a shoe, a helmet woke up, and it is an animal. No athletes, nobody wears anything: the gear *is* the body, whole, large and correctly made.

## Building rule
1. **One piece of gear is the trunk or the head**, recognisable from above. Every other part comes from the same sport (tees as spikes, rackets as wings).
2. **Legs are socks and bandages**, matt, with two stripes; **feet are cleats**, navy with a white sole and one broad orange collar, never slanted stripes.
3. Painted, never built: grain panels, seams with stitches, dimples, stripes, tread, seats, numbers. Built only: laces, bars, horns, whatever breaks the outline.
4. Low, tense, ready for the whistle. Every one stands as if the next second counts.

## Materials
matt leather and knit (`hide()`) | satin rubber and cloth (`cloth_()`) | one shiny shell or lamp each (`shell_()`)

## Colours
Orange `#f47b20` 60 % (deep `#a8400c`, light `#ffb163`), chalk `#f6efe2` 30 %, ink navy `#1b2440` 10 %. A single foreign colour only where the sport demands it (grass on the pitch, the boss).

## Sign and number
The **Kick-off**: a chalk disc with an ink ring, in it a big ball with its seam under one roof. High on the back or on top. Beside it the **number**: cut corners, chalk with an ink outline, one number each, 1 to 9.

## Eyes
Two slanted floodlight slits in an ink band, always under a rim, a brow pad or a seam (Jabberclaw carries them on stalks).

## Sizes
Small 1.4 to 1.8 m, one piece of gear. Medium 2.2 m, two pieces that belong together. Boss 3.8 m, a whole stadium.

## The eight

| | No. | Monster | Gear, and how the real one is made | Animal | Job | Meant to replace |
| --- | --- | --- | --- | --- | --- | --- |
| small 3 | 1 | **jabberclaw** Jabberclaw, Bell of the First Round | Punch ball of eight panels; one boxing glove: padded mitt, sewn thumb, laced cuff; one punch pad | crab | guard | grappolin |
| small 3 | 2 | **fairquill** Fairquill, Terror of the Back Nine | Golf ball: dimples, moulding seam; tees | hedgehog | thorns | halcyra |
| small 4 | 3 | **volanta** Volanta, Queen of the Long Rally | Shuttlecock: cork with a band, sixteen feathers tied twice; rackets | bird | flyer | volleira |
| small 4 | 4 | **laceron** Laceron, Hound of the Last Lap | Running shoe: sole with tread, toe cap, tongue, laces, heel tab | hound | hunter | kitsune, strikara |
| small 4 | 5 | **bullmitt** Bullmitt, Croak behind the Plate | Baseball mitt: fingers laced together, web, pocket; ball with two curved seams | frog | catcher | boundra |
| medium 5 | 6 | **courtoise** Courtoise, Keeper of the Paint | Basketball: eight panels, black channels, pebbled leather; ring and net | tortoise | wall | slapshot |
| medium 6 | 7 | **blitzhorn** Blitzhorn, Breaker of Lines | Football of four panels with laces; helmet with crown stripe and bars | rhino | charge | clobberack, gridrhino |
| boss 8 | 8 | **stadiodon** Stadiodon, the Home Ground | Stadium: outer arches, rising stands in blocks, roof ring, pitch, floodlights | elephant | fortress | uppercroc, grandslam |
| fusion 8 | 9 | **grandslam** Grandslam, Captain of Champions (rebuilt, same card; type now Dragon) | Trophy cup with two handles; basketball, football, volleyball, baseball, tennis ball; pennants; torch | dragon on two legs, the cup is its trunk | champion | itself |

The boss and the fusion alone may carry gold and one flame.

## Second round: cool, not creepy

The gear is no longer a toy that came alive, it is **armour that grew on a beast**: dark leather body, plates of orange lacquer or stitched leather over it, one trim line, a small head with lit slits under a hard brow. Kit: `Champ`, `wrap()`, `beast4()` in `sports.py`.

- **grandslam** (cover, redesigned from the ground): champion dragon; the cup is his breast, its handles his shoulders, its rim his collar; wings are the banners of every season on golden poles; the light of the final burns in his heart.
- **goalgrim**, Goalgrim, Keeper of the Last Line (cover, new slug, **replaces bullmitt**, same level, ATK, DEF, attribute, type): goalkeeper bear; leg pads like tower shields, blocker, mitt, cage mask, a stick like an axe. The card text is bullmitt's, changed from umpires to strikers.

## Third round: one thing, completely (_JUDGE.md)

The owner kept the new **grandslam**; the bear goalgrim was as "meh" as the frog before him. So no more animals of gear and no orange, white and blue livery. A sport is shown by **one whole athlete** or **one whole animal**. Colours: ivory and midnight navy with a thin golden line and one light, or the natural coat of the animal.

- **helikar**, Helikar, Thrower of the Falling Star (new slug, **replaces goalgrim and bullmitt**, same level, ATK, DEF, attribute; type now Warrior): a tall athlete at the highest tension of the throw, closed helmet without eyes, one mantle, the ball a comet whose tail closes the circle behind him.
- **tigravane**, Tigravane, Roar of the Final (new slug, **replaces blitzhorn**, same values): a real tiger, whole, nothing stuck on. Stands on the four-legged anatomy of `puppy.py`.

## Fourth round: sport as grand things

Every new thing without a face was called cool, so the deck now shows sport as buildings and machines. Orange lacquer, ivory, gold (see the last section); real leather, lacquered wood, steel, turf; one light. No eyes, no limbs.

- **stadiodon**, Stadiodon, the Home Ground (cover, same slug and values, type now Machine): a floating stadium with the outline of a crown. Arcade of light, two tiers of seats, turf, four masts, eight roof petals that close as its guard; the ball of light over the kick-off spot is its shot.
- **blitzhorn**, Blitzhorn, Breaker of Lines (cover, same slug and values, type now Machine, now ranged): a gun with a laced leather chamber, a barrel that opens like a horn, tall wooden wheels; the shot is a comet. The wheels turn exactly as far as it rolls.
- **tigravane** is dropped: a good animal, but it says nothing about sport. Its files stay, it replaces nobody.
- **helikar**, Helikar, Thrower of the Falling Star (cover, redrawn from the ground, same values): no longer a man in a thin suit but a master of the fencing hall, calm, with a closed outline: egg-shaped mask of dark mesh without eyes, quilted ivory jacket, orange lacquered shoulders, long orange coat with the lanes of the track round its hem, cape with the falling star. One huge javelin whose head is the star; he throws it, and it falls back into his hand when he is summoned. Stands on `Folk` of `undead.py`.

The rest of the deck in the same spirit; shared colours and parts are in `sports_things.py`. All are type Machine, names and values as before.

- **volanta**, Volanta, Queen of the Long Rally: a shuttlecock as large as a chapel bell with a turbine of light among its sixteen feathers. Boast: it is the shot; it flies at the enemy itself and loops home.
- **laceron**, Laceron, Hound of the Last Lap: a bobsleigh as a battering ram, a golden spearhead with four wings for a bow, a rocket at the stern. Boast: only the straight line. (The bow must never look like a mouth from ahead.)
- **jabberclaw**, Jabberclaw, Bell of the First Round: a boxing ring with its own great bell under two crossed arches. Boast: it leaps on the enemy, the ropes lash out, the bell strikes; as a guard the ropes take the blow and give it back.
- **fairquill**, Fairquill, Terror of the Back Nine: a siege engine whose beam is one gigantic golf club, the counterweight a dimpled ball. Boast: a single stroke. Now ranged.
- **courtoise**, Courtoise, Keeper of the Paint: a hoop as the gate of a fortress; the glass board is a portcullis that falls as its guard. Boast: nothing passes the paint. Now ranged, the ball flies in a high arc. (One wheel over the board: two looked like eyes.)

For the card picture every shape is rounded: large flat faces need `firm()`, or they are dented beside a narrow bevel.

## The colour of the deck

Orange, like grandslam (`#f47b20`): every large lacquered surface, cloth and roof is a deep warm orange (`#c9561a` to `#e06a1c`, darker in the hollows), with ivory and gold beside it and a warm white light. Navy only as a thin line or a small sign. helikar keeps his ice blue light as the one opposite. Models, poses and clips are those of the fourth round; only the paint changed.

## Fifth round: one real thing and one danger of its own

The owner called seven of nine cool; the plain boxing ring and the plain shuttlecock were not. Out of two drafts each (`draft3/`, `sports_drafts.py`) these won; slugs, titles, level, ATK, DEF as before, new lore.

- **volanta**: the shuttlecock drills. Dark steel, red hot in its grooves, fourteen forged blades for feathers, a flame behind. Drill and blades turn against each other; it bores for half a second in its target, and comes out of the ground nose first.
- **jabberclaw**: a siege crane whose wrecking ball is the spiked ring bell. The cart brakes and the bell flies on by itself; chain, bell, clapper and counterweight are pendulums of their own. As a guard the bell spins on its chain.

## Sixth round: one team

The sheets above are the old nine; they stay on the table until the deck is switched to the draft. The new deck is **one team of eight** in one kit (orange, cream, dark; a number on the back, one crest, one closed helmet with a polished visor). You draft them, put them on the pitch, swap from the bench, and build up to the captain. Shared kit, poses and effects: `team.py`; picture: `team.webp`. Level, ATK and DEF are stand-ins until the draft rule is set. Each has its own outline, also from above at 45 degrees.

| No. | Slug | Position | Outline | Attack | Guard |
| --- | --- | --- | --- | --- | --- |
| 1 | holdfast | Goalkeeper, small | wide and low, two gloves like shields | leaps out and punches | the save |
| 7 | quickstep | Sprinter, small | slender, running blades, long stride, two ribbons | sprint and shoulder | the dodge |
| 9 | kickstar | Striker, small | ball under the sole, hand on the hip | free kick | the ball as a shield |
| 4 | longshot | Batter, small | a huge bat over the shoulder | home run | the bunt |
| 3 | hardknock | Boxer, small | gloves larger than his head, low guard | jab, then uppercut | the cover |
| 8 | farthrow | Quarterback, medium | huge shoulder pads, arm drawn back | long pass | the shoulder as a door |
| 5 | skyhook | Centre, medium | very tall and thin, a ball on the fingertips | dunk | the block |
| 10 | overtime | Captain, ace | largest; crest, half cape, armband, glowing number, cup and star | calls the seven others, then volleys the star | the star as a wall |

Clips: idle, attack, defend, summon (out of the tunnel) and **fall** (down on one knee, the helmet sinks). Every ball of the team is light.
