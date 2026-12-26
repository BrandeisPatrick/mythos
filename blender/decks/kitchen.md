# Kitchen

**You are the chef of the last kitchen on the road: gather, cook, serve.** (Story and rules: docs/STORIES.md)

Six parts, and dishes that are nothing but these parts, stacked. Each part is built once, by one function in `diner.py`, and is the very same object alone and inside a dish.

| Slug | Card | Made of |
|---|---|---|
| bun | Golden Bun | `bread_low`, `bread_top` |
| cheddar | Aged Cheddar | `block_` with `cheese_` melting over it (dishes take the slice) |
| patty | Flame Patty | `meat_` |
| fillet | Crispy Fillet | `fish_` |
| lettuce | Crisp Lettuce | `salad_`, twice (dishes take the outer ring) |
| tomato | Ripe Tomato | `cap_`, two `slice_`, `cap_` (dishes take slices) |
| grilled_cheese | Grilled Cheese | bun, cheese |
| burger | House Burger | bun, meat |
| fish_sandwich | Fish Sandwich | bun, salad, fish |
| garden_club | Garden Club | bun, salad, two slices of tomato |
| cheeseburger | Cheeseburger | bun, meat, cheese |
| clubossus | Clubossus | everything |

- **A new dish** is one line: a list of parts for `Stack(...)`, then `dish_moves(m)`.
- **Motion** is simulated (`Stack.act`): every layer has weight, rests on the one below, lags and gives way; cheese corners and leaves have bones of their own. Drive the whole (`drive`), press the lid (`press`), lead single layers (`free`), bend edges (`bend`).
- **Clips:** idle, summon, attack, defend, defeat; dishes also `apart` (taken to pieces, every layer lands on its own place, for the un-fusion).
- **Look:** food photography. No faces, no animals, no machines, no weapons. Rich surface, few shapes.
- Levels, ATK and DEF belong to the rules; the numbers in the scripts are only a start.

Everything below is history (the decks before this one).

---

# Kitchen before (deck 'Kitchen')

