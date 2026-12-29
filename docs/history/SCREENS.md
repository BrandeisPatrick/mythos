# Home, decks and the match-up

**Reopened on 27 December 2026, evening · goal 2.** The owner wants the polish and flow of the best digital duel games, from home to deck, match-up, duel and result: cards that travel as real objects, a table that reacts, strong moments, clear state. Today's home is "not like a game", today's deck page and match-up "too complicated".

- **The key: flat and not distracting** (the owner, the same evening). Buttons, panels and labels are plain and quiet, the cards, monsters and table carry the show. [Style](../STYLE.md#interface)
- **Card art is the ground** of every screen outside the duel: one large trading card picture of a monster, the flat interface on it. The choice of what a spell calls and costs is to be redrawn too, with the best digital duel game as the yardstick.
- **Yardstick for every screen, home to result: the interface of Master Duel.** Look at real pictures of its screens first, learn order, clarity and flow, copy nothing. Each draft says in a few words what was learned.
- **Picked on 27 December, night: "3 but i like 2 card style".** Direction 3, one sign, one colour: every deck has one sign and one colour, card art lies dark behind the screen, only the ace stands in full light, one filled key. From direction 2, the card is a window, comes what the owner likes about its cards: "it goes out of frame that is cool". Wherever a card is shown large, a part of the monster breaks over the frame, and the called ace climbs out of his card. Name and numbers stay uncovered.
- **It is the look of the game**, for every deck: "New look: yes, for everybody." (the owner, 28 December). `?look=0` shows the one before it. Next: every other deck by eye as Dragon and Shark were, and a real phone. How it is built: [Handoff](../../HANDOFF.md), point 10 of the work in progress.
- The limits stay: no film cuts, shaking or flashes, little text, no arrows or badges on targets.
- Living world, Deck boxes and Big show do not come back. Everything below this list was written before the new look.
- `docs/research/DUEL_REVIEW.md` and `UI.md` are older than today's game. Check each point.

Branch `bp/confident-ride-y6ram9` at game source `56faf8b046de75238973c65363395824de8a8a2a`. Follow [the current order](../../HANDOFF.md) for screens and [fights](../plans/ATTACKS.md). Island is deferred. Keep the [duel controls](CONTROLS.md), existing friend entry and [lesson hooks](../plans/TUTORIAL.md). Read [Style](../STYLE.md), [Lessons](../LESSONS.md), [Open](../OPEN.md#pages-outside-the-duel) and the [historical screen notes](paused/README.md).

## Archived screen comparison

Keep the private comparison and `Mythos-game-screens.html` for read-only reference. Each study shows **Home**, **deck selection** and **match-up** beside today’s screens. Ignore any voting controls in older copies. Do not reopen this vote. The checks below are observations from the study team. The owner did not cite them as reasons.

| Rejected direction | What it showed | Historical design checks |
|---|---|---|
| A · Living world | The creature stands in its own setting. Nearby worlds lead to the next deck. | Do the unlabelled glass controls make sense? Can a newcomer see who starts? Make the Kitchen price clear when an ingredient is repeated. |
| B · Deck boxes | Pick a physical box from a shelf. The open box reveals Clubossus and Cook. Two rival cards face one another. | The shelf’s 23 small colour tabs need a larger selection surface. Two patties and two cheeses overlap in the still. Check whether the player can count both pairs. Keep the whole approved illustration visible on a final box. |
| C · Big show | Bold deck names and a large action key against a split background. | Keep faces, labels, turn and action separate on small screens. Check that the other decks stay recognisable beside the current one. Keep movement calm. |

This decision covers screen design only. Card art, monster shapes, size trials and the Island look have their own decisions. Never promote the stills, experimental pictures or Blender files to game assets by copying a folder.

## Evidence and reproduction

**Closed comparison `2a9216f419`.** The SHA-256 of the nine design JPEGs, joined in A, B, C order with Home, Decks and Versus within each, is `2a9216f419d9427f74b16bb1fd4bdcb607728a2dbeefa44b14ce37ecc3823dce`. The archive includes three 844 × 390 public captures. In a fresh phone-sized browser, visit Home and tap Decks, Back and Duel. Wait for Dragon and Kitchen, their card rows and the starter. The verified capture used a warmed second entry through Rivals. Both title rows, all cards and the first player were visible at 100% loading. The home page, lobby, table and stage matched the live build. Before the vote closed, the hosted review passed ten sizes down to 320 × 568 and 568 × 320. The offline copy passed 390 × 844 and 844 × 390. All four choices generated independent text with automatic and manual copy routes tested. Actual device checks remain open.

**Historical study set.** `Mythos-screens.html` and `Mythos-screen-sources.zip` include a fourth view, Kitchen deck details. Keep those three extra stills for reference. The vote covered the nine design images above.

The four A screenshots come directly from `docs/history/paused/screens/A_*.jpg`. B previously had source and no pictures. The private kit recovers the source, uses existing game images in place of missing local art paths, converts the included game fonts for Blender, builds the existing Clubossus model in scratch and renders the four scenes. This is a menu study. No new monster or rig was made.

The old C files referenced missing images for Duel, Choose, Kitchen, Shark and VS. The private recovery builds labels with the existing SVG lettering, moves names clear of the main action and makes “You start” legible below VS. The capture checks read the labels, their bounds and their separation from the main keys. The old `sheet.jpg` and `sources.tgz` alone cannot reproduce the repaired comparison.

**Checked on the earlier twelve-view gallery.** All four B scenes were rendered first at 422 × 195 and then at 1688 × 780. All 12 final stills were visually reviewed. Local HTTP and the portable file each passed Chromium checks at 844 × 390, 390 × 844, 667 × 375, 568 × 320, 320 × 568 and 1280 × 720. Each run opened all 12 views, checked image loading and layout, selected each option, deferred, reloaded, edited and exercised the manual copy fallback. The two formats produced identical Home captures at 844 × 390 and 390 × 844. These checks cover the gallery. No rebuilt lobby or physical phone was tested.

### Historical kit replay only

Use the private `Mythos-screen-sources.zip` in its own directory. Its README covers the fonts, Blender setup and exact inputs. The gallery can be checked directly from the included stills. On Linux run the following from the extracted kit with Node 22 and Playwright Chromium.

```sh
sha256sum -c SHA256SUMS
npm ci
npm run build
npm run overview
npm test
```

The kit’s `npm test` checks the earlier gallery only. Its local HTTP server binds to loopback and closes after the run. `results/screens/checks/checks.json` records the format, viewport and result. `results/screens/checks/overview-ABC.jpg` shows all 12 pictures. Keep these private.

To reproduce the historical stills, prepare `MYTHOS_ROOT` as in [shared setup](WORK_INDEX.md). Use Python 3.12 with FontTools and set `BLENDER_PYTHON` to the separate Python 3.13 interpreter with bpy 5.3.1, NumPy and Pillow. Use the small run first. One renderer at a time on a shared CPU. No rental or additional model service is needed.

```sh
python3.12 screens/prepare.py
RENDER_SCALE=0.25 SAMPLES=3 nice -n 10 bash screens/render.sh
```

Inspect `work/looks/build/screens/B/tmp/out/` before continuing. For an unchanged B use the supplied `renders/*.png` in that folder instead of rendering again. The script accepts a page name such as `deck` to repeat only the Kitchen view.

```sh
RENDER_SCALE=1 SAMPLES=10 nice -n 10 bash screens/render.sh
node screens/capture.mjs A B C
npm run build
npm run overview
npm test
```

The browser photographs the 844 × 390 stage at double resolution. The prepared layouts are fixed composition references. The comparison gallery can fit a portrait browser, but none of the stills proves an upright game layout.

## Future redesign for successors

1. **Design owner** starts from the live menus and confirmed style guidance when the task resumes. Prepare genuinely different private concepts. Compare the same three screens with the live path. Wait for the owner to select a new direction before implementation. Record the actual preference in Style and the handover. Preserve approved favourites and the single wide picture behind each menu. Present the next rival on the main action. Keep secondary controls quiet, use short labels and leave room at the edges for phone cutouts.
2. **Navigation implementer** owns `game/lobby.js`, `game/lobby.css` and the matching parts of `index.html`. Start with Dragon Home, its shelf or selector, Kitchen detail and Dragon against Shark. Reuse the live page transitions, `take`, `label`, `enter.deck`, `vs` and `result`. Keep Decks, favourites, sorting, the 22 rivals, card detail, Friend and Settings reachable. The four pictures illustrate different cases. Selecting Dragon must never open Kitchen by mistake.
3. **Scene implementer** owns `game/stage.js` and coordinates with the loading code in `game/opening.js` and `game/read.js`. Use offline renders or approved paintings behind real controls. Keep actual hit areas and accessible text separate from the picture. Never use the tiny shelf swatches as the only way to select a deck. Extend the picture at its edges. Honour reduced motion, late images, offline recovery and Back. Do not mount a live Blender scene on Home.
4. **Rules reviewer** checks `game/decks.js`, `game/decks.test.js`, `game/rules.js`, the stories and `assets/scenes/index.json` together. Show one calling idea, then offer Cards for detail. Clubossus takes a bun, two patties and two cheeses through Cook. Check quantities from current recipes, including smaller dishes that can count towards the total. Never infer the price from a draft image.
5. **One table integrator** owns `game/table.js` and coordinates the tutorial entry. Keep Island deferred. Preserve Continue, invitations, reconnect, scores and the dormant `lobby.lessons` interface. Do not replace ordinary duel saves or let a late opening picture cover the board. Keep the current limitation of one saved solo duel visible in the test notes.
6. **Independent reviewer** walks the four real pages on a disposable profile and compares them with the live version before extending the treatment to every deck. Check all 23, including the dim Cuculore thumbnail, the Clockwork title near its sign upright, long names, the fullest recipe and scrolling in How to play. Narrow changes to their own pages. Repeat the hand taps that once moved a card under a finger.

## Real entry and release checks

Run these from the **game checkout** only after implementing a newly approved design. The gallery run cannot substitute for them.

```sh
node --test game/decks.test.js
node tools/pages.mjs w=844 h=390
node tools/pages.mjs w=390 h=844
node tools/pages.mjs w=667 h=375 calm=1
node tools/hand.mjs size=852x393 notch=1
node tools/play.mjs duel w=1280 h=720 seed=7 decks=1
node tools/play.mjs duel w=390 h=844 seed=9
node tools/resume.mjs 1280 720 1
node tools/pair.mjs
```

Use `python3 -m http.server 8120 --bind 127.0.0.1` and open the root without a test query. Go from **Home → Decks → Kitchen**. Check the ingredients, inspect a card, go Back, choose Duel, read who starts and make the first summon. Leave, reload and Continue. In a fresh profile repeat with Dragon. Try Rivals, Friend, Settings, keyboard navigation, a slow first load and disconnect. Capture the same path before and after. Measure Home controls at least 44 × 44 CSS pixels. Ask a newcomer to find and start a duel without coaching. Use [real-device checks](../plans/DEVICES.md) for the phone and two-player gaps.

**A menu release needs** a direction the owner has selected, the new screens in the actual game, art that is permitted and [the complete clean release checks](WORK_INDEX.md) on the integrated game. Show the owner a private before-and-after of the working path and record what remains unverified. Keep the live duel available throughout. A selection or a passing gallery test is never a game release.
