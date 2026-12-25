# Tech: magnetic machines

**Idea.** Creatures whose parts do not touch. Smooth forms of black glass and white ceramic float a hand's width apart, held by rings of light: no joint, no cable, no screw.
When they strike, the parts are thrown out and snap back. When they come, they lie dark on the floor, the light goes on and they rise. Shared file: `tech.py`.

**Building rule.** Every part is one rounded pebble, cushion or blade. A **gap** lies between any two parts, wide enough to be seen from the table, and in it stands a **ring of light** with a soft waist of light.
A part turns round the middle of its ring, so limbs swing without joints; feet belong to nobody and stay where they stand. What faces a gap is a black dish with a ring of light in it.

| | |
| --- | --- |
| Materials | black glass and white ceramic (`bone`, plain lacquer), lights `glow:#5fe4ff`, thin fields `fx` |
| Colours | black `#15171c` (55), white `#f2f4f7` (35), cyan light `#4fdcf7` (10) |
| Black and white | the trunk and the head are black, what strikes, stands or protects (jaw, paws, shoulders, crest) is white; tips are dipped in the other colour behind one line of light |
| Painted | circuit inlay of three lines with a pad at each end, only at the brow and the back; crackle in the glaze at one end of a white part; the warning mark: two upright blocks, one tall and one half as tall, on a thin line; the lamp of the studio in the glass |
| Sign of the family | two arcs that face each other with a dot held between them, in light, on the back |
| Eyes | two flat slanted lights, flush in the black glass |
| Core | one ball of light in the largest gap of the body; the bigger the machine, the more of it one sees |

**Sizes.** Small: under 20 parts, the core half hidden. Medium: one part flies far away from the body. Boss: no body at all, only the core and what circles it.

**Moves.** `idle` the parts breathe apart and together; `attack` burst and snap; `defend` the parts close ranks, a sphere of field lines; `summon` dark parts, light, rise, snap;
`defeat` (0 = standing, the light goes out, the parts drop and lie): a fifth clip for when a machine falls in battle.

| Slug | Machine | Level, ATK / DEF | Outline | Job |
| --- | --- | --- | --- | --- |
| lodegar | **draft winner** the Riderless Wheel, a saw blade as high as a house | 4, 1800 / 1200, melee | WHEEL: twelve hooked teeth, no axle, a spark in the middle held by lightning | burns out, rolls through the enemy; as a guard it turns its spinning disc to the front |
| medusync | **new** whole deep-sea jellyfish of dark steel, no face | 3, 1100 / 1900 | ribbed bell with a hem of light, twelve long threads, four ruffled arms | opens like a flower and fires from its heart |
| coilopter | **new** gunship on two great fans, no face | 4, 1600 / 1700 | narrow hull, two wide rings, two long coil guns | dives and fires at close range |
| palmagon | **draft winner** the Opening Mine | 4, 1900 / 1000, melee | MINE: fourteen spiked plates hang round a star | rolls up shut and bursts open; shuts to guard; falls to caltrops |
| solenake | **new** serpent of the winding | 3, 1400 / 1300 | one unbroken snake wound as an electric coil round a core of light | light runs up the winding, then it strikes |
| repulsar | **draft winner** Forge of the First Star | 6, 2600 / 2000, melee | UPRIGHT JAWS: two crowns of steel teeth, a star between | opens over the enemy and slams shut |
| fluxara | manta | 5, 2200 / 1900 | broad wing in slices | glides, sends a wave |
| polarion | **draft winner** Axivorn, Dragon of Sixteen Swords | 8, 3000 / 2600, ranged | WINGED DRAGON: every feather is a sword | the swords fly as one volley, stand as a wall, rain down at the summon and fall at the defeat; the ace |
| omnistar | **draft winner** Monadron, the Swallowed Star | 7, 3000 / 2500, ranged | RINGS: three blade rings round a black sun | the rings stand in one line and it gives back all light as one ray |

Meant to replace, once all eight stand: bulwarq, apix, falkrin, voltlynx, ronix, arachnode, kaizuro, nullblade, ignis07, tyrannode. Nothing is removed by this deck.

## Whole machines (25 December, after the owner's word in `_JUDGE.md`)
One thing, completely: no loose floating parts, no face on a machine. `fluxara` stays as it is; the covers `omnistar` and `medusync` set the way for the rest. Dark steel (`steel`, `groove`, `bolts` in `tech.py`, class `Whole`), few ivory panels,
blue light only where the force comes from. Everything older in `tech.py` is unchanged, so that `fluxara` can be built again exactly as it was.
`melted()` in `tech.py` melts round forms into one skin with soft joints (whole animals); `strand()` hangs light between two bones and stretches with both (polarion's arc, repulsar's fists, solenake's core).
`Winner` in `tech.py` builds in the measures of a draft and scales everything by k; `sun`, `spark`, `tight` are its lights (a ball, lightning that stretches between two bones, a line set into steel), `shell` a piece of a thick ball.
