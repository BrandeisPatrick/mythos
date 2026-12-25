# Hero: the sheet of the deck

One fighter, seven armours. Nobody has seen the face. A spell turns the clasp, light runs along the seams, shells fly in and lock on. When a form is beaten, the shells fall and he fights on. Wholly our own design: no belt, no insect eyes, no antennae, no sign or name of any series.

- **Building rule.** The same adult body (`human.py`), the same head turn, stance, scarf and mask in every form (`body()` in `hero.py`). A form is only what is laid over it: 6 to 11 **large shells**, each on a bone of its own (`ar_*`), so that it can fly in and come off.
  A shell is one `slate()`: a curved plate with a real bevelled edge. All else is paint: white rim, a cut, one line of light along the edge.
- **Three materials.** Suit, scarf and cape (cloth, matt), shells and mask (lacquer), the rim of the clasp (metal). The only light: the glass of the clasp and the two cuts of the eyes.
- **Colours.** Hot magenta `#e6207e` (clasp, scarf, light lines), violet black `#2a2536` (suit), white `#ece8f2` (mask, wraps, boots, rims). Each form has ONE second colour, only on its shells.
- **Sign of the family.** The clasp in the middle of the breast, held by a star of four points, with the emblem of the form; the same emblem in a ring between the shoulder blades (on the final form large on the cape). Six notches in its rim stand for the six other forms.
- **Scarf.** One broad tail to his left, never two: it leaves the back free, and on the base hero it runs into the half cape.
- **Back.** What the player sees most: every form carries one large shell in its colour there (fin, tower, shoulder shell over the spine, open wings, mantle of fire, sun cape).
- **Suit.** Three painted textures: ribs round the waist, quilting on the thighs, a broad weave in two darks on breast and arms.
- **Eyes.** Two long cuts that rise to the temples, magenta, never another shape. Their line runs on round the cowl.
- **Rank.** Base: body, scarf, cape. Form: full armour and one boast. Final: the sun behind him has six blades, each in the shape and colour of one armour; long cape, crown, greatsword.
- **Stance.** Seven forms, seven stances (table). Right foot before, left foot behind and out where he stands: so both table cameras see two legs, the breast and the back.

| Slug | Form | Level | ATK / DEF | Colour | The boast | How he waits | Attack |
| --- | --- | --- | --- | --- | --- | --- | --- |
| masquerin | the hero | 4 | 1600 / 1400 | white, black | cape like a bird of prey | crouched, one hand on the ground | flying kick |
| galerin | swift | 5 | 2300 / 1500 | lime on pine green | two arm blades | the runner before the start, one line from heel to brow | drawn cut |
| murarin | bastion | 6 | 1900 / 2900 | cobalt | the two halves of the gate | square and low, one half already ahead | shield push |
| lancerin (cover) | lance | 6 | 2500 / 1800 | storm violet, steel | the great arm and a cone lance longer than he is tall | leaning into the storm, left fist ahead | lance thrust |
| alarin | wing | 6 | 2400 / 1900 | turquoise on night blue | four wings | hangs in the air, one knee drawn up | dive |
| cinderin | ember, ranged | 5 | 2200 / 1700 | ember on burnt wine red | the great bow, drawn | archer on one knee | arrow of embers |
| aurorin (cover) | final | 8 | 3000 / 2500 | white, gold | the sun of six blades | upright, breast lifted, greatsword low | one cut out of the sun |

**The armour kit (`hero.py`, second round).** Plates that follow the muscles and leave dark joints: `cuirass()`, `belt_()`, `pauldron_()`, `vambrace_()`, `leg_()`, `collar_()`, `helm_()`, `sword()`, `gem_()`. One painter, `plate()`: a narrow bright band a third of the way in, a dark core, one trim line, shade in the form's own dark (`hollow_`).
`ANG` cuts the outlines straight from corner to corner, `LOD` thins the corners for all but the boss. Small head (8 to 8.7 heads tall), shoulders at least 3.5 heads wide, fists nearly a head long. Gems are all of one cut and one light. The bare hero (`masquerin`) wears no armour: he is what remains.

**Clips.** `idle`, `attack`, `defend`, `summon` and one more in every model: **`defeat`** (about 2 s, does not loop, ends in the kneeling pose): a push, the shells let go, sink and lie round him, he kneels with the clasp still lit. It is meant to be played instead of the ashes when a form is beaten;
its last frame shows the bare hero, so the base hero (`masquerin`) can take his place there. `summon` starts with the bare hero as well: a change on the spot needs no cut. Until the game knows `defeat`, it does no harm.
**Shared moves in `hero.py`.** `entrance()`, `defeat()`, `light_up()` (thin lines that grow from the clasp to hands and feet), `turn_clasp()`, `carry()` (brings a shell to a true place, for gates and rings), `guardpose()`, `kneel()`, `ward_()`, `hit_ring()`. No white flash, no flicker: rings that open slowly and shells that ease in.
