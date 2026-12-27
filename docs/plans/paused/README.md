# Unfinished work, paused on 26 December 2026

**Since 27 December 2026, evening,** card pictures and screens have a new direction, see [the handoff](../../../HANDOFF.md). The six paintings are not used. The recipes below still show how the free picture model runs.

**Checkpoint on 27 December.** Use the [new work index](../handoff/README.md) for tasks, evidence, named kits and stop points. This folder preserves older source material. Art and screen drafts stay private. The [controls](../handoff/CONTROLS.md) are live. The [archipelago](../handoff/ISLAND.md) is a future project. Archive its three unapproved looks and ground experiment. No scene or vote now.

## 1. Card pictures · historical recipes

[Art comparison `fac57b9c14`](../handoff/ART.md) is closed. The model may redraw both monsters and places. Six paintings were preferred and four comparisons had no winner. Work privately on the six ritual scenes first. Leave all game files unchanged until each replacement has been reviewed and tested. Older forms, comments and trials describe earlier states.

These commands reproduce the original comparison. Run in a private copy of `paint/` outside the checkout. `bash get_model.sh` fetches the free 4.4 GB model. `venv/bin/python batch.py jobs1.json out` runs the first nine attempts. Use the private recipes linked in the art handoff to reproduce the selected retries. The following command reproduces the earlier shark.

  ```
  venv/bin/python paint.py shark2.png "Redraw this creature as a premium fantasy trading card illustration, painted by a master anime key artist. Keep exactly this creature: its colours, markings, horns, proportions. The whole body is visible, nothing is cropped. Rich painted detail in scales and light, sharp clean edges, strong rim light, deep shadows, dramatic depth, no text, no border. The gigantic dark blue shark with white belly bursts out of a huge storm wave, mouth wide open, a tiny sailing ship below shows its size, spray, thunder clouds, one ray of light." 512 768 1 4 refs/megalorn.webp
  ```
- It needs almost 12 GB of memory. The dragon was killed twice and the rider once, because other work ran beside it: **run it alone**, no film and no browser at the same time.
- Tried from a fresh copy: this very command made the same shark again (77 s to load, 268 s in all). The private trial ran `batch.py` successfully with all 26 model files verified.
- `easel.patch`: the older way of painting (`blender/scene/`, our own mix of three styles), stopped because the owner picked none of its pictures. Kept for its useful parts (posing, light, framing). `git apply docs/plans/paused/paint/easel.patch`; the same as commits in `easel.bundle`.

## 2. Screen directions · comparison closed

The owner chose **None of these** on [image revision `2a9216f419`](../handoff/SCREENS.md). Keep today’s live Home, deck selection and match-up. Do not build or release A, B or C. No reason was given. A fresh redesign remains open for successors. The separate [style check](../handoff/style/README.md) still needs owner confirmation before transfer.

The historical `screens/sheet.jpg` contains A and C. The closed comparison covered nine pictures across A, the rendered B and the repaired C. Keep the private comparison read-only. The three Kitchen detail views remain in the earlier archive. The private kit contains source, raw renders and historical replay checks.
- The old C loses labels, overlaps the name and makes the starter hard to read. The recovered private direction fixes those problems.
- To open them: `mkdir -p build/screens && tar xzf docs/plans/paused/screens/sources.tgz -C build/screens`, start the little server at the top of the repository, then `/build/screens/A/index.html` and `/build/screens/C/home.html`, `decks.html`, `deck.html`, `versus.html` (the pages need this depth). Tried in a fresh copy: A is complete; in C five words drawn as metal were never made (`w_duel`, `w_choose`, `w_kitchen`, `w_shark`, `w_vs` in `C/art/`), so its great keys are empty; B has no pictures.
- The scripts beside them (`src/`, `make/`) are run from the top of the repository, want Blender and the film kit `docs/plans/art/tools/M` copied to `build/art/work_M`, and were not run again since their paths were changed: take them as a pattern. Letters of C: Kanit, Racing Sans One, Reggae One, Saira Extra Condensed.
- Keep `ask_page.html` and `ask_test.mjs` as historical examples. Ignore the reply controls in older copies. Do not reopen this comparison.


## 3. Duel controls

The saved design has been applied. Its [plan and drawings](../duel/PLAN.md) moved out of this folder. The bundle, patch and picture scripts are historical references. Do not apply the patch a second time. The current calling rules are in [Play](../../PLAY.md). Check the named action and its cost with a first-time human player.
