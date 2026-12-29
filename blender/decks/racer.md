# Racer: the team NOXARO, flying racers of the future

**State on 25 December:** the owner said yes to monopard, so the whole deck follows it. Picture: `racer.webp`; the fleet before it: `racer_before.webp`.
The steam car (torquebull) was a "meh" and lives in commit `192b5c8c` only. coppermane and brassara are samples of an older idea and are not used.

**Building rule.** A racing machine is a racing machine: no face, no eyes, no legs, no claws. Low, long nose, one cockpit, a start number. Each has its own outline and
**one** boast; everything else stays quiet, because "busy" loses. The glazed canopy is the core of light. Rings with a turbine of light carry it, a bell of dark steel pushes it.

**Not the Starship deck:** those are grey warships with guns; these are black, slim, with rings of light, cockpit and number.

**Colours.** Near-black graphite `#16181b` and gunmetal, thin seams, few rivets. One light, the deck's own colour: lime `#c6e61e`, nearly white in the middle, in turbines, canopy, flames and leading
edges, and as one thin line of lacquer along the back. Never a lime body. Steel only at the points.

**Kit.** In `racer.py`: class `Flyer` with `fuselage()`, `canopy()`, `blade()`, `lance()`, `hoop()`, `bell()`, `gunpipe()`, `drive()`. monopard was made first and holds its own copies of the parts.

**Two values for the whole fleet.** `LIGHT` and `HULL` in `racer.py` colour all eight (`RACER_LIGHT='#ff5a3c'` before the command tries one). Four lights side by side: `racer_lights.webp`.

**The small ones are single parts** (28 December): an engine, a wheel, a capsule, each with one thing on it that opens, shuts or looks at you. Their parts are in `racer_parts.py` (`engine()`, `halo()`, `glassy()`). kartouche was two engines beside a pod before that; that body is in the history only.

| No. | Slug | Level | ATK / DEF | The one boast | Its blow |
| --- | --- | --- | --- | --- | --- |
| 3 | kartouche | 3 | 1300 / 1500 | one jet engine that breathes through a ring of gills | swings its tail round, spreads the gills and burns him |
| 8 | rimbolo | 3 | 1500 / 1300 | one ring of light, and an eye under a heavy lid in its middle | stands on its edge and saws |
| 12 | kabinou | 3 | 1600 / 1300 | a lone cabin with a visor and nobody in it but a lamp | shuts it, turns like a drill and bores its round nose in |
| 12 | gravelope | 4 | 1700 / 1400 | four rings on arms that rise like an X | leaps and comes down nose first |
| 7 | monopard | 4 | 1900 / 800 | the longest needle, two rings, one blade of a fin | corkscrew |
| 5 | driftara | 5 | 2200 / 1800 | a crescent moon round a slim hull | spins and cuts with the rim |
| 68 | quartermane | 5 | 2300 / 1500 | an air brake of five broad blades behind a long bonnet | rears up and rams |
| 24 | endurion | 6 | 2300 / 2100 | one flying wing with a bar of light along its front | ranged: two beams |
| 96 | behemotor | 7 | 2600 / 2900 | a needle that rides a giant saw blade, seven scythes on a turning rim | tips on edge and cuts through |
| 1 | torquebull | 8 | 3100 / 1900 | a spear through one giant turbine | straight ram |
