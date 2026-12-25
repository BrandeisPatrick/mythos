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

| Slug | Form | Level | ATK / DEF | Colours | State |
| --- | --- | --- | --- | --- | --- |
| lancerin | lance | 6 | 2500 / 1800 | violet, black | **the owner calls it cool: keep** (built with `hero.py`) |
| murarin | bastion | 6 | 1900 / 2900 | cobalt, black | **the owner calls it cool: keep** (built with `hero.py`) |
| aurorin (cover) | final | 8 | 3000 / 2500 | ivory, night blue | new: tall and calm in a long closed coat, a blade longer than he is; dawn in rings of light painted on the cape |
| cinderin (cover) | ember, ranged | 5 | 2200 / 1700 | wine red, old gold | new: a hooded archer in a long coat, a bow taller than he is; embers painted on the hem |
| masquerin | the hero | 4 | 1600 / 1400 | black steel, magenta | the owner's pick (draft A): the cloak bursts open and seven masks fly out; they strike for him and close to a wall before him |
| galerin | swift | 5 | 2300 / 1500 | night violet, mint | new: two fans as wide as he is tall, a pleated skirt to the ankles |
| alarin | wing | 6 | 2400 / 1900 | midnight steel | the owner's pick (draft B): kneels behind his wings, every feather is a sword on a joint of its own |

**What the owner's answers mean for this deck** (`_JUDGE.md`). One bold idea for each hero, a closed outline, a long coat or cape, one huge weapon, a calm stance, two colours. More plates and blades alone did not help: the armoured round of 25 December (commit 98b621d) was "meh".
**Two workshops.** `hero.py` is the first kit and stays as it was. `hero_armour.py` is the second: long coats (`coat_`, `mantle_`), one-piece weapons (`sword`, `hand_`), cloth that unfolds when he changes (`unfold`), and the armour of that round.

**Clips.** `idle`, `attack`, `defend`, `summon` and one more in every model: **`defeat`** (about 2 s, does not loop, ends in the kneeling pose): a push, the shells let go, sink and lie round him, he kneels with the clasp still lit. It is meant to be played instead of the ashes when a form is beaten;
its last frame shows the bare hero, so the base hero (`masquerin`) can take his place there. `summon` starts with the bare hero as well: a change on the spot needs no cut. Until the game knows `defeat`, it does no harm.
**Shared moves in `hero.py`.** `entrance()`, `defeat()`, `light_up()` (thin lines that grow from the clasp to hands and feet), `turn_clasp()`, `carry()` (brings a shell to a true place, for gates and rings), `guardpose()`, `kneel()`, `ward_()`, `hit_ring()`. No white flash, no flicker: rings that open slowly and shells that ease in.
