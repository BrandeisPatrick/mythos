# The ladder (newest, wins over everything below; story: docs/STORIES.md)

Every dragon is **one endless line**, and its loops are its rank. All seven come from `blender/decks/line.py`; the monster files only name the curve and the size of head and line.

| Loops | Dragon | Curve | Level | Head |
|---|---|---|---|---|
| 1 | torulon | ring | 3 | young, stubs of horns |
| 1 | strophane | ring drawn flat, with half a twist: one side only | 3 | young |
| 2 | catenyx | two linked rings, running opposite ways | 4 | short horns, first collar |
| 3 | trefyrn | trefoil | 5 | grown horns |
| 4 | tetranyx (new) | the figure-eight knot, in the form with four equal loops | 6 | long horns |
| 5 | pentavyrn (new) | star knot | 7 | three horns |
| 7 | nodurath | great braid, 14 crossings, the loops rise like petals round a light | 8 | crown of four, open jaws, high neck |

Outside white, inside violet, the seam of light between them. Clips: `idle` and `stance` (the line runs on through its loops for ever: it moves by whole squares of its net, so the round closes unseen), `attack` (a wave of light runs round, each loop pulls
tight, the head shoots out), `defend`, `summon` (a thread draws the figure and closes), `tie` / `untie`, `defeat`. Picture: `topology_ladder.webp`.

**Until the deck is switched over** the five rebuilt dragons wait in `assets/monsters/_topology/<slug>/` (the packer passes over names with `_`), and the two new ones stand in `tools/rest.txt`. To switch: move the five folders over the old ones, take the two
new names out of rest.txt and put bitorvane, sellaphyr and ampulvora in. A build from Blender writes to `assets/monsters/<slug>/` as always; `--try` writes to `build/line/`.

---

# Topology

**One idea:** a dragon whose body *is* one famous shape of mathematics, computed from its formula, not modelled after a picture.

**Building rule.** One shape, one head, one pair of fins, one tail or blade. No plates, no spikes. Whatever else there is to see is painted along the two directions
of the surface (`u`, `v` are the part's own coordinates). Every one of them flies.

**Colours.** 60 % violet black `#2a1f4f` (from `#150d2e` in the depth to `#4d3a99` at the bank), 30 % white `#f6f3ff` with lilac `#b3a4ec` at its rim, 10 % electric mint `#3dffc0`.

**Materials.** `bone` = lacquer (bodies, heads, horns), `skin` = soft (fins, ears, sails), `glow` (eyes only).

**Painted surface.** The white stream winds round the shape, so the eye follows the formula; the share of white differs (torulon mostly white, trefyrn half, nodurath mostly violet). A bold net of two families of
lines (22 mm small, 40 mm boss), full near the head and faint elsewhere. Lit nodes only along the mint bank of the stream, growing towards the head.

**The mark of the family:** a circle, a point at rest in it, two lines of the net that cross there and bend away. Mint, on the forehead of every member, where the player looks from above.

**Two heads.** bitorvane, sellaphyr, strophane and torulon keep the first head and their first look: the owner likes them as they are (`put_head` without `wears`, the default). The others have
**the new head** (`wears=`, chosen by the owner for nodurath and trefyrn; `keen=True` adds longer eyes and a stronger jaw for ampulvora and catenyx): a slim wedge skull like a helm, about 1.2 long at k = 1: hard brow, below it the face in black shade, one row of teeth of three sizes along a hard jaw edge, closed at rest and wide open in the blow,
dark wine red inside. Blade horns and two cheek blades sweep back; no ears, no pink, no round snout. **Eyes:** lit slits of mint without a pupil, 13 percent of the head, black round them. One lozenge of light on the brow.
Helm white (trefyrn, nodurath) or violet (catenyx, ampulvora). Another version of the liked four with the new head lies in commit 624fafc5, for comparison only.

**Second layer:** three overlapping white plates over the back of the neck (`lames`), each ending in a point; matt scales on the dark side of the chest. **Light in the lines:** the bank of the stream is a thin inlay that is really lit (`seam`).

**Ranks.** Small: shorter snout; a body of 2 m, about 27,000 to 34,000 triangles. Medium: mostly a white helm; 3 m, 35,000 to 39,000. Boss: broad head, a second, wide pair of horns, one big thing of its own
(nodurath the ball of light in its heart, open to both players, ampulvora the rings of light where the bottle goes through itself); 39,000 to 50,000. All of them under 40 loose pieces.

**On the head:** new head: only swept horns, nothing on top (nodurath a crown of four). First head: torulon horns closed to a ring, sellaphyr a saddle for a collar, bitorvane a crest with two holes, strophane a ribbon with half a twist.

**On the table.** Both players look down at 58 degrees, so the rings and knots lie back and only neck and head rise from them.

**Movement.** The body glides through itself along its own curve: gently in `idle`, by its whole length in `attack`. Effects are rings and drawn curves of light that open and fade; no flash.

| Monster | Shape | Level | ATK / DEF | Its job |
| --- | --- | --- | --- | --- |
| torulon | Torus: a ring that holds its own tail | 3 | 1200 / 2000 | wall that rolls |
| catenyx | Hopf link: two rings, each through the other | 4 | 1700 / 1400 | pair, hard to part |
| sellaphyr | Enneper's minimal surface as wings | 4 | 1800 / 1200 | fast flyer |
| bitorvane | Surface of genus two round a lemniscate | 5 | 2000 / 2500 | shield with two holes |
| strophane | Moebius band: one side, one edge | 5 | 2200 / 1700 | turns things over |
| trefyrn | Trefoil knot, slim and upright; its loops are scythes, in the blow it rolls like a saw | 6 | 2400 / 1900 | striker |
| ampulvora | Klein bottle, huge and clear, the dragon a shadow inside; he strikes out of its foot | 7 | 2600 / 2800 | boss, devours |
| nodurath | Figure-eight knot, the great knot | 8 | 3100 / 2400 | boss, striker |

**Glass without transparency** (ampulvora): two shells of the kind `glow` whose faces look inwards, so that only the far wall is drawn: the inner one dark violet, the outer one 2.6 cm larger and bright, seen only as a rim. The dragon stands before the far wall and nothing has to be sorted. `tools/sheet.mjs` draws an ink shell round such parts and shows them black; look at them in the game itself (`tools/qa.mjs only=ampulvora`).

Cover monsters: nodurath and trefyrn. All are new; none replaces an older monster.

## How it is built (`topology.py`)

- `Way`: a curve with frames; `sweep`: the skin round it, `sheet`: any surface x(u, v). Own coordinates of a part are the two directions of its surface, so the brush paints along the formula.
- `spine` and `lay_spine`: a row of bones on the curve; a clip says where on the curve every bone lies, so the body can run through its own knot.
- `cut` and `unwrap`: a body that crosses itself brings its own cut for the texture. The unwrapping of the kit goes by the direction of the faces and laid the strands of a knot on top of each other.
- `skin`, `lay`, `net`, `beads`, `mark`: the painters. `head_parts`: one head in three sizes. Shapes stay exact; only where neck or tail grow out are they rounded (`bends`).
