# Handover, 26 December 2026

For whoever goes on with this game and has only this repository. Work has resumed. Trials and design reviews stay private. "The owner" is the person whose game this is and who decides.

## In one minute
Mythos is a card duel like the very first ones, in 3D: monsters rise from their cards on a table and fight. It runs in the browser (three.js, no build step, no server), was made for phones held sideways, and works on computers too. 23 decks of 6 monsters, each with its own story, colour, battleground and way of play; all of them built around bringing out one great monster, the ace. Against the computer or a friend by link.

| | |
|---|---|
| Play link | https://brandeispatrick.github.io/mythos/ (branch `gh-pages`, version `c3a02386a9db32d8e75f463a7aeb4f802e66cdf9`, all tests green) |
| Current branch | **`bp/confident-ride-y6ram9`**. All work is here |
| `main` | holds only an empty first commit; the branch is about 3,000 commits ahead and none behind. **Pull request 1** (this branch into `main`) has been open since 25 December under an old title. Leave it alone: do not merge or close it without a word from the owner |
| Since the live version | Only the documents, helpers and drafts have changed here. The controls are being tested on a side copy. The art trials, Island and app prototypes are outside the game. |

## Words used here
| Word | Meaning |
|---|---|
| **Owner** | The person whose game this is. Decides all taste and money, tests on a phone, likes pictures more than text |
| **Ace** | The great monster of a deck. It waits face-up beside the deck and is *called*, never drawn. The four fusion decks have several such forms to choose from |
| **Calling** | Bringing the ace out, in one of four ways. **Fusion** (violet; Dragon, Topology, Hero, Kitchen): a spell card turns monsters into a greater one: a fixed pair or recipe (Dragon, Kitchen), loops that add up (Topology), a hero who takes another form (Hero). **Ritual** (crimson; Magician, Greek, Plant, Dino, Egypt, Norse): a spell card and monsters given up. **Stack** (orange; Shark, Tech, Undead, Cake, Trooper, Bird, Puppet, Pixel): equal monsters lie under the ace as its fuel. **Sum** (light blue; Sports, Yokai, Clockwork, Racer, Starship): the levels of several monsters add up exactly. Rules: `docs/PLAY.md` |
| **Deck names** | Five decks have another name in the code and in file names: Greek = `Myth`, Shark = `Fish`, Cake = `Candy`, Plant = `Garden`, Yokai = `Shadow`. `Arcade`, `Band`, `Western` and `Puppy` in the code are old decks that cannot be chosen; the place and the crest of Pixel lie in files called `arcade` |
| **Home-ground card, power card** | Spells every deck may have: one brings its own battleground, one is the lasting power of the deck |
| **Monument** | A small 3D object that stands on the table for a spell that stays (`assets/props/relic_*`) |
| **Robot** | A script in `tools/` that plays the game in a real browser and prints a line beginning with `ok` for each check |
| **Chain** | All tests before a release: `tools/chain.sh`. GREEN = release allowed |
| **Slug** | The short name of a monster in files: `cindermaw` is the fire dragon |
| **Page to tap** | How the owner likes to be asked: a web page with one question at a time, large pictures and buttons |

## Start
Tried on Linux with Node 22, Python 3 and git, four processor cores and 16 GB of memory.
```
git clone --depth 1 --branch bp/confident-ride-y6ram9 https://github.com/BrandeisPatrick/mythos
cd mythos && npm ci && npm test          # run every rule test
python3 -m http.server 8000               # in a second terminal, it keeps running; open http://localhost:8000
```
- **Take the shallow copy:** about 4 GB. The whole history is several GB more, and most of it is old models. What a shallow copy lacks: older commits. `git fetch --depth 1 origin <full number>` brings a single one, `git fetch --unshallow` all.
- The page loads three.js (and PeerJS for a duel with a friend) from a public address, so it needs the internet.
- Handy in the address: `?tier=weak`, `middle` or `strong` shows the game as weaker and stronger phones do.
- **Robots in a browser** need Playwright with Chromium: `npm i -g playwright && npx playwright install --with-deps chromium` (may want administrator rights). Then for example `node tools/pages.mjs`, `node tools/touch.mjs w=844 h=390`.
- **Everything before a release:** `bash tools/chain.sh` (5 to 10 minutes on a free machine; the last line says GREEN or RED). Then `bash tools/release.sh` puts the last commit on the play link. **It does not check the tests itself:** run it only when the chain was GREEN on that same commit. After it `bash tools/online.sh <commit>` and `node tools/online.mjs` check that it arrived and that a duel opens. `release.sh` signs the website commit with the former helper's lines: put your own there.
- Commit and push straight to `bp/confident-ride-y6ram9`. Pushing and releasing need write access to the repository.
- The owner has allowed releases to the play link whenever a better version has passed its tests. Everything else (another branch, `main`, a pull request, money) needs a word first.
- **Monsters:** Python 3.13 with `bpy==5.3.1` in `/opt/blender-venv` (see `blender/README.md`; other scripts expect that path).
- On a small machine send heavy things through `bash tools/slot.sh <command>`: three at a time, the others wait.

