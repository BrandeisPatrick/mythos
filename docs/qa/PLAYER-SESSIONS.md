# Playing through the changes

This record separates what reviewers tried, what the game measured and what still needs human judgment. The reviewers were independent software agents. They chose their own moves in isolated profiles of the real Unity Web player. The phone layout used touch events at 844 × 390 on a Mac. The desktop layout used a mouse at 1200 × 700. Reviewers saw screenshots after their moves. They could miss a sound, a fast flash or a transition between frames.

## Learning a deck through play

In an earlier build a desktop reviewer played Clockwork through turn 11. The dial went from 3 to 7 to 10. Going past 12 looked like lost progress. The reviewer could not tell why the next Wind was blocked. A system pause interrupted that run, so we left it out of the timing comparison.

A second reviewer studied the phone views. Choosing a monster hid the saved hour and left the normal Summon highlighted even when Wind could bring out Campanorex. They also found a full-field case where the game recommended a Level 4 from hand without an open zone. Keep the hour beside the proposed result. Highlight the move that reaches 12. The exact payment, protection and attack restrictions matter whether a player starts from a card, Wind, the dial or the Extra Deck.

[Watch the 27-second Web play](https://brandeispatrick.github.io/mythos/clockwork.mp4). At 8, the player spends a Level 4, checks the reset after Campanorex lands, then attacks for 2,900. In a separate turn-five save at 10, the player picked Pendulux from a list of six monsters. Adding 3 left 1. The Wind lock explained the one-per-turn limit. Both the payment and the new count matched the rules replay.

A fresh reviewer tried Clockwork on the landscape touch layout without move instructions. They wound Tintamar, Cuculore and Pendulux on turns 1, 3 and 5. The clock reached 5, 9 and 12. Campanorex cleared both opposing monsters. Tickit finished the game on turn 7 at 6,000 LP to 0. The session lasted 224 seconds and included 56 gestures and 13,406 drawn frames. The 95th percentile interval was 16.8 ms and the longest was 50 ms.

That player tapped Tickit while the boss was still resolving. The card rose early. Their next tap closed the newly available actions. We changed the first tap to display the pending card’s printed effect, with actions deferred until the play ends. The card rises once when ready. The reviewer also found a target outline hard to see. A gold ring with four inward pointers and a dark edge now marks the chosen slot.

A touch reviewer played Racer against Kitchen through turn 8. They made 56 moves and gestures in 219 seconds and lost to a 3,200 ATK Cheeseburger with 3,100 LP left. They looked for level information in the small card view, a Set button beside a trap and a clear way to change the target of Star of Ruin. The player drew 13,092 frames. The 95th percentile interval was 16.8 ms. We repeated the targeting sequence on phone and desktop layouts. Both previews could be cancelled or changed. Only the confirmed hit cost 1,000 LP.

## Following each decision

Two independent reviewers sampled the previous [Kitchen duel](https://brandeispatrick.github.io/mythos/duel-fusion.mp4) and [Practice recording](https://brandeispatrick.github.io/mythos/card-play.mp4) at 200 ms intervals. Both read the opening burger as a casualty at 20.4–22.6 seconds. The last caption still credited Hallowed Ground. Both looked for a comparison before impact.

The split now names the owner and the dish. It counts the pieces going to the field and hand. The first returning ingredient forms in the original spot while the dish opens. The attack comparison starts during the windup and keeps a concealed defender’s power private. A separate visual reviewer spotted a second selection during a hold and could not tell the two sides apart in mirror games. The reading gesture now gives one card focus, and matching deck names get a side label.

[Watch four rival payments](https://brandeispatrick.github.io/mythos/rival-payments.mp4) at game speed. These saved decisions were recorded in the development player. Kitchen uses three hand cards. Dragon combines a rider and a card from hand. Hero changes a set monster. Kitchen uses four hand cards and one set monster. All four plays ended on the expected save with 1,115 camera samples and no measured drift.

We also resumed Kitchen against Hero on turn 13 with all five lanes occupied. We held back the Clubossus model until after splitting it. The print held its place. The first ingredient landed in the vacated lane and four cards returned to hand. Releasing the late download did not replace the new piece. The browser save matched the C# result byte for byte.

The first rival Fusion pass drew the source count across the seal and briefly lost a set card. We inspected every frame around the transfer. The title waits for the top hand, and both title and count clear the rim. A set Hero turns from the horizontal position in its field slot. Its back stays visible through the merge.

## Playing with a fixed camera

[Kitchen’s first attack](https://brandeispatrick.github.io/mythos/duel-fusion.mp4) shows an unexpected result. Dragon destroyed Flame Patty with Maw of the Deep. Kitchen spent three cards from hand, summoned Cheeseburger, split it and attacked with all three ingredients. Dragon went from 8,000 to 4,400 LP. The reviewer followed the attack and damage. Seeing Flame Patty again was confusing. They needed the third page of the log to see where the three materials came from.

[In the rematch](https://brandeispatrick.github.io/mythos/duel.mp4), the same reviewer drew two cards, summoned Dravenna, then stopped a spell and a monster using Storm Needle and Maw. Later, outside the clip, they committed to Ashkarion. Kitchen countered Bond. The reviewer wanted the recipe visible before the spell became available and expected to set a trap in the exact lane they dragged it to.

The two recordings keep the decisions and game audio at normal speed. Across the visit the desktop browser submitted 20,670 WebGL draws over about 345 seconds. The 95th percentile interval was 16.8 ms and the longest was 66.7 ms. The tab stayed visible and kept its WebGL context. These measurements include screen recording.

The next reviewer used touch at 844 × 390. They entered Island, opened Help, steered, took the map route to the station and challenged Egypt. On the street they fused Ashkarion, revived Cindermaw and attacked three times. The two direct hits left Egypt with 2,900 LP. They liked the dotted route once discovered. They wanted the intro to explain how to reach a duel, and a way to tell what a visit earned.

Both reviewers identified the tucked hand as the hardest thing to read. They switched cards with taps and never tried the hold. A separate review found that Attack covered the usual tap point for the other Rimelda. The printed values underneath remained visible. Test switching units on a crowded row, particularly when selecting the adjacent figure would spend an attack. The touch visit recorded 8,717 draws over about 146 seconds. Its longest gap was 50 ms.

## What the players uncovered

| Test | What happened | Change to check |
|---|---|---|
| First visit | A player could select a card and still be unsure which spell or material would be spent. | Show legal choices at the source, with a separate cost review. Keep effects in the inspector. |
| Learn a deck | A visitor won with Dragon, then switched to Cake for Story. Another edited Clockwork and reached turn 13. | Keep the starter intact, save the equipped list and explain the dial before spending a card. |
| Story against Yokai | The visitor won on turn 19 after paying 1,000 life to clear the final defender. The next visit restored day three, the tide timer and the tent. The visitor expected something to happen at a destination. | Check the marked duel station in Neon City, the Fairground ticket, and interactions at all 14 landmarks. |
| Speed button | As the player went to change rival speed, End turn replaced it under the finger. The next human turn ended without a move. | Keep the two actions on opposite sides. Warn before skipping a fresh playable turn. |
| Custom Topology against Clockwork | The visitor won on turn 15, recovered a trapped ace, played a 6,000 ATK finisher, and saved two different builds. A six-card payment had only one solution. The boosted strength disappeared on the result screen. | Label loop counts. Preview the forced payment and keep confirmation reversible. Preserve the final battle power. |
| Dragon against Egypt on a phone screen | Won on turn 11, then saved and resumed day two. The visitor tapped an egg to pay for Frostvane. The game forgot the summon and selected the egg instead. The first row offered to sacrifice a 3,300 ATK ace. | Choose tributes on the field. Require an explicit confirmation. Test selecting and removing a payment, a double tribute, a set monster, a full field and a blocked slot. |
| Kitchen practice and a custom Topology deck | The visitor tapped the marked patty after aiming and nothing happened. The visitor then assumed Battle had disabled a continuous spell. The edited deck won on turn 13 with its one copy of Rain of Cinders against Kitchen at 300 LP. | Accept a second tap on the target. Expose Split or Untie on the active spell too. Combine duplicate material payments in the log. Preview a unique recipe even for a single host. |
| Walking to the fair | One player thought the walk had stopped, then saw a tower with a round hole and thought they had passed through it. On the repeat visit, the tent did appear. The collision grid showed the road behind the tower. | Prefer straight roads on paths with the same step count. Show the destination and arrival estimate. Check the view across the kiosk and from behind the Crown. |
| Defensive stance | Separate copies of a discard payment pushed Turn to attack onto the second page. A nearby action could also block an exposed stat plate. | Put the stance change first for a defender. Identify duplicate payments by hand position. Only the area under the open controls should take input. |
| Second independent client | A separate reviewer entered Story, chose Egypt and played four turns. A trade at 1,800 ATK and a 1,700 damage preview both resolved as expected. One life change took a trip to the duel log to explain. | Keep source, target and outcome connected. Check damage and costs while the rival is playing. |
| Street revisit | The camera showed the player through a roof as if standing on the roof. A tablet control crossed a rival’s head. The solid board covered the street emblem. | Clear foreground scenery in depth, keep paths and badges visible, preserve the crossed swords in the centre course and move the tablet controls. |

The first review rounds missed the feel of a constant-speed card. A correct outcome and a readable final pose do not establish momentum. Capture the full gesture, sample the distance at each frame, and check the sound, anticipation, contact, pause and recovery together. Use short scripted encounters to reproduce particular risks and longer visits to discover surprises.

## Measurements from the exploratory builds

Only frames that issued WebGL draws were counted. A long gap is over 100 ms. The figures include screen capture, first use of a screen and scene changes. They describe the earlier builds tested by each visitor. Measure the final build separately with [the pacing tool](../../unity/README.md#review-movement).

| Visit | Seconds | Inputs | Draws | Median ms | p95 ms | Worst ms | Long gaps |
|---|---:|---:|---:|---:|---:|---:|---:|
| Phone, deck change | 628 | 144 | 37,472 | 16.7 | 16.8 | 216.6 | 1 |
| Desktop, clock | 628 | 137 | 37,654 | 16.7 | 16.7 | 183.4 | 2 |
| Phone, Story | 630 | 132 | 37,593 | 16.7 | 16.8 | 249.9 | 3 |
| Desktop, custom builds | 635 | 166 | 38,063 | 16.7 | 16.7 | 83.4 | 0 |
| Phone, Egypt | 117 | 25 | 6,979 | 16.7 | 16.7 | 33.5 | 0 |
| Phone, street duel | 473 | 112 | 28,232 | 16.7 | 16.8 | 50.1 | 0 |
| Desktop, Kitchen and Topology | 478 | 107 | 28,661 | 16.7 | 16.7 | 183.4 | 1 |
| Phone, Dragon against Kitchen | 273 | 61 | 16,287 | 16.7 | 16.8 | 50.0 | 0 |
| Desktop, Topology against Kitchen | 154 | 26 | 9,215 | 16.7 | 16.7 | 83.4 | 0 |
| Phone, Dragon against Shark | 553 | 89 | 33,111 | 16.7 | 16.8 | 33.4 | 0 |
| Desktop, edited Topology and rematch | 739 | 102 | 44,322 | 16.7 | 16.7 | 83.4 | 0 |
| Phone, Dragon against Puppet and the bakery | 535 | 108 | 31,974 | 16.7 | 16.8 | 33.5 | 0 |
| Desktop, custom Clockwork and practice | 607 | 144 | 36,407 | 16.7 | 16.7 | 66.6 | 0 |
| Desktop, Dragon against Kitchen and rematch | 272 | 56 | 16,295 | 16.7 | 16.8 | 50.1 | 0 |
| Phone, Signal Bluffs and Undead | 244 | 59 | 14,586 | 16.7 | 16.8 | 33.5 | 0 |
| Desktop, two F Summons at 1× | 174 | 39 | 10,415 | 16.7 | 16.7 | 33.4 | 0 |

The long frame in the Kitchen and Topology visit began on the first trip from Practice to All 23 decks. The visible boxes and backdrop now share a bounded cache, with one preview decoded per quiet lobby frame. A fresh profile visiting All 23 decks without screenshots during the transition drew 84 frames in the first 1.45 seconds. The longest interval was 33.4 ms.

### What the players noticed

In a new Dragon game, the player spent five cards before Bond unlocked. Kitchen countered Maw of the Deep, beat Frostvane and removed Rimelda. The player had three copies of Bond and Call of the Elder Wyrm on turn five with no legal play. Kitchen won on turn six. The [earlier simulations](alternate-matches.tsv) found 366 turns with no action in 13,880 turns for the Dragon starter and 296 in 14,650 with Rider Relay. Those samples cannot show whether another play would have won this game. The lists and draw order stay unchanged.

The visitor thought Wyrmblood gave another summon. The print now names both riders and explains that the normal summon is still spent. When both pieces are missing, Bond can point to riders whose partners Call can still bring from the deck. At the table, check the attack previews separately. The visitor cancelled a losing attack in game one. In the rematch they accepted a loss of 500 life and lost exactly 500.

Three issues surfaced in those games. The side message cut off the name of the countered trap. Also, Clubossus used the text from the card when it destroyed the player's own Wyrmblood. The caption and restored log now count the actual cards lost on the correct side. The printed instructions remain in the inspector.

The player also tried to attack with Dravenna while Cindermaw’s details were open. We reproduced the missed drag in Practice with the unavailable copy of Rimelda open. In the updated phone and wide sessions, one drag from the visible Rimelda to Flame Patty dismissed the hand details and [previewed a 400 LP loss](../pictures/hand-aim.webp). Life stayed at 5,800 until confirmation. The original visitor checked the new captures and correctly predicted the drop to 5,400. They were less sure that Rimelda would leave the table. They could also explain Wyrmblood after reading the new wording.

The phone visitor steered right away, revealed the labels, found the baker and used the beacon at Signal Bluffs. They tapped a rival at (827, 304) on the street and at (355, 158) on the map without feedback. They found Undead through the station arrows. In the repeat test, a tap in either spot briefly identified the rival and their location. The view stayed put as the [marker hint](../pictures/story-rival.webp) faded. The same visitor understood where to find the rival but wondered whether they still needed to select the deck at the station. The station arrows make that choice. In the duel they fused Ashkarion, lost it to a trap and checked why two Frostvanes were unavailable. The visitor wanted a clearer view of the road behind roofs and expected to see a reply from the ship at the beacon.

The phone player fused Glacendra, dragged it onto Flame Patty, checked the predicted 1,200 damage and eventually lost on turn ten. On turn five the player had brought Frostvane straight from the deck with Call of the Elder Wyrm. Clubossus could still attack on turn six. The player had expected a freeze. A regular summon triggers Frostvane's effect, while the spell bypasses that trigger. The spell and log now say so. The two paths have separate rule checks.

The desktop player chose Topology for the loop arithmetic. They tied two dragons, attacked a set monster and used Maw of the Deep against Clubossus. Between two captures, the defender fell and the rival lost no life. The player went to the log to understand why. The impact caption now identifies a defender that fell without battle damage.

In an earlier Dragon duel, the concealed defender stayed anonymous until its card turned over. Domelet's face, name and defense appeared together. The model rose over its own print before Ashkarion wound up. Both life totals stayed at 8,000. The result stayed on screen as the attacker returned.

In an earlier game against Kitchen, the player summoned Rimelda, sent Dravenna into a face-down defender and hit directly with Rimelda. Aged Cheddar lowered the attackers’ power by 200. The player could see the new numbers but went to page two of the log to find the reason.

On turns five and six the player called Cindermaw, fused it with a spare Dravenna from hand and kept the rider on the table. They praised the payment labels and the way Clubossus stacked its ingredients. They tried twice to read a hand card while Kitchen played and saw no response. By turn seven Dragon led 7,200 to 5,100. We stopped there. Aged Cheddar’s reveal now explains the reduction. A press on a hand card during a rival move brings up a [read-only view](../pictures/rival-reading.webp). We held that press through the arrival of a trap prompt, released and checked that neither choice had been made. We repeated this at both rival speeds with mouse and touch.

An earlier Dragon vs Dino game began with another rider. Dravenna brings Kindrake onto the table. Dino plays two spells and Tricerion attacks twice. Watch Dragon lose 500 life and recover it when Kindrake falls. Later in the same match Glacendra fused from two cards on the table and hit for 900. That full visit drew 7,136 frames in 119 seconds on a 1200 × 700 desktop browser. The 95th percentile interval was 16.7 ms and the longest was 50 ms. That includes recording overhead.

Both visitors thought their own set spells looked active. Set cards now show their backs on both sides of the arena. The owner of a set card can still inspect it or choose it in the response panel. The hand stays intentionally low at rest. An open inspector can cover End turn, so the player must dismiss it before finishing the turn. Summons after an attack remain legal. Those new arrivals wait until their next turn to attack.

### Playing through the next turn

On the touch layout, a visitor won on turn eleven with Cindermaw dealing the last 1,300 damage. They had 4,400 LP left. They saved, left and returned to the Fairground on day two. They wanted to take the ticket mentioned on the sign. They also expected a drag to the rival's crest to show the direct attack.

The desktop visitor swapped a copy of Unbroken Line for Dawn of the Fallen and saved the list. They made Pentavyrn with 3 + 1 + 1 loops and won on turn three, then won a rematch on turn five. A four-loop selection still suggested an impossible fifth material. Refresh the choice as the sum changes. Another monster arrived after the first attack. The player expected it to attack immediately. Show that restriction before the summon.

Two more reviewers inspected the opening of Dragon against Dino, including the transfer of the extra card into the hand. Both understood why 500 life came back. Neither could tell why the player received two cards. The rules grant a comeback draw from turn three when the player has an empty field, the rival has a monster, the player is level or behind on life and there are enough cards in the deck. Inspect the turn flag as the second card moves. The earlier Dragon vs Dino recording predates this pass.

### Seventeen turns on a phone layout

Dragon beat Puppet with 1,200 LP left. Cindermaw struck for 3,100. A tap that worked earlier missed Attack when a new ally shifted the controls about 140 pixels. The visitor also struggled to separate the four-digit values under the defender. In a second game on the island they traded the ticket at the bakery, reloaded the visit and lost to the tide on the way back from Signal Bluffs.

We compared three placements in the same positions. The low row interfered with set spells. Splitting the controls kept Attack on the right and the other choice on the left. The final pass checked 15 positions each on phone, tablet and desktop. In all four phone versions of the original play, the missed point at (431, 195) landed inside Attack. The stat line now separates the two numbers.

After several face-down defenders in succession the visitor wanted a faster way through the reveal and strike. We replayed the same Ritual lesson with **My attack animations** at both speeds. From input release, the phone layout sent the hit cue at 2,897 and 1,963 ms, and desktop at 2,853 and 1,919 ms. The last summon cue moved by at most 5 ms. All five attack cues played in the same order. This measures the command to the mixer. The default remains 1×.

### A close call with Clockwork

The next desktop player swapped in Clepsamir and Tintamar, saved the custom deck and beat Kitchen on turn 16. The rival controlled five monsters and still had 3,000 life. It had played two copies of Vault of Ages, drawn its last four cards and then lost on the next draw. The pile still looked full, and the log ended at the start of the turn. Empty piles now give up their printed card, and the log records the win and its cause.

Storm Needle showed the name of the targeted spell below “Activate spell.” The player tried to tap that card, then dragged onto it. The interaction now previews the legal target, shows a face-down card by position and asks for a separate confirmation. A Hero practice deal reproduced all three targets on touch and mouse. The test switches targets and cancels by tapping or dropping on an empty area. It resolves a field spell and a face-down card in separate runs.

In the Clockwork match, Wind replaced Defend and a skill later replaced Wind. The extra choices were inside the details box. Label the additional actions and preview the attack restriction before paying for a tower in battle. The player also tried the same summon in Practice and returned to the saved duel.

## Reading the hand

Two independent reviewers looked at the same three hands without a key. One read every available slot. The other mistook a bright monster for a disabled one and mixed up two slots in the Fairground hand. Both understood that faded cards were unavailable. The art alone can be hard to read at phone size. A tap lifts the card into full colour, shows its type and explains any restriction.

In the [touch recipe](../pictures/touch-recipe.webp), the player can see which of two identical cards will be spent. The Dragon practice hand includes two copies of Rimelda. The drag test compares the second copy before and after the first summon, away from the edges shared with neighbouring cards. It checks luminance contrast separately from colour variation. It also opens and closes the unavailable copy to verify that the tap still works. Hero practice supplies a full-colour trap whose only play is to set it.

On the touch layout the unavailable copy retained 52.3% of the luminance contrast and 26.0% of the colour variation measured before summoning. On the desktop layout it retained 53.7% and 26.5%. The shader halves saturation and opacity in the same draw. A second check kept Storm Needle’s target visible through a field spell and set a trap on the next tap.

## Testing pause and resume

When Menu opened between rival moves, the camera stayed still but the ship and torches continued to move. We paused the whole duel whenever the menu was open. We compared the full images on touch at 844 × 390 and on desktop at 1280 × 720. Both pairs matched pixel for pixel at rest and during the rival’s move. [The input test](../../unity/tools/play-drag.mjs) also checks Continue, reopening Menu during a summon and restarting a practice hand.

## Reviewing single moves

The [saved positions](../../unity/Mythos/Assets/Mythos/Rules.Tests/Golden/effects.json) include the original seed, steps, chosen move, ordered effects and final state check. Replay them with `npm run unity:test`. For the visual review the development player loaded each position and executed one legal move. We captured 30 images per game second and paired the game’s own sound effects with their recorded cue frames. The [46 recorded plays](effect-plays.tsv) cover 6,481 frames and 196 cue starts. Across the 46 plays the camera stayed fixed for 7,971 measurements. The [short reel](https://brandeispatrick.github.io/mythos/effects.mp4) shows a trap, reflections, a shield response, a return to hand and damage. These clips measure choreography. For hardware performance, use the separate Web player timings.

| Where we looked | What the reviewers saw | What changed |
|---|---|---|
| Summon into Maw of the Deep | A tapped card appeared over its destination before its first moving frame. Teeth outlasted the portal. | Leave from the selected hand slot unless there is an actual dropped preview. Retract the teeth with the water. |
| Vengeful Mirror | The far side showed the back of the prop. Numbers returned for a few frames before the reflected strike. | Angle the glass toward its victim and hold the labels down through impact. |
| Shield and counter | A blocked reflection was easy to miss. The cancellation mark sat on a hidden defender. | Keep the shield intercept visible and draw the seal over the interrupted spell. Check that the attack continues. |
| Pull the Thread | A returned monster vanished before its card appeared. | Fold it into the rising print. Show only the back of an opposing card. |
| Damage and recovery | Two copies of the same number overlapped near the life plate. | Hand the value from the traveling number to the counter once. Verify the displayed total as well as the save. |
| Equipment and field spells | A sword passed through the bearer. Activate covered the old strength. | Plant the blade beside the figure and shift covered figures’ values above their heads. |
| Storm Needle | The follow-up message covered surviving cards after the animation. | Keep queued outcomes on the same side as the spell. Verify the untouched cards without dismissing the message first. |

A fresh reviewer read “Shield blocks destruction” as protection for the defender. The [updated Mirror decision](../pictures/mirror-warning.webp) identifies the shielded attacker. Both Pass and Use predict the loss of Taperling and 1,900 LP. The warning explains that using Mirror also spends the trap. The replay starts with Hangarde attacking Taperling. Hangarde survives, Taperling falls, the defending player goes from 8,000 to 6,100 and Taperling deals a separate 200 damage to the rival. The revised replay kept the same eight sound cues and resolved on frame 209. The reviewer identified both outcomes on a second viewing. A fresh reviewer chose Pass without coaching to save the trap. They also identified the loss of Rimelda and 400 LP in the attack preview.

## Two reviews of the same moves

We tracked the centre of the print on an 844 × 390 display at 30 samples per game second. In the earlier prototype all eight hand summons reached maximum speed in the very first interval. For two matched plays we compared the projected card path after the change. Both versions took 467 ms. Distances below are fractions of each card's own path.

| Play | By 25% of the time | By halfway | By 75% | Peak speed at |
|---|---:|---:|---:|---:|
| Winter, earlier | 43.4% | 74.9% | 92.9% | 3.6% |
| Winter, revised | 17.7% | 51.3% | 85.5% | 53.6% |
| Kings, earlier | 43.4% | 74.3% | 92.5% | 3.6% |
| Kings, revised | 16.6% | 49.4% | 83.8% | 53.6% |

The card now lifts before it accelerates. The last sampled step still carries a quarter to a third of peak speed into contact. Both revised flights began at the last measured position in the hand. These are controlled camera measurements. How the hand, footfall and hit feel still needs a player's judgment.

Both reviewers flagged the token. The pen traced a border for several frames and then the full face appeared in one frame. A moving card can cover a fast handoff at contact. A token has no moving print. Its ink now follows the border over about a quarter of a second. At 30 fps the change is visible from frames 110–117 of the crowded Dragon play.

The second review compared matching frames. In Blender, Regnath now loads its right leg and lifts its neck before the other foot lands. Glacendra unfolds the wings before banking. Kindrake pushes through its shell. The meshes, paint, resting skeletons, durations and other moves survived a separate comparison of all three files. Both reviewers preferred the revised entrances and wanted to keep Megalorn’s breach. One still found Glacendra’s first two wingbeats quick.

At the same spell activation, Bond now contracts in front of Rimelda. A stat line stays down as the card crosses it. The four attack previews moved above the marked targets to clear the shark’s head. The reviewers used 30 fps frame sequences and selected sound excerpts. The browser tests separately time the actual flip, wind-up, launch and contact cues.

## What the two camera positions caught

Four independent visual passes covered all 154 attackers in both seats. Each duel had eight arrival samples and eight attack samples. Timing and successful loading passed even when the picture failed. The Norse hall hid the dinosaur’s bite behind a ship rib in one direction. The tower, the top bun of Clubossus and the swords around Polarion crossed the top edge. Several small attackers merged with the defender. The camera now excludes high scenery near the lens. The tall assemblies stay compact until their parts descend. Affected melee fighters aim at the open side of the guard.

A second comparison covered 26 affected matchups from both sides. The arrival, contact and attack times were unchanged in those 52 comparisons. The reviewer still found a long wait on Rotorix, daylight between Hardknock and its card and an off-centre run by Quickstep. We captured every pose at a fixed 60 steps per second and moved the beginning of those entrances closer to the lift or footfall. The original clip duration still sets the time allowed for the action.

The hand, unit and spell options use the same distinction between a target and a cost. Tapping a monster can mark a legal target on either side. A shield warning keeps the actual discard, tribute, skipped attack, attached part or life cost visible. An action button covering the stat plate no longer disables the exposed part of the unit. The draw tests above measure live browser playback separately from these controlled comparisons.

### Returning to the same decisions

The Shark test went through three deals on phone, tablet and widescreen. The first pass left the attack values beneath Activate and Set. On widescreen the details panel also covered part of 1400. The revised controls leave space for those values. The same tap on the empty space above Serrath now dismisses the panel. We marked each ally, switched without paying, cancelled, then equipped each one separately. The changes were 1400 to 2100 for Malleor and 1500 to 2200 for Serrath.

In the third deal we set the spell, inspected the back, dismissed it above Serrath and opened it again to equip Malleor. The shoulder of a moving fish could drift under a stationary pointer. Repeating the same tap over three deals caught a miss even after 15 single attempts at different timings had passed. The upper edge now uses the pose under the initial press. In each deal the other attack value stayed fixed, the third hand card left and the hidden rival model remained unloaded.

In Kitchen we set a Golden Bun, played Cook, summoned Clubossus, dealt 1600 damage, then split the dish using the active spell. The earlier sequence returned only three of five ingredients in 8.4 seconds. The group now separates from the actual dish. With Cheddar deliberately delayed, all five lanes contained a figure or print by the 4.5-second check. Releasing the request replaced both prints. The log names the opposing side as Rival in a mirror match.

### Where the attack lands

Two more reviewers independently inspected the 23 deck sheets from opposite seats. The Garden fighters seemed to snap at empty tiles. The sparks hit the defender, but several jaws and thorns stayed at the distance set in Blender. Of the 53 ranged fighters, 12 move a total of 127 painted joints with their shots. Clockwork also has two ranged fighters with tinted effects. Verify the jaws on the defender, the trail meeting the jaws and the attacker's own eyes and armour staying in place.

The repeat at 60 simulation steps per second covered 21 pairings in both directions. The 18 pairings with matching earlier recordings retained their timings and outcomes. Snaptrix now closes around Alcyrix, Nepelikar around Holdfast and Sylvagrand around Mantepher. The second reviewer also caught two loops closing beside their targets. All four Topology wraps now use the centre of their loop to measure reach. Look at both the small target inside Catenyx and the wide one inside Pentavyrn.

The latest review found border changes in 152 of 308 entrances. In 129 the changes were confined to the card’s flight and landing. We checked the remaining 23 sets of five poses. A camera shift brings lamps and railings into the margin. Murarin’s armour descends from above and joins at the shoulders. We recorded Murarin, Regnath and Clubossus from both seats at 60 simulation steps per second. The tail and the top bun stayed in view. The largest one-frame dark patch in those six transfers was 29 pixels.

Eight attack poses left a reviewer unsure whether Alcyrix missed. We revisited both seats at 60 simulation steps per second. The reviewer could then follow the beak to the rim of Finnarel’s water shield, see the flash and watch the recoil. The shield remains faint from the front. From both sides the same reviewer saw Ankylord curl into a ball and ram Vigilette. Its [attack in Blender](../../blender/monsters/ankylord.py) folds the club under the body for impact and releases it as the animal unrolls.

The first 42 continuous entrances exposed a new fault that the selected poses had missed. At frame 50, a black triangle shot across the board for one frame in nine of them. A [repeatable image check](../../unity/tools/check-ink.mjs) reproduced all nine. At 384 × 216 the largest patch contained 1,738 unusually dark pixels visible for only one frame. After making the outline switch uniform, 22 retests including all nine had at most 17 such pixels. The check looks at the first 22 intervals after the figure mounts. Inspect candidate frames in context. Intentional dark markings can move quickly too.

Another twelve entrances covered five more affected figures and the return arc after Nodurath wraps a defender. The horn tip stayed inside the frame and the largest one-frame patch contained 22 pixels. On the near side, the last blocks of Quadrixel now assemble below the opposing archer.

### Sound alongside the picture

Two reviewers listened to recordings from the Web player. They could distinguish the card landing from the creature rising, and the launch from the hit. Both heard the same glass break when the ice rider and the ship attacked. A fresh pair compared five mixes under anonymous labels. Both chose the shorter crack with a splash for the shot. In a separate three-way comparison they chose the wooden click before the launch. The rider keeps the longer shatter. Impact tests now check both the names requested by Unity and the intervals between audible buffers in the browser. Physical phone speakers still need a listening test.

A fresh player watched the five Practice clips with sound. They heard the last crackles end before the patty broke up and before the cheese separated. The cue used to trigger 650 ms after contact. It now plays as the defeated rig sheds fragments. In the final Web recordings, both of these 1.867-second source clips triggered the sound 1,067 ms after impact. The reviewer confirmed the crackles coincided with the breakup in both replays. A surviving guard should stay silent at this point and a trade should give just one cue.

The same visitor had to count cards to find a duplicate fusion material. The new panel specifies both the name and the position of the alternative. Short number labels above the two riders match the hand positions in the cost review. The reviewer could distinguish them even in a 720-pixel-wide recording.

## A summon, decision by decision

The [official duel example](https://www.youtube.com/watch?v=rS3rfEMcIko&t=241s) shows a particular spell. Its target comes before its result. Mythos uses the recipe on the chosen result to determine legal payments. The important comparison is what the player can see and revise at each step.

| Decision | In the example | In Mythos |
|---|---|---|
| Inspect | At 4:01–4:10 the hand lifts a choice beside a reading area. | Lift the selected print from the tucked hand. Show its effect, current numbers and cost outside the frame. |
| Activate | At 4:26 the field remains in sight. | Activate the spell beside the card. Dismiss on open space before committing. |
| Identify a result | At 4:28–4:29 a short tray shows eligible outcomes. | If there are multiple results, show the available Extra Deck monsters. If one is legal, proceed to its recipe. |
| Pay | The highlighted actor establishes exactly which field copy is involved. | Pick copies directly in the hand and field. Use the zone, hand slot and loop total to distinguish them. Show what remains. |
| Revise | The player can see the selected target when confirming. | Untick a material, change the result, or back out. A second identical copy is still a choice. Spend only on confirmation. |
| Resolve | At 4:30–4:36 the finish connects the result to its place on the field. | Follow the real payments, seat the print at the destination and let the 3D figure rise there. Retire the print when the body is present. |

The [Pocket placement example](https://www.youtube.com/watch?v=erNdwmFvsRg&t=456s) and [attack example](https://www.youtube.com/watch?v=erNdwmFvsRg&t=352s) give two more checks. Follow the selected print through arrival. Keep contact, life change and removal easy to tell apart.

## Rendering the same figures eight ways

Twelve aces shared the same lights, camera positions and poses for the look comparisons, with style-specific lighting in the shader. Four tables each had six active figures. The motion study sampled eleven points in the same attack. The review included broad wings, white teeth, metal, cloth, clockwork, painted pages and food.

| Look | Main finding |
|---|---|
| A, current paint | Quiet interiors, less separation from the floor. |
| B, strong ink | Strong at board size. Dark seams compete with faces on close inspection. |
| C, brush texture | Scratches distract from printed markings and read as dirt on food. |
| D, studio finish | Convincing depth on teeth and wings. Pale fur tips go grey. |
| E, fine ink and reflective armour | Keeps the markings and face legible, with reflections concentrated on metal. The owner chose this finish. |
| F, printed dots | Distinct on a large wing. Dots get in the way of eyes and teeth. |
| G, crystal | A permanent glow looks too much like a selection highlight. |
| H, painted miniature | Warm organic surfaces. Small steel parts can disappear against a runway. |

Two independent visual reviewers chose E after the second round. The final shader strengthens the outside edge at board distance. The silhouette pass runs only on the relevant figures. Other pieces share the original shadow and colour passes.

The synchronized camera test included readback and rendering at 1280 × 720. Median time across 28 samples per treatment ranged from 4.05 to 4.45 ms. That small spread was insufficient to rank performance. Use the actual browser and native game for frame timing.

## Island and traveler

We compared the [24 SVG controls](../pictures/shore-icons.svg) with and without labels across 844 × 390, 1024 × 768 and 1280 × 720. Two magnifying glasses looked alike on a phone. The local action now uses a hand and a star. The same loaf marks the Fairground errand and the bakery on the map. In a separate review the loaf looked too close to the movement area and changed sides between views. The action now stays on the left, clear of the drag area. Neon City and the station have two routes to one block. The leader lines meet in one ring and stop at the edges of the labels. Keep the errand on the left and the duel on the right.

On a fresh review of the phone screenshots, the visitor picked the loaf and then the highlighted Duel station label. With Help open they expected the arrows to change opponents and the stick to move the traveler. They hesitated over the unlabelled station controls and the countdown. Check those first impressions in a playable session.

[See keyboard movement with Help open](../pictures/island-keys.webp). [Watch the change of input](https://brandeispatrick.github.io/mythos/steering.mp4) in the Unity Web player. In a desktop browser the first version mistook touch capability for an actual touch. The next run entered from a mouse with no stick. It showed a guide from the Help icon, kept the labels after the guide faded and hid the stick through both WASD and arrow-key travel. With a mouse drag still held, D took over. Releasing D stopped the traveler even when the held pointer moved again. A new drag restored steering. In the same session the reviewer saved and resumed a street duel, abandoned the run and checked that the original quick duel survived.

We also repeated the ticket, station, opponent selection and reload in WebKit at 844 × 390. WebKit used touch taps and mouse drags. Chromium exercised finger drags and cancellations. None of these sessions measured a physical phone.

In the 844 × 390 touch run the same press location took the ticket, opened the map and started a route to the bakery. Changing the station opponent and reloading preserved both that choice and the spent ticket. After two nights, a press on Save & exit dismissed the risk warning and left the map open. Going to Signal Bluffs and using Return to safety brought the traveler inside the ring again after 3.71 seconds in this run. At 1170 × 1050 a reviewer found that the hit areas of Cancel and Cinder Steps overlapped. After the fix the same reviewer measured a nine-pixel gap. A tap at (760, 1006) closed the warning and left the traveler in place. We resized back to phone width, dismissed the warning through Save & exit and reopened it with the next tap.

The visual references were the publisher’s screenshots for [Persona 3 Reload](https://store.steampowered.com/app/2161700/Persona_3_Reload/), [Persona 4 Golden](https://store.steampowered.com/app/1113000/Persona_4_Golden/) and [Persona 5 Royal](https://store.steampowered.com/app/1687950/Persona_5_Royal/). Compare the scale of a door to a passerby, the way a canopy identifies a stop, and how shop signs and light change the street. Mythos uses its own meshes, costume, artwork and emblems.

One island unit represents 2.25 metres. A 0.78-unit traveler stands about 1.76 metres tall. The same landmark, route and 20-joint rig remain on the island during the duel. When exploration ends, the game sets the duel view and scene scale before the platform opens. The camera stays fixed until exploration resumes. A quick duel keeps the deck’s own arena.

The development camera visits seven region centres, seven outposts, the Crown, a crossing, the starting camp and two station views. It walks to the station from spawn, stages other encounters at known coordinates and reloads selected fights through the real save format. It simulates the result for the return-camera check. The browser route uses ordinary controls with a fresh profile. Repeat these walks on real devices to assess finger reach, heat and battery use.

The [latest camera checks](board-camera.tsv) followed all 19 encounters on each layout. The phone, desktop and tablet runs captured 148 views apiece, including the approach, the opening platform and a resumed fight. They recorded 5,268 camera samples across these encounters. None of the four projected corners moved.

The first 844 × 390, 1280 × 720 and 1024 × 768 runs each captured 102 views. Check the station opening against the crosswalk, then compare the monster and the same street after a reload. A reviewer located the traveler at the lighthouse thanks to the gold silhouette behind the roof. The crowded full map now uses a gold compass and a rotating heading for the traveler.

On the next pass the Cake rival was behind a shop at the Fairground. A change in transparency broke the roof into speckles. The rival now walks around the shop to a point the camera can see. The path search counts actual steps around the player. The camera checks both shoulders before settling. At Night Hollow the gold name above the selected rival agrees with the Duel button, even with a second name in view.

At Ember Peak a reviewer saw the traveler's boots hovering above broken rocks. Sixteen different positions left a blocked view or an uneven surface. A short Blender staircase now gives both figures a flat place to stand. The highest step carries a compass, and the scale lifts clear of the lantern. The walking grid checks 22 points against the exported stone.

[The station opening](https://brandeispatrick.github.io/mythos/market-street.mp4) follows an assisted walk through Neon City. Dragon changes rivals at the station and starts a duel with Starship. In the separate [frame sequence](../pictures/station-camera.webp), compare the street markings, counters and doors as the two duelists take their places. The platform opens around the crossed swords. The final images compare a summon in progress and the figures in their saved positions.

In an earlier station visit Dragon walked from camp to Neon City, looked around the station and challenged Plant. During the third turn a trap took out Ashkarion. Its rider returned in defense. The other rider attacked a concealed defender with 2,000 defense and lost 300 life. The two characters, street stalls and platform remained together throughout. We recorded this visit before the last changes to duplicate card labels and the sound of a defeated monster breaking apart. The entire 117-second session ran in a 1200 × 700 desktop browser on an M4 with canvas capture and game audio. We counted 7,028 drawn frames. The 95th percentile interval was 16.8 ms. The longest was 50 ms. No WebGL context was lost.
