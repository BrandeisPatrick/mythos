# Mythos handover · 27 December 2026 UTC

**Start on `bp/confident-ride-y6ram9`. The default `main` is empty.** The owner decides taste and spending. The [work index](docs/plans/handoff/README.md) has setup, commands and expected results.

## The next stage · the owner's newest word, 27 December 2026, evening

It wins over every older note, [Style](docs/STYLE.md) included. It reopens the interface and the island, drops the six paintings chosen earlier and sets a new direction for all card art. Other decisions stand. Attacks and the tutorial wait. Six goals in this order, one decision at a time, the next ones prepared in the background.

| Goal | What is asked | State |
|---|---|---|
| **1 · Unity or not** · [Unity handoff](docs/plans/unity/README.md) · [the owner's steps](docs/plans/unity/STEPS.md) | Asked: stay in the browser, wrap it as apps, or rebuild in Unity. **Decided: both, in full and side by side.** The browser game goes on as planned. A full Unity version is built beside it, on the owner's Mac, starting with one ground, ten monsters and one whole fight. Rules, cards, models and pictures keep one common source. Installing Unity, the account and its terms are the owner's own steps. The phone test still tells how the browser game does on a real phone | Decided. The handoff and the export (`tools/unity.mjs`) are ready. Nothing has been opened in Unity yet. Next: the owner's steps on the Mac, then step 0 of the handoff |
| **2 · Interface** · [Screens](docs/plans/handoff/SCREENS.md) · [Controls](docs/plans/handoff/CONTROLS.md) | **The key: flat and not distracting.** Polish and flow of the best digital duel games from home to result. Three different directions, each with home, match-up and one big duel moment at phone size. After the pick one deck's full path as a private playable version | **Picked: one sign, one colour, and the monster goes out of the frame of its card** ([Style](docs/STYLE.md#interface)). **It is the look of the game now**, for every deck; `?look=0` shows the one before it. Tuned by eye only for Dragon against Shark; the other decks come next, and a try on a real phone |
| **3 · Card art** · [Art](docs/plans/handoff/ART.md) | Every picture must read as a real trading card at card size. Three new directions on the same three cards in the real frame. Then the six ritual cards, the four subjects without a winner, the six dropped ones, then deck by deck | **Picked: monsters are called up, spells are the blow**, and a part goes over the frame. **Of the first 125 new cards the owner accepted 68 and refused 57** ("All different reasons proportion clarity etc"). **Of the 55 painted again the owner accepted 50** ("all but Murarin, Lancerin, Aurorin, Nodurath, Feeding Time"), with them the repaired versions of 15 older ones. All accepted ones are in the game (`tools/over.py` brings a card in, `viewer/over.js` says where the part over the frame lies) but two: the painting of Snaptrix (long white spikes) shows another body than the monster has now, Arcwright is too close to a machine of another game. **Of 60 more new ones the owner took all** ("New cards: yes, all of them."); they are in the game too. Of Shizuren, Origamune and Tytonelle there were two versions: the one built more like the body is used. **Of the last nineteen the owner took 17**: Murarin 1, Lancerin 2, Aurorin 2, Galerin 2, Nodurath 2, Pentavyrn 1, Tesserax 2, the five of the sports team, Girasolde (now with round petals), Pinxel, Foliander, Gelbit, Cupalier; Snaptrix keeps today's card. Not solved: **Feeding Time, refused for the third time**; all three were a pair of jaws seen from close by, the next one shows the whole animal at its meal; until then today's picture stays. Stegorin, Corvantis and Regnath are being painted after their repair, the small new monsters and Racer with their decks |
| **4 · Monsters against the rule** · [Monsters](docs/plans/handoff/MONSTERS.md) | All 138 with fresh eyes at table size from both seats. One list: follows, breaks it with the smallest fix, fair exception. No model, size or rig changes before the owner picks | **"True sizes for all"**: 57 monsters change, the true size wins over the tier. Being built privately, with every attack checked; the owner plays it before anything goes live. The list against the rule was too kind: **all 30 fixes are drawn as pictures and the owner agreed to all: ten are live (Ashkarion, Lodegar, Aurippos, Crostaceus, Nodurath, Bombarque, Alcyrix, Pavorion, Kondorath, Nepelikar; their factors stand in `game/sizes.js`), the other twenty are in the game too, Stegorin and Corvantis as today's model repaired, and all 23 decks are judged again** for the three steps from small unit to ace, Racer first, at most six to eight monsters a deck, Hero by a rule of its own ([Style](docs/STYLE.md#monsters)). **First word on it, 28 December, morning:** good monsters are not dropped, some of the new small ones are too simple, Sports stands at one size like Hero. The line-ups are arranged anew with six to eight monsters each: **twelve of fourteen have a yes, Racer and Egypt come back, and no small object has eyes any more.** The owner picks before any other model changes in the public game |
| **5 · The island** · [Island](docs/plans/handoff/ISLAND.md) | Was a story mode. Since 28 December: **the gameplay first, battle royale and card duel in one**, with points to stake. The story waits | Eight duelists, seven lands in 3D, look anime sun, the last one standing wins. A private version against seven computer rivals can be played from start to end; it lives behind `?royale` and is not in this repository yet. **The owner's word on it: "Yes, this is it."** It is being polished, then made ready for friends. Nothing of it goes onto the play link before the owner has seen that version and says so |
| **6 · Mac, mobile, Steam** · [Apps](docs/plans/handoff/APPS.md) | Builds of the browser game from this repository, first the Home Screen version and the Mac app. The Unity version makes its own later. The owner does the installs. Submit nothing | **The Home Screen version is on the play link** since 28 December, in the owner's words "Yes, put it on the link". Tested in Chromium and in Safari's engine on Linux, not yet on a real iPhone. The way back is `HOME_STOP=1 bash tools/release.sh`. **The real Mac app waits for the Unity version** ("Wait for unity"): on the Mac the game goes into the Dock from Safari. An unsigned Mac app and the folders for iOS and Android rest as private patches; nothing of them has run on a real device |

**How a decision is shown.** One private page with large pictures or a playable link, few words, one question, our pick and always "none". Two fresh reviewers look at the drafts first and do not choose for the owner. The answer comes in the chat. Silence is not a yes. A draft may break a look rule if it says which. Drafts, private links and raw answers stay out of this repository.

**Older decisions that stand.** All 16 originals of [3D row review 3](docs/plans/monsters/REVIEW.md) (`cf44b19bcd`) are kept. Living world, Deck boxes and Big show (`2a9216f419`) stay away. The ways to call an ace are starting ideas only, names and signs will be our own. The older sign-off steps for the style folder are replaced by one short picture guide. **The style is agreed** (27 December, evening): seven points approved, three changed and written into [Style](docs/STYLE.md): card art behind the flat interface, sizes that tell the truth, a better choice of what to call.

## The checkpoint

| Reference | What it establishes |
|---|---|
| Game source `516d0074886116ab4e35e4c17d93f2c2c3b364b1` | 451 rule tests and the complete release chain GREEN on 28 December, 21:29 UTC. Protocol 37. New since `5aabf9e`: painted cards of Stegorin, Corvantis, Driftara, Quartermane and Endurion; the key Set in a drawer with a price no longer looks dead. New since `ef01bd7`: names stay free under the arrows of the home page, the strip of the Tech deck can be read, small cards in the drawer of a low screen. New since `956e568`: six sharks swim to their blow and bite, three new entrances. New since `751464a`: Stegorin and Corvantis repaired, 17 more painted cards. New since `703ee89`: eighteen repaired monsters, no sign of somebody else, 39 entrances of their own, 124 painted cards, three faults at the table mended. New since `c7ea2f6`: the new look for every deck, and prices chosen in the drawer. New since `5b7ff86`: whoever strikes close runs straight at the one he hits, and the camera leans aside. New since `a7b4ab6`: ten repaired monsters with their sizes in `game/sizes.js`, 61 card pictures the owner accepted, the part of a picture that goes over the frame, the three piles kept free on a flat phone screen, and the card pictures of Cuculore, Coilopter and Fluxara made again. The work notes may be newer than the released game. |
| Published `gh-pages` artifact `c5258b1ccafba1f9ee1c14da8aa9eae0289e2ac4` | 1317 files, 138 monsters. Compared with the link right after the release: the same. The website and source have different commit histories. |
| [Public browser duel](https://brandeispatrick.github.io/mythos/) | Dragon summoned Dravenna against Kitchen. Kitchen summoned Golden Bun against Sports. Both resumed after reload, finished and returned Home in a simulated 844 × 390 touch browser. The remaining turns ran at higher speed. |
| Physical evidence still needed | A real phone held sideways, two real phones playing together, a listener and an uncoached beginner. Browser tests do not establish heat, memory or human understanding. |

## Task map

Give each worker the [index](docs/plans/handoff/README.md) and one task below. One integrator owns each shared file. A handoff names the exact revision, commands, expected result, evidence, gaps and one next step.

| Start here | Current state and next step |
|---|---|
| [Monster roster, tiers, sizing and rigs](docs/plans/handoff/MONSTERS.md) · [Fit](docs/plans/monsters/FIT.md) | All 138 shapes stay. The first pass kept 91, the owner retained all 16 reviewed originals, and the independent 31 size checks remain undecided. No size has changed. |
| [Card art](docs/plans/handoff/ART.md) | Reopened as goal 3. None of the six earlier paintings is used. The inventory has 210 card subjects and 23 wide scenes. |
| [Controls and ace flow](docs/plans/handoff/CONTROLS.md) · [Clockwork check](docs/plans/handoff/CLOCKWORK.md) | Live. Check the first hesitation and the preview on real phones. Never reapply the old patch. |
| [Island](docs/plans/handoff/ISLAND.md) · [Saved plan](docs/plans/island/PLAN.md) | Goal 5. The match of eight duelists is built first, the story waits. |
| [Steam, Mac, iOS, Android and offline play](docs/plans/handoff/APPS.md) | Private development kits exist. Verify the chosen physical devices. No signed or store build. |
| [Screens](docs/plans/handoff/SCREENS.md) | Goal 2. The picked direction is the look of the game. Next: the other decks by eye, a real phone, then take out the look before it. |
| [Attacks](docs/plans/handoff/ATTACKS.md) | Five historical weaknesses. Capture Heliantheon against three kinds of target first. No new attack is complete. |
| [Tutorial](docs/plans/handoff/TUTORIAL.md) | Two lesson endings reproduced in the current rules. Build and observe the actual lesson later. |
| [Real devices](docs/plans/handoff/DEVICES.md) · [Other unfinished work](docs/plans/handoff/BACKLOG.md) | Use the field form, protect saves, retest balance and texture costs, keep the remaining choices separate. |

**First independent rehearsal.** A fresh reviewer started from the index alone. [Clockwork](docs/plans/handoff/CLOCKWORK.md) passed both orientations on an unchanged rerun. A busy run saw the clock reset late after cancel. No gear was spent. [Sylvagrand](docs/plans/handoff/SYLVAGRAND.md) reproduced the recorded contacts in both seats and stopped before construction. The owner kept the current rig. Both drafts are archived.

Older notes name private zips and pages. They are not needed: make again what you need. Never commit private URLs, answers, source kits, study renders or unapproved assets.

## In one minute
Mythos is a card duel like the very first ones, in 3D: monsters rise from their cards on a table and fight. It runs in the browser (three.js, no build step, no server), was made for phones held sideways, and works on computers too. 23 decks of 6 monsters, each with its own story, colour, battleground and way of play; all of them built around bringing out one great monster, the ace. Against the computer or a friend by link.

| | |
|---|---|
| Play link | https://brandeispatrick.github.io/mythos/ on `gh-pages`. The latest website commit names the source revision. Verify the served files with `bash tools/online.sh <source revision>`. |
| Current branch | **`bp/confident-ride-y6ram9`**. All work is here |
| `main` | holds only an empty first commit; the branch is about 3,000 commits ahead and none behind. **Pull request 1** (this branch into `main`) has been open since 25 December under an old title. Leave it alone: do not merge or close it without a word from the owner |
| Current work | The six goals above. The life display, controls and ace calls are live. |

## Words used here

The glossary describes the current browser game. Its calling names, signs and colours help locate the existing code and tests. Future naming and presentation remain open.
| Word | Meaning |
|---|---|
| **Owner** | The person whose game this is. Decides all taste and money, tests on a phone, likes pictures more than text |
| **Ace** | The great monster of a deck. It waits face-up beside the deck and is *called*, never drawn. The four fusion decks have several such forms to choose from |
| **Calling** | Bringing the ace out, in one of four ways. **Fusion** (violet; Dragon, Topology, Hero, Kitchen): a spell card turns monsters into a greater one: a fixed pair or recipe (Dragon, Kitchen), loops that add up (Topology), a hero who takes another form (Hero). **Ritual** (crimson; Magician, Greek, Plant, Dino, Egypt, Norse): a spell card and monsters given up. **Stack** (orange; Shark, Tech, Undead, Cake, Trooper, Bird, Puppet, Pixel): equal monsters lie under the ace as its fuel. **Sum** (light blue; Sports, Yokai, Clockwork, Racer, Starship): the levels of several monsters add up exactly. Rules: `docs/PLAY.md` |
| **Deck names** | Five decks have another name in the code and in file names: Greek = `Myth`, Shark = `Fish`, Cake = `Candy`, Plant = `Garden`, Yokai = `Shadow`. `Arcade`, `Band`, `Western` and `Puppy` in the code are old decks that cannot be chosen; the place and the crest of Pixel lie in files called `arcade` |
| **Home-ground card, power card** | Spells every deck may have: one brings its own battleground, one is the lasting power of the deck |
| **Monument** | A small 3D object that stands on the table for a spell that stays (`assets/props/relic_*`) |
| **Robot** | A script in `tools/` that plays the game in a real browser and prints a line beginning with `ok` for each check |
| **Chain** | `tools/chain.sh` tests the complete game. GREEN on the exact clean commit is required for a permitted release. |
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
- **Test of a real phone:** `?phonetest` in the address, 12 minutes by itself, a line to copy at the end. On the play link since 28 December 2026, no real phone has run it yet. `docs/PERFORMANCE.md` says how to read it.
- Handy in the address: `?tier=weak`, `middle` or `strong` shows the game as weaker and stronger phones do.
- **Robots in a browser** need Playwright with Chromium: `npm i -g playwright && npx playwright install --with-deps chromium` (may want administrator rights). Then for example `node tools/pages.mjs`, `node tools/touch.mjs w=844 h=390`.
- **Release checks.** Run `bash tools/chain.sh` from the clean working branch. On a software renderer it can take much longer than ten minutes. If the machine shares one renderer, use `MYTHOS_JOBS=1 bash tools/chain.sh` to run all tests in order with the same deadlines. `MYTHOS_JOBS=1` also runs the row pictures one at a time. Linux hosts with Mesa and headless EGL can set `MYTHOS_EGL=1` for the browser tests. Wait for GREEN on that commit, push only the working branch, then run `bash tools/release.sh`. Where git push is unavailable but the GitHub CLI has write access, `bash tools/release.sh --github-api` uses the same test guard and previous website parent. Confirm with `bash tools/online.sh <commit>` and `node tools/online.mjs`.
- Commit and push straight to `bp/confident-ride-y6ram9`. Pushing and releasing need write access to the repository.
- Release to the play link only what the owner picked, a test for the owner's phone behind an address switch, or a plain fix. Always after `tools/chain.sh` ends GREEN on that commit, with `tools/release.sh`. Everything else (another branch, `main`, a pull request, money) needs a word first.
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
| `sw.js`, `game/home.js`, `manifest.webmanifest` | the version on the Home Screen: `docs/HOME.md` |
| `tools/` | robots, films, measuring, packing, release; each file says at its top what it does |

Some older notes (`docs/plans/`, `docs/research/`) name folders below `/home/user/mythos/build/lab`. That was the working copy on the old machine: read it as the top of the repository; what lay in its `build/` is not kept unless the note says so.

**Read in this order:** `docs/STYLE.md` (taste, one page, wins over all), `docs/LESSONS.md` (what went wrong before), `docs/STORIES.md` and `docs/PLAY.md` (decks and rules), `docs/PERFORMANCE.md` (phones). For looks also `docs/research/`.

## Work in progress
1. All 385 original rule tests passed. The new 409-test set and the full chain passed on the game revision above. Dragon lost to Kitchen on turn 12. Kitchen defeated Sports on turn 13. These were particular browser deals. See [the entry evidence](docs/plans/handoff/CONTROLS.md).
2. Nine private card proposals came from 32 runs. We checked the small card frames, corrected a cropped meteor scene and put the nine beside today’s art. The earlier Megalorn trial brings the review to ten comparisons.
3. The ten comparison choices were overruled on 27 December: none of the six paintings is used, "Not TCG enough". The permission to redraw monsters and places in pictures stands.
4. [The roster](docs/plans/monsters/REVIEW.md) covers all 138 figures from three angles. Two later reviewers checked 144 study views. Sixteen drafts changed across two reviews. After refitting, all 32 cleared the specific middle-slot rows and reopened in Blender. The [wider scan](docs/plans/monsters/FIT.md) ran 18,432 placements, including originals. Seven drafts cleared every case. Five more cleared with trial adjustments. Twenty did not clear those trials. The owner kept all 16 originals. Archive the 32 still models without further work.
5. The saved duel design is integrated. Touch a calling spell to preview the ready results and their prices. Touch the named move to pay. A missing ingredient can be opened to see where to find it. Check that both friends have the current page. New full-table calls need online version 37. The waiting pile shows every result. Reading a card leaves the duel alone. Four first-time AI reviewers tried Dragon or Kitchen. A real newcomer and real phones are still needed.
6. The [Island trial](docs/plans/handoff/ISLAND.md) tested every pair in both seats on seven lands. Starting at 4,000 life missed the goal in 12 decks. Removing the penalty still left 11 outside. A private 7,000-life trial with a +300 home advantage, no penalty and six spell swaps cleared 45–55% overall for every deck twice. On 141,680 fresh duels the range was 46.57–53.38%. Yokai beat Bird 401 times in 560. Keep stakes on hold. The look and rules are separate decisions. No 3D scene exists yet.
7. Nine of the twelve private screen stills are in the closed comparison `2a9216f419` alongside three public-game captures. The three Kitchen detail views stay in the archive. Deck boxes was rendered and Big show was repaired. The new tutorial replay reached the third player turn with two winning routes. The screens, tutorial and attacks still require actual game work.
8. The private wrapper checks passed on Linux and in offline Chromium. Both Mac bundles and the mobile projects matched all 901 game assets. These checks do not prove a Mac launch, a mobile build or a Steam installation.
9. Whom to call and what to pay for it is chosen in the drawer: the cheapest are proposed, a touch changes them. `?drawer=0` shows the way before it, `?drawer=pick` proposes nobody. The parts: `game/drawer.js` works out every price the rules take, `desk()` in `game/table.js` draws it, `desk()` in `game/world.js` brings the camera to your row, `node tools/drawer.mjs` is its robot. A page with the drawer only meets friends with the drawer. Later take out `fan()`, `#calls`, `tools/row.mjs` and the switch, and raise `VERSION` in `game/net.js`.
10. The look of the game: one sign, one colour; the monster goes over the edge of its card, the ace climbs out of his. `?look=0` shows the one before it (without the drawer); **the way back for everybody** is `<script>window.LOOK = 0</script>` before that line in `index.html`. On home a few specks of light rise slowly (`.l3v`, off with reduced motion) and the painted ace stands free in his painted place; `?stand=card` puts him in his card there, `?stand=plain` shows the pages without the card, `?ground=print` the grounds in one colour. The parts: `game/look3.js` and `game/look3.css`, called from a few places in `lobby.js`, `table.js` and `world.js` that ask for `NEW`; the pictures in `assets/look3/` are drawn from the game's own models by `tools/base.mjs` and `tools/places.py`; the painted cards are the game's own (`viewer/over.js` is the only list, so a newly accepted card shows here by itself). `free_<slug>.webp` is a painted ace without a card for home, taken in by `tools/painted.py`; his place comes in by `tools/glow.py`; sizes and places stand in `assets/look3/look.json`. The free Ashkarion on home comes from a painting that the owner has not accepted as a card. Only Dragon against Shark has been tuned by eye.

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
| **New card pictures** | Goal 3. Monsters are called up, spells are the blow ([Art](docs/plans/handoff/ART.md)). Of the six ritual cards only Feeding Time still uses a borrowed file. |
| **Life points, buttons, turns** | The design is in `docs/plans/duel/PLAN.md`. Try it with a real first-time player. Fresh AI reviewers only tried it in a browser. |
| **Screens like a game** | Goal 2, [the picked direction](docs/plans/handoff/SCREENS.md) is built for every deck and is the look of the game. Open: every deck but Dragon and Shark by eye, a real phone, a few pages on an upright phone. |
| **Tutorial** | Planned. The current [rules replay](docs/plans/handoff/TUTORIAL.md) finishes with 2,900 or 2,800 life against zero. The old exercise numbers need correction before implementation. |
| **Full picture review** | The historical 249 entries in `docs/plans/art/scenes.json` include unused keys and miss eight active calls. The current inventory covers 138 monster pictures, 72 spell pictures and 23 wide scenes. Rewrite any direction that cuts off part of a monster. No bulk replacement. |

## Owner decisions
- **Art direction.** The first test of a card picture: at card size, beside real trading cards, does it read as one? One dramatic moment, whole monster, strong light, our own style. `docs/plans/paused/paint/shark.jpg` shows what is not wanted.

- Home and choice of decks: "Not like a game". Deck page and match-up: "Too complicated".
- Is it clear how your ace comes? "Confusing".
- **Monster design.** A babies are small and round. B important monsters stay small with lots of detail. C aces are large and detailed. Let decks such as Hero keep their own shape and story when this does not fit. These tiers guide the look of a deck. They do not change levels or rules.
- **The island is a story mode.** Three islands, seven lands, tap and glide in 3D, computer rivals first, lands that favour certain decks. Create an original world, story and cast. One land and one chapter first, with its own save. Balance is not solved, so no stakes yet.
- Try private app prototypes for Steam on Mac and for mobile. Keep them separate from the web release.
- Knows a beginner who can test the tutorial.
- Questions come as a page to tap, one at a time with large pictures, not as text in the chat. `docs/plans/paused/ask_page.html` is the last one, as a pattern: it ran as a private page inside the former helper's program, which also kept the answers. If yours has nothing like it, a plain web page that ends with a short text to copy back into the chat is enough. The owner is reached only in the chat where you were started.

- **Private versions open silent.** The owner: "for test game can u mute the sound by default". Every version made for the owner to try starts with sound and music off and the settings turn them on (`set.fx` and `set.music` at 0, in the private build only). The public game keeps its sound.
- **No half versions to play.** 28 December, evening: "I don't wanna play it I just wanna review the final game when it is ready". Everything unfinished comes together in one private final version; we play and test it ourselves; the owner reviews it once. Before that only pictures or films that need the owner's eye, and into the public game only what already has a yes, and plain repairs.

## Waiting for the owner
In the game since the evening of 28 December, each with the owner's yes: twenty repaired monsters (Stegorin and Corvantis last, their old models with round tips and tops), all signs that could be misread, the new entrances of 39 monsters (and the attacks of Ankylord, Domelet and Pipraptor), 60 more card pictures, 17 of the nineteen after them and five of the last ones.

Being made again, shown to the owner before anything goes live:
- moves. **Picked and in the game:** the six sharks, and the entrances of Vigilette (1), Catenyx (2) and Tetranyx (2). A shark on his way home is waited for, 1.8 seconds at most. Still being made, for the final version: Velocyne with stiff wings ("it suppose to be riged"), Vigilette's wings off the turning ring, small bends of Skirrow, Vexillor and Coilopter, the rests of the sharks each with a rhythm of its own, Carcharion's entrance, Nodurath, Holdfast, Stegorin, Tricerion. Every other machine was measured: nothing bends
- Regnath: **picked: body A**, the proportions of a real skeleton; he goes in with moves made for it, which are shown first
- Racer: **picked: the row that keeps today's monsters** (Kartouche, Rimbolo, Driftara, Quartermane, Monopard, Endurion, Torquebull), but "replace one jet with the spinning disk one": Behemotor came back as a middle monster in place of Monopard. **"Racer row: yes, with Torquebull 1"**: the ace of today stays
- the versions of the ten small objects without eyes are **picked**: Trochelios 1, Engrenix 1, Quadrixel 2, Cabochip 2, Gaussel 1, Sondelle 1, Benbenor 2, Kartouche 2, Rimbolo 1, Kabinou 1 (Kabinou is in no deck for now)
- the last cards: **21 of 25 picked.** Stegorin 2, Corvantis, Driftara, Quartermane and Endurion are in this version. Regnath 1, Feeding Time 2 and the cards of monsters that are not in the public game yet come with the final version. Finnarel, Lamnette, Gaussel and Behemotor were not accepted, no reason given: two new versions each are painted and wait for the owner's pick. If no Behemotor is taken, his body changes first (test viewers say the thin hull looks stuck on the disk), then the picture
- the number on Dawnkeel's wing read as broken letters and is gone, the number on the tank guard is no longer mirrored
- fifty pictures were cleaned of marks that looked like letters, signs or repairs, faults only, the look unchanged. The gate, the rope and the paper strips of the Yokai deck are signs of a living religion and get a plain shape in the final version

Arranged anew: Greek, Plant, Magician, Shark, Clockwork, Puppet, Pixel, Norse, Tech, Starship, Dragon, Sports and, since the afternoon, Egypt (Benbenor, Khepsol, Akridos, Papyrath, Mantepher, Selkarth, Khepharon), and Racer (Kartouche, Rimbolo, Driftara, Quartermane, Endurion, Behemotor, Torquebull). They are part of the one final private version, without eyes on small objects, and go into the public game after the owner has reviewed it.

Open on 28 December, each shown on a private page, none of them a yes yet:
- the one final private version: the match of eight alone and with friends, fourteen rearranged decks at true sizes, the small objects without eyes, the last moves (Velocyne with stiff wings, Regnath on body A), painted aces on the home page, every ace climbing out of his card, a shorter wait after the blow. None of it goes to the play link before the review. **Ready since 28 December, 23:10 UTC:** the whole chain is green on it, every deck played three others twice, friends played with two and four browsers. Not tested: a real phone, Safari, two phones in one match, the sound. It waits for the owner's one review

Later, asked for by the owner: another difficulty (ask which way first), the piles on an upright screen.

One question at a time, in the order of the six goals. Before each of these ask again: spending or renting, opening an account, accepting terms, signing, sending to a store or tester, installing on the owner's devices.

## Known problems
The whole list, with what is proven and what is only reported: **`docs/OPEN.md`**. The most important:
- Nobody has tried it on real phones: speed, memory, a duel between two phones. No newcomer has played it.
- The original balance sample found Trooper over Cake at 79% and Sports over Dragon at 72%. Other deals exposed more uneven pairs. [Use the actual seeds and rules](docs/plans/handoff/BACKLOG.md).
- One card that calls an ace still wears an old picture: Feeding Time.
- At the table, found by fresh players on 28 December: the rival's cards pass by too fast to read. Three plain faults of the same day are mended (a card that can be played and set, an attack dragged from the body of a monster, the rival's card while a question is open).
- Weakest attacks: heliantheon, dravenna, sylvagrand, khepsol, domelet.
- Only one unfinished duel is kept; a second one overwrites it.
- A full table, five great monsters against five, needs about a tenth more memory for textures than we allow.

## Where it goes from here
The six goals at the top, in that order. Attacks, tutorial, more monsters and decks wait.

- **Steam on Mac and mobile.** Private prototypes only. Before distribution, settle the following.
  - The private kit bundles the local game files, fonts, three.js and PeerJS. It has separate unsigned Apple silicon and Intel bundles, Linux smoke evidence, a Steam launch layout and projects for iOS and Android. The Linux executable resumed and finished a duel. An offline phone simulation restored a save and finished after the web server stopped.
  - A staged project or an inspected Mac executable still needs a device test. Check saves, offline solo play, sound, memory, controller, interruptions and the friend link. The owner chooses devices and stores.
  - A duel with a friend uses a free public meeting server of PeerJS. A sold game should not depend on it.
  - To find out before promising anything: fees and rules of the stores, signing for the Mac, and what must be said about pictures made with a picture model.

## How to work with the owner
- Show, do not tell: a real picture or a playable link, few words, plain language. Drafts first, then build what was picked. The last round failed because we built before asking, and because blind judges liked what the owner did not.
- Write every new word of taste into `docs/STYLE.md` and every lesson into `docs/LESSONS.md` in the same commit.
- Everything is original: no names, pictures or texts of other games. No money without a yes. No names of people in code or commits.
