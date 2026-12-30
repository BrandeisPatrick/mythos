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

Unity first measured 6,604 labels and paragraphs at 844 × 390, 1024 × 768, 1280 × 720 and 1920 × 1080. The five-ingredient Kitchen recipe exceeded the available width at every size. Grouping repeated ingredients made it fit. A second pass found zero overflows. Extending the check to include the effect banner, spell categories and post-summon choices produced 9,840 measurements with no overflows. The ivory lobby and deck selector pass covered 10,228 labels and paragraphs with no overflow. A first check flagged the long Kitchen recipe in three viewports. The recipe now appears in the two-line Extra Deck price area, so the test measures that area with the correct font, actual number of choices and any extra cost. Ordinary actions still have one line for their cost. The test measures text bounds. Inspect placement and legibility as well.

The 23 deck buttons have three states each. The preview checks the 69 foreground and fill combinations in linear light. With feedback concentrated at the border, the lowest nominal text contrast is 4.85 to 1. This check covers solid button colours. It does not measure glare or legibility on a physical phone.

### Frame pacing

The web player follows the display refresh. The earlier 48 fps timer gave an uneven pattern on a 60 Hz display. The [frame intervals](qa/frame-pacing.tsv) count refreshes that contain a WebGL draw. Capture the screenshots in a separate pass so that recording does not affect these numbers.

In Chromium on an M4, the 844 × 390 touch layout used a 1266 × 585 drawing buffer. The hand play, four summon methods, damaging attack and hidden defender test averaged 59.7 to 59.9 fps each. Across those seven actions the slowest p95 interval was 16.8 ms and the longest gap was 33.3 ms. The next draw after a tap took 28 to 31 ms. This measures submission to the browser. The time until a player actually sees a frame can be longer.

At 1920 × 1080 in Chromium on the same M4, the seven actions averaged 59.8 to 60 fps each. The slowest p95 was 16.8 ms and the longest gap was 33.4 ms during the R Summon. The next draw followed a mouse release by 7 to 12 ms. Opening Decks and entering S practice each had a gap of about 67 ms. Walking on the island averaged 59.9 fps.

WebKit initially paused for 173 ms about one second into the first F Summon. Four replays in fresh browser sessions had no gap above 35 ms. To test shader caching, a separate diagnostic changed a fractional shader constant in the browser. This produced a fresh compilation at the same point and a 97 ms frame gap. Unity now draws the transparent effect once at startup and reuses the same material for all four summons. Repeating the diagnostic moved compilation to startup. The longest gap fell to 34 ms on both first use and replay. The diagnostic change stays out of the game.

In the full WebKit retest at 844 × 390, all seven actions averaged 59.6 to 59.8 fps. The slowest p95 was 19 ms. The longest gap was 35 ms and the next draw followed touch release by 17 to 30 ms. The [96 measurements](qa/frame-pacing.tsv) include the two Chromium runs before the startup change and the WebKit run after it. These are browser tests on a Mac. Repeat the touch test with the packaged player before release.

The seven-card deck selector at that size was slower at 56.3 fps. Cycling to the previous deck settled within 321 ms, including screenshot capture. The opening fan spreads the texture work across frames. The longest intervals in the four practice openings fell from roughly 67 to 84 ms in the earlier run to 50 to 51 ms in this run. The comparison covers short samples on one computer. Use the [device checklist](plans/DEVICES.md) to check sustained play, heat and touch comfort on phones.

The gallery has a separate test for all 227 pairs, notes, delayed pictures, retry, resume and transfer between fresh browser profiles.

![The tutorial previews a target, zone and damage](pictures/unity-attack.webp)

## Cards and table

The [illustration review](CARD-ART.md) covers 223 starter faces, three tokens and the extra Topology field painting. All 227 use the selected crisp ink finish on slate scenery.

![The same monster and spell with four rim finishes](pictures/card-finishes.webp)

