# Shark (the Fish deck)

**One idea:** every monster is one species of shark, swimming in the air above the table. No armour, no gear, no lamps: the animal itself is the design.

**Building rule.** One smooth hull from snout to tail with a real mouth cut into it, then only fins, eyes and teeth (`shark.py`). Take the three most telling features of the species and
exaggerate them. Everything else is painted. Under 45,000 triangles, a boss too. The body bends from the skull to the tail in one travelling wave, `m.swim`; all clips start and end in the same curve.

**Three colours.** Ocean blue `#1f63c4` (ridge `#123f8c`, flank `#5da2ea`), milk belly `#eef5f6`, coral `#ff6a3a` as the only accent: gill slits, rim of the iris, tips of the fins, one drop in the sign.
Dark above and light below, as in the real animal, with one clean wavy water line between them.

**Three materials.** Wet skin (`bone`, which the game lacquers), the matt inside of the mouth (`skin`), eyes like glass (`gem`). Teeth are painted ivory, water is `fx`.

**Sign of the family.** A ring of tide, open in front, with a wave that curls towards a coral drop: painted in white on the back before the great fin, where the player's camera looks.
Every member also has five gill slits lined with coral. The rose of the goblin shark is the one exception in colour, because its blood shows through its skin.

**Eyes.** A dark ball with a coral iris and an upright slit, a heavy lid that falls towards the snout, one small light. Only the two patient ones (whale shark, wobbegong) have round pupils.

**Small, medium, boss.** Small: one trick, slender or flat. Medium: full muscle, big fins, one organ of the species as the weapon. Boss: twice the bulk, a pattern over the whole body, larger water,
and one light: the coral drop in its sign glows (`drop`). Eighteen to thirty loose pieces each: rows of teeth, the saw and the frill are one part each.

**Water.** Soft crescents, rings on the table, a few round drops, a clear wall when it defends. Every shark enters by climbing out of a ring of water.

| Slug | Species, telling features | Level, ATK / DEF | Job in play | Meant to replace |
| --- | --- | --- | --- | --- |
| `serrath` | Sawshark: flat saw with long and short teeth by turns, two feelers, two equal fins, saddles | 4, 1800 / 1200 | quick cutter, two slashes | razorfin |
| `shagrune` | Tasselled wobbegong: flat carpet, fringe of skin around the chin, net pattern | 3, 900 / 2100 | wall that lies in wait | pagurix |
| `gobrilith` | Goblin shark: shovel snout, jaws that shoot forward, rosy skin showing through | 4, 1600 / 1500 | reaches further than it looks | corallance |
| `malleor` | Scalloped hammerhead: notched hammer, eyes at its ends, tall sickle fin | 5, 2200 / 1800 | breaks defences with a blow from above | nerivane |
| `threscia` | Thresher: tail as long as the body, large eyes, short snout | 6, 2300 / 2000 | whip from afar | maridelle |
| `carcharion` | Great white: torpedo, ragged water line, black tips under the breast fins, jaws that slide | 6, 2400 / 1800 | plain strength | harborclaw |
| `rhincora` | Whale shark: broad flat head, mouth in front, ridges, chequerboard of stars | 7, 2500 / 2400 | guardian, breathes a stream of water | maelstra |
| `megalorn` | Megalodon: broad blunt head, two rows of teeth, long strong body as in the 2025 reconstruction | 8, 3000 / 2300 | the end of the game | thalgrim, tidewrath |

**The old ones.** They carry brass, robes, lances and lamps, so none can stand beside real sharks as it is.
- *May stay later as true fish, if they lose their gear and are repainted with `shark.py`:* lanternmaw (anglerfish, without lantern, hoses and plates) and corallance (seahorse, without shell and lance).
- *Replace:* razorfin, pagurix, harborclaw, thalgrim, abyssel, maelstra. *Replace, or move to a deck of people:* cyanelle, nerivane, maridelle, tidewrath.
