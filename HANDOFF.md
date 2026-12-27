# Handover, 26 December 2026

For whoever goes on with this game and has only this repository. Work has resumed. Trials and design reviews stay private. "The owner" is the person whose game this is and who decides.

## In one minute
Mythos is a card duel like the very first ones, in 3D: monsters rise from their cards on a table and fight. It runs in the browser (three.js, no build step, no server), was made for phones held sideways, and works on computers too. 23 decks of 6 monsters, each with its own story, colour, battleground and way of play; all of them built around bringing out one great monster, the ace. Against the computer or a friend by link.

| | |
|---|---|
| Play link | https://brandeispatrick.github.io/mythos/ on `gh-pages`. The latest website commit names the source revision. Verify the served files with `bash tools/online.sh <source revision>`. |
| Current branch | **`bp/confident-ride-y6ram9`**. All work is here |
| `main` | holds only an empty first commit; the branch is about 3,000 commits ahead and none behind. **Pull request 1** (this branch into `main`) has been open since 25 December under an old title. Leave it alone: do not merge or close it without a word from the owner |
| Current work | The new life display, duel buttons and ace calls are on the working branch. The private art and model studies, Island and platform prototypes stay out of the game. |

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
- **Release checks.** Run `bash tools/chain.sh` from the clean working branch. On a software renderer it can take much longer than ten minutes. If the machine shares one renderer, use `MYTHOS_JOBS=1 bash tools/chain.sh` to run all tests in order with the same deadlines. `MYTHOS_JOBS=1` also runs the row pictures one at a time. Linux hosts with Mesa and headless EGL can set `MYTHOS_EGL=1` for the browser tests. Wait for GREEN on that commit, push only the working branch, then run `bash tools/release.sh`. Where git push is unavailable but the GitHub CLI has write access, `bash tools/release.sh --github-api` uses the same test guard and previous website parent. Confirm with `bash tools/online.sh <commit>` and `node tools/online.mjs`.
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
1. All 385 original rule tests passed. The new set has 409 passing tests. Dragon and Kitchen were each played from Home on a simulated landscape phone. Both resumed after reload and reached a result with the remaining play accelerated. The final gate is the whole chain on the commit to release.
2. Nine private card proposals came from 32 runs. We checked the small card frames, corrected a cropped meteor scene and put the nine beside today’s art. The earlier Megalorn trial brings the review to ten comparisons.
3. The owner has the private comparison. Wait for the reply on the individual pictures and whether the model may redraw monsters. Hold all 249 pictures until then.
4. All 138 monsters were reviewed from three angles. [The roster](docs/plans/monsters/REVIEW.md) records 91 to keep, 31 size checks and 16 pairs of private shape drafts. Two later reviewers checked all 144 study views. Sixteen drafts changed across two reviews. Five touched a neighbour in the first full rows. After refitting, all 32 cleared both rows in one static pose. All 32 reopened in Blender. Keep the original choices selectable. No rig before a pick.
5. The saved duel design is integrated. Touch a calling spell to preview the ready results and their prices. Touch the named move to pay. A missing ingredient can be opened to see where to find it. Check that both friends have the current page. New full-table calls need online version 37. The waiting pile shows every result. Reading a card leaves the duel alone. Four first-time AI reviewers tried Dragon or Kitchen. A real newcomer and real phones are still needed.

## Do not
- Do not merge into `main` (pull request 1 is one click away from it), open another pull request, spend money or push to other branches without a word from the owner (`gh-pages` through `tools/release.sh` is allowed).
- Do not rewrite the history of the branch, and do not delete monsters: what is not used is put away (`tools/rest.txt`).
- Do not loosen a test to get GREEN; only add checks.
- Do not bring back what the owner refused: arrows and badges on targets, film cuts, shaking and flashes (headache), plain human faces, sharp edges, long texts, a picture of a figure before a coloured disc.
- Do not copy names, pictures or texts of other games, and do not write names of people into code or commits. The repository is public.

## Half done
See `docs/plans/paused/README.md` for the pictures and screens. The earlier controls patch is archived with its drawings.

| What | State |
|---|---|
| **New card pictures** | Megalorn is in `docs/plans/paused/paint/shark.jpg`. The nine trials and any repeats stay private while the owner decides how far the model may redraw. |
| **Life points, buttons, turns** | The design is in `docs/plans/duel/PLAN.md`. Try it with a real first-time player. Fresh AI reviewers only tried it in a browser. |
| **Screens like a game** | UNFINISHED: two of three drafts exist (`docs/plans/paused/screens/sheet.jpg`), not judged, not shown to the owner |
| **Tutorial** | Planned only. Four exercises were checked against an older rule set. Recheck all damage in `docs/plans/tutorial/PLAN.md`. |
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
The monster shape and size studies also need picks. Keep a previous favourite until the owner chooses a replacement.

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
1. **Art.** Wait for the picks. If approved, start with six rituals that still wear old pictures. Keep the monster shape choices separate.
2. **Duel controls.** Keep the simpler preview and named action. Confirm with a real newcomer and compare both seats on two actual phones.
3. **Mythos Island.** Follow the order in `docs/plans/island/PLAN.md` below.
4. **Screens** that look like a game and show one thing at a time. The third draft needs finishing.
5. **Fights.** Another round for the weakest attacks (list above).
6. **Tutorial,** then the beginner.
7. **More monsters and decks.**

Two larger pieces of work stay separate from today's duel.
- **Mythos Island.** First check every pairing on all seven lands. Each deck must win 45 to 55 percent across the archipelago. The grouping in the plan is a proposal. Test the existing home advantage and show any proposed changes before adopting them. A flat map, background or menu cannot stand in for the 3D journey. Mend unfair pairs before stakes. Version one ends with one final at the neutral Crown. Sixteen duelists, the wild land and two knock-out rounds come later. Keep the existing duel available.
- **Steam on Mac and mobile.** Private prototypes only. Before distribution, settle the following.
  - The private test kit bundles the local game files, fonts, three.js and PeerJS. It includes unsigned builds for Apple silicon and Intel, a Linux test executable, a Steam launch layout and projects for iOS and Android. In a Linux test the desktop executable resumed and finished a duel. An offline phone simulation also restored a save and finished its duel after the web server shut down.
  - A staged project or an inspected Mac executable still needs a device test. Check saves, offline solo play, sound, memory, controller, interruptions and the friend link. The owner chooses devices and stores.
  - A duel with a friend uses a free public meeting server of PeerJS. A sold game should not depend on it.
  - To find out before promising anything: fees and rules of the stores, signing for the Mac, and what must be said about pictures made with a picture model.

## How to work with the owner
- Show, do not tell: a real picture or a playable link, few words, plain language. Drafts first, then build what was picked. The last round failed because we built before asking, and because blind judges liked what the owner did not.
- Write every new word of taste into `docs/STYLE.md` and every lesson into `docs/LESSONS.md` in the same commit.
- Everything is original: no names, pictures or texts of other games. No money without a yes. No names of people in code or commits.
