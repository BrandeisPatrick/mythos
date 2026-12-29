# How the rules are carried from JavaScript to C#

The browser game is the source. `game/rules.js` and `game/effects.js` decide what is right; the C# version has to give the same events and the same state after every move. Nothing in the browser game is changed for this.

## Names
- Same names, first letter large: `d.me.field[0]` is `d.Me.Field[0]`, `d.canAttack(z)` is `d.CanAttack(z)`, `STYLES` is `Styles`, `SPELLS` is `Spells`. A leading underscore or a trailing one is dropped.
- Parameters keep their order. Options objects become named optional parameters: `summon(id, { hidden, tributes, zone })` is `Summon(int id, bool hidden = false, List<int> tributes = null, int? zone = null)`; `start(z, { id, give, at })` is `Start(int z, int? id = null, int? give = null, int? at = null)`.
- `do(...)` is `Do(Move m)`. A zone or an id that may be absent is `int?`. "No zone" is null, never -1, except where the browser game itself returns -1 (`top`).
- Data: `Model.cs`. One class `Card` for cards and for monsters on the table. Static data: class `Book` (`Book.Styles["Fish"]`, `Book.Spells["mirror"]`, `Book.Effects["megalorn"]`, `Book.Needs`, `Book.Loops`, `Book.Like`, `Book.Answers`, `Book.Monsters`), filled once by `Book.Load(string json)` from `mythos-data.json`. `RULES` is the static class `Rule` (`Rule.Life`, `Rule.Hand`, `Rule.Second`, `Rule.Most`, `Rule.Zones`, `Rule.Copies`, `Rule.Spare`, `Rule.Tributes(level)`), read from the same file.
- Free functions of `rules.js` are static methods of `Deck` (`Deck.Build(monsters, style)`, `Deck.Knit`, `Deck.IsAce(info)`, `Deck.Renew`, `Deck.Outdated`) and of `Mind` (`Mind.Think(d, tricks)`, `Mind.Reply(d, ask)`).
- `minds[p]`: `d.Minds[p]` of type `Mindset`: `Mindset.None` (null), `Mindset.Ask` ('ask'), or `Mindset.Of(Func<Duel, Ask, int?>)`; `Mindset.Computer` is `reply`.
- `think(d)` returns `Func<List<Ev>>` or null, exactly as in the browser game: call it to play the move; null means `d.Finish()`.

## Traps
- `sort` in JavaScript keeps equal ones in order. `List.Sort` does not: use `OrderBy` / `ThenBy` or a stable insertion sort.
- `Math.round(x)` is `Math.Floor(x + 0.5)`. `Math.imul` and `>>>` need `unchecked` and `uint`.
- Absent, `null`, `false` and `0` are not the same in JavaScript. Look at each `??`, `||`, `=== undefined` and `?.` on its own.
- `{ ...x }` is a shallow copy (`Clone`). Lists inside stay shared.
- The order in which `rnd()` is called must stay the same, also in branches that look useless. `d.Rolls` is compared.
- Objects are walked in the order in which they were written. `Book` keeps the order of the file (lists or insertion order), `Object.values(this.cards)` follows the list given to the constructor.

## Language
C# 9, .NET Standard 2.1, no Unity types, no packages, nothing that needs reflection (the phone and browser builds cannot make code while running). No `record`, no `init`, no `System.Text.Json`. `Json.cs` is our own small reader.

## Comparing both versions
Both sides write the same text and compare a short sum of it.
- **Events:** each event as JSON with its keys in alphabetical order under the JavaScript names; keys that are absent, null or false are left out; numbers stay, also 0. Inside `card` only `extra`, `id`, `kind`, `slug`, `up`. No spaces.
- **State:** `ask`, `ids`, `phase`, `player`, `rolls`, `side`, `studied`, `turn`, `winner`, each object with its keys in alphabetical order under the JavaScript names. Keys that are absent, null, false, 0, an empty text or an empty list are left out, except `player` and `winner`: 0 stays, `winner` is left out while it is null. In lists an empty place is `null`. `type` is never written. `ask` is written like an event.
- **Sum:** FNV-1a, 32 bit, over the UTF-16 codes of `events + "|" + state`, as eight hexadecimal digits.

`unity/tools/golden.mjs` plays duels in the browser game's rules and writes the sums to `Rules.Tests/Golden/`. The C# tests play the same duels and must reach the same sums. `node unity/tools/golden.mjs show ...` prints the full text of one step, to find the first difference.

### Exactly
- **The duels:** the cards are the live monsters of `mythos-data.json` (`monsters`, without `old`) in the order of the file; each deck is `Deck.Build` of its own monsters, the styles are the two deck names (`Pixel`, not `Arcade`). `Minds` and `Choice` are set before `Begin()`. The generator of the moves is only in `golden.mjs`; C# reads the moves.
- **`ai.json`:** a list of `{ a, b, seed, steps, winner, turns, rolls }`, both sides `Mindset.Computer`. `steps[0]` is the sum after `Begin()`, each further one that after a step of `Think` (or `Finish`), until somebody has won.
- **`moves.json`:** a list of `{ a, b, seed, choice, moves, steps, winner, turns, rolls }`, both sides `Mindset.Ask`. `steps[0]` is the sum after `Begin()`, `steps[i + 1]` belongs to `moves[i]`: a sum, or `{ "x": message }` where the move is refused in exactly these words and nothing changes. A move holds only what is given: absent means null, `hidden` stands there only when it is true. `winner` is null when the duel was cut off.
- **Leaving out** is about the keys of objects only. What stands in a list always stays, also 0; an absent or null entry is `null`. In events and in `ask` an empty list stays (`"may":[]`), in the state it goes. Minus zero is `0`.
- **Order of keys:** by character code (`string.CompareOrdinal`). `card` of a `stopped` event is `true`, `from` is a text or a zone, `at` a number or a list, as in the browser game.
- **`due`** in the state: each entry is a list of three, `[from, n, not]`, with `null` for what is absent.
- **Sum:** starts with 0x811c9dc5; each UTF-16 code is taken whole, not split into bytes: `h = (h ^ code) * 0x01000193`. Small letters, leading zeros stay.
- `chain`, `minds` and `choice` are not compared. A difference there shows one or two steps later.
- Only retired cards use these, so no recorded duel holds them: `held` on a monster (the turn in which its extra life was used, deed `hard`), `heads` of the event `coin`, the event `shot`, `aims`, `dash` and `again`.
- `play` without an `id` ends in a type error in the browser game while a place behind the monsters is empty. Such moves are not recorded; C# may refuse them with "You cannot play that now."
