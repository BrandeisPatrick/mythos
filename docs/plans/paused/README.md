# Unfinished work, paused on 26 December 2026

**Checkpoint on 27 December.** Use the [new work index](../handoff/README.md) for tasks, evidence, named kits and stop points. This folder preserves older source material. Art and screen drafts stay private. The [controls](../handoff/CONTROLS.md) are live. The approved [archipelago](../handoff/ISLAND.md) has a ground experiment and a three-look review. Only after the visual pick comes 3D construction.

## 1. Card pictures awaiting two decisions

See the [current art handoff](../handoff/ART.md) before using the historical commands below. The nine selected trials and the earlier shark are available privately. A preference for one picture and permission to redraw a creature are separate.
The free model drew the shark in `shark.jpg` and the nine other proposals were tested privately. The comparison includes the original beside each trial. Keep the whole batch on hold until the owner answers. The instructions below reproduce the original tests.
- In this folder: `bash get_model.sh` fetches the model (4.4 GB). `venv/bin/python batch.py jobs1.json out` paints the next nine into `out/`: dragon, dragon rider, cuckoo clock, meteor, masked hero, knot dragon, cheeseburger, puppet theatre, wide shark. **All nine ran in a private copy.** Repeats and the owner’s review are in progress. Keep the trials out of the game until approved. Their starting pictures are in `refs/`. A single picture goes like this; these are the words, the size, the seed and the steps of the shark:
  ```
  venv/bin/python paint.py shark2.png "Redraw this creature as a premium fantasy trading card illustration, painted by a master anime key artist. Keep exactly this creature: its colours, markings, horns, proportions. The whole body is visible, nothing is cropped. Rich painted detail in scales and light, sharp clean edges, strong rim light, deep shadows, dramatic depth, no text, no border. The gigantic dark blue shark with white belly bursts out of a huge storm wave, mouth wide open, a tiny sailing ship below shows its size, spray, thunder clouds, one ray of light." 512 768 1 4 refs/megalorn.webp
  ```
- It needs almost 12 GB of memory. The dragon was killed twice and the rider once, because other work ran beside it: **run it alone**, no film and no browser at the same time.
- Tried from a fresh copy: this very command made the same shark again (77 s to load, 268 s in all). The private trial ran `batch.py` successfully with all 26 model files verified.
- `easel.patch`: the older way of painting (`blender/scene/`, our own mix of three styles), stopped because the owner picked none of its pictures. Kept for its useful parts (posing, light, framing). `git apply docs/plans/paused/paint/easel.patch`; the same as commits in `easel.bundle`.

## 2. Screen directions awaiting a visual pick
The historical `screens/sheet.jpg` contains A and C. The [current screen review](../handoff/SCREENS.md) also includes the newly rendered B and repaired C, all four views for each. The private kit contains source, raw renders and replay checks. The real menu has not changed.
- The old C loses labels, overlaps the name and makes the starter hard to read. The recovered private direction fixes those problems. Check them again in the chosen playable menu.
- To open them: `mkdir -p build/screens && tar xzf docs/plans/paused/screens/sources.tgz -C build/screens`, start the little server at the top of the repository, then `/build/screens/A/index.html` and `/build/screens/C/home.html`, `decks.html`, `deck.html`, `versus.html` (the pages need this depth). Tried in a fresh copy: A is complete; in C five words drawn as metal were never made (`w_duel`, `w_choose`, `w_kitchen`, `w_shark`, `w_vs` in `C/art/`), so its great keys are empty; B has no pictures.
- The scripts beside them (`src/`, `make/`) are run from the top of the repository, want Blender and the film kit `docs/plans/art/tools/M` copied to `build/art/work_M`, and were not run again since their paths were changed: take them as a pattern. Letters of C: Kanit, Racing Sans One, Reggae One, Saira Extra Condensed.
- Let the owner choose a look. Keep `ask_page.html` and `ask_test.mjs` as historical examples. The new review produces a short copy-back reply and never sends a choice automatically.


## 3. Duel controls

The saved design has been applied. Its [plan and drawings](../duel/PLAN.md) moved out of this folder. The bundle, patch and picture scripts are historical references. Do not apply the patch a second time. The current calling rules are in [Play](../../PLAY.md). Check the named action and its cost with a first-time human player.
