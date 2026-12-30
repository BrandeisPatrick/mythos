# Open faults · 30 December 2026

What is known to be wrong or weak in the public game. "Checked": seen in code, in a browser or on the picture. "Reported": still needs a fresh look. How to measure on a real phone: [DEVICES](plans/DEVICES.md).

## Current checks

The [design report](DESIGN-CHECKS.md) records measurements and the [player sessions](qa/PLAYER-SESSIONS.md) record play decisions. Gameplay is landscape only. Portrait issues below describe the older browser build.

- Have a new player try Clockwork without coaching. Ask what is spent, whether 10 plus 3 summons the tower, and how to tell when Wind can be used again. Include a full field and a protected rival.
- Check the first deal, a hidden defender, speech-free sound effects and a three-duel session on physical phones. Include a human newcomer. Simulated viewports cannot measure comfort, heat, speaker response or battery drain. See [Devices](plans/DEVICES.md).
- Ask how easily players find End turn when the inspector is open, and whether they can tell a spell from a monster at the edge of a full hand. The owner chose the circular window on a square base. Review stronger rarity treatments in a later design round.
- Ask a newcomer to explain two spells in succession, why a defender fell without taking life, and where a bonus draw came from. Aged Cheddar now shows its 200 ATK reduction when revealed. Check whether the caption is readable on a small phone. Read a hand card during a long rival turn and hold it through a response prompt.
- Compare the first-turn view of a locked F Summon with the later recipe. A reviewer learned too late that a rider in hand could count. Test whether players can trace the source of a rival’s materials without opening the log, and whether dragging a trap to the back row puts it where they expect.
- Check Finnarel’s water shield in a phone duel. A reviewer could see the beak hit the shield in the close replay of Alcyrix’s attack but found the rim faint from the front. Keep this separate from the protection that stops Mirror.
- Check whether the **At risk** label and the attack preview together make it clear which monster falls and how much life is lost. Ask a player what spending a trap would change against a shielded attacker. Keep hidden outcomes uncertain.
- Time three direct attacks in a row with a human player. One desktop visitor found the repeated confirmations slow. Keep damage visible before the player commits.
- Check decisions near deck exhaustion. One rival played two draw spells while ahead on the board and ran out of cards. Verify the empty pile and the last line of the log before changing how the rival chooses.
- At close zoom, a cutaway in a roof can look like the traveler running on the roof. Check the street behind the timber house on the way to the station. After removing the earlier story hints, check whether optional visits still make the available actions clear.
- Try thumbstick steering, the map marker, the Fairground ticket and the bakery on a physical phone. The keepsakes are short encounters. The pedestrians have no separate dialogue.
- Compare the four uneven matchups in human play. Separate deck strength from how early the computer spends a response.
- Keep native mobile signing and distribution open. The public mobile game uses the Unity web player.
- If a saved island duel fails replay validation, the player returns to the island and the next save clears that encounter. The island survives. Keep a copy of a failing save before trying recovery. The reviewers did not find this failure in a valid save.

## Earlier browser build
- **Three uneven pairs** (simulated): Trooper over Cake 80 to 20, Sports over Dragon 71 to 29, Hero over Shark 71 to 29. All decks together win 46 to 55 of 100.
- Two aces facing each other: mine covers part of the rival's. The wings of the three great dragons overlap. Megalorn's fin lies over his own number. My Clockwork tower hides the attack number of the second monster.
- Papyrath's feelers touch Khepharon. Starship's jet is cut for a moment at the upper edge when it arrives.
- Some heavy dinosaurs walk home backwards. Malleor's blow lands at the feet. Bird's condor circles before he strikes.
- Small things that may read as eyes although small objects should have none: Endurion's fans, Rimbolo's lamps, Behemotor's hub. Still with real eyes: the lantern Chochinra, the book Snaptome, the clock Pendulux; ask the owner.
- Skyhook's ball looks like a football.
- Arcwright wears its old picture; the accepted painting is too close to a machine of another game.
- Match of eight with friends: all share the same days, so whoever is out early or wins fast waits and sees only the score of the others. A phone that is away for 60 seconds hands its duel to the computer until the next day. Everybody needs the same version of the page.
- Dragon against Kitchen loads 13.4 MB before the first turn, 0.7 more than before the decks grew.
- Nothing on the screen says how to attack; that is for the tutorial.

