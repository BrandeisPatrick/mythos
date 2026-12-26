# Myth, turned Greek: living marble beasts

**One idea:** beasts carved from white marble and pieces of Greek building, broken long ago, joined again with gold, and alive. Creature first, Greek element second: columns, gables, a round temple, a painted jar, a shield.
No retelling of the known heroes and no people.

| | |
| --- | --- |
| Building rule | One sculpted body without seams (`Stone` in `myth.py`) and one piece of Greek building or craft that has become part of the animal. All detail is painted |
| Materials | matt **white marble** (`stone`), old **olive bronze** and glaze (`metal`, once `gem`), **gold** |
| Colours | warm white `#f4eee8`, in the shade violet `#bfb0cc`, never brown (60 %); olive `#47522a` (30 %); gold `#e0a92e` (10 %): joints, trims, claws. One exception: cerbaros is black marble (night blue `#15172a`) |
| Broken and mended | two or three broad joints of gold right through a large form (`joint`), and one piece that was made again in gold (`chip`: an ear, a corner, a roof tile) |
| Sign of the family | the head of an Ionic column: slab, two scrolls, fluted neck, olive with gold lines, freestanding (`sign`, `capital_on`). On the shoulders; larger on axe or wing. **Never** a wreath, a ring, a whirl, a cross or a lone square meander as an emblem, and no meander inside a ring: that comes close to emblems of extremist parties |
| Frieze | one painted band, key pattern (only as a plain border along an edge), running wave, laurel or tongues (`frieze`), at neck, waist, wrist or cornice |
| Eyes | inlaid amber that glows, a dark slit, a rim of bronze |
| Effects | rings of gold laurel, soft gold arcs, chips of marble. No white, no flash |
| Rank | small: animal and one object. Medium: a second animal, several heads or a weapon. Boss: a whole temple |

## The eight

| Slug | Creature and element | Level, ATK / DEF | Outline and job | Could replace |
| --- | --- | --- | --- | --- |
| tholodon | a marble column that is a snake: below still a fluted column with light in its seams, above it unwinds and strikes from under its own capital; it shuts to a plain column when it defends | 3, 1000 / 2100 | a wall | sphyrra |
| strixaspis | owl whose face is a shield, on an Ionic capital | 4, 1600 / 1500 | a disc with a crest; swoops | gargolet |
| aurippos | a winged horse that breaks out of a raw block of marble: in front it leaps, behind it is still uncut stone, a seam of gold between | 4, 1800 / 1200 | wide wings; quick attacker | zephrax |
| amphorax | octopus in a painted amphora, turned over; the potter's eyes are its eyes | 5, 2100 / 2200 | a jar on eight arms | vipera |
| trileon | lion of three broken statues: marble, column drum, olive bronze | 5, 2200 / 2000 | a mane and a drum; leaps | hoplyon |
| asterax | the labyrinth itself: three square walls of marble round a shaft of light, two huge bronze horns out of its sides; the walls rise, the horns gore | 6, 2500 / 1900 | wide horns, wide axe | gorrath |
| cerbaros | a gate of black bronze with fire behind it, three hounds' heads burst out of it; the torn leaves slam shut when it defends | 6, 2400 / 2100 | three heads | petasyr |
| stylodrax | **boss**: dragon with fluted columns for neck and tail, a capital under the head, wings like temple gables, a laurel crown | 8, 3000 / 2600 | two gables; ranged | solhart |

## Notes for the coordinating session

- "Could replace" only proposes; nothing was removed or changed: hoplyon, petasyr and all other old ones are as they were. **anubrax moves to the Egyptian deck**; his files were not touched. sphyrra wears an Egyptian headcloth and may go with him.
- heliantheon is rebuilt in this manner under its old slug, name and values (fusion, level 8, 2600 / 3200): four marble horses grow as one body out of the hub of a sun wheel with ten columns for spokes, over a stone sea. Its kind is now Beast.
- `myth.py` can serve other decks: `Stone` (soft forms melt into one skin; written with openvdb, which comes with Blender), `wing_sheet` and `quills`, `column` and `flutes`, `hairline`, `serpent`, `Beast` (paws that stay planted), `Statue` (garments of `human.py` that take a brush).
- New parts in `myth.py`, all optional, nothing old changed: `slit` (narrow lit eye), `war_skull`, `war_mouth`, `fangs` (open jaw, one row of teeth), `talons`; `armour`, `blade`, `war_helm`, `gem` were tried and are not in use.
