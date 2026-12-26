# Unfinished work, paused on 26 December 2026

These items are outside the live game. The controls patch is being tested on a side copy. The play link is version c3a0238 and works. When a piece is finished, take its files out of this folder. The order the owner chose: art, life points and buttons, fights, tutorial, more monsters.

## 1. Card pictures: `paint/` (UNFINISHED)
A stronger free picture model draws the whole card anew and keeps to a picture of our monster. One is finished: `shark.jpg` (Megalorn, made from `refs/megalorn.webp`), about four minutes on four processor cores. **The owner has not yet said yes to it** (only to painted places behind the monsters), so nothing goes into the game before that.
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

## 3. Life points, buttons, turns: `duel/` (UNFINISHED)
The design was decided after three drafts and tests on still pictures, in which AI helpers played newcomers; no real person has tried it: `PLAN.md`, drawings in `drawings/`. All its points are built, on top of this branch, but kept out of it on purpose, so that the branch stays what the play link shows.
- **To take it in:** `git apply --index docs/plans/paused/duel/duel.patch` from the top of the repository. The same as single commits: `duel.bundle` (`git fetch docs/plans/paused/duel/duel.bundle refs/tmp/duel`; needs the whole history, not a shallow copy).
- **Proven:** every robot of `tools/chain.sh` is green on it (391 rule tests), first alone and then once more joined with this branch.
- **Not proven:** nobody who is new to the game has seen it, nobody has judged the last pictures, and it was never tried on a phone. To look at it after taking it in: `mkdir -p build/hud && cp docs/plans/paused/duel/*.mjs build/hud/ && node build/hud/states.mjs only=01_table_at_rest`; pictures land in `build/hud/s1/`, all names of states are in the list `S` in the script, without `only=` it makes all. `whole.mjs` plays through one duel.
- **Still to do:** calling the ace. The owner finds it confusing; this work did not change that yet. Then show the owner before and after, run `tools/chain.sh`, release.
- `PLAN.md` was written before the four ways of calling the ace; where they differ, `docs/PLAY.md` is right. Drawings 16 and 25, which it names, are not kept.