- Use one narrow, stationary rim. Monsters have cut corners. Spells and traps have round corners. Keep the silhouette at every rarity. The four textures are matte bronze, brushed blue, woven violet and faceted gold foil. The inspector also spells out the grade.
- Hands show just the painting and frame. Keep the original cutout above the rim. The reading panel holds name, ATK, DEF, level, effect, cost and condition. Show current strength on the field. Conceal an unknown face-down rival. Keep a log so a fast effect can be read again.
- Rarity is descriptive. It changes no odds, damage or price. The two Dragon aces and the other finishing monsters get foil. Small companions stay matte. The grade table lives in [frames.js](../game/frames.js). The comparison deliberately uses the same art four times.
- In landscape, keep the board central and the life plates in opposite corners. A touch should have the same meaning as a click. A normal move should be easy to find. Show the cost before spending. Warn before skipping an unopposed hit. A question about a response should leave the attacker, target and life totals visible.
- An F Summon begins by activating the spell. Choose a result, select legal cards from hand or field, review, then confirm. Toggling, backing up or cancelling spends nothing. The result and its materials use the same rules in the drawer and in play.
- Show progress with things on the table. Count levels in dots and parts as cubes, cake layers, fins, pupils, birds, strings or lamps. Selected gears preview the clock hand. Clearing the selection restores it.
- Preserve the painted backgrounds, still flat controls, distinctive deck colours, readable silhouettes and original illustrations. Let creatures and cards move. Avoid screen shake, flashes and compulsory camera cuts. Match each attack to its body, aim and landing point.

The shared [frame finishes](../game/frames.js) and [registered rims](../game/folio.js) keep colour and shape consistent within a type and grade. Measure visible alpha after export. Every starter face crosses the rim, with a minimum reach of 1.54% of a card width in the Unity textures. Check all 227 full-size faces and matching rim layers inside each packaged player.

![Reviewing two selected materials before committing](pictures/unity-fusion.webp)
![The cards and summoned creature on the table](pictures/unity-board.webp)

## Controls and playtests

The [phone lobby](pictures/unity-yokai.webp) test switched through all 23 decks, returned from the last deck to Dragon, changed the rival and verified the previous selection and sound state after reload. At 844 × 390 each cover cleared the controls. Starship’s pale stripe is subtle on ivory. The deck name and crest carry the same information. Check the edge of the Trooper tread against the raised card when changing the camera.

