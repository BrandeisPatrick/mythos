# Unfinished work, paused on 26 December 2026

Nothing here is in the game. The play link is version c3a0238 and works. When a piece is finished, take its files out of this folder. The order the owner chose: art, life points and buttons, fights, tutorial, more monsters.

## 1. Card pictures: `paint/` (UNFINISHED)
A stronger free picture model draws the whole card anew and keeps to a picture of our monster. One is finished: `shark.jpg`, three and a half minutes on four processor cores. **The owner has not yet said yes to it** (only to painted places behind the monsters), so nothing goes into the game before that.
- `bash get_model.sh` fetches the model (4.4 GB). `venv/bin/python paint.py` paints one picture, `venv/bin/python batch.py jobs1.json out` the next nine: dragon, dragon rider, cuckoo clock, meteor, masked hero, knot dragon, cheeseburger, puppet theatre, wide shark. **None of the nine is done.** Their starting pictures are in `refs/`.
- It needs almost 12 GB of memory. The dragon was killed twice and the rider once, because other work ran beside it: **run it alone**, no film and no browser at the same time.
- The scripts were changed to run from this folder after the shark was made and have not run in this form.
- `easel.patch`: the older way of painting (`blender/scene/`, our own mix of three styles), stopped because the owner picked none of its pictures. Kept for its useful parts (posing, light, framing). `git apply docs/plans/paused/paint/easel.patch`; the same as commits in `easel.bundle`.

## 2. Screens that look like a game: `screens/` (UNFINISHED)
Drafts of home, decks, deck page and match-up. `sheet.jpg` shows the two that exist: A the living world (above), C the big show (below). B, the things of a player (deck boxes on a table), has only its beginnings and no picture. Nobody has judged them, the owner has not seen them.
- Seen so far: in C the great key covers the end of the name, and "You start" can hardly be read.
- `sources.tgz` holds pages and scripts; the cut out monsters are made anew by the scripts. Letters of C: Kanit, Racing Sans One, Reggae One, Saira Extra Condensed.
- Next: finish B, repair, then the owner chooses. `ask_page.html` is the page of the last questions (it kept the answers in a small database of the place where it was shown, and its pictures lay beside it, so here it is only a pattern); `ask_test.mjs` taps through it.

## 3. Life points, buttons, turns: `duel/` (UNFINISHED)
The design was decided after three drafts and tests with newcomers on still pictures: `PLAN.md`, drawings in `drawings/`. All its points are built, on top of this branch, but kept out of it on purpose, so that the branch stays what the play link shows.
- **To take it in:** `git apply --index docs/plans/paused/duel/duel.patch` from the top of the repository. The same as single commits: `duel.bundle` (`git fetch docs/plans/paused/duel/duel.bundle refs/tmp/duel`; needs the whole history, not a shallow copy).
- **Proven:** every robot of `tools/chain.sh` is green on it (391 rule tests), first alone and then once more joined with this branch.
- **Not proven:** nobody who is new to the game has seen it, nobody has judged the last pictures, and it was never tried on a phone. `states.mjs` photographs every state of the duel, `whole.mjs` plays through one (both expect to lie in `build/hud/`).
- **Still to do:** calling the ace. The owner finds it confusing; this work did not change that yet. Then show the owner before and after, run `tools/chain.sh`, release.
- `PLAN.md` was written before the four ways of calling the ace; where they differ, `docs/PLAY.md` is right. Drawings 16 and 25, which it names, are not kept.
