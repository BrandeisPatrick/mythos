# Norse: iron, oak, fur and ice

**One idea.** Everything alive in the North wears one endless line. Interlace is carved and painted along belts, collars, shields, horns and flanks; it runs over and under, stands
proud by about a centimetre, and never ends. Whoever wears it has made a promise.

**Building rule.** One big quiet body, one mass of fur (or hair, or feathers) in large sculpted locks, one or two pieces of iron that carry the interlace. Nothing else. No rows of spikes, no plates upon plates.
Heavy, slow power: every blow takes its time and lands with its whole weight.

| | Main 60 % | Second 30 % | Accent 10 % |
| --- | --- | --- | --- |
| Colour | ice grey `#33495a` `#668497` `#9db4c4` `#c6d6e0` `#eaf3f7` | dark iron `#161d24` `#2a353f` `#465560`, knots in pale iron `#dbe6ec` | cold light `#8fdcff`, warm fur brown `#94633a` |
| Material | `hair`: fur, coat, feathers, with combed strands | `metal`: forged iron, one soft band of light | `skin` / `stone`: leather and oak; `gem`: ice |

- **Sign of the family:** one round knot in pale iron, a single endless line with seven loops and a point of light in the middle (`knot()`, `brooch()` + `sign()`). Always on a disc of iron, on breast, belt or throat.
- **Eyes:** narrow almonds of cold light in dark sockets (`eye_()`), never round, never with a pupil. People look through a spectacle helm (`helm_()`); no face is shown.
- **Marks of light:** six marks of our own, made of staffs, rings, bows, bars and points. On purpose no arrows, forks, zigzags, hooks or wheels: nothing that is a real rune, and nothing that is used by groups of today.
- **Beast heads** (`beast()`): the carver's profile with almond eye, long lip and a lappet that rolls back. Bands end in them.
- **Effects:** the wheel of interlace in light is the guard of all eight; ribbons of driven snow gather strength; blades of ice rise where a blow lands; breath is a curl of frost. No flashes.
- **Small** (1.6 m): one piece of iron, one trick. **Medium** (2.4 m): two pieces of iron, a full coat. **Boss** (3.5 m and more): the interlace covers a whole flank or the whole armour, and its grooves glow.

## The eight

| | Name | Level | ATK / DEF | Outline | Job |
| --- | --- | --- | --- | --- | --- |
| small | **Skvaldur**, Gossip of the World Tree (squirrel in grey winter coat, tufted ears) | 3 | 1200 / 1900 | a tail larger than the body | throws frozen cones, ranged |
| small | **Hrafnor**, Messenger of the Black Fell (raven) | 4 | 1800 / 1200 | two wings, one beak | dives |
| small | **Ambolt**, Smith below the Mountain (dwarf) | 4 | 1700 / 1800 | anvil on the back, hammer out to the side | one heavy blow |
| medium | **Skjalda**, Keeper of the Chosen (shield maiden, winged helm) | 5 | 2100 / 2200 | round shield, spear, wings on the helm | shield first, then spear |
| medium | **Vargrim**, Breaker of the Ninth Chain (wolf) | 6 | 2500 / 1600 | long and low, ruff and brush | leaps and bites |
| medium | **Attefax**, Stride of Eight Winds (horse with eight legs) | 6 | 2300 / 2000 | eight legs, a mane like a wave | rides the rival down |
| boss | **Hrimgard**, Father of Glaciers (frost giant) | 8 | 3100 / 2400 | shoulders of ice, a tree trunk in iron | strikes the ground |
| boss | **Verdorm**, Ring around the World (serpent) | 8 | 2900 / 2700 | a ring and a neck, two horns like ship's stems | breath from afar |

All eight are new; none of them replaces an older monster.

## Notes

- Fur rows are one piece each: `locks()` melts neighbours together and leaves the tips free. Bodies carry `tile('fur')`, locks `tile('hair')`, oak `bark`; painted iron stays plain.
- `dens(part, k)` gives a part k times as many texture pixels a metre. The kit has no such step, so `norse.py` writes it into a copy of `Monster._textures`; if forge.py changes there, all parts simply get the same share again.
- `m.aim` thins the big smooth parts until the figure has that many triangles.
- Explicit weights cannot be mirrored by the kit (`Geo.mirrored`); `Dense.add` does it here.
- Still weak: on wolf and horse one pixel is about 8 mm (5 is the aim), their long bodies need the surface; the raven's wings cannot fold flat, so he stands with them half raised.
