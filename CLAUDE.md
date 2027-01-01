# mythos

A 3D card duel built in Unity, with monsters made in Blender. Ship every platform from `unity/Mythos/` at the same revision. Use touch, mouse and rendering settings to adapt to hardware. The old web sources and migration fixtures are for reference.

- **New here?** `HANDOFF.md` says what exists, what is half done and what waits for the owner. Keep it true: change it in the same commit that changes the state.
- **Taste:** read `docs/STYLE.md` before you make or change anything that is seen, moves or is played. It wins over every other file. Whenever the owner of the game says something about how it should look, move, feel or play, add it there in the same commit: the rule in its section, a line in the diary. Keep it one page: replace what is no longer true instead of adding beside it.
- **Factions:** `docs/FACTIONS.md` is the design system of the coming redesign. Use it for any new duelist, place, ace or summon. Keep decided and open apart.
- **Picks:** whenever the owner chooses or refuses something, add the lines to `docs/picks.csv` and the round to `docs/PICKS.md` in the same commit.
- **Lessons:** read `docs/LESSONS.md` before you build, animate or review; add what you learned in the same commit.
- **Tests:** `npm test` for the rules, `bash tools/chain.sh` for everything before a release, `bash tools/release.sh` puts a tested version on the play link.
- **Looking at movement** uses the Unity player. Run `node unity/tools/play-motion.mjs phone` and follow the [two-seat review instructions](unity/README.md#review-movement).
- **Monsters:** one script each in `blender/monsters/`, the kits of the decks in `blender/decks/`. `blender/README.md` says how they are built and packed.
- Write plainly in code and commits; no names of people, no names of models (the address a tool downloads from may name one).