## Where things are
| Place | What |
|---|---|
| `game/rules.js` | all rules and decks (`STYLES`, `CALL`); no picture in it, tested by `game/*.test.js` |
| `game/table.js`, `world.js` | the duel on the screen, the player's moves and the saved duel; the 3D world, camera, fights |
| `game/acts.js`, `effects.js`, `rites.js`, `story.js` | how single monsters fight and arrive; what they can do; the shows around calling an ace |
| `game/lobby.js`, `stage.js`, `road.js`, `opening.js` | home, decks, deck page, match-up, end; loading |
| `game/net.js`, `tier.js` | duel with a friend, phone to phone; how much a device can bear |
| `viewer/look.js`, `print.js`, `toon.js` | names, colours and pictures of decks and cards; what is printed on a card; how a monster is dressed for the duel |
| `assets/monsters/index.json` | the 138 monsters of the game. The other 222 folders are put away, not deleted (the owner wants it so) |
| `blender/monsters/`, `blender/decks/` | one script for each monster; the kits and rules of the decks |
| `tools/` | robots, films, measuring, packing, release; each file says at its top what it does |

Some older notes (`docs/plans/`, `docs/research/`) name folders below `/home/user/mythos/build/lab`. That was the working copy on the old machine: read it as the top of the repository; what lay in its `build/` is not kept unless the note says so.

**Read in this order:** `docs/STYLE.md` (taste, one page, wins over all), `docs/LESSONS.md` (what went wrong before), `docs/STORIES.md` and `docs/PLAY.md` (decks and rules), `docs/PERFORMANCE.md` (phones). For looks also `docs/research/`.

## Work in progress
1. The original 385 rule tests passed. Dragon and Kitchen both reached a result in the browser.
2. All nine card trials ran privately with the free model. Check the new pictures against the original monster at thumb size and repeat failures. Keep the pictured monster whole. The earlier shark is in `docs/plans/paused/paint/shark.jpg`.
3. Show the owner today's art beside each new picture, one pair at a time. Ask separately whether the model may redraw the monsters. Wait before applying any art or starting the full set of 249.
4. Review the six monsters of each deck against the three visual tiers in `docs/STYLE.md`. Draft changes where needed and keep them private for comparison. Hero is an exception.
5. The controls patch is on a side copy for testing. Run `bash tools/chain.sh`, ask fresh reviewers to play, mend what confuses them, simplify calling the ace and show before and after. Release only the improved controls after the chain passes on that commit.

## Do not
- Do not merge into `main` (pull request 1 is one click away from it), open another pull request, spend money or push to other branches without a word from the owner (`gh-pages` through `tools/release.sh` is allowed).
- Do not rewrite the history of the branch, and do not delete monsters: what is not used is put away (`tools/rest.txt`).
- Do not loosen a test to get GREEN; only add checks.
- Do not bring back what the owner refused: arrows and badges on targets, film cuts, shaking and flashes (headache), plain human faces, sharp edges, long texts, a picture of a figure before a coloured disc.
- Do not copy names, pictures or texts of other games, and do not write names of people into code or commits. The repository is public.

## Half done
All of it lies in `docs/plans/`; `docs/plans/paused/README.md` says for each piece how to go on.

| What | State |
|---|---|
| **New card pictures** | Megalorn is in `docs/plans/paused/paint/shark.jpg`. The nine trials and any repeats stay private while the owner decides how far the model may redraw. |
| **Life points, buttons, turns** | The design in `docs/plans/paused/duel/PLAN.md` is on a side copy for fresh checks and review. Calling the ace still needs work. |
| **Screens like a game** | UNFINISHED: two of three drafts exist (`docs/plans/paused/screens/sheet.jpg`), not judged, not shown to the owner |
| **Tutorial** | Planned and proven by a script, not built: `docs/plans/tutorial/PLAN.md` |
| **Remake of all 249 pictures** | Not begun. `docs/plans/art/scenes.json` has a written scene for every card, but the scenes are older than the owner's last answer and some cut the monster ("cut at the hip", "cut at the knees"). `docs/STYLE.md` wins: the whole monster, nothing cut. Go through them before painting |

