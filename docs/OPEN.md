# Open faults · 27 December 2026 UTC

These faults remain open on the working branch. Checked items were confirmed in code, in a browser or from the artwork. Reported items still need a fresh check. Use the [task index](plans/handoff/README.md) for reproduction steps and [field form](plans/handoff/DEVICES.md) for device observations.

The [style corrections](plans/handoff/style/README.md) are closed. The style itself was agreed point by point on 27 December, see the diary in [Style](STYLE.md). Approval of wording leaves the open design and testing issues below unchanged.

## The game
- **Matchups vary with the deals.** In the historical 140-game samples Trooper beat Cake 110 times and Sports beat Dragon 101 times. New ordinary control deals found seven pairings above 70% and Dragon and Hero below 45% overall. [Reproduce both samples](plans/handoff/BACKLOG.md). In the separate [Island trial](plans/handoff/ISLAND.md), Yokai beat Bird 401 times in 560. Stakes wait for fairer pairings. No deck changes have shipped.
- **Only one unfinished duel is kept** (read in the code): start another one and the first is overwritten without a word. Home offers "Continue" only while the same deck is chosen. `game/table.js`, `game/lobby.js`
- **Dragging onto the rival’s portrait.** Umbrelace and Matronyx were each checked in both orientations with a clear table and with a defender. Eight simulated phone gestures passed. Repeat on a phone where the original problem was reported.
- **Cooking, tying and their opposites** (reported) were filmed only from the player's own side. Not looked at: the rival doing it, monsters in defence, skipping halfway, online, the timing of the sounds. `tools/story.mjs`

## Never tried on real things
- A duel with a friend on two real phones; so far only between two browser tabs. `game/net.js`
- `?phonetest` is on the play link and waits for its first real phone. It measures speed, crashes and what the heat costs, not memory. [Use](PERFORMANCE.md)
- Phones that fold, tried in a browser only (28 December 2026): hand, drag and phone test pass at 951 × 585 (open) and 594 × 368 (closed). Opened and closed at Home and in a duel, both ways up: the duel stays, the picture fills the new size, nothing is cut off. Two small faults: upright my life covers the attack of the monster in my first or second place, and on the closed phone sideways the small cards of a deck page are 42 points wide instead of 44. [Sizes](plans/handoff/DEVICES.md)
- Speed, heat and memory on a real phone: three duels in a row on an iPhone, change to another app and come back.
- Sound: never judged by a listener, not in step with the picture.
- No person who does not know the game has played it yet. The owner knows a beginner.

## Cards and pictures
- [Art review `fac57b9c14`](plans/handoff/ART.md) is closed. Check Megalorn’s jaw and tail, Dravenna’s boots, Cuculore’s toes, Nodurath’s continuous knot and Maestrigon’s strings and legs. Cheeseburger cleared a component check only. Four other subjects still need genuinely different options. No artwork has shipped from this review.
- **Three cards that call an ace by a rite still wear an old picture:** those of Greek, Magician and Dino. Garden, Norse and Egypt have theirs since 28 December. `UNPAINTED` in `viewer/look.js` lists their decks; after the owner picks an exact picture, verify the correct `assets/spells/make_<deck>.webp` before taking only that deck out of the list.
- "Order Up!" shows tomato and lettuce, which the kitchen no longer has.
- Pictures of places on the cards show the battlegrounds before they were renewed.
- Counting the words that appear on each form, five effects still exceed 16 words. Marchipane (`torteron`) has 20, Aurorin 19, and Kondorath, Dawnkeel and Cinderin 17 each.

## The table
- **Crowded rows.** A separate studio found contact between today's Gobrilith and Megalorn and between Torulon and Nodurath. Maestrigon’s strings left the phone frame in two Puppet rows. Recheck those poses on the live table, including defence and motion. See [the model review](plans/monsters/REVIEW.md). The [whole-slot check](plans/monsters/FIT.md) found contacts even after the particular middle-slot shots looked clear. Both Sylvagrand proposals add seven teammate contacts and clip upright. A static mesh has no animated guard.
- **Upright phones** (reported): the clock beside the Clockwork deck and the four rune stones of Norse are tiny, though one has to read them.
- **Clockwork reset timing.** In a busy simulated browser cancel once showed ten lights after 900 ms while the count stayed seven. The next screenshot showed seven. The unchanged [focused check](plans/handoff/CLOCKWORK.md) passed on an idle rerun in both orientations. Repeat on a real phone with the close button.
- **Monuments that show an older rule** (checked): Dino (breaks a shield, now eats), Cake (a cobra, now tiers), Greek (shields, now a sunrise), Sports (two gloves, now a line-up), Starship (a battery, now ships jumping in). `assets/props/relic_*.glb`, scripts in `blender/props/`, the rules in `docs/STORIES.md`.
- The strings of the Puppet monument run through themselves for a tenth of a second (reported).
- The rings of light of the Bell of Silence may cast a dark shadow (the code allows it; look at the table). `make()` in `game/props.js`
- A face-down monster given up for a rite just vanishes (reported). `game/story.js`
- Five battlegrounds are a little over 60,000 triangles: garden, fish, candy, myth, bird (61,490 to 62,890).

## Pages outside the duel
The owner chose none of [the three directions](plans/handoff/SCREENS.md) in review `2a9216f419`. A new redesign is under way as goal 2. The reports below help it.
- The fourth card of Clockwork (Cuculore) is almost black in the small row.
- Upright, the sign of the calling touches the word "Clockwork" in the choice of decks.
- "How to play" has to be scrolled.
- The hand used to move under a second tap while closing. After the change all 72 replayed card taps at 667 × 375 and 852 × 393 reached their intended card. Repeat on a phone with a notch.

## Attacks
Weakest first, scores of our reviewers out of 10 in `docs/ATTACKS.md`: heliantheon (the wheel does not roll, needs a new attack), dravenna, sylvagrand, khepsol, domelet. Also worth another round: quickstep, pendulux, cheeseburger, corvantis, masquerin, cinderin, tetranyx, alcyrix, springald, umbrelace, and with a named fault (all reported):
- skvaldur hangs in the air before it throws · coilopter's shots last a tenth of a second · dawnkeel's ray looks short against huge enemies · campanorex hides its own bell when nobody stands opposite · rondivane's wing passes over small enemies · drakhavn's sail covers a neighbour · hangarde's fighters are tiny on the deck · gobrilith's teeth are hardly seen · gelbit's lid looks grey

## Weight
- A full table, five great monsters against five, needs 212 to 221 MB of textures on middle phones and 264 to 271 MB on strong ones, about a tenth over our limits (200 and 250 MB). `docs/PERFORMANCE.md`
- The new attacks made some files heavier: polarion, rhincora, kartouche, torquebull and quartermane by 5 to 7 %; 18 monsters have over 5 % more bones.

## If one of the sixteen new decks is chosen
Weak spots their makers named: in Sealed only the ace has its closed form; the Fiend king's head is too small for a card; the Colossus hand looks like a spider; the sword on the Hollow dragon's back is hard to see; the vault door of Locks looks like Krullor.
