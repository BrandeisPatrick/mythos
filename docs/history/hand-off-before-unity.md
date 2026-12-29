# Handover · checkpoint of 29 December 2026

Everything that is finished is in the public game and in this repository. This page is enough to start with no other knowledge. Work branch: `bp/confident-ride-y6ram9` (the website lies on `gh-pages`).

**Read next:** [CLAUDE.md](../../CLAUDE.md) (rules of work) · [docs/STYLE.md](../STYLE.md) (the owner's taste, wins over every other page) · [docs/LESSONS.md](../LESSONS.md) (what went wrong before) · [docs/README.md](../README.md) (index of all pages). The long story up to here is in [docs/history](../history/README.md).

## What is live
| | |
|---|---|
| Public game | https://brandeispatrick.github.io/mythos/ |
| Released source | `55d570129de2ca4b719ab1f41f9928b4cfcfdc1a`, whole chain GREEN (29 of 29, 508 rule tests), released 29 December, 03:47 UTC |
| Website `gh-pages` | `6b21f1dfcb749897104e1d0186b6cd2e64a9414c`, 1405 files, 186 MB |
| Check | `bash tools/online.sh 55d570129de2ca4b719ab1f41f9928b4cfcfdc1a` says `LIVE` |

The owner's word on the final version (29 December): all of it goes public. In it:
- **154 monsters in 23 decks**, six to eight each, arranged as small unit, critical unit, ace; true sizes; no eyes on small objects. List: [README](../../README.md#the-decks).
- **All cards the owner accepted**, painted, monsters climbing out of the frame. One is held back on purpose, see below.
- **One look for every deck:** one sign, one colour, flat. The drawer shows whom to call and what it costs.
- **The match of eight**, alone and with friends: seven lands, points at stake, the last one standing wins.
- **Movement:** everybody runs straight at the one he hits, every monster arrives in its own way, machines stay stiff.
- **Home Screen version** that starts without a network.

## What waits for the owner
| Question | Why |
|---|---|
| May everything go onto `main`, so that the front page of the repository shows it? | `main` holds only an empty first commit. It is an ancestor of the work branch, nothing would be overwritten |
| Card of Arcwright | The painting was accepted, but it looks too much like a machine of another game. Today's picture stays until there is a new painting |
| Difficulty of the computer | "We need to change difficulty later". Ask first: easier, harder or a choice |
| Upright phone | "Deck and extra deck position can be optimized in a vertical screen but we deal with that later" |
| A licence for the code | None chosen: all rights stay with the owner |

**Ask before each of these:** spending or renting, opening an account, accepting terms, signing, sending to a store or a tester, installing on the owner's devices, a new branch or pull request, writing to `main`.

## Not tested
No real iPhone, Mac or Safari has run this version, nobody has listened to the sound, no two real phones have played one match, and nobody who does not know the game has played it. Everything else was tested in Chromium on a computer, the Home Screen version also in Safari's engine on Linux. How to do it on real devices: [DEVICES](../plans/DEVICES.md). `?phonetest` in the address measures a phone by itself in 12 minutes.

## What to do next
In this order unless the owner says otherwise.
1. **A real phone:** [field check](../plans/DEVICES.md). It decides how much can still go onto the table.
2. **Open faults:** [docs/OPEN.md](../OPEN.md), weakest first.
3. **Balance:** Trooper over Cake, Sports over Dragon and Hero over Shark win 7 to 8 of 10. [How to measure](../plans/BACKLOG.md).
4. **Attacks:** five weak ones, [plan](../plans/ATTACKS.md).
5. **Tutorial:** planned and tried in the rules, not built, [plan](../plans/TUTORIAL.md).
6. **Unity version** beside the browser game, decided by the owner: the export `tools/unity.mjs` and the [handoff](../plans/unity/README.md) are ready, nothing has been opened in Unity. The owner does the [first steps](../plans/unity/STEPS.md) on the Mac. The real Mac app waits for it.
7. **Stores:** [APPS](../plans/APPS.md). Submit nothing without a word.
8. **Story on the island:** parked, [plan](../plans/ISLAND.md).

## How the owner decides
- One question at a time, on a page with large pictures or a film of every single thing, two versions, our pick marked, and always "none". Few words. The answer comes in the chat; silence is not a yes.
- "Repair before replace": show the smallest repair first.
- Unfinished things are not played: "I just wanna review the final game when it is ready". Private versions open without sound, the public game keeps it.
- Every word of taste goes into [STYLE](../STYLE.md) at once and is pushed; every pick into [PICKS](../PICKS.md).
- Only what has a yes goes into the public game, and plain repairs.
- Nothing private in this repository: no drafts, no private links, no names of people, no names of picture or language models, no keys.

## Test and release
```sh
npm test                              # the rules, half a minute
bash tools/chain.sh                   # everything, 30 to 60 minutes on four cores; wait for "<commit> GREEN"
bash tools/release.sh                 # puts exactly that commit on the public link
bash tools/online.sh <full commit>    # is the website the released version?
```
- The chain wants a clean tree and gives its GREEN to one commit only. Do not touch the tree while it runs. The result lies in `build/chain/result`.
- The browser robots need Playwright with Chromium (`npm i -g playwright && npx playwright install --with-deps chromium`). `MYTHOS_JOBS=1` runs one test at a time on a small machine, `MYTHOS_EGL=1` uses Mesa without a screen.
- `bash tools/release.sh --github-api` where git may not push. Way back for the Home Screen version: `HOME_STOP=1 bash tools/release.sh`.
- Friends need the same version of the page (`VERSION` in `game/net.js`, now 37 with the count of the cards behind it): after a release both load the page again.
- Look at every movement as a film before it goes in: `node tools/motion.mjs <monster> clips=attack,summon both=1`.
- Monsters: Python 3.13 with `bpy==5.3.1` in `/opt/blender-venv`, [blender/README.md](blender/README.md). A painted card comes in with `python3 -I tools/over.py <folder>`.

## Where things are
| Place | What |
|---|---|
| `game/rules.js` | all rules and decks (`STYLES`, `CALL`), no picture in it; tests in `game/*.test.js` |
| `game/table.js`, `world.js` | the duel on the screen, moves and the saved duel; the 3D world, camera, fights |
| `game/acts.js`, `effects.js`, `rites.js`, `story.js` | how monsters fight and arrive, what they can do, the shows around an ace |
| `game/lobby.js`, `stage.js`, `road.js`, `opening.js`, `look3.js` | home, decks, deck page, match-up, end; loading; the look of the game |
| `game/drawer.js` | what it costs to call somebody |
| `game/royale.js`, `realm.js`, `match.js` | match of eight: rules, seven lands in 3D, pages and saves |
| `game/crew.js`, `room.js`, `crowd.js`, `net.js` | the same with friends; play from phone to phone |
| `game/sizes.js`, `tier.js`, `home.js` + `sw.js` | true sizes; how much a device can bear; the Home Screen version ([HOME](../HOME.md)) |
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
| **Calling** | **fusion** (a spell turns monsters into a greater one), **ritual** (a spell and monsters given up), **stack** (equal monsters lie under the ace), **sum** (levels add up exactly). Rules: [PLAY](../PLAY.md) |
| **Slug** | the short name of a monster in files: `cindermaw`. Three differ from the name on the card: Marchipane is `torteron`, Axivorn `polarion`, the card Feeding Time `make_dino` |
| **Deck names** | five differ in the code: Greek `Myth`, Shark `Fish`, Cake `Candy`, Plant `Garden`, Yokai `Shadow`. `Arcade`, `Band`, `Western`, `Puppy` are old decks nobody can choose |
| **Robot** | a script in `tools/` that plays in a real browser; one line beginning with `ok` for each check |
| **Chain** | `tools/chain.sh`, every test |

## Do not
- Do not write to `main`, open a pull request or rewrite history without a word from the owner. Pull request 1 (from 25 December) was closed on 29 December: its branch is the work branch, so nothing was only in it.
- Do not loosen a test to get GREEN. Do not delete monsters.
- Do not bring back what was refused: arrows and badges on targets, film cuts, shaking, flashes (headache), plain human faces, long texts, the six early paintings, "Living world", "Deck boxes", "Big show".
- Do not copy names, pictures, layouts or texts of other games.
