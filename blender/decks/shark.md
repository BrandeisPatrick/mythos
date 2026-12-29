# Shark (the Fish deck)

**One idea:** every monster is one species of shark, swimming in the air above the table, and each carries a piece of the sea on its back. The species is always true; one invention from the common
element of the deck, the sunken fleet and the tide, makes it a legend.

**Building rule.** One smooth hull from snout to tail with a real mouth cut into it, a full lower jaw, then only fins, eyes and teeth (`shark.py`). Take the three most telling features of the species and
exaggerate them. The invention is painted, or it is one great shape. Eighteen to forty loose pieces, the boss sixty: rows of teeth, the saw and the frill are one part each.

**Stance.** A tight turn, like a swimmer at the wall: the tail comes round to the flank, breast and face stay with the rival, the head is 15 degrees up, the breast fins lie flat (`style['curve']`, `style['rear']`).
So the shark is short and wide, fills its place on the board, and the table's camera sees face and painted back at once. It uncoils for the strike.
The body bends from the skull to the tail in one travelling wave, `m.swim`; all clips start and end in the same curve.

**Three colours.** Ocean blue `#1f63c4`, moved a little for each species with `palette()`; milk belly `#eef5f6`; coral `#ff6a3a` as the accent: gill slits, iris, tips of the fins, one drop in the sign.
Old gold `#e8b04a` belongs to the sunken fleet (saw, anchor, healed scars). Dark above and light below, as in the real animal, with one clean wavy water line between them.

**Three materials.** Matt shark skin with painted strokes, mottling along the water line and a soft net of water light (`skin`), eyes like glass (`gem`), ivory teeth (`bone`). Water is `fx`.

**Sign of the family.** A ring of tide, open in front, with a wave that curls towards a coral drop: painted on the back before the great fin, where the player's camera looks.
Every member also has five gill slits lined with coral; those of the whale shark burn, and so does the drop in its sign.

**Eyes.** A dark ball with a coral iris and an upright slit, a heavy lid that falls towards the snout, one small light. Only the patient one (whale shark) has round pupils.

**Small, medium, boss.** Small: one trick, slender or flat. Medium: full muscle, big fins, one organ of the species as the weapon. Boss: twice the bulk, a pattern over the whole body, light, larger water.

**Three steps** (28 December): the small ones are a part of the ace or its young, `finnarel` (its fin) and `lamnette` (its pup); then the kinds of shark; then `megalorn`. The small ones wear no sign on the back and hardly any pattern.

**Water.** Soft crescents, rings on the table, a few round drops, a clear wall when it defends. Every shark enters by climbing out of a ring of water.

| Slug | On its back, and its invention |
| --- | --- |
| `finnarel` | nothing: a smooth drop under a fin almost as long as itself. It sinks into the table until only the fin looks out. Its belly is blue, or at the blow one sees a white blot |
| `lamnette` | nothing: a ball with great amber eyes, its first few teeth, and already a little blue light in its throat |
| `serrath` | kelp in three broad saddles, turquoise; its saw is the brass blade of a cutter |
| `shagrune` | no pattern, only scratches; the snout is a drill, one ivory tooth wound in two threads to a point, embers in the groove. It always turns; in the strike it races |
| `gobrilith` | the deep sea with a few lights of its own; its snout is the lantern |
| `malleor` | sunlight on sand; its head is a ship's anchor with gilded flukes, shank and stock, the sign is the ring |
| `threscia` | nothing: the whole shark is one sickle from the snout to the point of the tail, its outer edge ground to a thread of cold light, two arcs of water beside it |
| `carcharion` | breaking surf that runs up the flank; three harpoon scars healed with gold |
| `rhincora` | the night sky, with constellations over the true pattern of bars and spots |
| `megalorn` | nothing but scars; its blue has gone almost black. The teeth run inwards in one spiral, and in the throat turns a slow whirlpool, the only light it carries |

| Slug | Species, telling features | Level, ATK / DEF | Job in play | Meant to replace |
| --- | --- | --- | --- | --- |
| `finnarel` | The fin alone | 4, 1200 / 1500 | dives, comes on as a fin, the fin falls on him like an axe | gobrilith |
| `lamnette` | The pup: round, short, all eyes | 4, 1400 / 1300 | bites and does not let go | carcharion |
| `serrath` | Sawshark: flat saw with long and short teeth by turns, two feelers, two equal fins, saddles | 4, 1800 / 1200 | quick cutter, two slashes | razorfin |
| `shagrune` | Cookiecutter shark: slim dark cigar, burning gills, bites round holes | 3, 900 / 2100 | holds the turning drill before itself; bores through what it strikes | pagurix |
| `gobrilith` | Goblin shark: shovel snout, jaws that shoot forward, rosy skin showing through | 4, 1600 / 1500 | reaches further than it looks | corallance |
| `malleor` | Scalloped hammerhead: notched hammer, eyes at its ends, tall sickle fin | 5, 2200 / 1800 | breaks defences with a blow from above | nerivane |
| `threscia` | Thresher: tail longer than the body, small head, large eyes | 6, 2300 / 2000 | turns once round its own circle, the cut flies on without it | maridelle |
| `carcharion` | Great white: torpedo, ragged water line, black tips under the breast fins, jaws that slide | 6, 2400 / 1800 | plain strength | harborclaw |
| `rhincora` | Whale shark: broad flat head, mouth in front, ridges, chequerboard of stars | 7, 2500 / 2400 | guardian, breathes a stream of water | maelstra |
| `megalorn` | Megalodon: broad blunt head, two rows of teeth, long strong body as in the 2025 reconstruction | 8, 3000 / 2300 | the end of the game | thalgrim, tidewrath |

**The old ones.** They carry brass, robes, lances and lamps, so none can stand beside real sharks as it is.
- *May stay later as true fish, if they lose their gear and are repainted with `shark.py`:* lanternmaw (anglerfish, without lantern, hoses and plates) and corallance (seahorse, without shell and lance).
- *Replace:* razorfin, pagurix, harborclaw, thalgrim, abyssel, maelstra. *Replace, or move to a deck of people:* cyanelle, nerivane, maridelle, tidewrath.

**The owner's taste** (`_JUDGE.md`): whole real animals, one long clean curve, nothing stuck on. Tried and dropped: a wreck as wings, a sail of water as tail, armour on the skull, a wave round the body, a plain big shark with wide jaws, flower-like coral stickers on bright blue, a round gaping mouth on a flat body, a plain thresher with a long tail.
**Picked by the owner from two drafts each** (`shark_drafts.py`): the drill shark and the sickle shark.
`shark.py`: every default is the look the owner called cool; `teeth(sizes=)`, `style['bank']`, `style['face']` and `fin(even=)` are options; the first look is always the default.
