# Norse: iron, oak, fur and ice

**One idea.** Everything alive in the North wears one endless line. Interlace is carved and painted along belts, collars, shields, horns and flanks; it runs over and under, stands
proud by about a centimetre, and never ends. Whoever wears it has made a promise.

**Beasts of the North, made of the North.** No retelling of known figures: a ship that woke, a stag who carries the winter sky, a walrus who is a shield wall. One smith, who made the iron on all of them.

**Building rule.** One big quiet body, one mass of fur (or hair, or feathers) in large sculpted locks, one or two pieces of iron that carry the interlace. Nothing else. No rows of spikes, no plates upon plates.
Heavy, slow power: every blow takes its time and lands with its whole weight.

| | Main 60 % | Second 30 % | Accent 10 % |
| --- | --- | --- | --- |
| Colour | ice blue `#25486a` `#4d83ab` `#86b7da` `#bcdcf0` `#eef8fd` | dark iron `#161d24` `#2a353f` `#465560`, knots in pale iron `#dbe6ec` | cold light `#8fdcff`, northern light `#3affc0` `#7aa8ff` `#a98bff`, oak brown `#704826`, embers `#ff9a3c` (only the smith) |
| Material | `hair` / `skin`: fur and hide, matt | forged iron: painted and matt, dark where it looks up at the camera, with broad pale lines | `skin` / `stone`: leather and oak; `gem`: ice |

- **Sign of the family:** one round knot in pale iron, a single endless line with seven loops and a point of light in the middle (`knot()`, `brooch()` + `sign()`). Always on a disc of iron, on breast, belt or throat.
- **Eyes:** narrow almonds of cold light in dark sockets (`eye_()`), never round, never with a pupil. People look through a spectacle helm (`helm_()`); no face is shown.
- **Marks of light:** six marks of our own, made of staffs, rings, bows, bars and points. On purpose no arrows, forks, zigzags, hooks or wheels: nothing that is a real rune, and nothing that is used by groups of today.
- **Beast heads** (`beast()`): the carver's profile with almond eye, long lip and a lappet that rolls back. Bands end in them.
- **Effects:** the wheel of interlace in light is the guard of all eight; ribbons of driven snow gather strength; blades of ice rise where a blow lands; breath is a curl of frost. No flashes.
- **Small** (1.6 m): one piece of iron, one trick. **Medium** (2.4 m): two pieces of iron, a full coat. **Boss** (3.5 m and more): the interlace covers a whole flank or the whole armour, and its grooves glow.

## The eight

| | Name | Level | ATK / DEF | What it is | Seen from the table | Job |
| --- | --- | --- | --- | --- | --- | --- |
| small | **Skaldvegg**, the Wall that Sleeps | 3 | 1000 / 2100 | a walrus | nine round shields that overlap | wall |
| small | **Hrafnor**, Messenger of the Black Fell | 4 | 1800 / 1200 | a raven whose feathers are sword blades | two wings of steel with light in the fullers | dives |
| small | **Ambolt**, Smith below the Mountain | 4 | 1700 / 1800 | a dwarf | the sign on the anvil on his back, a hammer still hot | one heavy blow |
| medium | **Steinbjorn**, the Ring that Opens | 5 | 2000 / 2400 | seven standing stones on one iron ring, a shell round a cold light | the light in the open shell, glowing runes | shuts like a wall, flies open and the light strikes |
| medium | **Vargrim**, Breaker of the Ninth Chain | 6 | 2500 / 1600 | a wolf | iron band on the spine, a great ruff | leaps and bites |
| medium | **Himmelhorn**, Who Carries the Winter Sky | 6 | 2400 / 1800 | a stag | curtains of northern light between the tines | light from afar |
| boss | **Drakhavn**, the Ship that Woke | 8 | 3100 / 2500 | a dragon that is a longship | the hull full of northern light, two striped sails | the clear boss |
| boss | **Verdorm**, Ring around the World | 8 | 2900 / 2700 | a serpent | one endless glowing interlace, two coils long | breath from afar |

In reserve, finished in the same style: Skvaldur (squirrel, 3), Skjalda (shield maiden, 5), Attefax (a storm horse: eight legs that dissolve into wind and northern light, a mane like a banner, 6), Hrimgard (frost giant, 8). None of them replaces an older monster.

## Notes

- **The owner's rule (25 December): be one thing, completely.** The second half of the rule came later: one danger of its own as well. So Attefax is now a storm with eight legs (`gait()` and `run()` in his script turn them like a wheel, `RUN` sets pace, flare and tilt for each clip); Steinbjorn is no bear any more but the old ring itself (draft D): each stone turns on its own hinge, its rune is a part of its own; `RUN['open']` and `RUN['rune']` in his script say how far and which, for each clip. The other eight are liked as they are and stay. Fur of the bear: `pelt()` in his script (pointed tufts in two sizes and fine hair, on matt ground).

- Fur rows are one piece each: `locks()` melts neighbours together and leaves the tips free. Bodies carry `tile('fur')`, locks `tile('hair')`, oak `bark`; painted iron stays plain.
- `dens(part, k)` gives a part k times as many texture pixels a metre. The kit has no such step, so `norse.py` writes it into a copy of `Monster._textures`; if forge.py changes there, all parts simply get the same share again.
- `m.aim` thins the big smooth parts until the figure has that many triangles.
- Explicit weights cannot be mirrored by the kit (`Geo.mirrored`); `Dense.add` does it here.
- Still weak: on wolf, bear, dragon and horse one pixel is about 8 mm (5 is the aim), their long bodies need the surface; the raven's wings cannot fold flat, so he stands with them half raised.
