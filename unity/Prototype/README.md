# The prototype of the four factions

The redesign in [FACTIONS](../../docs/FACTIONS.md) as a playable world: one open world with four lands, a white home screen, four heroes, and real duels in the street. The Mac app comes first; the older web version is a walk through single places.

**The duel is the game's own.** `Assets/Game` and `Assets/Plugins` are links into `unity/Mythos`: rules, board, cards, decks, rival, movements and screens are the same files. Editing them here edits the game. The prototype adds lands and figures, and lays its own card pictures, deck boxes and monster colours over the game's (`tools/links.py`, from `unity/builds/Prototype/own`); the game's files stay as they are. `csc.rsp` sets `MYTHOS_LANDS`, so the game waits until a land calls it. `Venue.cs` in the game is the hook: a place that lends its ground to a duel. `Assets/Runtime/Duel.cs` is our venue, the duel station.

| Land | Places |
|---|---|
| Dominance | Curtain Street (duel station), the opera palace, below the stage |
| Freedom | Sunrise Street (duel station), the ring road on a light bike |
| Resistance | the night camp (duel station), Crow Lane, Luna Park, Ghost Gate, the Hideout, Pump Hall, Night Market |
| Sacred | the sky islands (duel station) |

**Play.** The start page has four doors. **Duel**: your deck, the other deck, a place, Start. The tab Friend makes a room or enters one. **Story**: choose an origin and one of its two decks; a saved story has Continue and New. **Decks**, **Tutorial** and Collection are the game's own pages in white. In a land, walk with WASD, the arrows or a thumb on the left, turn the camera with the mouse, a thumb on the right, Q or E, and walk up to the rival for a duel. On every page the arrow keys move a gold ring, Enter presses, Escape goes back.

**The open world.** `World.cs` loads and draws the lands in squares of 48 metres and three grades of detail, `Ground.cs` knows where a foot can stand, `Stroll.cs` is the walker and the light bike, `Crowd.cs` the people around the walker, `Story.cs` the signs, the map on M, the journeys, the duel stations and the saved place. Nobody is set down where there is no way out: every start, arrival and station goes through `World.Open`.

**Rides as long as the loading.** `Ride2` in `Story.cs` lays the tunnel for the bike (`V.bytes`) or the subway (`T.bytes`) from changing pieces and ends when `Fetch` has brought the next land. An app keeps the whole world; a browser keeps one land (`World.OneByOne`) and rides into the next one at a stop or at the border. Test it on the Mac with `AS_WEB=1` and a slow line with `AS_SLOW=2` (MB a second).

**The horizon of a browser.** `tools/world/far.py` melts each land into a shape of 0.1 to 2 MB (`F_far.bytes` and so on); `World.Horizon` shows it wherever the land itself is not loaded. Run it after every new pack.

**Short of power.** `World.Pace` draws coarser and throws shorter shadows while the pictures come too slowly, and goes back when they are fast again.

**White pages.** `Runtime/Ui.cs` has the parts: plate with a soft shadow, band with a slanted edge, round button, pill, ink button, pin for the map, loading line. `Home.cs`, `Versus.cs`, `Origin.cs` are the new pages, `Rooms.cs` opens the game's own. In the game, `Visit.cs` is the hook for that; `pale` in `Interface.cs` turns its dark pages white. Without `MYTHOS_LANDS` the game looks as before. `Online.cs` and `Story.cs` are stand-ins with the agreed names.

**Build.** `bash unity/Prototype/build.sh Mac` or `Web`. The player lands in `unity/builds/Prototype/`.

**Look.** `bash unity/Prototype/shots.sh "opera:s=20,yaw=10;gate:film=120;ui-map;ui-hero:l=X" out_dir` takes pictures without a window. `s` is the way walked in metres, `film` the number of frames. `SIZE=812x375` is a phone. The game's own pages are only seen in a window: start the player with `-screen-fullscreen 0 -shots "ui-room:r=Decks" out_dir`. `-try "ready;tap:DUEL;ready;tap:START;duel;win:0;snap:won" out_dir` lets the program play itself; a tap goes through the same rays as a finger, and `list` names every button that is covered, outside or too small (`Runtime/Check.cs`). In the world: `walk:3`, `ride:X`, `site:2`, `boot:Defy`, `boot:OpenChart`, `fast` counts pictures a second, and **`reach` tries every place where the game sets somebody down**. Run it after every change of a land.

