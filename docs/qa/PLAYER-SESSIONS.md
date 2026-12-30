# Playing through the changes

This record separates what reviewers tried, what the game measured and what still needs human judgment. The reviewers were independent software agents. They chose their own moves in isolated profiles of the real Unity Web player. The phone layout used touch events at 844 × 390 on a Mac. The desktop layout used a mouse at 1200 × 700. Reviewers saw screenshots after their moves. They could miss a sound, a fast flash or a transition between frames.

## What the players uncovered

| Test | What happened | Change to check |
|---|---|---|
| First visit | A player could select a card and still be unsure which spell or material would be spent. | Show legal choices at the source, with a separate cost review. Keep effects in the inspector. |
| Learn a deck | A visitor won with Dragon, then switched to Cake for Story. Another edited Clockwork and reached turn 13. | Keep the starter intact, save the equipped list and explain the dial before spending a card. |
| Story against Yokai | The visitor won on turn 19 after paying 1,000 life to clear the final defender. The next visit restored day three, the tide timer and the tent. The visitor expected something to happen at a destination. | Add a marked, reachable duel station in Neon City with an opponent picker. The other landmarks still have discovery text. |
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

The long frame in the Kitchen and Topology visit began on the first trip from Practice to All 23 decks. The visible boxes and backdrop now share a bounded cache, with one preview decoded per quiet lobby frame. A fresh profile visiting All 23 decks without screenshots during the transition drew 84 frames in the first 1.45 seconds. The longest interval was 33.4 ms.

### What the last two players noticed

The phone player fused Glacendra, dragged it onto Flame Patty, checked the predicted 1,200 damage and eventually lost on turn ten. On turn five the player had brought Frostvane straight from the deck with Call of the Elder Wyrm. Clubossus could still attack on turn six. The player had expected a freeze. A regular summon triggers Frostvane's effect, while the spell bypasses that trigger. The spell and log now say so. The two paths have separate rule checks.

The desktop player chose Topology for the loop arithmetic. They tied two dragons, attacked a set monster and used Maw of the Deep against Clubossus. Between two captures, the defender fell and the rival lost no life. The player went to the log to understand why. The impact caption now identifies a defender that fell without battle damage.

In an earlier Dragon duel, the concealed defender stayed anonymous until its card turned over. Domelet's face, name and defense appeared together. The model rose over its own print before Ashkarion wound up. Both life totals stayed at 8,000. The result stayed on screen as the attacker returned.

The [continuous Dragon vs Dino clip](https://brandeispatrick.github.io/mythos/duel.mp4) shows the opening exchange of a fresh, ordinary duel. Dravenna brings Kindrake onto the table. Dino plays two spells and Tricerion attacks twice. Watch Dragon lose 500 life and recover it when Kindrake falls. Later in the same match Glacendra fused from two cards on the table and hit for 900. That full visit drew 7,136 frames in 119 seconds on a 1200 × 700 desktop browser. The 95th percentile interval was 16.7 ms and the longest was 50 ms. That includes recording overhead.

Both visitors thought their own set spells looked active. Set cards now show their backs on both sides of the arena. The owner of a set card can still inspect it or choose it in the response panel. The hand stays intentionally low at rest. An open inspector can cover End turn, so the player must dismiss it before finishing the turn. Summons after an attack remain legal. Those new arrivals wait until their next turn to attack.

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

The visual references were the publisher’s screenshots for [Persona 3 Reload](https://store.steampowered.com/app/2161700/Persona_3_Reload/), [Persona 4 Golden](https://store.steampowered.com/app/1113000/Persona_4_Golden/) and [Persona 5 Royal](https://store.steampowered.com/app/1687950/Persona_5_Royal/). Compare the scale of a door to a passerby, the way a canopy identifies a stop, and how shop signs and light change the street. Mythos uses its own meshes, costume, artwork and emblems.

One island unit represents 2.25 metres. A 0.78-unit traveler stands about 1.76 metres tall. The same landmark, route and 20-joint rig remain on the island during the duel. An encounter changes the camera and the scale of the whole scene. A quick duel keeps the deck’s own arena.

The development camera visits seven region centres, seven outposts, the Crown, a crossing, the starting camp and two station views. It walks to the station from spawn, stages other encounters at known coordinates and reloads selected fights through the real save format. It simulates the result for the return-camera check. The browser route uses ordinary controls with a fresh profile. Repeat these walks on real devices to assess finger reach, heat and battery use.

We checked all 19 encounters on each of three landscape layouts. The 844 × 390, 1280 × 720 and 1024 × 768 runs each captured 102 views. Check the station opening against the crosswalk, then compare the monster and the same street after a reload. A final reviewer could still locate the traveler at the lighthouse thanks to the gold silhouette behind the roof. The rival emblems made the player marker harder to pick out on the full island map.

In the [recorded station visit](https://brandeispatrick.github.io/mythos/market-street.mp4) Dragon walked from camp to Neon City, looked around the station and challenged Plant. During the third turn a trap took out Ashkarion. Its rider returned in defense. The other rider attacked a concealed defender with 2,000 defense and lost 300 life. The two characters, street stalls and platform remained together throughout. The video skips pauses between inputs. We recorded this visit before the last changes to duplicate card labels and the sound of a defeated monster breaking apart. The entire 117-second session ran in a 1200 × 700 desktop browser on an M4 with canvas capture and game audio. We counted 7,028 drawn frames. The 95th percentile interval was 16.8 ms. The longest was 50 ms. No WebGL context was lost.
