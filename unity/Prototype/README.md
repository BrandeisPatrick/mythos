# The prototype of the four factions

The redesign in [FACTIONS](../../docs/FACTIONS.md) as a playable world: a map, the places of four lands to walk or ride through, four heroes, the units, the summons, and real duels in the street.

**The duel is the game's own.** `Assets/Game` and `Assets/Plugins` are links into `unity/Mythos`: rules, board, cards, decks, rival, movements and screens are the same files. Editing them here edits the game. The prototype adds lands and figures, and lays its own card pictures, deck boxes and monster colours over the game's (`tools/links.py`, from `unity/builds/Prototype/own`); the game's files stay as they are. `csc.rsp` sets `MYTHOS_LANDS`, so the game waits until a land calls it. `Venue.cs` in the game is the hook: a place that lends its ground to a duel. `Assets/Runtime/Duel.cs` is our venue, the duel station.

| Land | Places |
|---|---|
| Dominance | Curtain Street (duel station), the opera palace, below the stage |
| Freedom | Sunrise Street (duel station), the ring road on a light bike |
| Resistance | the night camp (duel station), Crow Lane, Luna Park, Ghost Gate, the Hideout, Pump Hall, Night Market |
| Sacred | the sky islands (duel station) |

**Play.** Tap a land on the map, then a place. Walk with WASD, the arrows or a thumb on the left. Turn the camera with the mouse, a thumb on the right, Q or E. At the end of a path a door leads to the next place. Escape goes back to the map. Choose one of two decks beside the hero. Walk up to the rival and press Enter or the plate with their name. In the duel the key beside the menu folds the board away.

**Build.** `bash unity/Prototype/build.sh Mac` or `Web`. The player lands in `unity/builds/Prototype/`.

**Look.** `bash unity/Prototype/shots.sh "opera:s=20,yaw=10;gate:film=120;ui-map;ui-hero:l=X" out_dir` takes pictures without a window. `s` is the way walked in metres, `film` the number of frames. `SIZE=812x375` is a phone.

## Where things come from

`Assets/StreamingAssets` is not in git: it is made from the Blender scenes.

- `tools/land.py` packs one place: shapes, materials, people, and the light of every lamp per corner. Only the sun is live. **Bake one place at a time.** Several at once run out of graphics memory and come out black; the tool now stops when that happens.
- `tools/marks.py` lists or cuts thin painted marks out of a station's floor without a new bake.
- `tools/tight.py` packs lands, units and figures to less than half, without loss; `tools/thin.py` does it for pictures. The plain files stay in `unity/builds/Prototype/plain`; `marks.py` reads those.
- `tools/decks.py` copies the files of the chosen real decks beside the lands; `tools/coats.py` paints their aces in the colours of the faction by the rules in `tools/looks.py`.
- `tools/cards/all.sh work_dir` makes the card pictures, deck boxes and the screen after a duel from our own 3D: the monster in a pose (`figures.py`, poses in `jobs.py`), a place of its faction behind it, its edges over the frame (`prints.py`), the boxes (`boxes.py`).
- `tools/pack.py` bundles the web build for a small host: fewer files, none over 32 MB, all of it under 250 MB. The page asks the server each time whether a stored pack is still right, so an update never mixes old and new files. `tools/links.py` leaves the campaign's island out.
- `tools/figures.py` packs the heroes, the people and the bike, `tools/figures/` their bodies, hair and cloth, which `Runtime/Soft.cs` moves live; the monsters on the unit pages wear the colours of their faction; `tools/pictures.sh` the painted surfaces; `tools/icons.mjs` the signs; `tools/discs.py` the moon.
- Blender looks along another axis: a point (x, y, z) there is (x, z, y) here, and turning directions are mirrored.

## Not real yet

- The four summons on their own page are films made in Blender. In a duel the game's present summons play.
- The heroes on the choice screen are pictures of 3D figures in two layers, land and figure, so that the land can drift behind them. Walking figures are simpler.
- Faces are covered on purpose, see FACTIONS 58.
- Nobody can be talked to. One rival waits at each station. Days, rewards and the shrinking map of [RUN](../../docs/RUN.md) are not built.
- Eight monsters wear the colours of their faction in a duel, among them the aces of six decks. The others keep their old ones, on the board and on their cards; Topology and Magician have none yet. Spell cards still show the old paintings.
- The places of a faction are cut from drafts; their maps are not drawn to scale with each other.
