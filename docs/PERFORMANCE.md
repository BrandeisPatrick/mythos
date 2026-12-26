# How the game fits weak and strong phones

Monsters get the power of the device, everything around them gives way first. `game/tier.js` holds the budgets, the choice and the pilot; `game/read.js` brings models into memory; `game/world.js` uses both.

## Three tiers

| | weak | middle | strong |
|---|---|---|---|
| meant for | 2 GB, or 4 GB with four cores; Adreno up to 615, Mali G57 and older, PowerVR | most phones, iPhones, laptops with built-in graphics | Adreno 730+, Mali G710+, computers with a graphics card |
| dots per point, at most | 1.5 | 2 (computer 1.5) | 2 |
| shadows | soft spot, one drawing for all | 1536 | 2048 |
| glow, element on the skin | no | yes | yes |
| fine structure of the bodies | no | 256, from one side | 512, from three sides |
| body | the far body only | near and far | near and far |
| colours / relief of a monster (bosses) | 512 / 512 (768 / 512) | 1024 / 768 (1536 / 1024) | 1024 / 1024 (1536 / 1024), on computers as in the file |
| pictures of the ground, of a graveyard | half, 256 | three quarters, 512 | whole, 512 |
| drifting specks | 30 % | 60 % | 60 %, on computers all |
| pictures a second, at rest | 30, 20 | 60, 30 | 60, 30; computers are not held back |

Colours and the line of ink are the same everywhere.

**Budgets** for a duel with ten monsters on a phone held sideways:

| | weak | middle | strong |
|---|---|---|---|
| drawings | 100 | 150 | 150 |
| triangles | 500,000 | 750,000 | 750,000 |
| textures | 70 MB | 200 MB | 250 MB |
| passes | 2 | 16 | 16 |

## Choice and correction

1. The name of the graphics card, memory, cores and a test drawing of at most about 200 ms decide on the first visit. The limits of the test drawing are reckoned, not yet checked on real phones.
2. The pilot looks at how long pictures take. Two bad seconds bring one step down (glow, specks, half the shadows, sharpness, a steady 30, smooth edges). A step up needs 15 calm seconds, and more after every failed try; after two failures a step is not tried again. Steps change only while nothing is going on, never in a fight.
3. The result is kept (`mythos-tier` in localStorage). Whoever stays at the last step, loses the graphics context while playing or has to be reloaded after a crash begins one tier lower next time.
4. Settings, Graphics: Auto, Low, Medium, High. A fixed choice switches the pilot off. `?tier=weak` shows any tier for one visit. Automated checks always get middle (phone) or strong (computer).

A new choice in the settings changes the picture at once; bodies and their pictures follow with the next monster.

## Before and after

Phone held sideways, 844x390 at 3 dots per point, arena, Dragon against Fish. Counted by `tools/cost.mjs`.

| monsters | | before | weak | middle | strong |
|---|---|---|---|---|---|
| 0 | drawings | 60 | 36 | 57 | 57 |
| | triangles | 114k | 88k | 113k | 113k |
| | textures | 143 to 152 MB | 38 MB | 122 MB | 162 MB |
| 4 | drawings | 105 | 58 | 86 | 87 |
| | triangles | 363k | 237k | 362k | 363k |
| | textures | 197 MB | 50 MB | 168 MB | 210 MB |
| 10 | drawings | 187 | 92 | 139 | 138 |
| | triangles | 744k | 463k | 743k | 743k |
| | textures | 224 MB | 59 MB | 194 MB | 244 MB |
| | programs, their length | 64, 2.97M letters | 39, 1.55M | 51, 1.71M | 50, 1.70M |
| any | passes | 16 | 2 | 16 | 16 |
| | dots drawn into | 7.8M | 1.5M | 7.8M | 9.7M |
| | buffers | 37 MB | 15 MB | 37 MB | 37 MB |

The drawn look (two tones, ink) keeps to the same budgets: with ten monsters 750k triangles on the middle tier and 502k on the weak one. The ink and the shadows at the size of the table use a third, still lighter body, made in memory by `broad()` in `game/surface.js`; with eight or more monsters a weak phone leaves the ink away on the table.

Not in the table: at rest a phone draws 30 (weak: 20) pictures a second instead of 60, and a new shadow only for every second one.

Loading over 1.6 Mbit/s and 150 ms with the processor slowed down four times: 0.8 MB before the first tap, before and after; 4.5 MB before, 3.8 MB now until the first monster stands on its ground (22 s and 19 s in one run each, on a computer).

## The heaviest tables, also in a fight

After the new attacks of 26 December 2026. Ten monsters, always the five with the most triangles of a deck, great forms and tokens included; the second number is the dearest picture of any attack of the first side. Before: commit 8c6e42a.

| | | weak | middle | strong |
|---|---|---|---|---|
| Topology, Garden | triangles before | 394k, fight 562k | 751k, 836k | 751k, 836k |
| | now | 393k, **428k** | 744k, **744k** | 744k, 744k |
| Undead, Garden | before | 371k, 507k | 661k, 765k | 661k, 765k |
| | now | 368k, **397k** | 660k, 666k | 660k, 666k |
| Kitchen, Trooper | before | 313k, 432k | 561k, 694k | 561k, 694k |
| | now | 309k, 330k | 557k, 626k | 557k, 626k |
| drawings, at most | before | 100 | 140 | 140 |
| | now | 88 | 140 | 140 |
| textures | as before | 65 MB | 212 to 221 MB | 264 to 271 MB |

- The weak tier went over its limit in every fight on a full table, because the ink came back for all ten. Now only the two who fight, and whoever arrives, have ink.
- All 138 models together: 4.26 to 4.16 million triangles, their effects 581k to about 490k, nothing larger than before by more than 5 % in triangles.
- Still over the limit: the textures of five bosses against five bosses on the middle and the strong tier, by about a tenth. That was so before the attacks.

## What was left out

- **A small file per monster** for weak phones: about 0.55 MB instead of 1.1 MB on the way, but some 130 MB more on the site (four monsters tried). Models are made small in memory instead.
- **A service worker**: not needed. The website's list of monsters names the content of each file (`mark`, written by `tools/site.mjs`). `game/read.js` keeps a monster under that number and only if its content fits it, so an old version cannot come back. The latest 60 are kept.

## Measuring

    node tools/cost.mjs n=10 tier=weak          drawings, triangles, passes, memory, programs
    node tools/cost.mjs n=10 tier=weak decks=Topology,Garden heavy=1 fight=1   the heaviest table, at rest and in its dearest moment of a fight
    node tools/slim.mjs <slug>                  takes out what no clip shows and gives new effects their light list; after every new clip
    node tools/cost.mjs n=0 load=1 cpu=4        bytes and time to the first tap and first monster, slow 4G
    node tools/cost.mjs root=<other checkout>   the same for another version
    node tools/tiers.mjs                        choice, pilot, rest, settings, lost context, keeping of files
    node --test game/tier.test.js               the choice and the pilot alone

All of this counts work. There is no graphics card behind these tests, so frame rates, heat and battery have to be looked at on real phones: open the game there with `?tier=...&test` and read `game.world.spare` (the step) and `game.world.draws`.