[Compare pictures](pictures/art-gallery.webp) · [Review a card](https://brandeispatrick.github.io/mythos/art/)

The local Unity Web player completed 23 practice lessons at 844 × 390 through touch input. The run covered four F, five S, eight X and six R decks. Each lesson returned to the original deck. For each F Summon the input test picked a result, backed out, chose it again, selected a material and removed it before confirming the recipe. Sports also went through its draft and Bird waited for its landing.

At 844 × 390 with touch and 1280 × 720 with a mouse, the editor opened a suggested build, changed counts and rejected an incomplete list. Undo and redo restored the visible counts. Save, equip, discard a reset, reload and resume all preserved the expected deck. The desktop check also used keyboard search and named a build.

Repeat both checks whenever the release candidate changes. Touch emulation does not measure a physical phone’s sustained speed or temperature.

```sh
node unity/tools/lobby.mjs phone build/lobby-phone
node unity/tools/lessons.mjs phone build/lessons
node unity/tools/edit-deck.mjs phone build/editor-phone
node unity/tools/edit-deck.mjs wide build/editor-wide
```

## Animation checks

[Watch 48 seconds of play](https://brandeispatrick.github.io/mythos/card-play.mp4). This silent capture of the Unity web player runs at normal speed. It cuts between five practice hands. Watch the card leave the hand, the four summon methods, a hit against a visible unit and an attack on a concealed defender.

A play begins at the card’s position in the fan, pile or grave. The hand closes the gap as the card travels. Show the print during a slow load and retire it when the creature appears. Keep the figure, shadow, stats and tap area together when the camera moves. Spells and concealed cards still need a surface.

![Two Alcyrix figures facing Aged Cheddar with their stats and no prints beneath them](pictures/duel-birds.webp)

In the repeatable Bird check the first Alcyrix has 1800 attack and the second has 1100. Aged Cheddar defends with 1200. The smaller attack costs its owner 100 life. The check verifies the three figures and three hidden prints before refresh, after refresh and after the attack.

Two independent reviewers examined the movement strips. The [scan](qa/animation-clips.tsv) included 706 clips on 154 monsters and 76 clips on 30 spell and relic models. Eight poses per clip gave 6,256 samples covering entrances, idle poses, walks, attacks, guards, falls, splits, knots, projectiles and relic actions. Recheck unusual borders through the game camera. A projectile can leave the close-up and still hit a shield on the table.

Each monster attacked and defended on both sides of the table. The [154 matchups](qa/animation-timing.tsv) produced 4,928 game-camera frames. The median entrance took 2.08 seconds. Attacks reached contact 1.25 seconds after starting and finished at 2.75 seconds. The two reviewers checked both seats again for the 22 matchups where a tall entrance, a small attacker or a contact point needed adjustment. A final pass checked two impacts at closer range. These retests preserved the outcome and timing of each duel.

The walkthroughs captured 252 action frames with touch and 249 with a mouse. The times below include the full sequence from confirmation until the controls reappear, including screenshot overhead. The attack on a hidden unit includes its reveal, guard and fall.

| Play | Touch at 844 × 390 | Mouse at 1280 × 720 |
|---|---:|---:|
| Play from hand | 3.0 s | 2.8 s |
| F Summon | 6.3 s | 6.3 s |
| S Summon | 5.6 s | 5.5 s |
| X Summon | 6.0 s | 5.8 s |
| R Summon | 7.2 s | 7.2 s |
| Attack a visible unit | 3.0 s | 3.0 s |
| Attack a hidden unit | 4.8 s | 4.6 s |

A second walkthrough delayed the arena by 950 ms and the creature by 2.05 seconds. The emblem covered the empty scene, the print stayed present during the creature download and duplicate taps opened a single inspection. Setting a hidden unit requested no model.

The first round caught clipped entrances, contact hidden behind a large attacker and hits aimed below a floating defender. Tall figures unfold as they descend. Wide melee attackers aim at an exposed shoulder along a straight path. Floating guards have a tracked contact point. The opponent braces before the hit. The impact sound and damage start on contact, followed by recoil and recovery.

![Aged Cheddar appears after the attack is committed](pictures/defender-reveal.webp)

Keep a concealed defender unknown until it turns over. Even when the hit defeats it, show the turn, guard and fall. A cancelled spell skips its work animation. During recovery a tap can request the next inspection. It cannot spend a card.

![Eight in-game camera samples from each of seven spells](pictures/spell-motion.webp)

The rows show draw, dusk, equip, hush, mirror, pit and revive. In these 56 samples no spell hit the top or bottom of the central play area. The largest near-white area was 0.38% of a frame. The measurements exclude the two torch margins. Crowded rows can still overlap during a lunge.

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

## The Last Shore

![A route across the south to Cinder Steps](pictures/island-route.webp)

The Blender island covers 57,719 walkable cells, up from 17,123 on the first map. The 55 terrain tiles hold 330,080 triangles. Test the seven regions, seven outlying destinations and the routes between them after each terrain export. Separate **Regions** and **Sights** labels share the same touch points. Select a place to plot a path. A white dotted line shows the walk.

The blue line marks the current safe area. The broken gold line marks tomorrow’s. Daylight lasts 75 seconds unless a duel ends it sooner. Duels pause the tide. Each night the safe radius falls from 43 through 33.5, 24 and 14.5 to 5. The player has 12 seconds of grace outside and recovers it inside. The 20-bone player model and the island have reproducible [Blender exports](../unity/README.md).

The landscape browser test followed [eight duelists at dusk](pictures/shore-dusk.webp) into [day two with five survivors](pictures/shore-day2.webp). After moving, leaving and reloading, the same second day resumed.

## Every deck has a job

The deck drawing is unique. Its outline identifies the temporary summon method. F uses a circle, S a diamond, X a hexagon and R a shield. Each deck has its own colour, one-sentence joke and a practice hand. In Unity choose **Practice** and then **All 23 decks**. The four examples also work as direct shortcuts. Practice uses normal opening draws and replays valid moves without replacing a saved match.

| Deck | Call | Colour | Decision to try |
|---|---|---|---|
| Dragon | F | #c8302c | Pair the right rider and dragon. Decide whether to spend the rider on the field or in hand. |
| Kitchen | F | #ff6a4d | Combine ingredients, then split the dish to reuse the layers. |
| Clockwork | S | #c8744e | Wind to exactly twelve. A gear played after six can make Ratchet stronger. |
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
