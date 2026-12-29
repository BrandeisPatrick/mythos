# Mythos handover

`main` holds both players, their shared assets, the Blender generators and the tests. The two editions use the same cards, balance, effects and artwork. Keep the browser edition at its original address so existing saves, links and the match of eight keep working.

| Edition | Source | Live |
|---|---|---|
| Unity duels and The Last Shore | [Build guide](unity/README.md) | [Unity Web](https://brandeispatrick.github.io/mythos/unity/) |
| Browser duels, friends and match of eight | [Browser notes](docs/HOME.md) | [Play](https://brandeispatrick.github.io/mythos/) |

Read [CLAUDE.md](CLAUDE.md), [Style](docs/STYLE.md) and [Lessons](docs/LESSONS.md). [Earlier handover](docs/history/hand-off-before-unity.md) and the old plans record the pre-Unity game. Their branch names and revision numbers are historical.

## Current scope

- Read [Design checks](docs/DESIGN-CHECKS.md) with [Style](docs/STYLE.md). These cover the deck exceptions, finish textures, one-turn lessons, player-facing controls, measured sizes, simulation results and issues found in play. Test a category in both editions before changing its rules.
- The 23 opening positions in `Practice.cs` use real cards and seeds. A deck change can invalidate an opening. Verify that the player can still summon the ace through the visible options, including Bird’s delayed landing.
- Current Unity duels use save version 2. Keep version 1 playable. New passive triggers change both the AI choices and the replay hash. The tests exercise an earlier save for each deck.

- F, S, X and R are testing labels. The keys in saved rules remain fusion, sum, stack and ritual. The palette and emblem shapes come from `game/identity.js` and the existing drawings. Keep numbers and rules outside hand art.
- The browser and Unity players have separate saves. Unity streams the original models when needed. Its Friends button opens the browser player. The classic match of eight still lives in the browser edition.
- Before shipping native mobile builds, test on phones and arrange signing. Do not sign, submit to a store or accept new terms without the owner. An exported Xcode project is only a starting point.
- The [device checklist](docs/plans/DEVICES.md) covers real-device play. A simulated viewport cannot establish heat, battery use or comfort. Treat the remaining tasks in [Open](docs/OPEN.md) as a starting list.

## Test and release

1. Run `npm ci`, `npx playwright install chromium` and the [Unity checks](unity/README.md). Run `npm run unity:build -- Web Windows Mac` after exporting content. This includes the web shell and verifies the models and paintings.
2. Commit the source. With a clean checkout run `npm run check` and `bash unity/tools/package.sh`. The browser chain checks the current full commit, including touch, multiplayer, reload and offline tests.
3. Push that tested revision to `main`. Run `bash tools/release.sh` with a GitHub CLI account that can publish releases and dispatch the Pages workflow. This publishes the player packages and deploys the browser site plus the corresponding Unity web build. The Pages source is GitHub Actions.
4. Watch the Publish Mythos run. Verify `bash tools/online.sh` and launch both links. A deployment does not add a commit or branch.

## Where things are
| Place | What |
|---|---|
| `game/rules.js` | all rules and decks (`STYLES`, `CALL`), no picture in it; tests in `game/*.test.js` |
| `game/skills.js`, `effects.js`, `identity.js`, `frames.js` | named abilities, trigger conditions, emblem silhouettes, colours and the two frame profiles |
| `game/table.js`, `world.js` | the duel on the screen, moves and the saved duel; the 3D world, camera, fights |
| `game/acts.js`, `effects.js`, `rites.js`, `story.js` | how monsters fight and arrive, what they can do, the shows around an ace |
| `game/lobby.js`, `stage.js`, `road.js`, `opening.js`, `look3.js` | home, decks, deck page, match-up, end; loading; the look of the game |
| `game/drawer.js` | what it costs to call somebody |
| `game/royale.js`, `realm.js`, `match.js` | match of eight: rules, seven lands in 3D, pages and saves |
| `game/crew.js`, `room.js`, `crowd.js`, `net.js` | the same with friends; play from phone to phone |
| `game/sizes.js`, `tier.js`, `home.js` + `sw.js` | true sizes; how much a device can bear; the Home Screen version ([HOME](docs/HOME.md)) |
| `viewer/look.js`, `print.js`, `toon.js`, `over.js` | names, colours, pictures; what is printed on a card; how a monster is dressed; the part over the frame |
| `assets/monsters/index.json` | the monsters of the game. The other folders beside them are put away, not deleted (the owner wants it so, `tools/rest.txt`) |
| `blender/monsters/`, `blender/decks/` | one script for each monster; the kits and rules of the decks |
| `tools/` | robots, films, measuring, packing, release; each file says at its top what it does |

Switches in the address, for tests: `?tier=weak|middle|strong`, `?look=0` (the look before this one), `?drawer=0`, `?match=1`, `?royale`, `?phonetest`, `?home`.

## Words used here
| Word | Meaning |
|---|---|
| **Owner** | whose game this is; decides taste and money |
| **Ace** | the great monster of a deck; waits face-up beside it and is *called*, never drawn |
| **Calling** | **fusion** (a spell turns monsters into a greater one), **ritual** (a spell and monsters given up), **stack** (equal monsters lie under the ace), **sum** (levels add up exactly). Rules: [PLAY](docs/PLAY.md) |
| **Slug** | the short name of a monster in files: `cindermaw`. Three differ from the name on the card: Marchipane is `torteron`, Axivorn `polarion`, the card Feeding Time `make_dino` |
| **Deck names** | five differ in the code: Greek `Myth`, Shark `Fish`, Cake `Candy`, Plant `Garden`, Yokai `Shadow`. `Arcade`, `Band`, `Western`, `Puppy` are old decks nobody can choose |
| **Robot** | a script in `tools/` that plays in a real browser; one line beginning with `ok` for each check |
| **Chain** | `tools/chain.sh`, every test |
