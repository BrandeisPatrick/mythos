# Garden: Plant

**One idea:** every fighter is one plant species, grown to a warrior from its own leaves, stem, fruit and flower. Its armour is grown: plates of leaf, rind and husk, thorns for horns.

**Building rule.** The body is the plant, never a person dressed in leaves, and a plant needs no face (`saguardian`, `bambusar`, `snaptrix`, `nymphaedra`): a column, a coil, a cane frame, a stalk, a rosette, a fruit. No two share a build: flail, crown of jaws, hooded mage, iron maiden, flower cobra, lion, single trap, sheaf of lances, armoured giant, rose dragon. One big head form that is the flower, fruit, cap or trap of the species; at most eight broad leaf sheets.
Everything else is painted by `garden.py`: veins, ribs, thorn stars, florets, bark, wax. Shared there: `strip` and `disc` (curved sheets that know their own flat drawing), `leafart`, `petalart`, `stemart`, `sign`, `eyes`, `hands`, `rootfoot`, `bloom` (petals on hinges) and `Actor` (poses with true points for hands and feet, leaves that swing after).

| | |
| --- | --- |
| Materials | living stem, matt and fibrous; leaf, petal and rind, matt wax (`garden.Monster` gives every painted part `tile('hide', plain=True)`); wood or husk. One glossy thing at most: the nut of the tree, the lip of the pitcher |
| Colours | deep to light green `#0a2a1d` `#12492b` `#2a7737` `#62a644` (60 %), rind and claw `#8f8a58` `#d8d3a0` `#f7f3d2` (30 % with the undersides), one flower colour each (10 %) |
| Armour | one painted trim line `#ecdf9a` round every plate; at most two amber stones `#ff9e1c`, one of them on the breast |
| Sign of the family | the amber stone in its pale setting and the trim line; the painted ring of three pale leaves where the throat or cap is free |
| Eyes | two narrow lit slits under a hard brow of thorn, the lid falling to the nose, never white, never round; amber (the mage's are pale green) |
| Hands and mouths | clawed gauntlets; one row of curved teeth in three sizes, dark inside |
| Entrance | a bud in a ring of ground leaves swells, turns, rises, and only then opens |
| Guard | flowers shut, leaves break out of the ground round the feet |
| Size | small 1.6 to 2 m, one flower, stout; medium 2.4 to 2.8 m, big flower or many limbs; boss 3.2 m and more, a fruit or a crown as heavy as the body |

**Third generation, one plant with one danger** (drafts: `garden_drafts.py`, pictures `draft3/`): `thorn`, `fibre`, `roots`, `alight`, `matt`.

**Second generation in `garden.py`:** `leafhide` (leaf scales and belly plates), `blade`, `armour`, `gem`, `helmhead` (skull, jaw, lit slits), `talon`, `sunhalo`, `capeleaf`, `beast` (weights for four legs).

## The ten

| Slug | Species, and its three telling features | Role | Level, ATK / DEF | Flower colour | Replaces |
| --- | --- | --- | --- | --- | --- |
| **saguardian** | Cactus as a flail: a ribbed globe with long amber thorns, whirled on a chain of its own root | small, melee | 3, 1400 / 2000 | amber | bramblit |
| **nymphaedra** | Black water lily that opens like a crown of jaws: two rows of ivory fangs round one cold light, claws of something inside. It opens and bites shut | small, melee | 3, 1000 / 2100 | black and rose, sea-green light | herself, new body |
| **amanitor** | Death cap (*Amanita phalloides*): the cap is the hood of a mage with a dark face, the torn ring a collar, the sac a long coat; a staff with a lamp of spores | small, melee | 4, 1800 / 1300 | ivory | thornwick |
| **nepelikar** | Pitcher plant (*Nepenthes*) as an iron maiden: two doors with thorns inside, acid light between them, a lid like an upper jaw | small, ranged | 4, 1600 / 1800 | wine red, acid green light | pollenna |
| **taraxleon** | Dandelion (*Taraxacum officinale*, the lion's tooth) as a lion: a mane of toothed leaves inside a great clock of seeds that fly away, hide of leaf scales, a flower on the tail | medium, melee | 5, 2200 / 1600 | seed white and yellow | extra, or for verdantis |
| **girasolde** | Black cobra whose hood is the open sunflower (*Helianthus annuus*); it rears, flares and spits the sun | medium, ranged | 5, 2200 / 1700 | gold | extra |
| **snaptrix** | Venus flytrap (*Dionaea muscipula*), and only that, no face: one colossal trap, two crimson jaws, long amber thorns, embers in the throat, one thick stem | medium, ranged | 5, 2000 / 2300 | dark crimson | herself, new body |
| **bambusar** | Golden bamboo with the green groove (*Phyllostachys vivax*), and only that, no face: canes cut like lances, twisted through one waist of dark rope, green light in the cuts | medium, melee | 6, 2400 / 1700 | gold, green light | mantissa |
| **cucurbaron** | Giant pumpkin (*Cucurbita maxima*): a king in armour of rind: ribbed shoulders, breast lit from inside, helm with a visor under a crown of thorn, leaf as cape | boss, melee | 7, 2700 / 2700 | orange | scarabront |
| **sylvagrand** | A dark rose (*Rosa*) as a dragon: petals for wings and mane, scaled stem, thorns down back and tail; on guard it closes to a bud | boss, ranged | 8, 2800 / 2900 | deep crimson | himself, new body |

**verdantis**, the fusion (level 7, 2900 / 2800, ranged): the stag and the sunflower grown into one; a knightly stag of leaf scales, the bloom a halo behind a horned head, antlers over it, two leaves as a cape. **rosabriar**, the old rose knight, rests.
