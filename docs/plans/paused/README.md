# Unfinished work, paused on 26 December 2026

The new art and screen drafts stay outside the live game. The approved archipelago follows the duel controls. Then come the screens, fights, tutorial and more monsters.

## 1. Card pictures: `paint/` (UNFINISHED)
The free model drew the shark in `shark.jpg` and the nine other proposals were tested privately. The comparison includes the original beside each trial. Keep the whole batch on hold until the owner answers. The instructions below reproduce the original tests.
- In this folder: `bash get_model.sh` fetches the model (4.4 GB). `venv/bin/python batch.py jobs1.json out` paints the next nine into `out/`: dragon, dragon rider, cuckoo clock, meteor, masked hero, knot dragon, cheeseburger, puppet theatre, wide shark. **All nine ran in a private copy.** Repeats and the owner’s review are in progress. Keep the trials out of the game until approved. Their starting pictures are in `refs/`. A single picture goes like this; these are the words, the size, the seed and the steps of the shark:
  ```
  venv/bin/python paint.py shark2.png "Redraw this creature as a premium fantasy trading card illustration, painted by a master anime key artist. Keep exactly this creature: its colours, markings, horns, proportions. The whole body is visible, nothing is cropped. Rich painted detail in scales and light, sharp clean edges, strong rim light, deep shadows, dramatic depth, no text, no border. The gigantic dark blue shark with white belly bursts out of a huge storm wave, mouth wide open, a tiny sailing ship below shows its size, spray, thunder clouds, one ray of light." 512 768 1 4 refs/megalorn.webp
  ```
- It needs almost 12 GB of memory. The dragon was killed twice and the rider once, because other work ran beside it: **run it alone**, no film and no browser at the same time.
- Tried from a fresh copy: this very command made the same shark again (77 s to load, 268 s in all). The private trial ran `batch.py` successfully with all 26 model files verified.
- `easel.patch`: the older way of painting (`blender/scene/`, our own mix of three styles), stopped because the owner picked none of its pictures. Kept for its useful parts (posing, light, framing). `git apply docs/plans/paused/paint/easel.patch`; the same as commits in `easel.bundle`.

## 2. Screens that look like a game: `screens/` (UNFINISHED)
Drafts of home, decks, deck page and match-up. `sheet.jpg` shows the two that exist: A the living world (above), C the big show (below). B, the things of a player (deck boxes on a table), has only its beginnings and no picture. Nobody has judged them, the owner has not seen them.
- Seen so far: in C the great key covers the end of the name, and "You start" can hardly be read.
- To open them: `mkdir -p build/screens && tar xzf docs/plans/paused/screens/sources.tgz -C build/screens`, start the little server at the top of the repository, then `/build/screens/A/index.html` and `/build/screens/C/home.html`, `decks.html`, `deck.html`, `versus.html` (the pages need this depth). Tried in a fresh copy: A is complete; in C five words drawn as metal were never made (`w_duel`, `w_choose`, `w_kitchen`, `w_shark`, `w_vs` in `C/art/`), so its great keys are empty; B has no pictures.
- The scripts beside them (`src/`, `make/`) are run from the top of the repository, want Blender and the film kit `docs/plans/art/tools/M` copied to `build/art/work_M`, and were not run again since their paths were changed: take them as a pattern. Letters of C: Kanit, Racing Sans One, Reggae One, Saira Extra Condensed.
- Next: finish B, repair, then the owner chooses. `ask_page.html` is the page of the last questions and `ask_test.mjs` the robot that tapped through it. Both are only a pattern: the pictures of the page and the place that kept the answers are not here.


## 3. Duel controls

The saved design has been applied. Its [plan and drawings](../duel/PLAN.md) moved out of this folder. The bundle, patch and picture scripts are historical references. Do not apply the patch a second time. The current calling rules are in [Play](../../PLAY.md). Check the named action and its cost with a first-time human player.
