# Dragon: dragons, and the warriors who wear them

**One idea.** Every warrior carries one dragon of the deck: its scales as mail, its skull as a casque, its horns, its wing or mane, its element. The boss is that pair grown into one body.

**Building rule.** One skin melted from a few tubes (`beast`), one skull (`head`), one pair of wings (`wing`); scales, belly plates, veins, face plate, keel and sign are painted (`dragon.py`).
No plates modelled on plates. A small dragon has 29 thousand triangles, a medium one about 50, a warrior 39 to 48, a boss 52 to 68, effects included; 39 to 100 loose pieces.

**Colour.** 60 % crimson `#c62a2e` (dark `#4a0a1e`, `#8e1428`, light `#e2483c`), 30 % the colour of the pair, 10 % ivory `#f0cf9e` (belly, teeth) or gold `#ffc04a`.
Ice `#b4e2f4` / `#5f9fd0`, storm jade `#1f9a86` / `#7fe0b4`, stone amber `#e2761e` / `#ffb53e`, mire wine `#6e2a5c` with gold `#f0b83a`, cliff sand `#eebf88`, ember `#e06a1c` / `#ffb23c`.

**Materials.** `skin` for hide and wings, `bone` for horns, claws and lacquered armour, `metal` only for thin trim.

**Sign of the family.** A flame between two horns, painted on both shoulders in the light colour of the pair (`sign`), and once more on the back of every warrior.

**Eyes.** Lit from inside, a dark slit, a dark socket. Warriors: two slanted lights in the dark under the beak of the casque, and the painted eye of the dragon above.

**From above.** The game looks down on the backs: so every dragon has a keel of its own along the spine, and every warrior something that lies on the back (wing, mane, shell).

| Element | Dragon | Warrior | Fused |
| --- | --- | --- | --- |
| Fire | **Cindermaw** (8), rebuilt: obsidian over embers, wings that burn at the rim | **Dravenna** (6), rebuilt: burning cape, folded wing as shield, horn lance | Ashkarion (8), 119,563 -> 69,469 triangles, same look |
| Fire, banner | Oriflam (4) | Embrath (4) | |
| Ice | **Frostvane** (6), repainted: wyvern, frost ferns in the wings | **Rimelda** (5), new: wing cape, bow of ice horns | **Glacendra** (8), new: a dragon with the warrior where its neck was, glaive |
| Storm | **Shenlao** (6), repainted: long coil, cloud mane | **Kaivorn** (5), new: hooded, a long coat of rain, a spear that is a living rain dragon with the blade in its jaws; night blue and white, only a crimson sash | **Kaishenar** (8), new: warrior above, coil of the dragon below |
| Stone | **Quarrix** (3), new: a low, broad winged dragon; the wings open like a cut geode, agate bands and amber | **Geodrun** (5), new: great hammer, crystal shoulders | |
| Stone, cliff | **Scorvane** (3), new: stands upright like a cliff, wings straight up, rock layers in arcs through the skin | | |
| Mire | **Tricoryx** (8), new: three heads, three gestures, all horns swept back, a crest of plates | | |
| Light | Prismyr (4), as it is | | |

Nothing is replaced: repainted monsters keep slug, name, level, ATK and DEF. New ones: Rimelda, Glacendra, Kaivorn, Kaishenar, Geodrun.

**Fusions for the game:** Cindermaw + Dravenna = Ashkarion; Frostvane + Rimelda = Glacendra; Shenlao + Kaivorn = Kaishenar.

**Two looks in one kit.** The first look is the default; the monsters the owner called cool keep it. `duel()` right after the import asks for the second: wedge heads with a hard brow and small slit eyes, swept plates (`scute`), armour for warriors (`regalia`). Used by Tricoryx, Glacendra, Geodrun, Quarrix, Scorvane, Kaivorn. `drake()` builds a whole winged dragon in one call.