> **Round three (after the owner's answers, see `_JUDGE.md`; it wins over everything below).** Two ways only: a real, whole creature, or superb food that is only food.
> Never a face or limbs on food, no coral skin, no round eyes. Baked browns, black iron, oven light as the one core of light; coral hardly at all.
> The food threatens with its own tools: cleaver, spit, falling layers, live coals. Kit: the last part of `kitchen.py` (`brioche`, `seared`, `amber`, `cleaver_steel`, `iron`, `cloche`, `steam`).
> Eight are rated cool by the owner, and sandwyrm, no dragon any more, is built from the draft the owner picked, C of `draft3/`. Everything below this list is history (rounds one and two).

| | Slug | What it is | The one boast | Light |
| --- | --- | --- | --- | --- |
| recipe 8 | **clubossus** | a colossal burger, its layers afloat | the cleaver in the crown | molten cheese between the patties |
| recipe 7 | **sandwyrm** | a charcoal bun sprung open like a trap (draft C, picked by the owner) | two shells with saw teeth | the ball of molten cheese between them |
| recipe 6 | **submoray** | a moray, smoked and glazed | one long coil, needle teeth | the net of its skin |
| recipe 5 | **mantamelt** | a manta ray of dark crust | the swept wings | molten cheese off the trailing edge |
| recipe 5 | **bunkertoise** | a domed brick oven on iron wheels | the fire behind its doors | the hearth |
| normal 4 | **porkullis** | a glazed ham on the spit | the spit as a lance | live coals |
| normal 3 | **emmentail** | a wheel of cheese | seven scythes on its hoop | the heart, seen in the missing wedge |
| normal 2 | **tomatoad** | a cauldron of tomatoes boiling over | three crossed spears | coals and brew |
| normal 2 | **loafric** | a bread guillotine with its loaf | the slanting blade | the hot edge, the split crust |

`emmentail`: its card is painted with `--art --out=build/emm` only if the normal one shows torn seams.

**One idea:** gather the recipe, then summon the sandwich. Four small living ingredients come first; with the right ones on the table a recipe stacks them into one great creature, and one still sees every layer.

## Building rule
1. **The food is the body, the bread is the armour.** Each ingredient is one great shape. A sandwich is a real, famous kind of sandwich and one animal: its layers, in their real order, are the anatomy.
2. **Layers from the side are the signature:** crust, crumb, lettuce frill, tomato, cheese drip, meat, sauce. Every layer stands a little further out than the one above it, so that the camera of the table sees it too.
3. **Flesh is tomato coral:** head, limbs and tail of all nine are the same smooth coral skin, cream below, with cream nails; roasted in patches with a broken edge where the fire reached it, and floury where it leaves the bread, so that it never looks like rubber. That is what ties golden bread, yellow cheese, red tomato and pink ham together.
4. Every layer has a bone of its own (`lay1`, `lay2` ...): it drops, leans, squeezes and falls apart.
5. Pores, blisters, seeds, scoring, veins, grill marks and the checked cloth are **painted**. Built are only what changes the outline: frills, drips, slices.

## Materials
Matt (`matt()`): crumb, cloth, toast, patty | satin (`satin()`): crust, cheese, skin, lettuce, ham | wet (`wet()`): sauce, tomato, eyes, olive.

## Colours
Tomato coral `#ff6a4d` (deep `#d43a28`, light `#ff9d7e`), cream `#fff2dc`, golden crust `#dc9440`. Shadows are wine `#8a1f2a` in red and burnt sugar `#8a4318` in gold, never grey.
Ingredients by colour at 100 pixels: bread gold `#dc9440`, cheese yellow `#ffcb3a`, tomato red `#e8291c` with a green star, ham pink `#ff93a4`.

## Sign of the family
The **checked cloth**, coral and cream, tied round every one (sash, collar or saddle) with a knot of two pointed ends where the camera sees it.

## Eyes
Round, cream, olive green iris, always under a heavy lid of the creature's own skin: calm and proud. The lid is a bone of its own (`lids`): asleep it is shut, and a sandwich opens its eyes last.

## Sizes
Ingredients 1.2 to 1.6 m, one shape and the cloth. Sandwiches 2.4 to 4 m long, three to six layers. Boss 3.6 m, broad, everything, the olive on its pick as crown.

## The nine

| | Monster | What it is, and how the real one is built | Outline | Needs | Job |
| --- | --- | --- | --- | --- | --- |
| normal 2 | **tomatoad** Tomatoad | Beefsteak tomato, ribbed, green calyx; and the tomato frog, which is real and as red | round, squat | | leaper |
| normal 2 | **loafric** Loafric | Tin loaf: white cut face, crust all round, split crown, short cuts over the shoulders; shield = the first slice | square block with a slice as shield | | guard |
| normal 3 | **emmentail** Emmentail | Wedge of holey cheese with its rind; a mouse | wedge, two round ears, long tail | | thief |
| normal 4 | **porkullis** Porkullis | Baked ham: scored in diamonds with cloves, honey glaze, cut face with bone and fat rim; a boar | heavy drop with tusks | | charge |
| recipe 5 | **mantamelt** Mantamelt | Grilled cheese: two toasts with grill marks, cheese that runs out at the edge | kite with raised wings, cheese-string tail | loafric, emmentail | glider |
| recipe 5 | **bunkertoise** Bunkertoise | Hamburger: bottom bun, lettuce, patty, cheese, tomato, sauce, sesame bun; a tortoise | dome on four legs | loafric, porkullis | wall |
| recipe 6 | **submoray** Submoray (takes the place of subodile) | Submarine roll cut open lengthwise: ham folds, cheese, tomato, lettuce; a moray eel, the cut is its bite, the net on its skin and the leaf along its back are the real animal's | long roll on a winding body | loafric, tomatoad, porkullis | hunter |
| recipe 7 | **sandwyrm** Sandwyrm | Banh mi: thin crackling baguette, pickled carrot, cucumber, coriander, chilli; a long dragon | S with fins and crest | loafric, emmentail, tomatoad | striker |
| boss, recipe 8 | **clubossus** Clubossus | Club sandwich: three toasts, two fillings, everything on it, held by one pick with an olive | broad giant on his fists | all four | titan |

## For whoever builds on it
`kitchen.py`: `slab`, `cutlet`, `bun_top`, `bun_low`, `frill`, `melt`, `tomatoes` make a layer of any outline (`circle`, `pill`, `toast`); `carve` cuts round holes; `quad`, `plant`, `gallop` are four legs; `eye` + `shut` the lids; `stack_in` the entrance, `loose` the defeat.
A bone with a `wave` in a clip keeps the size it starts the clip with: do not wave a bone that grows from nothing.

## Clips
`idle attack defend summon` as in every deck, and `defeat`: it falls apart into its layers and stays down (the last frame is not the stance).
JSON: `role` is `normal` or `recipe`; a recipe carries `needs`, the slugs of its ingredients.
