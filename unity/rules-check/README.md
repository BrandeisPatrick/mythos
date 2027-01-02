# Test the C# code without Unity

Run `npm run unity:test` with .NET 10 on PATH, or put the SDK in `unity/.tools/dotnet`. The first run downloads NUnit and the .NET Standard 2.1 reference pack. The runner compiles the same sources as Unity. Use `bash unity/rules-check/run.sh --where "class =~ Golden"` to check only the reference replays.

Run the Unity player as well to verify graphics, import settings and platform-specific behavior.

`bash unity/rules-check/line.sh` plays duels between two players over the local relay, without packages and without Unity.

## Play the four hardest pairings

Run `bash unity/rules-check/matchups/run.sh 1000 314159` for 64,000 games of the Unity rules. Omit both numbers for a quick run of 2,560 games. The arguments are deals per seating order and the starting seed. Run `node unity/tools/export-data.mjs --check` first.

Each pairing plays both orders. Keep the same deal seed for every list and strategy, then repeat with the seats reversed. Unity shuffles by seat and gives the second player an extra card. The seed increases by 7,919 per deal and by 131 per pairing.

- Normal uses the usual computer player for both sides and tests all four combinations of starter and suggested decks. The alternate list comes through the same builder, save and deal path as the editor.
- Early spends an eligible Pit or Mirror when the usual player would pass. Save holds the same responses against visible tier-zero threats below 2,000 ATK while above 3,000 life. Both sides follow the same policy. In these runs only the underdog swaps lists. These seven decks do not exercise Starship's shield.
- Results go to `build/matchups/<deals>-<seed>/`. Check `games.tsv` for decisions and errors, `lists.tsv` for deck contents and `summary.tsv` for outcomes. A is the favourite. B gained and B lost count changes from the two starter decks for that strategy, seed and seating order. Shark appears as Fish and Cake as Candy in the data.

The four response columns count individual Pit and Mirror decisions that changed for each deck. One game can have several changes. Compare the opportunities before interpreting win rates. Dragon has a Pit and no Mirror in both lists.

An unfinished game, missing result or exception fails the run. The policies explore computer play. Human strategy, deck strength and first-use difficulty still need separate player sessions.
