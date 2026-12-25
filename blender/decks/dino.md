# Dino: the field guide

**One idea.** Every monster is one real species, as a good naturalist would paint it from life. No gear, no armour, no gods: size, teeth, horn, and a coat that belongs to a country.

**Building rule.** One unbroken skin over the whole animal (`Body` and `skin` in `dino.py`: smooth volumes that flow into each other, finer quads at head and feet), a separate lower jaw,
two wet eyes, teeth, claws, and at most one great display form: dome, frill, crest, plates, sail. Everything else is painted with `Hide`.

**Three materials.** `skin` (hide, soft) · `bone` (horn, claws, teeth: lacquered, dark at the root, pale at the worn point) · `gem` (only the eyes: wet).

**Three colours.** 60 % chestnut `#8d4f2a` between bark `#532611` and tawny `#bd7f47` · 30 % sand `#e6c691` to cream `#f6e6c3` on throat, belly and the inner side of the legs · 10 % display brick `#a8321c` with ochre `#e09a35`, only on the display form. Lines and patterns are umber `#2c150c`.

**Sign of the family.** The *mask*: a dark stripe from the nostril through the eye to the neck, with a cream line under it (`Hide.mask`). And the last hand's breadth of every tail is ringed.

**The eye.** Amber to orange, a dark rim, a vertical slit, one large wet light and a small one; set in a swollen lid with an almond opening, always under a brow. It blinks with a real lid.

**Skin.** Pebbles that do not overlap over back and flank; larger low cones in rows along the spine (known from Triceratops, Carnotaurus, hadrosaurs); broad folds on throat and belly; dark back, light belly (countershading, known from Psittacosaurus and Borealopelta). Feathers only where science sees them: the raptor.

**Movement.** Nothing glides. Before a step the weight shifts; the heel leaves first, the toes hang, the sole lands flat and the body sinks after it. Tails follow on springs. Effects are only dust at the feet and one soft crescent of air at the blow.

| Size | How it differs |
| --- | --- |
| small | 2 to 3.5 m long, large head and eyes, quick steps, under 50,000 triangles |
| medium | 4 to 5 m, on four legs or heavy, up to 50,000 |
| boss | about 6 m, small eyes, deep skull, slow; up to 70,000 |

## The eight

| Slug | Species | Outline | Its one bold pattern | Job | Replaces |
| --- | --- | --- | --- | --- | --- |
| `stegorin` 3 | Stegosaurus stenops | arched back, plates, tail spikes | rising suns on the plates | wall that hits with the tail | itself, repainted |
| `domelet` 4 | Pachycephalosaurus | upright biped with a dome | fawn dapples, ringed dome | ram | itself |
| `pipraptor` 4 | Velociraptor | feathered runner, arm wings, tail fan | hawk barring | quick strike | itself, and `karnoth` |
| `ankylord` 5 | Ankylosaurus | low, broad, club | giraffe net between the bone buttons | fortress | itself, and `tarrok` |
| `lyrhadon` 6 | Parasaurolophus walkeri | long curved crest | okapi bars on the haunches, banded crest | ranged: its call | `cornuphon`, `pterastorm` (no dinosaur) |
| `tricerion` 7 | Triceratops horridus | frill and three horns | two false eyes on the frill | charge | itself |
| `regnath` 7 | Tyrannosaurus rex | deep skull, tiny arms | tiger stripes | bite | `karnarok` |
| `spinarok` 8 | Spinosaurus aegyptiacus | sail, crocodile snout, oar tail | burning bands on the sail | river tyrant | itself |

Slug, name, level, ATK and DEF of the reworked ones are unchanged. `karnarok` is a fusion card: if `regnath` takes its place, the coordinating session decides which pair makes it.