## Where things come from

`Assets/StreamingAssets` is not in git: it is made from the Blender scenes.

- `tools/land.py` packs one place: shapes, materials, people, and the light of every lamp per corner. Only the sun is live. **Bake one place at a time.** Several at once run out of graphics memory and come out black; the tool now stops when that happens.
- `tools/world/` makes the open world: `lay.py` says where each land lies, `ways.py` builds what is between them (hills, ring road, stops, the dead city, villages, harbours, mills), `out.py` packs one scene into squares, `rides.py` the train and the lift, `plan.py` the map of where one can walk. Run `plan.py` last, after every land has been packed: it needs 7 GB of memory and a minute and a half. `out.py` with `quick` is for trying; leave it away for a better bake.
- `tools/folk/` makes the people who move: bodies, clothes and short loops, one cast for each land.
- `tools/marks.py` lists or cuts thin painted marks out of a station's floor without a new bake.
- `tools/tight.py` packs lands, units and figures to less than half, without loss; `tools/thin.py` does it for pictures. The plain files stay in `unity/builds/Prototype/plain`; `marks.py` reads those.
- `tools/decks.py` copies the files of the chosen real decks beside the lands; `tools/coats.py` paints their aces in the colours of the faction by the rules in `tools/looks.py`.
- `tools/screens.sh work_dir` makes the pictures of the white pages from our own 3D: backdrops and big signs (`white.py`), deck crests (`crests.mjs`), the closed box (`cards/boxes.py`), the four heroes without their sticker edge (`clean.py`).
- `tools/cards/all.sh work_dir` makes the card pictures, deck boxes and the screen after a duel from our own 3D: the monster in a pose (`figures.py`, poses in `jobs.py`), a place of its faction behind it, its edges over the frame (`prints.py`), the boxes (`boxes.py`).
- `tools/pack.py` bundles the web build for a small host: fewer files, none over 32 MB, all of it under 255 MB. Start it with Blender's python, it needs numpy. `tools/dense.py` packs the meshes a second time, as differences and then with LZMA; `tools/unlz.js` unpacks them beside the page. What was packed once is kept in `unity/builds/Prototype/dense`. The page asks the server each time whether a stored pack is still right, so an update never mixes old and new files. `tools/links.py` leaves the campaign's island out.
- `tools/figures.py` packs the heroes, the people and the bike, `tools/figures/` their bodies, hair and cloth, which `Runtime/Soft.cs` moves live; the monsters on the unit pages wear the colours of their faction; `tools/pictures.sh` the painted surfaces; `tools/icons.mjs` the signs; `tools/discs.py` the moon.
- Blender looks along another axis: a point (x, y, z) there is (x, z, y) here, and turning directions are mirrored.

## Not real yet

- The four summons on their own page are films made in Blender. In a duel the game's present summons play.
- The heroes on the choice screen are pictures of 3D figures in two layers, land and figure, so that the land can drift behind them. Walking figures are simpler.
- Faces are covered on purpose, see FACTIONS 58.
- In the browser the page is empty for two or three seconds between Begin and the ride.
- The stops of the subway and the lift cut to the other place. That has to become a way one sees. The map sets a pin but does not let the hero walk.
- Nobody can be talked to. One rival waits at each of the six stations. Days, rewards and the shrinking map of [RUN](../../docs/RUN.md) are not built.
- Eight monsters wear the colours of their faction in a duel, among them the aces of six decks. The others keep their old ones, on the board and on their cards; Topology and Magician have none yet. Spell cards still show the old paintings.
- Under the lands there is nothing yet: the lower town of Dominance and the tunnels of Resistance are not in the open world.

**A friend by room code.** `Online.Host(deck)` or `Online.Join(code, deck)`, show `Online.Code` and `Online.Why`, and hand each `Online.Ready` to `Friendly(duel)`. It is switched off until `Address` in `Online.cs` names a relay: [how to switch it on and try it](../../server/room/README.md).
