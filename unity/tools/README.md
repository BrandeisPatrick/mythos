# Tools of the Unity version

Run them from the top folder of the repository. The first two need nothing but Node.

## `export-data.mjs`: the shared card data
`node unity/tools/export-data.mjs` reads the browser game's own modules and writes `unity/Mythos/Assets/Mythos/Resources/mythos-data.json`: rules, spells, decks, effects, all monsters and the retired ones that the tests still play. Never change that file by hand.

- Run it after every change of cards, texts, decks or numbers in the browser game.
- `--check` writes nothing and ends with exit code 1 when the file is out of step.

## `golden.mjs`: the recorded duels
`node unity/tools/golden.mjs` plays duels in the browser game's rules and writes a short sum after every step to `unity/Mythos/Assets/Mythos/Rules.Tests/Golden/`. The C# tests play the same duels and must reach the same sums. It prints how often each move, answer and event occurred, and what never did.

- `ai.json`: 506 duels of computer against computer, every pair of decks once in each order.
- `moves.json`: 460 duels moved by a seeded generator, with allowed and refused moves.
- `--check` plays them again and names the first duel and step that differ, with exit code 1.
- `show ai Dragon Fish 12` or `show moves 29 28` prints the full text behind one sum. Print the same step in C# and compare the two.
- Run it when a change of the rules in the browser game is meant, after `export-data.mjs`. The C# tests then fail until the change is carried over.

The reference replays are in `unity/Mythos/Assets/Mythos/Rules.Tests/Golden/`.

## `export.sh`: models, pictures and sounds
Calls the browser game's `tools/unity.mjs` for this project and runs all checks. The full interchange files stay in build/unity. pack.mjs produces the smaller player resources described in [the guide](../README.md).
