# Garden: Plant

**One idea:** every fighter is one plant species, grown to a warrior from its own leaves, stem, fruit and flower. No armour, no cloth, no gold: what looks like a coat is a leaf, what looks like a helmet is a fruit or a flower.

**Building rule.** A strong stem as body (one smooth form), root feet with three toes, closed fists; one big head form that is the flower, fruit, cap or trap of the species; at most eight broad leaf sheets.
Everything else is painted by `garden.py`: veins, ribs, thorn stars, florets, bark, wax. Shared there: `strip` and `disc` (curved sheets that know their own flat drawing), `leafart`, `petalart`, `stemart`, `sign`, `eyes`, `hands`, `rootfoot`, `bloom` (petals on hinges) and `Actor` (poses with true points for hands and feet, leaves that swing after).

| | |
| --- | --- |
| Materials | `skin` living stem, matt and fibrous; `bone` leaf, petal and rind, waxed; `glow` eyes. On the tree `bone` and `skin` are bark, `cloth` the leaf |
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
| **taraxleon** | Dandelion (*Taraxacum officinale*, the lion's tooth) as a lion: clock of seeds that flies away, leaves with teeth that point back, yellow flower on a hollow stalk | medium, melee | 5, 2200 / 1600 | seed white and yellow | extra, or for verdantis |
| **girasolde** | Sunflower (*Helianthus annuus*): florets in two families of spirals, double ring of rays, heart-shaped leaves | medium, ranged | 5, 2200 / 1700 | gold | extra |
| **snaptrix** | Venus flytrap (*Dionaea muscipula*): trap with interlocking teeth, red lobes with trigger hairs, winged leaf stalks | medium, ranged | 5, 2000 / 2300 | crimson | herself, new body |
| **bambusar** | Moso bamboo (*Phyllostachys edulis*): jointed culm with double node, white bloom under each node, fans of narrow leaves | medium, melee | 6, 2400 / 1700 | cream and violet sheaths | mantissa |
| **cucurbaron** | Giant pumpkin (*Cucurbita maxima*): deep ribs, flared stalk, lobed leaves with silver patches, yellow bell flower | boss, melee | 7, 2700 / 2700 | orange | scarabront |
| **sylvagrand** | Horse chestnut (*Aesculus hippocastanum*): plated bark, leaves of seven fingers, upright flower candles, the shiny nut | boss, ranged | 8, 2800 / 2900 | pink white, golden nut | himself, new body |

Unchanged members: **rosabriar** (the rose, ninth species) and **verdantis** (the review would drop it). For the fine structure of the game (`OF` in game/surface.js) nothing has to change.