## What the owner answered last (26 December)
- Card art: liked the dragon as a **film still** and the dragon rider as a **painted world**; "none of these" for the older tries of the shark, the cuckoo clock, the meteor spell and the wide shark picture. Liked and refused pictures: `docs/plans/art/tries/` (`M_cindermaw`, `K_dravenna` are the two liked; K = painted world, M = film still, T = drawn).
- A picture model may paint the **places** behind the monsters: yes.
- Home and choice of decks: "Not like a game". Deck page and match-up: "Too complicated".
- Is it clear how your ace comes? "Confusing".
- **Monster design.** A babies are small and round. B important monsters stay small with lots of detail. C aces are large and detailed. Let decks such as Hero keep their own shape and story when this does not fit. These tiers guide the look of a deck. They do not change levels or rules.
- **Mythos Island is approved.** Finish life points and buttons first. Start with eight duelists and seven lands spread across three playable islands. Each island has distinct geology that helps particular deck families. Build a navigable 3D world. Tap a land and the camera glides there, including across water. Keep the terrain and its advantage clear on a phone held sideways. Computer rivals first, then a friend.
- Try private app prototypes for Steam on Mac and for mobile. Keep them separate from the web release.
- Knows a beginner who can test the tutorial.
- Questions come as a page to tap, one at a time with large pictures, not as text in the chat. `docs/plans/paused/ask_page.html` is the last one, as a pattern: it ran as a private page inside the former helper's program, which also kept the answers. If yours has nothing like it, a plain web page that ends with a short text to copy back into the chat is enough. The owner is reached only in the chat where you were started.

## Waiting for the owner
1. **May the picture model redraw the monsters too,** not only the places? The shark is the example. No such picture goes into the game before a yes.
2. **Which style for the new screens?** First finish and repair the three drafts, then ask.
3. **Island look.** After checking the ground rule, show three drafts. Each must show all three islands, all seven lands and which decks benefit. Wait for the owner's choice before building the 3D scene. The mode, travel, rivals and timing are decided.
4. **Apps.** Which devices and stores to target. No paid work, signing, submission or distribution is approved.
5. **Do the renewed battlegrounds please?** One for each deck and a neutral one, before and after in `docs/grounds/`; asked, never answered.
6. **A rented graphics card** for the 249 pictures, if this way is chosen: four minutes for each picture on a small machine is about 17 hours. Costs money, so ask with a real price. Nothing was ever rented.
7. **Sixteen ideas for more decks:** `blender/decks/_NEW.md`, pictures in `blender/decks/new/`. None chosen yet.
8. **`main`:** should pull request 1 be merged, or closed? Until then whoever opens the repository page sees an empty project.

## Known problems
The whole list, with what is proven and what is only reported: **`docs/OPEN.md`**. The most important:
- Nobody has tried it on real phones: speed, memory, a duel between two phones. No newcomer has played it.
- Two unfair pairings: Trooper against Cake (79 %), Sports against Dragon (72 %).
- Six cards that call an ace still wear old pictures.
- Weakest attacks: heliantheon, dravenna, sylvagrand, khepsol, domelet.
- Only one unfinished duel is kept; a second one overwrites it.
- A full table, five great monsters against five, needs about a tenth more memory for textures than we allow.

## Where it goes from here
In the order the owner chose:
1. **Art.** Show the private trials. If approved, start with the six ritual cards that still wear old pictures, then work deck by deck.
2. **Duel controls.** Finish, test on people who do not know the game, release. In the same go make calling the ace much simpler: one card, one touch, fewer rings and signs.
3. **Mythos Island.** Follow the order in `docs/plans/island/PLAN.md` below.
4. **Screens** that look like a game and show one thing at a time. The third draft needs finishing.
5. **Fights.** Another round for the weakest attacks (list above).
6. **Tutorial,** then the beginner.
7. **More monsters and decks.**

Two larger pieces of work stay separate from today's duel.
- **Mythos Island.** First check every pairing on all seven lands. Each deck must win 45 to 55 percent across the archipelago. The grouping in the plan is a proposal. Test the existing home advantage and show any proposed changes before adopting them. A flat map, background or menu cannot stand in for the 3D journey. Mend unfair pairs before stakes. Version one ends with one final at the neutral Crown. Sixteen duelists, the wild land and two knock-out rounds come later. Keep the existing duel available.
- **Steam on Mac and mobile.** Private prototypes only. Before distribution, settle the following.
  - The game is a folder of files (about 150 MB), so it can be wrapped as an app for the Mac and for phones without being written anew. On phones it already runs in the browser: ask the owner whether an app in the stores is meant.
  - Both need what the browser does not: three.js, PeerJS and the letters inside the package instead of from public addresses; saved games in a file (today `localStorage`); a window, full screen, keys and a controller; a check on real devices.
  - A duel with a friend uses a free public meeting server of PeerJS. A sold game should not depend on it.
  - To find out before promising anything: fees and rules of the stores, signing for the Mac, and what must be said about pictures made with a picture model.

## How to work with the owner
- Show, do not tell: a real picture or a playable link, few words, plain language. Drafts first, then build what was picked. The last round failed because we built before asking, and because blind judges liked what the owner did not.
- Write every new word of taste into `docs/STYLE.md` and every lesson into `docs/LESSONS.md` in the same commit.
- Everything is original: no names, pictures or texts of other games. No money without a yes. No names of people in code or commits.
