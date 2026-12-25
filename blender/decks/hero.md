# Hero: the sheet of the deck

One fighter, seven armours. Nobody has seen the face. A spell turns the clasp, light runs along the seams, shells fly in and lock on. When a form is beaten, the shells fall and he fights on. Wholly our own design: no belt, no insect eyes, no antennae, no sign or name of any series.

- **Building rule.** The same adult body (`human.py`), the same head turn, stance, scarf and mask in every form (`body()` in `hero.py`). A form is only what is laid over it: 6 to 11 **large shells**, each on a bone of its own (`ar_*`), so that it can fly in and come off.
  A shell is one `slate()`: a curved plate with a real bevelled edge. All else is paint: white rim, a cut, one line of light along the edge.
- **Three materials.** Suit, scarf and cape (cloth, matt), shells and mask (lacquer), the rim of the clasp (metal). The only light: the glass of the clasp and the two cuts of the eyes.
- **Colours.** Hot magenta `#e6207e` (clasp, scarf, light lines), violet black `#2a2536` (suit), white `#ece8f2` (mask, wraps, boots, rims). Each form has ONE second colour, only on its shells.
- **Sign of the family.** The round clasp in the middle of the breast with the emblem of the form; the same emblem in a ring between the shoulder blades (on the final form large on the cape). Six notches in its rim stand for the six other forms.
- **Scarf.** One broad tail to his left, never two: it leaves the back free, and on the base hero it runs into the half cape.
- **Back.** What the player sees most: every form carries one large shell in its colour there (fin, tower, shoulder shell over the spine, open wings, mantle of fire, sun cape).
- **Suit.** Three painted textures: ribs round the waist, quilting on the thighs, a broad weave in two darks on breast and arms.
- **Eyes.** Two long cuts that rise to the temples, magenta, never another shape. Their line runs on round the cowl.
- **Rank.** Base: body, scarf, half cape. Form: one big thing that makes the outline. Final: ring of six real pieces, one of each armour (blade, half gate, lance tip, feather, flame, half his mask), long cape, diadem.
- **Stance.** Right foot before, left foot behind and out: so both table cameras see two legs, the breast and the back squarely.

| Slug | Form | Level | ATK / DEF | Second colour | Outline | Attack | role |
| --- | --- | --- | --- | --- | --- | --- | --- |
| masquerin | the hero | 4 | 1600 / 1400 | white | broad scarf tail, wide half cape | flying kick | small |
| galerin | swift | 5 | 2300 / 1500 | lime `#b4de2e` | forearm and heel blades, back fin, scarf stretched level | drawn cut | form |
| murarin | bastion | 6 | 1900 / 2900 | cobalt `#2f5fe0` | two halves of a gate at the shoulders | shield push | form |
| lancerin | lance | 6 | 2500 / 1800 | violet `#7f55ee` | huge lance out to the side, one heavy shoulder, one solid horn | lance thrust | form |
| alarin | wing | 6 | 2400 / 1900 | turquoise `#1fc3d0` | four hard wings lying open | dive | form |
| cinderin | ember, ranged | 5 | 2200 / 1700 | orange `#f2701c` | great bow, fan and mantle of fire plates | arrow of embers | form |
| aurorin | final | 8 | 3000 / 2500 | gold `#eab13c` | ring of armour pieces, diadem, shoulder blades, long cape | blow that travels on as rings | form |

**Legs.** Two dark plates with a white rim on each thigh and painted folds at groin and knee: they give the long black legs a build.

**Clips.** `idle`, `attack`, `defend`, `summon` and one more in every model: **`defeat`** (about 2 s, does not loop, ends in the kneeling pose): a push, the shells let go, sink and lie round him, he kneels with the clasp still lit. It is meant to be played instead of the ashes when a form is beaten;
its last frame shows the bare hero, so the base hero (`masquerin`) can take his place there. `summon` starts with the bare hero as well: a change on the spot needs no cut. Until the game knows `defeat`, it does no harm.
**Shared moves in `hero.py`.** `entrance()`, `defeat()`, `light_up()` (thin lines that grow from the clasp to hands and feet), `turn_clasp()`, `carry()` (brings a shell to a true place, for gates and rings), `guardpose()`, `kneel()`, `ward_()`, `hit_ring()`. No white flash, no flicker: rings that open slowly and shells that ease in.