## The game
- **Matchups vary with the deals.** Before the decks were arranged anew other deals found seven pairs above 70 of 100. Measure with several seeds: [how](plans/BACKLOG.md).
- **Only one unfinished duel is kept** (read in the code): start another one and the first is overwritten without a word. Home offers "Continue" only while the same deck is chosen. `game/table.js`, `game/lobby.js`
- **Dragging onto the rival’s portrait.** Umbrelace and Matronyx were each checked in both orientations with a clear table and with a defender. Eight simulated phone gestures passed. Repeat on a phone where the original problem was reported.
- **Cooking, tying and their opposites** (reported) were filmed only from the player's own side. Not looked at: the rival doing it, monsters in defence, skipping halfway, online, the timing of the sounds. `tools/story.mjs`

## Never tried on real things
- A duel with a friend on two real phones; so far only between two browser tabs. `game/net.js`
- `?phonetest` is on the play link and waits for its first real phone. It measures speed, crashes and what the heat costs, not memory. [Use](PERFORMANCE.md)
- Phones that fold, tried in a browser only (28 December 2026): hand, drag and phone test pass at 951 × 585 (open) and 594 × 368 (closed). Opened and closed at Home and in a duel, both ways up: the duel stays, the picture fills the new size, nothing is cut off. Two small faults: upright my life covers the attack of the monster in my first or second place, and on the closed phone sideways the small cards of a deck page are 42 points wide instead of 44. [Sizes](plans/DEVICES.md)
- Speed, heat and memory on a real phone: three duels in a row on an iPhone, change to another app and come back.
- Sound: never judged by a listener, not in step with the picture.
- No person who does not know the game has played it yet. The owner knows a beginner.

## Cards and pictures
- Counting the words that appear on each form, five effects still exceed 16 words. Marchipane (`torteron`) has 20, Aurorin 19, and Kondorath, Dawnkeel and Cinderin 17 each.

## The table
- **Crowded rows.** A separate studio found contact between the earlier Gobrilith and Megalorn and between Torulon and Nodurath. Maestrigon’s strings left the phone frame in two Puppet rows. Recheck those poses on the live table, including defence and motion. See [the model review](history/monsters/REVIEW.md). The [whole-slot check](history/monsters/FIT.md) found contacts even after the particular middle-slot shots looked clear. Both Sylvagrand proposals add seven teammate contacts and clip upright. A static mesh has no animated guard.
- **Upright phones** (reported): the clock beside the Clockwork deck and the four rune stones of Norse are tiny, though one has to read them.
- **Clockwork reset timing.** In a busy simulated browser cancel once showed ten lights after 900 ms while the count stayed seven. The next screenshot showed seven. The unchanged [focused check](history/CLOCKWORK.md) passed on an idle rerun in both orientations. Repeat on a real phone with the close button.
- **Monuments that show an older rule** (checked): Dino (breaks a shield, now eats), Cake (a cobra, now tiers), Greek (shields, now a sunrise), Sports (two gloves, now a line-up), Starship (a battery, now ships jumping in). `assets/props/relic_*.glb`, scripts in `blender/props/`, the rules in `docs/STORIES.md`.
- The strings of the Puppet monument run through themselves for a tenth of a second (reported).
- The rings of light of the Bell of Silence may cast a dark shadow (the code allows it; look at the table). `make()` in `game/props.js`
- A face-down monster given up for a rite just vanishes (reported). `game/story.js`
- Five battlegrounds are a little over 60,000 triangles: garden, fish, candy, myth, bird (61,490 to 62,890).

## Pages outside the duel
- Upright, the sign of the calling touched the word "Clockwork" in the choice of decks, and "How to play" has to be scrolled (reported before the new look).
- The hand used to move under a second tap while closing. After the change all 72 replayed card taps at 667 × 375 and 852 × 393 reached their intended card. Repeat on a phone with a notch.

## Attacks
Weakest first, scores of our reviewers out of 10 in `docs/ATTACKS.md`: heliantheon (the wheel does not roll, needs a new attack), dravenna, sylvagrand, khepsol, domelet. Also worth another round: quickstep, pendulux, cheeseburger, corvantis, masquerin, cinderin, tetranyx, alcyrix, springald, umbrelace, and with a named fault (all reported):
- skvaldur hangs in the air before it throws · coilopter's shots last a tenth of a second · dawnkeel's ray looks short against huge enemies · campanorex hides its own bell when nobody stands opposite · rondivane's wing passes over small enemies · drakhavn's sail covers a neighbour · hangarde's fighters are tiny on the deck · gobrilith's teeth are hardly seen · gelbit's lid looks grey

## Weight
- A full table, five great monsters against five, needs 212 to 221 MB of textures on middle phones and 264 to 271 MB on strong ones, about a tenth over our limits (200 and 250 MB). `docs/PERFORMANCE.md`
- The new attacks made some files heavier: polarion, rhincora, kartouche, torquebull and quartermane by 5 to 7 %; 18 monsters have over 5 % more bones.
