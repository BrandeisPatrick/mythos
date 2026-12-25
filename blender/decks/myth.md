# Myth, turned Greek

**One idea:** gods, heroes and beasts of Greece as living statues. Each was cut from one block of warm honey marble, broke long ago, and was joined again with gold.

| | |
| --- | --- |
| Building rule | One sculpted body without seams (`Stone` in `myth.py`, or a body from `human.py`), then at most a few pieces of bronze on it. Everything else is painted: veins, joints, friezes, feathers, scales, hair |
| Materials | polished **marble** (`bone`), old **bronze** (`metal`), **leather** straps (`skin`). Eyes glow |
| Colours | honey marble `#f0cf8c` (60 %), dark bronze `#5a3016` (30 %), gold `#e0a92e` (10 %); now and then one olive green thing `#73853a` (a ribbon, two serpents, the leaves on a helm) |
| Sign of the family | a wreath of laurel round one line that winds into a square, gold on dark glaze, on the left and right shoulder (`sign`) |
| Frieze | one painted band at the neck, waist or hem: key pattern, running wave or laurel (`frieze`) |
| Marble | dark and rich below, light above; a few brown veins with a soft cloud on one side; two to five gold joints, 7 mm proud, that run out and never make a net; amber in the hollows, never grey |
| Eyes | inlaid as on old bronzes: amber that glows, a dark slit, a rim of bronze |
| Effects | rings of gold laurel, soft gold arcs, chips of marble with gold. No white, no flash |
| Small | one clear pose, one frieze. **Medium:** a weapon or a second animal. **Boss:** twice the mass, several heads or a giant's height |

## The eight

| Slug | Who | Level, ATK / DEF | Outline and job | Replaces |
| --- | --- | --- | --- | --- |
| hoplyon | Shield of the Temple, repainted | 4, 1700 / 1700 | a wall behind a tower shield | himself |
| petasyr | Runner of the Four Winds, repainted | 4, 1700 / 1200 | a runner on one foot with a ribbon | himself |
| aurippos | Foal of the Spring (Pegasus), new | 4, 1800 / 1200 | a rearing horse, wide wings; quick attacker | zephrax |
| chimaerix | Quarrel of the Mountain (Chimera), new | 5, 2100 / 1900 | lion, goat and serpent in one | sphyrra or gargolet |
| euryssa | Whose Mirror Is Kind (Medusa), new | 5, 2200 / 1700 | woman on a serpent's coil, shield as a mirror; ranged | vipera |
| asterax | Keeper of the Winding House (Minotaur), new | 6, 2500 / 1900 | bull's head, double axe | gorrath |
| brontor | Smith under the Mountain (Cyclops), new | 7, 2700 / 2500 | a giant with a column for a club | solhart |
| cerbaros | Three at the Gate (Cerberus), new | 8, 2900 / 2600 | three heads, serpent tail | the place of anubrax |

**anubrax moves to the Egyptian deck**, made by another session; his files are not touched here. sphyrra wears an Egyptian headcloth and may go with him; gargolet is Gothic and has no place in this deck.
heliandros and the fused boss heliantheon are Greek and stay as they are. The review of all monsters (`_REVIEW.md`) would keep gorrath: he and asterax are the same creature, so the deck needs only one of the two. If gorrath leaves, heliantheon can be fused from asterax and heliandros: the maze and the dawn of its story.

## Notes for the coordinating session

- hoplyon keeps skeleton, moves and shield of light; his mane is one sculpted piece instead of 190 locks, the relief of the shield is painted, his skin is marble. petasyr keeps all his moves; body, hat, wings, staff and cloak are new. The old light blue of his wind is now gold.
- The big `hoplyon.glb` and `petasyr.glb` in git are still the old models (the scripts make the new ones in a minute); the `_web.glb` files are new.
- `myth.py` can sculpt for other decks too: `Stone` (soft forms that melt into one skin, written with openvdb, which comes with Blender), `hairline`, `serpent`, `small_wing`, `Beast` (paws that stay planted), `Statue` (garments of `human.py` that take a brush).
