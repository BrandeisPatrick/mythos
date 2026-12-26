# Handover, 26 December 2026

For whoever goes on with this game and has only this repository. The work is **paused**, nothing runs anywhere. "The owner" is the person whose game this is and who decides.

## In one minute
Mythos is a card duel like the very first ones, in 3D: monsters rise from their cards on a table and fight. It runs in the browser (three.js, no build step, no server), was made for phones held sideways, and works on computers too. 23 decks of 6 monsters, each with its own story, colour, battleground and way of play; all of them built around bringing out one great monster, the ace. Against the computer or a friend by link.

| | |
|---|---|
| Play link | https://brandeispatrick.github.io/mythos/ (branch `gh-pages`, version `c3a02386a9db32d8e75f463a7aeb4f802e66cdf9`, all tests green) |
| Current branch | **`bp/confident-ride-y6ram9`**. All work is here |
| `main` | holds only an empty first commit; the branch is about 3,000 commits ahead and none behind. **Pull request 1** (this branch into `main`) has been open since 25 December under an old title. Leave it alone: do not merge or close it without a word from the owner |
| Since the live version | only documents, helper scripts and drafts changed, no file of the game |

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
cd mythos && npm ci && npm test          # 385 rule tests, half a minute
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

## Your first job, step by step
The owner put the card pictures first. Nothing of this needs money.
1. **Get to know it.** Start the game (above), play one duel with Dragon and one with Kitchen, run `npm test`. Read `docs/STYLE.md` and `docs/LESSONS.md` to the end.
2. **Look at the open question.** Compare `docs/plans/paused/paint/shark.jpg` (the new way) with the picture this card wears today, `assets/monsters/megalorn/megalorn_pic.webp` (every monster has its own `_pic.webp` in its folder, spells in `assets/spells/`). The monster is Megalorn, the ace of the Shark deck.
3. **Paint the nine test pictures** (making tests is fine without asking; only the game has to wait) as `docs/plans/paused/README.md`, part 1, says: about four minutes each, 12 GB of free memory, nothing else running. Less memory? Skip to step 6 and tell the owner.
4. **Judge them yourself first:** is it still the same monster, whole, no limb cut or bent, the head not filling the frame, standing in its own world and not pasted in front of it, readable as small as a thumb, no two alike? Paint again what fails.
5. **Ask the owner** on a page to tap: today's picture beside the new one, large, one card at a time, and the one real question: may the model redraw the monsters themselves? Then wait. Do not build 249 pictures or put one into the game before the answer.
6. **While you wait: the duel controls.** In a second folder (`git worktree add -b duel ../mythos-duel`, there `npm ci`): `git apply --index docs/plans/paused/duel/duel.patch`, commit, `bash tools/chain.sh`. The patch also touches `docs/STYLE.md` and `docs/LESSONS.md`; if it is refused because they have changed, add `--exclude='docs/*'` and join those two by hand. Show the duel to reviewers who have never seen the game, mend what they stumble over, make the calling of the ace simpler, show the owner before and after. Release when it is green and better.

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
| **New card pictures** | Our own mix of styles was refused. A new way (a free picture model redraws the whole card from a picture of our monster) made one picture, the shark `docs/plans/paused/paint/shark.jpg`. The owner has seen it and not answered yet |
| **Life points, buttons, turns** | UNFINISHED: built from a decided design (`docs/plans/paused/duel/PLAN.md`), all robots green, but no newcomer has been tested on it, nobody has judged the last pictures, and calling the ace is as confusing as before. A patch that fits this branch lies beside the design |
| **Screens like a game** | UNFINISHED: two of three drafts exist (`docs/plans/paused/screens/sheet.jpg`), not judged, not shown to the owner |
| **Tutorial** | Planned and proven by a script, not built: `docs/plans/tutorial/PLAN.md` |
| **Remake of all 249 pictures** | Not begun. `docs/plans/art/scenes.json` has a written scene for every card, but the scenes are older than the owner's last answer and some cut the monster ("cut at the hip", "cut at the knees"). `docs/STYLE.md` wins: the whole monster, nothing cut. Go through them before painting |

## What the owner answered last (26 December)
- Card art: liked the dragon as a **film still** and the dragon rider as a **painted world**; "none of these" for the older tries of the shark, the cuckoo clock, the meteor spell and the wide shark picture. Liked and refused pictures: `docs/plans/art/tries/` (`M_cindermaw`, `K_dravenna` are the two liked; K = painted world, M = film still, T = drawn).
- A picture model may paint the **places** behind the monsters: yes.
- Home and choice of decks: "Not like a game". Deck page and match-up: "Too complicated".
- Is it clear how your ace comes? "Confusing".
- Order of the work: **art, life points and buttons, fights, tutorial, more monsters.**
- Knows a beginner who can test the tutorial.
- Questions come as a page to tap, one at a time with large pictures, not as text in the chat. `docs/plans/paused/ask_page.html` is the last one, as a pattern: it ran as a private page inside the former helper's program, which also kept the answers. If yours has nothing like it, a plain web page that ends with a short text to copy back into the chat is enough. The owner is reached only in the chat where you were started.

## Waiting for the owner
1. **May the picture model redraw the monsters too,** not only the places? The shark is the example. No such picture goes into the game before a yes.
2. **Which style for the new screens?** First finish and repair the three drafts, then ask.
3. **The island** (below): is it a go, and the three picks in its plan.
4. **Steam and mobile** (below): nothing decided yet.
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
1. **Art.** Finish the nine test pictures (`docs/plans/paused/paint/`), let the owner choose, then remake all: first the six ritual cards that still wear old pictures, then deck by deck.
2. **Duel controls.** Finish, test on people who do not know the game, release. In the same go make calling the ace much simpler: one card, one touch, fewer rings and signs.
3. **Screens** that look like a game and show one thing at a time. (Not in the owner's list; they stand here because the drafts only need a choice.)
4. **Fights.** Another round for the weakest attacks (list above).
5. **Tutorial,** then the beginner.
6. **More monsters and decks.**

And two bigger plans of the owner, neither started:
- **Mythos island,** a battle royale: 16 duelists on a 3D island of seven lands, the land makes a deck stronger or weaker, sparks are staked, the last one at the Crown wins. The whole plan, with its order of building: `docs/plans/island/PLAN.md`. It wants the duel controls finished first.
- **A Steam version for Mac, and a mobile version.** Only the wish exists, no plan. What the code means for it:
  - The game is a folder of files (about 150 MB), so it can be wrapped as an app for the Mac and for phones without being written anew. On phones it already runs in the browser: ask the owner whether an app in the stores is meant.
  - Both need what the browser does not: three.js, PeerJS and the letters inside the package instead of from public addresses; saved games in a file (today `localStorage`); a window, full screen, keys and a controller; a check on real devices.
  - A duel with a friend uses a free public meeting server of PeerJS. A sold game should not depend on it.
  - To find out before promising anything: fees and rules of the stores, signing for the Mac, and what must be said about pictures made with a picture model.

## How to work with the owner
- Show, do not tell: a real picture or a playable link, few words, plain language. Drafts first, then build what was picked. The last round failed because we built before asking, and because blind judges liked what the owner did not.
- Write every new word of taste into `docs/STYLE.md` and every lesson into `docs/LESSONS.md` in the same commit.
- Everything is original: no names, pictures or texts of other games. No money without a yes. No names of people in code or commits.
