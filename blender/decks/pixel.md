# Pixel: everything is built of cubes

**One idea.** A picture of pixels in three dimensions. Every monster stands on one grid with one cube of 10 cm, drawn as rows of letters in its script (one letter, one cube); `pixel.py` turns the drawing into a
clean mesh of outer faces and paints it. The rule "round, not sharp" is lifted for this deck: the cube is the idea. Only the outermost edges are rounded, by 10 mm, and light runs round them.

**Building rule**
- The fighting pose itself is drawn, bent knees and spread wings included: in the first picture of `idle` every cube lies square on the one grid. Only motion turns them. No half cubes, no slopes, no round parts, nothing that is not made of cubes, effects included.
- The body is cut into chunks of a few cubes, each on its own small bone. In `defend` the monster opens like an exploded drawing, every piece still in line with its limb, and closes click by click; in `summon` the chunks
  lie scattered and fly together from the feet up.
- Three to six loose cubes hover beside each monster. Their place is prepared in the body (tip of the blade, horns, claw, muzzle): at the blow they fly home and lock in, afterwards they drift off again.

**Surface: pixel art, sixteen fine pixels on each face of a cube**
- Each letter owns five colours from dark and rich to light. Height, light from above and a small difference of its own choose the step for each cube; between two steps half cubes are dithered. The picture is laid out so that every cube gets a whole even number of pixels.
- A light row of pixels along upper outer edges, a dark one in corners, a fine sunken joint between neighbours, a stronger one where two colours meet.
- Tiles for special places: scales on the dragon, lamps for lights. Pictures in fine pixels (`m.ink`) at head, chest, back and weapon only; the rest stays plain cubes.
- Inside the body (seen only when it falls apart) the cubes are deep blue, each its own tone.

**Three materials:** smooth enamel (cyan, white, accent), dark metal (near black), light (eyes, cores).

**Three colours:** cyan `#35d0f2` with its deep shade `#10508c` (60 %), white `#f7fcff` and near black `#1a2338` (30 %), one accent (10 %).

**Sign of the family:** an open frame with one pixel that has left it and a block in its heart, always on the back, where the player sees it; bosses and knights carry it twice as large.

**Eyes:** blocks of light in the accent colour in a black socket, one white pixel in the upper corner. No other face features glow.

**Sizes:** small about 16 cubes high, medium about 24 (30 with hat or raised blade), bosses 34 to 38. Small ones are one or two big forms; medium carry a weapon, a mane or a robe; bosses have one unique big form (wings, a keep that hovers in blocks) and one light in the chest.

**Pieces:** the count at the build includes the faces between two chunks inside the body, which nobody sees until it falls apart.

| Monster | Role | Outline | Job | Accent | Meant to replace |
| --- | --- | --- | --- | --- | --- |
| **gelbit**, Keeper of the Save Point | small, level 3, WATER, 1100 / 1900 | **draft winner** a black treasure chest that has learned to eat: teeth of gold light, a tongue of coins | wall; leaps and bites | gold `#ffc84a` | cabinox |
| **pinxel**, Low-Tide Raider | small, level 4, EARTH, 1800 / 1200 | low and wide, one huge claw | attacker | orange `#ff9a1f` | tiltaron |
| **rotorix**, the Bird That Loads Again | wide in the air, level 4, WIND, 1700 / 1300 | **draft winner** a black phoenix that burns from the feathers inward and falls apart into glowing pixels at the tail | dives claws first; wraps itself in its wings; gathers itself out of burning pixels | orange `#ff8a24` | arcade phoenix |
| **lupixel**, Runner of the Side-Scroll | medium, level 5, WIND, 2300 / 1500 | a whole wolf on the prowl, true to life | swift attacker | amber eyes `#ffc23a` | joystrix |
| **tesserax**, Mage of the Last Tile | medium, level 5, DARK, 2100 / 1800 | tall hat, wide robe, ring of tiles | caster | violet `#b06cff` | glitchara |
| **voxalier**, Knight of the Last Continue | tall and long, level 6, LIGHT, 2500 / 1900 | **draft winner** a hooded rider with a scythe on a horse of bones, green fire for heart, mane, tail and hooves | leaps in and reaps; the horse rears behind a wall of fire; rides up out of green flames | green `#3cff7a` | arcade knight |
| **cubolossus**, the Walking Fortress | boss, level 7, EARTH, 2700 / 2700 | a whole war mammoth, tusks as long as its body | bulwark | ivory `#f7efd8` | vectorion |
| **draxelor**, the First Boss | boss, level 8, FIRE, 3000 / 2300 | wings, long neck, horns | ace, breath from afar | flame `#ff7a2e` | hiscorion |

The old Arcade and Tech monsters stay in the game until the coordinating session decides.

**Whole creatures (25 December, after the owner's word in `_JUDGE.md`).** `sculpt()` in `pixel.py` melts round limbs into one body and cuts it into cubes, so that an animal keeps the true shape of its species. `draxelor`, `pinxel` and `tesserax` are liked and stay as they are.
`whole()` closes joints that meet only at an edge and drops stray cubes: use it for thin cloth and feathers.
`settle()` around `burst`/`gather` keeps big pieces from dipping into the floor.
