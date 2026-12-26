# Dino: the field guide

**One idea.** Every monster is one real species, as a good naturalist would paint it from life, in body and gait. No gear, no armour.
**One invention: amber.** The great display form of each (plates, dome, crest, frill, sail, club) is not horn but old resin, and in it something has been caught for a hundred million years: a fern, a sea shell, a beetle, dragonflies, a shoal, the teeth of rivals. Nothing else on the animal is invented.

**Building rule.** One unbroken skin over the whole animal (`Body` and `skin` in `dino.py`: smooth volumes that flow into each other, finer quads at head and feet), a separate lower jaw,
two wet eyes, teeth, claws, and at most one great display form: dome, frill, crest, plates, sail. Everything else is painted with `Hide`.

**Three materials.** `skin` (hide, soft) · `bone` (horn, claws, teeth: lacquered, dark at the root, pale at the worn point) · `gem` (the eyes, wet, and the amber: `amber()` in `dino.py`).

**Three colours.** 60 % the coat, one earthy back colour that belongs to this animal alone (`coat()`), darkest along the spine and towards the feet · 30 % sand `#e6c691` to cream `#f6e6c3` on throat, belly and the inner side of the legs · 10 % amber from `#5e1e06` at the rim to `#ffd772` in the heart, with brick `#a8321c` as its edge, only on the display form. Lines and patterns are umber.

**Sign of the family.** The *mask*: a dark stripe from the nostril through the eye to the neck, with a cream line under it (`Hide.mask`). And the last hand's breadth of every tail is ringed.

**The eye.** Amber to orange, a dark rim, a vertical slit, one large wet light and a small one; set in a swollen lid with an almond opening, always under a brow. It blinks with a real lid.

**Skin.** Pebbles that do not overlap over back and flank; larger low cones in rows along the spine (known from Triceratops, Carnotaurus, hadrosaurs); broad folds on throat and belly; dark back, light belly (countershading, known from Psittacosaurus and Borealopelta). Feathers only where science sees them: the raptor.

**Movement.** Nothing glides. Before a step the weight shifts; the heel leaves first, the toes hang, the sole lands flat and the body sinks after it. Tails follow on springs. Effects are only dust at the feet and one soft crescent of air at the blow.

| Size | How it differs |
| --- | --- |
| small | 2 to 4 m long, large head and eyes, quick steps, 36,000 to 38,000 triangles |
| medium | about 5 m, on four legs, one weapon of nature, up to 42,000 |
| boss | about 6 m, deep skull, slow, up to 60,000 for the fusion |

**Told apart from behind.** Seen from the table each has a back of its own: `stegorin` dark slate, `domelet` sand, `pipraptor` golden ochre, `ankylord` dark cocoa under pale buttons, `lyrhadon` moss, `tricerion` red-brown with a frill of pale amber,
`regnath` near-black with an ember-red crest, `spinarok` rust with a pale sail, `karnarok` ash grey with the orange ridge.

## The eight

| Slug | Species | Outline | Pattern of the coat | In the amber | Job | Replaces |
| --- | --- | --- | --- | --- | --- | --- |
| `stegorin` 3 | Stegosaurus stenops | arched back, plates, four spikes | rows of low cones, barred legs | plates: a frond of fern in each | wall that hits with the tail | itself |
| `domelet` 4 | Pachycephalosaurus | upright biped with a dome | fawn dapples | dome: a coiled sea shell, seen from above | ram | itself |
| `pipraptor` 4 | Velociraptor | feathered runner, wings, tail fan | hawk barring | great claws, quills, a drop on every tail feather | leap | itself, `karnoth` |
| `ankylord` 5 | Ankylosaurus | low, broad, flank spikes | giraffe net between bone buttons | tail club: a beetle | fortress | itself, `tarrok` |
| `lyrhadon` 6 | Parasaurolophus walkeri | long curved horn | okapi bars on haunch and arm | horn: dragonflies | ranged: its call | `cornuphon`, `pterastorm` |
| `tricerion` 7 | Triceratops horridus | frill laid back, three horns | dark back, low cones | frill: stained panes round two false eyes, on both faces | charge | itself |
| `regnath` 7 | Tyrannosaurus rex | huge skull, crest, tail held high | five black tiger stripes | crest: the teeth of his rivals; his scars healed in light | bite | stands beside `karnarok` |
| `spinarok` 8 | Spinosaurus aegyptiacus | sail, crocodile snout, oar tail | broken black bars | sail: a shoal of fossil fish | river tyrant | itself |

Slug, name, level, ATK and DEF of the reworked ones are unchanged. **The fusion.** `karnarok` 7 is Tricerion and Regnath grown into one: four pillars for legs, the tyrant's jaws under three horns and a low frill, and the whole back one ridge of amber
with a complete skeleton in it. The bosses (`regnath`, `spinarok`, `karnarok`) have a fifth clip, `defeat`: the knees give way, the head goes down, the eyes close.
