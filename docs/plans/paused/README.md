# Paused on 26 December 2026

The owner asked for a pause. Nothing runs. The play link is version c3a0238 and works. Everything half done lies here, so that the work can go on from a fresh copy of the repository. When a part is finished, take its files out of this folder.

Order of the work, as the owner chose it: art, life points and buttons, fights, tutorial, more monsters.

## 1. Card pictures: `paint/`
A stronger free picture model draws the whole card anew and keeps to a picture of our monster. One is finished: `paint/shark.jpg`, 211 seconds on this machine. **The owner has not yet said yes to it** (only to painted places behind the monsters), so nothing goes into the game before that.
- `get_klein.sh` fetches the model (4.4 GB) beside itself, `klein.py` paints one picture, `batch.py jobs1.json out` the next nine: dragon, dragon rider, cuckoo clock, meteor, masked hero, knot dragon, cheeseburger, puppet theatre, wide shark. None of the nine is done.
- It needs almost 12 GB of memory. The dragon was killed twice and the rider once because other work ran beside it: **run it alone**, no film and no browser at the same time.
- `jobs1.json` points at pictures in `build/`; if they are gone, use the `_card.webp` and `_pic.webp` of the monster.
- `easel.bundle`: the older way of painting (`blender/scene/`), stopped, because the owner picked none of its pictures.

## 2. Screens that look like a game: `screens/`
Drafts of home, decks, deck page and match-up. `sheet.jpg` shows both that exist: A the living world (above), C the big show (below). B, the things of a player, has only its beginnings and no picture. Nobody has judged them yet.
- Seen so far: in C the great key covers the end of the name, and "You start" can hardly be read.
- `sources.tgz` holds pages and scripts; the cut out monsters are made anew by the scripts. Letters of C: Kanit, Racing Sans One, Reggae One, Saira Extra Condensed.
- Next: finish B, repair, then the owner chooses on the question page (`ask_page.html`, `ask_test.mjs`; new questions get new ids). Only then build.

## 3. Life points, buttons, turns: `duel.bundle`
26 commits on top of the branch: `git fetch docs/plans/paused/duel.bundle HEAD`, then look at FETCH_HEAD.
- Part one (aiming, the price of great monsters, life) passed all rule and browser tests at 36ec4a2. Part two (questions, turns, the end of a duel, words) is committed but **not tested**.
- Next: finish part two, test on people who do not know the game, repair, `tools/chain.sh`, release. Calling the ace must become much simpler in the same go: the owner finds it confusing.
