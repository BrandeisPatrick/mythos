# Mythos design checks

[Style decisions](STYLE.md) · [Unit measurements](unit-scale.tsv) · [Matchups](qa/duels.tsv) · [New skills](qa/skills.tsv) · [Build and test](../unity/README.md)

## Reading a duel

![Unity deck selection and match controls](pictures/unity-home.webp)

[Opening screen](pictures/unity-launch.webp) · [Deck picker](pictures/deck-picker.webp) · [All 227 illustrations](https://brandeispatrick.github.io/mythos/art/)

The [phone layout review](research/UI.md) and [duel review](research/DUEL_REVIEW.md) put two questions first. What can I do now? What happens if I choose that action? The [mobile battle reference](https://www.fayerwayer.com/entretenimiento/2022/02/03/yu-gi-oh-master-duel-desde-hoy-esta-disponible-en-todo-el-mundo-para-ios-y-android/) also shows why the phase and both life totals matter while targeting. Mythos uses its own art, icons and controls.

- Keep the middle of the arena free at rest. Put both life plates in corners, the current phase at the right, and the hand below the action. Open details on demand.
- Use Oxanium for the ivory lobby and deck selector, Alegreya for display names and Asap for actions, numbers and rules. Measure words at the rendered size and align text on physical pixels. Keep deck names and button labels on a single line. Give a named skill its own line. Show costs and forecast damage below the verb.
- Use the deck colour as a stripe on the ivory Duel button. Pressing it turns the button navy. During play, distinguish the usual choice with a light fill. Keep other choices dark and reactions equally weighted. Tapping a locked card must explain the rule. Keep all controls still. Indicate focus, selection and availability with shape or wording as well as colour.
- Test with a mouse and landscape touch. Check long names, two copies in different zones, the selected card at both ends of a fan, low life, a hidden rival and a skipped attack. The first guided duel should teach one summon and one attack by playing them.

A counter against Maw of the Deep clipped its name on the side of the board. That area was missing from the first text check. It now lets the title wrap before placing the result. A second pass caught the longer text for Aurorin on four screens. The shorter version gives the five-card limit and the order of removal. Unity checked 46,800 labels and paragraphs across 844 × 315, 844 × 390, 1024 × 768, 1200 × 700, 1280 × 720 and 1920 × 1080. No text overflowed those measured areas. The five-ingredient Kitchen recipe originally exceeded the available width. The confirmation view now groups repeated ingredients by source and gives them two lines. Compare both copies with the hand before confirming. An ordinary action gets one line of detail, with room at the right for a check.

The [uncoached play sessions](qa/PLAYER-SESSIONS.md) found issues that measurements missed. The same values were readable in one inspector and overlapped by a quick action in another. During targeting, place the hand buttons above the card and move affected stat plates over their allies. Keep the choices on the same side while switching targets. A tap above a short figure can dismiss the inspector.

The 23 deck buttons have three states each. The preview checks the 69 foreground and fill combinations in linear light. With feedback concentrated at the border, the lowest nominal text contrast is 4.85 to 1. This check covers solid button colours. It does not measure glare or legibility on a physical phone.

### Frame pacing

The web player follows the display refresh. The earlier 48 fps timer gave an uneven pattern on a 60 Hz display. The [frame intervals](qa/frame-pacing.tsv) count refreshes that contain a WebGL draw. Capture the screenshots in a separate pass so that recording does not affect these numbers.

The [96 samples](qa/frame-pacing.tsv) came from three fresh browsers on the same M4 Mac. Each ran seven actions, including a play from hand, F, S, X and R Summons, a damaging attack and a concealed defender. The table gives the range of average frame rates by action, the slowest 95th percentile interval, the longest interval inside those actions and how long it took to submit the next draw after input. A draw can still contain the old state.

| Browser and input | Viewport | Drawing buffer | Action fps | 95th percentile | Longest gap | Input to draw |
|---|---:|---:|---:|---:|---:|---:|
| Chromium touch | 844 × 390 | 1688 × 780 | 59.7–59.9 | 16.8 ms | 33.4 ms | 28–32 ms |
| Chromium mouse | 1920 × 1080 | 1920 × 1080 | 59.9–60.1 | 16.8 ms | 16.8 ms | 9–16 ms |
| WebKit touch | 844 × 390 | 844 × 390 | 59.8–59.9 | 19 ms | 35 ms | 18–29 ms |

A short pause when the deck boxes first appear can be distracting even when the duel runs smoothly. Check openings and travel separately.

| Browser | Deck selector | Longest practice opening gap | Island walk | Longest gap in the session |
|---|---:|---:|---:|---|
| Chromium touch | 56.2 fps | 66.7 ms | 59.9 fps | 66.7 ms, opening F Practice |
| Chromium mouse | 58.1 fps | 66.7 ms | 60.0 fps | 66.7 ms, opening F Practice |
| WebKit touch | 56.2 fps | 198 ms | 60.0 fps | 198 ms, opening F Practice |

One WebKit run had a 198 ms gap on entry to F Practice. Three repeats in new browser profiles measured 74, 62 and 71 ms. All 21 measured gameplay actions across the three browsers stayed under 36 ms per frame.

Earlier in development, WebKit paused for 173 ms during the first F Summon. A separate diagnostic changed a fractional shader constant to force a new compilation. The stall moved to startup when Unity drew the transparent effect once during loading. The four summons now share that material. The diagnostic change stays out of the game.

The simulated touch results cover layout and input on the Mac. Use the [device checklist](plans/DEVICES.md) to assess sustained play, heat, sound and touch comfort on a phone.

The gallery has a separate test for all 227 pairs, notes, delayed pictures, retry, resume and transfer between fresh browser profiles.

In a separate upgrade test, the previous gallery saved a choice and a note for Severed Word. The new gallery reopened the same card with its new trap frame and both decisions intact. All 227 keys still match their earlier illustrations. Page files and images use the release identifier to refresh the browser cache.

![The selected rider previews 900 damage with Attack beside it](pictures/unity-attack.webp)

## Cards and table

The [illustration review](CARD-ART.md) covers 223 starter faces, three tokens and the extra Topology field painting. All 227 use the selected crisp ink finish on slate scenery.

![Four rarity finishes on the three card types](pictures/card-finishes.webp)

- A monster has a copper rim and clipped corners. The owner chose C for spells. The whole teal circle sits above a narrow square base with a hollow diamond. A trap has a magenta notch at the top, two side cuts and a split foot. Check the exposed half of the hand with all names hidden.
- Keep that silhouette and base colour at every rarity. Change the finish from matte to brushed, woven or faceted foil. A short inlay on the lower edge picks up the rarity colour. The inspector also spells out the grade.
- The hand has no status bars. A card with no legal play blends halfway to grey and shows half the table through it. Keep set-only cards in colour. Fade over 160 ms when the legal choices change. Tapping a dimmed card restores its full colour for inspection and explains what is missing. Keep mandatory picks and material selection separate.
- Hands show just the painting and frame. Monsters and traps keep their original cutouts above the rim. Use the full circle to crop spell art in the hand, on the table, during flight and in both gallery editions. The reading panel holds name, ATK, DEF, level, effect, cost and condition. Show current strength on the field. Conceal an unknown face-down rival. Keep a log so a fast effect can be read again.
- Rarity is descriptive. It changes no odds, damage or price. The two Dragon aces and the other finishing monsters get foil. Small companions stay matte. The grade table lives in [frames.js](../game/frames.js). The comparison deliberately uses the same art four times.
- In landscape, keep the board central and the life plates in opposite corners. A touch should have the same meaning as a click. A normal move should be easy to find. Show the cost before spending. Warn before skipping an unopposed hit. A question about a response should leave the attacker, target and life totals visible.
- An F Summon begins by activating the spell. Choose a result, select legal cards from hand or field, review, then confirm. Tapping another copy swaps it in. The proposed ingredients must still work with every chosen card. The final price identifies hand numbers, zones and other costs. Toggling, backing up or cancelling spends nothing.
- In a rival F Summon, count the cards from the hand and field. Keep the backs on private cards. For a set material, start sideways at the original spot. Let the top row clear the title before it appears.
- Hold or slide to read a tucked card. Crossing into another card should keep the gesture in reading mode until release. Drag up from the first card to aim. On a crowded field, leave the body and stats of the next fighter free to tap, including when there is a gap.
- Show progress with things on the table. Count levels in dots and parts as cubes, cake layers, fins, pupils, birds, strings or lamps. Selected gears preview the clock hand. Clearing the selection restores it.
- Preserve the painted backgrounds, still flat controls, distinctive deck colours, readable silhouettes and original illustrations. Let creatures and cards move. Avoid screen shake, flashes and compulsory camera cuts. Match each attack to its body, aim and landing point.

The shared [frame finishes](../game/frames.js) and [registered rims](../game/folio.js) keep colour and shape consistent within a type and grade. Measure visible alpha after export. Of 223 starter faces, 154 extend beyond the rim by at least 1.54% of a card width. The other 69 sit inside round spell windows. Check all 227 full-size faces and matching rim layers inside each packaged player.

The 69 starter spell pictures and Topology’s additional field each have their own [window](../blender/illustrations/spell-windows.json). All 292 marked details fit the circular window in the small and large prints. Tall compositions use extra scenery at the sides. The original paintings, full portraits, rims and three trap prints stay intact. The game checks the small and large prints during export and verifies them again inside each player.

[All 70 fitted spell paintings](pictures/spell-frames.webp) · [Earlier and fitted windows](pictures/spell-frames-before-after.webp) · [Two columns on a phone](https://brandeispatrick.github.io/mythos/spell-frames-before-after-phone.webp)

[See the unavailable monster](pictures/hand-faded.webp) · [Check why it cannot be played](pictures/hand-reason.webp) · [Aim from the open inspector](pictures/hand-aim.webp) · [Inspect a set spell](pictures/spell-target.webp) · [Check all five lanes after a split](pictures/kitchen-split.webp) · [Summon or set from hand](pictures/hand-actions.webp) · [Read the Dragon box](pictures/deck-case.webp)

![Reviewing two selected materials before committing](pictures/unity-fusion.webp)
![The cards and summoned creature on the table](pictures/unity-board.webp)

## Controls and playtests

On the island, use the [original SVG icons](pictures/shore-icons.svg) over transparent controls. Tap **?** or press **H** for short labels. Leave urgent tide warnings and remaining time visible without Help. A new touch player gets a 1.9-second guide. After release, show the centred stick for 0.42 seconds and fade it over 0.28 seconds. WASD or arrows hide it immediately until a new drag. Verify a stationary tap during an assisted walk and a keyboard takeover with the mouse button still held.

[Explore with Help closed](pictures/story-station.webp) · [Open Help](pictures/story-help.webp) · [Labels after the stick fades](pictures/story-rest.webp) · [Identify a rival](pictures/story-rival.webp) · [Locate the bakery](pictures/story-bakery.webp)

The [phone lobby](pictures/unity-yokai.webp) test switched through all 23 decks, returned from the last deck to Dragon, changed the rival and verified the previous selection and sound state after reload. At 844 × 390 each cover cleared the controls. Starship’s pale stripe is subtle on ivory. The deck name and crest carry the same information. Check the edge of the Trooper tread against the raised card when changing the camera.

[Compare pictures](pictures/art-gallery.webp) · [Review a card](https://brandeispatrick.github.io/mythos/art/)

The local Unity Web player completed [all 23 practice lessons](pictures/phone-duels.webp) at 844 × 390 through touch input. The last image shows a street fight in the same player. The run covered four F, five S, eight X and six R decks. Each lesson returned to the original deck. For each F Summon the input test picked a result, backed out, chose it again, selected a material and removed it before confirming the recipe. Sports also went through its draft and Bird waited for its landing.

At 844 × 390 with touch and 1280 × 720 with a mouse, the editor opened a suggested build, changed counts and rejected an incomplete list. Undo and redo restored the visible counts. Save, equip, discard a reset, reload and resume all preserved the expected deck. The desktop check also used keyboard search and named a build.

Repeat both checks whenever the release candidate changes. Touch emulation does not measure a physical phone’s sustained speed or temperature.

The [landscape resize test](../unity/tools/play-resize.mjs) alternates between 844 × 315 and 844 × 390 to model a browser toolbar. In both Chromium and WebKit we chose the first fusion material, expanded the view, chose the second and reduced the view again. The selected pair survived. Glacendra appeared in the middle zone. After two more size changes the attack left Kitchen at 7100 LP.

```sh
node unity/tools/lobby.mjs phone build/lobby-phone
node unity/tools/lessons.mjs phone build/lessons
node unity/tools/edit-deck.mjs phone build/editor-phone
node unity/tools/edit-deck.mjs wide build/editor-wide
```

## Animation checks

The [effect review](qa/PLAYER-SESSIONS.md#reviewing-single-moves) follows 46 legal moves through the board, captions, sound cues and life totals. [Watch four rival payments](https://brandeispatrick.github.io/mythos/rival-payments.mp4) with private cards hidden. [Watch seven examples](https://brandeispatrick.github.io/mythos/effects.mp4), including both sides of a reflection.

[Watch Kitchen fuse, split and attack](https://brandeispatrick.github.io/mythos/duel-fusion.mp4) and [see Dragon stop two plays in the rematch](https://brandeispatrick.github.io/mythos/duel.mp4). Both are continuous stretches of ordinary play at 1×. [The Practice reel](https://brandeispatrick.github.io/mythos/card-play.mp4) cuts between five practice hands in the Unity web player at game speed. Compare a card played from hand, the four summon methods, an attack against a visible unit and a concealed defender. All three captures use the game's own effects audio.

A play begins at the card’s position in the fan, pile or grave. The hand closes the gap as the card travels. Show the print during a slow load and retire it when the creature appears. Keep the figure, shadow, stats and tap area together. Both the battle board and camera stay fixed. Only the available screen size can change the framing. Spells and concealed cards still need a surface.

![Two Alcyrix figures facing Aged Cheddar with their stats and no prints beneath them](pictures/duel-birds.webp)

In the repeatable Bird check the first Alcyrix has 1800 attack and the second has 1100. Aged Cheddar defends with 1200. The smaller attack costs its owner 100 life. The check verifies the three figures and three hidden prints before refresh, after refresh and after the attack. It then sends a face-down tribute to the graveyard. The printed surface must leave the zone without ever needing a visible face.

Two independent reviewers examined the movement strips. The [scan](qa/animation-clips.tsv) included 706 clips on 154 monsters and 76 clips on 30 spell and relic models. Eight poses per clip gave 6,256 samples covering entrances, idle poses, walks, attacks, guards, falls, splits, knots, projectiles and relic actions. Recheck unusual borders through the game camera. A projectile can leave the close-up and still hit a shield on the table.

The battle camera holds 44 degrees throughout a duel. It starts wide enough to fit Maestrigon’s defensive stance. On the island it includes the two duelists. During the attack a long creature can turn its head into contact. Keep all four corners of the board still. The [camera report](qa/board-camera.tsv) covers two roster passes, 46 effect decisions and 19 locations on each of three landscape layouts. The 55,224 samples showed no camera movement. The two roster passes accounted for 41,829 samples, the saved decisions for 7,971 and the encounters for 5,424. Each pass also recorded 2,464 images. The entrance checks flagged no clipped or stationary figures.

Each monster attacked and defended from both seats. The [154 matchups](qa/animation-timing.tsv) produced 4,928 camera samples across 308 plays. The median entrance took 2.46 seconds, including the print's flight and landing. Attacks reached contact after a median 1.04 seconds and finished after a median 2.42 seconds. Each attack registered one contact. The 154 defeated defenders each triggered one breakup cue after impact. The 154 survivors triggered none.

Independent reviewers checked the poses from both seats. The [follow-up recordings](qa/PLAYER-SESSIONS.md#where-the-attack-lands) exposed a one-frame outline fault, jaws closing short of their targets and four loops missing their marks. Review these moments at normal speed, then step through the approach, point of contact and recoil. The frame and timing checks alone cannot tell whether a hit feels convincing.

The walkthroughs captured 230 action frames with touch and 229 with a mouse. These are upper bounds from input release until the controls visibly return, including screenshot overhead. The attack on a hidden unit includes the reveal, guard and fall.

| Play | Touch at 844 × 390 | Mouse at 1280 × 720 |
|---|---:|---:|
| Play from hand | 2.5 s | 2.5 s |
| F Summon | 5.6 s | 5.5 s |
| S Summon | 4.8 s | 4.8 s |
| X Summon | 5.1 s | 5.1 s |
| R Summon | 6.0 s | 6.0 s |
| Attack a visible unit | 3.0 s | 3.0 s |
| Attack a hidden unit | 4.8 s | 4.8 s |

The Dragon attack took Kitchen from 8000 to 7100 LP. The first captured change in the digits came by 1.97 seconds on touch and 1.80 seconds with a mouse. The damage number travels before the counter updates. The [input check](../unity/tools/play-motion.mjs) measures the digit strokes separately from the scenery behind the translucent plate. In the hidden-defender example, Unity requested the defender 510 ms after the touch and 462 ms after the click. The defender was visible by 573 ms and 566 ms respectively.

A second walkthrough delayed the arena by 950 ms and the creature by 2.05 seconds. The emblem covered the empty scene, the print stayed present during the creature download and duplicate taps opened a single inspection. Setting a hidden unit requested no model.

The first round caught clipped entrances, contact hidden behind a large attacker and hits aimed below a floating defender. Tall figures unfold as they descend. Wide melee attackers aim at an exposed shoulder along a straight path. Floating guards have a tracked contact point. The opponent braces before the hit. The impact sound and damage start on contact, followed by recoil and recovery.

![Aged Cheddar appears after the attack is committed](pictures/defender-reveal.webp)

Keep a concealed defender unknown until it turns over. Even when the hit defeats it, show the turn, guard and fall. A cancelled spell skips its work animation. During recovery a tap can request the next inspection. It cannot spend a card.

![Eight in-game camera samples from each of seven spells](pictures/spell-motion.webp)

The rows show draw, dusk, equip, hush, mirror, pit and revive. In these 56 samples no spell hit the top or bottom of the central play area. The largest near-white area was 0.27% of a frame. The measurements exclude the two torch margins. Crowded rows can still overlap during a lunge.

## Size rules

Use the same projection and distance for a whole group. Measure an upright body or the book spine separately from equipment and poses. A screenshot that fits each unit individually cannot check these rules.

| Deck | What to compare | Current implementation in table units |
|---|---|---|
| Hero | Six forms of one adult, all with ace detail | 2.35 standing height in every form |
| Sports | Comparable human heights, including the captain | 2.35 for five players and 2.47 for Skyhook. Exclude ball, cape and trophy |
| Kitchen | A single bun fits all three plain ingredients | Ingredient widths 1.83–1.85. Stack more layers up to the club sandwich |
| Topology | The same dragon with progressively more loops | Width increases at each of six loop counts |
| Magician | Compare physical books, then what emerges | Five spines of 1.32. The ink creature stays small |
| Dragon | Two riders, their dragons and two prominent aces | Fire and ice stay larger than their base forms. Egg and hatchling stay smaller than the rider and never enter a hand |

These lengths implement the art direction and can be tuned. They do not prescribe a real person's height. In the other decks, use the family silhouette, body area, height and expected relative size. Compare the units together [from the front](pictures/units-front.webp) and [from the table](pictures/units-table.webp). The images group the six exceptions. The measurement file covers all 154 models.

Long figures can turn into clear space. A tall monster stands slightly farther back, with its stats below it. Track the piece by zone so its position and turn can change without affecting the attack target. Check the head and tail under the actual camera. The [head tap](pictures/dino-tap.webp) opened Regnath’s attack against Flame Patty even though that point is outside the original card footprint.

![Regnath next to an opposing stat label](pictures/dino-profile.webp)

## Island run

![The map shows seven seconds left on the walk to the bakery and duel station in Neon City](pictures/island-route.webp)

The Blender island covers 57,729 connected cells. Its 55 terrain tiles hold 390,945 triangles. The new basalt stair at Ember Peak changed 104 height samples and kept every walkable position. Check both zoom levels, the estimated time on the walk and the feet of both characters on arrival.

Each of the seven regions has a [Blender keepsake](pictures/shore-keepsakes.webp). The meshes add 8,224 triangles to the download. Only the held object is shown. Test a repeat visit, leave while the object is in the air, and make sure every landmark keeps its mark. The seven outer sights have their own short interactions. The Fairground ticket can be used once at the Neon City bakery. These visits leave combat and deck strength unchanged.

[On the walk through Neon City](https://brandeispatrick.github.io/mythos/market-street.mp4), **Map → Duel station** leads to a marked platform on Market Street. The player may change opponents at the station during the first three days. A challenge on foot keeps the actual surroundings, including at a bridge or at the island center. Resume the fight in the same setting. Regular Duel uses its own arena.

The traveler stands 1.76 metres tall at the same scale as doors and shop counters. The 20-bone rig has 9,973 vertices and 17,991 triangles. [Check the export](../unity/tools/check-avatar.py) before inspecting the figure during a turn, stopping, walking behind scenery and signaling a duel.

Move with the thumbstick or the keyboard. Select a map label to walk to a destination. Ground taps should leave a stationary traveler still and should never interrupt an active trip. Check the thumbstick at both zoom levels. A canceled touch, a change of focus and a released key all have to stop manual movement.

The blue line marks the current safe area. The broken gold line marks tomorrow’s. Daylight lasts 75 seconds unless a duel ends it sooner. Duels pause the tide. Each night the safe radius falls from 43 through 33.5, 24 and 14.5 to 5. The player has 12 seconds of grace outside and recovers it inside. The map flags destinations beyond the ring or threatened by the tide. Confirm or cancel a risky route. Return to safety follows open ground without pausing the countdown. The 20-bone player model and the island have reproducible [Blender exports](../unity/README.md).

The landscape browser test followed [eight duelists at dusk](pictures/shore-dusk.webp) into [day two with five survivors](pictures/shore-day2.webp). After moving, leaving and reloading, the same second day resumed.

## Every deck has a job

![The 23 deck crests](pictures/deck-emblems.webp)

[Download the 23 SVGs](pictures/mythos-deck-emblems.zip) or edit the [source drawings](../game/crests.js). The same shape and ink appear on the life plate, case and deck selector. Judge the tiny image first. The internal cuts must survive at phone size.

The deck drawing is unique. Its outline identifies the temporary summon method. F uses a circle, S a diamond, X a hexagon and R a shield. Each deck has its own colour, one-sentence joke and a practice hand. In Unity choose **Practice** and then **All 23 decks**. The four examples also work as direct shortcuts. Practice uses normal opening draws and replays valid moves without replacing a saved match.

| Deck | Call | Colour | Decision to try |
|---|---|---|---|
| Dragon | F | #c8302c | Pair the right rider and dragon. Decide whether to spend the rider on the field or in hand. |
| Kitchen | F | #ff6a4d | Combine ingredients, then split the dish to reuse the layers. |
| Clockwork | S | #c8744e | Spend one monster per turn. Add its level to the clock. Exactly 12 summons Campanorex. Going past 12 keeps the excess. |
| Dino | R | #8d4f2a | Defeat prey first. Feed it from the opposing graveyard to a surviving dinosaur. |
| Sports | S | #f47b20 | Draft around Holdfast and two level fours. Save a four in hand. |
| Myth | R | #e0a92e | Make two columns. Keep one standing to protect the sun in battle. |
| Trooper | X | #616829 | Keep a soldier alive, then spend the tank crew one shot at a time. |
| Racer | S | #c6e61e | Combine three and four. Use the immediate attack against defenders. |
| Garden | R | #5aa62e | Protect a plant through a turn. Trade the bloom for the ace. |
| Undead | X | #3f9ea6 | Let teachers fill the classroom. Trade three pupils for the headmistress. |
| Pixel | X | #35d0f2 | Arrange matching levels, then spend cubes on extra attacks. |
| Fish | X | #1f63c4 | Swallow two sharks. Release one for pressure or hold both for defence. |
| Bird | X | #a9dcf7 | Launch two birds and protect the open field until the condor lands. |
| Norse | R | #556a79 | Pay life carefully. At 4000 life or below, a single beast can wake the ship. |
| Egypt | R | #2a3cae | Recycle two fallen insects. Leave mummies in the opponent's zones. |
| Starship | S | #dfe6ee | Add two level threes to the scout. Mark a target before moving the fleet. |
| Tech | X | #15171c | Dock three machines and spend the parts on removal. |
| Shadow | S | #2f2d66 | Set the parade face down. Let the lantern turn up the other two for their effects. |
| Magician | R | #7a45c8 | Cast spells for ink. Use two ink creatures to open the great book. |
| Topology | F | #b7a4f7 | Count loops, tie or untie a knot, then lock the lane opposite it. |
| Candy | X | #ff9fc8 | Stack two cakes. Add tiers for both attack and defence. |
| Hero | F | #d21a71 | Change the same hero's form to match the threat. Save Last Stand for a fall. |
| Puppet | X | #7d1f45 | Spend a string to turn an exposed enemy against its own side. |

The table uses engine keys. Five titles in the picker differ. Fish appears as Shark, Candy as Cake, Garden as Plant, Shadow as Yokai and Myth as Greek.

## Balance audit

Run `node tools/balance.mjs now n=250 seed=821 workers=2 skills=build/skill-counts.json` on the packaged roster. The [table](qa/duels.tsv) gives the row deck's win percentage against the column deck, rounded to whole percentages. Each pairing includes 250 games in each starting position. These are computer opponents using the same strategy on each side.

Across 126,500 duels, overall rates ran from 46.4% for Fish to 52.8% for Racer and Topology. The starting player won 47.4%. The middle half took 9–17 turns. Four pairings exceeded 70% in this run. Sports beat Dragon 74% of the time, Trooper beat Candy 74%, Hero beat Fish 73% and Dino beat Dragon 71%. These are priorities for further playtesting. A balanced average can hide a difficult opponent.

The 114 new abilities all resolved in matches. The [skill list](qa/skills.tsv) includes each condition, player-facing text and number of resolutions. Multiple uses in one game count separately. Earlier Unity saves replay with the earlier skill set.

The four strongest results were retested on a fresh seed. Each pair played 2,500 games in each starting order, 20,000 additional games in total. The same side retained the advantage in all four. The two samples use the same computer strategy.

| Favoured deck | Opponent | First sample, 500 games per pair | Retest, 5,000 games per pair |
|---|---|---:|---:|
| Sports | Dragon | 74% | 72.0% |
| Trooper | Cake | 74% | 72.7% |
| Hero | Shark | 73% | 70.4% |
| Dino | Dragon | 71% | 70.3% |

```sh
node tools/balance.mjs now n=2500 seed=2467 workers=2 pairs=Sports-Dragon,Trooper-Candy,Hero-Fish,Dino-Dragon
```

### Changing a deck or saving a response

The [Unity retest](qa/matchup-retest.tsv) played 64,000 additional games using the actual C# rules. Each cell below shows wins by the **first named deck** as a percentage of 2,000 games. Each comparison paired the same 1,000 seeds in each starting order. Only the opponent switched to its suggested list in the second column of results. The last two columns keep both starters and vary how **both** players use Pit and Mirror.

| Pairing | Starters | Opponent switches | Spend early | Save for a threat |
|---|---:|---:|---:|---:|
| Sports vs Dragon | 70.80% | 70.40% | 70.30% | 73.80% |
| Trooper vs Cake | 72.10% | 69.80% | 72.60% | 68.15% |
| Hero vs Shark | 68.45% | 70.35% | 68.40% | 62.75% |
| Dino vs Dragon | 70.95% | 64.20% | 71.30% | 69.85% |

Against Dino, Dragon's Rider Relay turned 414 losses into wins and 279 wins into losses. Against Sports, the same switch gained only eight net wins. Shark's Undertow lost 38 net wins against Hero. Saving a response improved Shark's result in that pairing but hurt Dragon's against Sports. A trap must be present to change a decision. Dragon has one Pit and no Mirror in either list.

All games finished. At least one reply changed in 8,872 games. These are simulations using the same computer planner on both sides. Keep the alternatives optional and test these pairings with human players before changing the rules. See [how to rerun the comparison](../unity/rules-check/README.md#play-the-four-hardest-pairings) for the policy definitions and all eight combinations.

## Optional builds and hand quality

The Unity deck editor keeps the starter intact. Select a deck, open **Edit cards**, choose an existing saved copy or **Builds**, and inspect the additions and cuts. **Try build** changes the working list. **Undo** reverses the whole change. Save to one of three slots per deck. Switching lists takes effect at the next new match. Older saves retain their original order.

Two deterministic checks compare the same seeds in both lists. The full matches use the current game AI against starter opponents. These are simulated decisions. The results do not measure how easy the game feels to a new human player.

- [Opening hands](qa/openings.tsv) cover 4,000 seeds per deck and list. After summoning the first eligible monster face up, the player had no legal follow-up in 3,287 of 92,000 starter hands (3.57%) and 1,902 of 92,000 alternate hands (2.07%). Dino went from 733 to 245 of 4,000. A legal follow-up can be a set or a response setup, and does not guarantee a strong line.
- [Full duels](qa/alternate-matches.tsv) cover all 22 other starter opponents, both seats and 54 seeds per seat for each of the 23 decks. The starters won 27,265 of 54,648 matches. Alternate lists won 28,271 of 54,648. Turns starting without an available action went from 1,060 of 368,083 to 891 of 370,428. Some decks got worse on this measure. Watch Clockwork, Trooper, Bird, Topology and Hero. Dino was the strongest alternate against the starters (56.2%). These are optional lists, with no automatic substitution for a starter or a saved deck.
- Removing a board clear from Norse cost it too much against established boards. The revised version keeps its clears and trades a healing draw for a two-card draw. In the fresh sample it won 1,240 of 2,376 games. At 4,000 life or below a single beast can wake the ship.

Reproduce with the checked-in lists.

```sh
node tools/openings.mjs 4000 181000000
node tools/openings.mjs 54 245111222 --matches
```

## Playing the difficult matchups

The following games and screenshots document earlier visits, before the hand, life plates and battle camera changed. For the current player, see [the latest duel and rematch](qa/PLAYER-SESSIONS.md#playing-with-a-fixed-camera).

An agent chose moves from the rendered Unity game, using the same clicks and taps as a player. It took the first random deal in each match and did not inspect the seed, an opponent’s hand or hidden game state. These games can expose a confusing interaction. They cannot estimate a win rate or replace a first-time human player. The captures span successive revisions.

| Player | Rival | Result | Decision that mattered |
|---|---|---|---|
| Dragon | Sports | Lost on turn 6 | Tried Bond before having a pair. Eventually summoned Glacendra into a trap, got the rider back, then used Cindermaw’s effect at 1,000 life. Sports finished with two attacks. |
| Shark | Hero | [Won on turn 15](pictures/shark-result.webp) | Set a defender, made Megalorn, then released a shark. Hero returned with Last Stand. A final hit for exactly 900 won with 4,400 life left. |
| Cake | Trooper | [Lost on turn 14](pictures/cake-result.webp) | Revived Slicerath and stacked it with Krullor. The third tier took Marchipane to 3,100 ATK before Fire from Orbit removed it. A set Blade saved 700 life. Bastigon eventually dealt the last 300. |
| Dragon | Dino | [Won on turn 7](pictures/dragon-result.webp) | Reloaded during Storm Needle’s response and kept the save. Vault drew the missing dragon. Fused Ashkarion using two cards from hand. When Dino had 800 life, the end-turn warning saved a direct attack by Dravenna. |

Two Arcwrights had the same name. Their positions and individual forecasts made the choice clear. Zone 3 dealt exactly 1,000 including Sugar Rush. The player used the sword in a later response to reduce an incoming 800 to 100.

![Comparing two targets of the same name](pictures/zone-choice.webp)
![Incoming attack and a set sword](pictures/attack-window.webp)

The matches led to changes in wording, tap targets and feedback. The inspector identifies missing materials and distinguishes field, equip, continuous and quick spells. Either the spare cake or Marchipane can add a tier. A cancelled spell stays in the log with its result and skips the animation that would suggest success. Tests cover passing, responding and countering a response.

![A decision that survived a reload](pictures/response-restored.webp)
![A touch-controlled F Summon with two hand materials](pictures/ashkarion-touch.webp)

The Dragon vs Dino game included a reload at a pending response. The player chose **New duel**, checked the replacement warning, chose **Keep save**, then **Resume duel**. The same turn, life totals and unknown set card returned. The rival's card stayed anonymous. Later, the damage preview on a face-down defender stayed unknown. The log showed the discard from Rimelda without disclosing a hand.
