# Pixel: everything is built of cubes

**One idea.** A picture of pixels in three dimensions. Every monster stands on one grid with one cube of 12 cm, drawn as rows of letters in its script (one letter, one cube); `pixel.py` turns the drawing into a
clean mesh of outer faces and paints it. The rule "round, not sharp" is lifted for this deck: the cube is the idea. Only the outermost edges are rounded, by 11 mm, and light runs round them.

**Building rule**
- At rest all cubes of a monster lie on the same grid, limbs hang straight; only bones turn them. No half cubes, no slopes, no round parts, nothing that is not made of cubes, effects included.
- The body is cut into chunks of a few cubes, each on its own small bone. In `defend` the monster opens like an exploded drawing, every piece still square to the grid, and closes click by click; in `summon` the chunks
  lie scattered and fly together from the feet up.
- Three to six loose cubes hover beside each monster. Their place is prepared in the body (tip of the blade, horns, claw, muzzle): at the blow they fly home and lock in, afterwards they drift off again.

**Surface: pixel art, sixteen fine pixels on each face of a cube**
- Each letter owns five colours from dark and rich to light. Height, light from above and a small difference of its own choose the step for each cube; between two steps the pixels are dithered.
- A light row of pixels along upper outer edges, a dark one in corners, a fine sunken joint between neighbours, a stronger one where two colours meet.
- Tiles for special places: scales, fur, studs, slits, lamps. Pictures in fine pixels (`m.ink`) at head, chest, back and weapon only; the rest stays plain cubes.
- Inside the body (seen only when it falls apart) the cubes are deep blue, here and there one with a lit heart.

**Three materials:** lacquer (cyan, white, accent), dark metal (near black), light (eyes, cores).

**Three colours:** cyan `#35d0f2` with its deep shade `#10508c` (60 %), white `#f7fcff` and near black `#1a2338` (30 %), one accent (10 %).

**Sign of the family:** an open frame with one pixel that has left it and a block in its heart, always on the back, where the player sees it; bosses and knights carry it twice as large.

**Eyes:** blocks of light in the accent colour in a black socket, one white pixel in the upper corner. No other face features glow.

**Sizes:** small ones about 13 cubes high, one or two big forms, a loose cube or four; medium about 22 cubes with weapon or mane; bosses 30 cubes and more, wide, with their own effects.

| Monster | Role | Outline | Job | Accent | Meant to replace |
| --- | --- | --- | --- | --- | --- |
| **gelbit**, Keeper of the Save Point | small, level 3, WATER, 1100 / 1900 | a dome with a crown | wall | pink `#ff4f9a` | cabinox |
| **pinxel**, Low-Tide Raider | small, level 4, EARTH, 1800 / 1200 | low and wide, one huge claw | attacker | orange-yellow `#ffb02e` | tiltaron |
| **rotorix**, Eye above the Level | small, level 4, WIND, 1700 / 1300 | a hovering cross with four rotors | shooter | green `#6dff8a` | galaxira |
| **lupixel**, Runner of the Side-Scroll | medium, level 5, WIND, 2200 / 1500 | a wolf in full stride, long tail | swift attacker | yellow `#ffe04a` | joystrix |
| **tesserax**, Mage of the Last Tile | medium, level 5, DARK, 2100 / 1900 | tall hat, wide robe, ring of tiles | caster | violet `#b06cff` | glitchara |
| **voxalier**, Knight of the Last Continue | medium, level 6, LIGHT, 2500 / 1900 | shield, sword, crest, cape | duelist | red `#ff3b52` | blockard, parryx |
| **cubolossus**, the Walking Fortress | boss, level 7, EARTH, 2700 / 2800 | a giant with fists like houses | bulwark | gold `#ffc53a` | vectorion |
| **draxelor**, the First Boss | boss, level 8, FIRE, 3000 / 2300 | wings, long neck, horns | ace, breath from afar | flame `#ff7a2e` | hiscorion |

The old Arcade and Tech monsters stay in the game until the coordinating session decides.
