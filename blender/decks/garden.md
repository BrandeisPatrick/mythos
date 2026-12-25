# Garden: Plant

**One idea:** every fighter is one plant species, grown to a warrior from its own leaves, stem, fruit and flower. No armour, no cloth, no gold.

**Building rule.** The body is the plant, never a person dressed in leaves: a column, a coil, a cane frame, a stalk, a rosette, a fruit. No two share a build: column, water rider, stalk, pelican, cobra, lion, rosette, stag, fruit giant, tree. One big head form that is the flower, fruit, cap or trap of the species; at most eight broad leaf sheets.
Everything else is painted by `garden.py`: veins, ribs, thorn stars, florets, bark, wax. Shared there: `strip` and `disc` (curved sheets that know their own flat drawing), `leafart`, `petalart`, `stemart`, `sign`, `eyes`, `hands`, `rootfoot`, `bloom` (petals on hinges) and `Actor` (poses with true points for hands and feet, leaves that swing after).

| | |
| --- | --- |
| Materials | living stem, matt and fibrous; leaf, petal and rind, matt wax (`garden.Monster` gives every painted part `tile('hide', plain=True)`); wood or husk. One glossy thing at most: the nut of the tree, the lip of the pitcher |
| Colours | leaf green `#17502a` `#2f8a34` `#4fa83d` `#a6d95a` (60 %), pale leaf `#eef6c4` (30 % with the undersides), one flower colour each (10 %) |
| Sign of the family | a painted ring of three pale leaves at the throat, one in front, two behind the shoulders |
| Eyes | two narrow lit almonds, the outer corner high, in a dark painted seat; warm yellow `#ffe58a` |
| Entrance | a bud in a ring of ground leaves swells, turns, rises, and only then opens |
| Guard | flowers shut, leaves break out of the ground round the feet |
| Size | small 1.6 to 2 m, one flower, stout; medium 2.4 to 2.8 m, big flower or many limbs; boss 3.2 m and more, a fruit or a crown as heavy as the body |

## The ten

| Slug | Species, and its three telling features | Role | Level, ATK / DEF | Flower colour | Replaces |
| --- | --- | --- | --- | --- | --- |
| **saguardian** | Saguaro (*Carnegiea gigantea*): ribs, thorn cushions in rows, waxy white crown flowers and red fruit | small, melee | 3, 1400 / 2000 | white, red fruit | bramblit |
| **nymphaedra** | White water lily (*Nymphaea alba*): slit pad with violet underside, spiral of petals, yellow stamens | small, melee | 3, 1000 / 2100 | rose white | herself, new body |
| **amanitor** | Death cap (*Amanita phalloides*): silky olive green cap, hanging ring, torn sac at the foot | small, melee | 4, 1800 / 1300 | ivory | thornwick |
| **nepelikar** | Tropical pitcher plant (*Nepenthes*) as a pelican: jug with a ribbed glossy lip, lid, leaves that run on as tendrils | small, ranged | 4, 1600 / 1800 | wine red and amber | pollenna |
| **taraxleon** | Dandelion (*Taraxacum officinale*, the lion's tooth) as a lion: clock of seeds, each a stalk with a star of hair, that flies away, leaves with teeth that point back, yellow flower on a hollow stalk | medium, melee | 5, 2200 / 1600 | seed white and yellow | extra, or for verdantis |
| **girasolde** | Sunflower (*Helianthus annuus*) as a cobra, the flower is the hood: florets in two families of spirals, double ring of rays, heart-shaped leaves | medium, ranged | 5, 2200 / 1700 | gold | extra |
| **snaptrix** | Venus flytrap (*Dionaea muscipula*): trap with interlocking teeth, red lobes with trigger hairs, winged leaf stalks | medium, ranged | 5, 2000 / 2300 | crimson | herself, new body |
| **bambusar** | Moso bamboo (*Phyllostachys edulis*) as a stag: jointed canes with double nodes and white bloom, ends cut on the slant, antlers swept back, one great calm leaf over the back | medium, melee | 6, 2400 / 1700 | straw and violet husks | mantissa |
| **cucurbaron** | Giant pumpkin (*Cucurbita maxima*): deep ribs, flared stalk, lobed leaves with silver patches, yellow bell flower | boss, melee | 7, 2700 / 2700 | orange | scarabront |
| **sylvagrand** | Horse chestnut (*Aesculus hippocastanum*): plated bark, leaves of seven fingers, upright flower candles, the shiny nut | boss, ranged | 8, 2800 / 2900 | pink white, golden nut | himself, new body |

**verdantis**, the fusion (level 7, 2900 / 2800, ranged): the bamboo stag and the sunflower cobra grown into one; antlers round the flower, a glowing seed in the cage of canes, leaves as wings. **rosabriar**, the old rose knight, rests.
