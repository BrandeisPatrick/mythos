# Cake (deck 'Candy')

**One idea:** splendid cakes. Since the owner's word "not everything has to have a face": every monster is **either one real cake pushed to the extreme, without face, limbs or armour, or one whole creature** made of chocolate, caramel and boiled sugar. Never a sweet with a face, arms or legs.

## Building rule
1. **The thing itself is the monster.** Take a real cake, keep its real build (crumb, jam, cream, glaze in their order) and push one property: it cuts, breaks like a wave, towers, shines.
2. **One bold outline**, few parts. Something of the inside is always seen: a cut face, a filling, a crumb.
3. **One warm light** inside (`#ffb040`): windows, boiling caramel, a hot rim. It takes the place of the face.
4. **Good enough to eat:** glaze with real thickness and long drops (`poured`, `drape`), open pores, torn feet of macarons, seeds, flakes of nut, gold leaf. Painted, not stuck on.
5. It threatens with its own parts: it rolls, unrolls, turns, throws light or shards of sugar.
6. Creatures (torteron, confectra, slicerath): dark chocolate or burnt caramel hide (`noir`), wings and hoods of church glass (`glass_wing`), narrow lit slits under a brow (`slits`).

## Colours
Dark chocolate `#1c070a` to `#74382e`, baked gold `#a8642a` to `#e6b264`, cream `#fff4e2`; wine red and ruby as fruit, a single thread of pink `#ffb0cc`, old gold for stands and leaf. No candy pink bodies, no lime.

## The eight

| | Monster | Cake | The bold idea | Attack |
| --- | --- | --- | --- | --- |
| small 3 | **cupalier** Cupalier, Palace of the Last Guest | Wedding cake | gothic palace, sugar windows lit from inside, one slice cut out | tiers rise and turn, shards of sugar break out of the ground |
| small 4 | **rouladon** Rouladon, the Rolling Tide | Swiss roll | a sheet that breaks like a wave, cream peaks as spray, hot caramel in its eye | unrolls over the enemy |
| small 4 | **krullor** Krullor, the Ring That Rolls | Glazed ring | saw blade, teeth of glowing burnt sugar | rolls in and cuts |
| medium 5 | **macarella** Macarella, the Turning Tower | Macarons | seven that turn against each other, light in the fillings, a ribbon of caramel | throws two macarons |
| medium 5 | **crostaceus** Crostaceus, the Rose Window | Fruit tart | shield with a rose window of fruit and sugar above boiling caramel | turns and strikes flat |
| medium 6 | **slicerath** Slicerath, the Missing Piece | Cheesecake slice | hunter whose jaws are the slice (waits for the owner's word) | bites |
| boss 7 | **confectra** Confectra, Empress of the Last Course | Caramel | cobra queen, hood of amber glass. **Chosen by the owner: do not change** | spits caramel |
| boss 8 | **torteron** Marchipane, the Seven-Tier Castle | Wedding cake | chocolate dragon, wings of berry glass, tiers as armour. **Chosen by the owner: do not change** | shards of berry sugar |

Slugs, levels, ATK and DEF are the old ones; five subtitles and texts followed the new bodies. `cake_before.webp` shows the deck before 25 December, afternoon.
In `cake.py` the looks of the two chosen ones are the defaults (`slits`, `claw`); newer looks are options. `shrink(m, k)` scales a finished monster with its painting and moves.

Soufflara (a cook, not a cake) has no successor here; her place is free or stays as she is.
