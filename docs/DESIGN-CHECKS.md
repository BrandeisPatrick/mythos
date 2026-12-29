# Mythos design checks

[Style decisions](STYLE.md) · [Unit measurements](unit-scale.tsv) · [Matchups](qa/duels.tsv) · [New skills](qa/skills.tsv) · [Build and test](../unity/README.md)

## Reading a duel

![Unity deck selection and match controls](pictures/unity-home.webp)

[Opening screen](pictures/unity-launch.webp) · [Deck picker](pictures/deck-picker.webp) · [All 223 faces at hand size](pictures/hand-faces.webp)

The [phone layout review](research/UI.md) and [duel review](research/DUEL_REVIEW.md) put two questions first. What can I do now? What happens if I choose that action? The [mobile battle reference](https://www.fayerwayer.com/entretenimiento/2022/02/03/yu-gi-oh-master-duel-desde-hoy-esta-disponible-en-todo-el-mundo-para-ios-y-android/) also shows why the phase and both life totals matter while targeting. Mythos uses its own art, icons and controls.

- Keep the middle of the arena free at rest. Put both life plates in corners, the current phase at the right, and the hand below the action. Open details on demand.
- Use Alegreya for names and Asap for actions, numbers and rules. Measure words at the rendered size and align text on physical pixels. Keep deck names and button labels on a single line. Give a named skill its own line. Show costs and forecast damage below the verb.
- Use a deck colour for the main menu action. During play, distinguish the usual choice with a light fill. Keep other choices dark and reactions equally weighted. Tapping a locked card must explain the rule. Keep all controls still. Indicate focus, selection and availability with shape or wording as well as colour.
- Test with a mouse and landscape touch. Check long names, two copies in different zones, the selected card at both ends of a fan, low life, a hidden rival and a skipped attack. The first guided duel should teach one summon and one attack by playing them.

Unity first measured 6,604 labels and paragraphs at 844 × 390, 1024 × 768, 1280 × 720 and 1920 × 1080. The five-ingredient Kitchen recipe exceeded the available width at every size. Grouping repeated ingredients made it fit. A second pass found zero overflows. Extending the check to include the effect banner, spell categories and post-summon choices produced 9,840 measurements with no overflows. This measures text bounds, so still inspect the screens for poor placement or hard-to-read type.

The 23 deck buttons have three states each. The preview checks the 69 foreground and fill combinations in linear light. With feedback concentrated at the border, the lowest nominal text contrast is 4.85 to 1. This check covers solid button colours. It does not measure glare or legibility on a physical phone.

The browser checks ran on an M4 Mac. In four-second samples, Chromium drew about 47 frames per second in a duel and on the island at 1920 × 1080 and in a simulated 844 × 390 touch viewport at 1.5× pixel density. WebKit drew 30 frames per second in the duel at 844 × 390. These short checks count frames during normal play. Use the [device checklist](plans/DEVICES.md) to assess sustained play, heat and touch comfort on phones.

![The tutorial previews a target, zone and damage](pictures/unity-attack.webp)

## Cards and table

![The same monster and spell with four rim finishes](pictures/card-finishes.webp)

- Use one narrow, stationary rim. Monsters have cut corners. Spells and traps have round corners. Keep the silhouette at every rarity. The four textures are matte bronze, brushed blue, woven violet and faceted gold foil. The inspector also spells out the grade.
- Hands show just the painting and frame. Keep the original cutout above the rim. The reading panel holds name, ATK, DEF, level, effect, cost and condition. Show current strength on the field. Conceal an unknown face-down rival. Keep a log so a fast effect can be read again.
- Rarity is descriptive. It changes no odds, damage or price. The two Dragon aces and the other finishing monsters get foil. Small companions stay matte. The grade table lives in [frames.js](../game/frames.js). The comparison deliberately uses the same art four times.
- In landscape, keep the board central and the life plates in opposite corners. A touch should have the same meaning as a click. A normal move should be easy to find. Show the cost before spending. Warn before skipping an unopposed hit. A question about a response should leave the attacker, target and life totals visible.
- An F Summon begins by activating the spell. Choose a result, select legal cards from hand or field, review, then confirm. Toggling, backing up or cancelling spends nothing. The result and its materials use the same rules in the drawer and in play.
- Show progress with things on the table. Count levels in dots and parts as cubes, cake layers, fins, pupils, birds, strings or lamps. Selected gears preview the clock hand. Clearing the selection restores it.
- Preserve the painted backgrounds, still flat controls, distinctive deck colours, readable silhouettes and original illustrations. Let creatures and cards move. Avoid screen shake, flashes and compulsory camera cuts. Match each attack to its body, aim and landing point.

The two editions share [frame finishes](../game/frames.js) and [artwork outlines](../game/cutouts.js). Twenty-three faces needed a custom outline, and eleven had too little visible overhang. The other 189 use their original placement. The source paintings are unchanged. The Unity check ignores faint shadows and transparent padding. The smallest visible extension over the rim was 1.77% of a card width. The browser check rendered 223 distinct faces, each with one picture, one overlay and no printed text in the hand.

![Reviewing two selected materials before committing](pictures/unity-fusion.webp)
![The cards and summoned creature on the table](pictures/unity-board.webp)

## Animation checks

![Eight in-game camera samples from each of seven spells](pictures/spell-motion.webp)

The scan loaded 706 clips on 154 monsters and 76 clips on 30 spell and relic models. It sampled eight poses per clip, 6,256 in total. Automated checks look for broken transforms, failed loads and missing motion. Review unusual borders and small movements by eye. A projectile may leave a close-up. Recheck the effect at the actual camera and scale before deciding what to change.

Reviewed the strips for all 782 clips. The set includes attacks, guarded poses, arrivals, defeats, walks, splits, knots, projectiles and relic actions. For a board check, compare the two sides of a reveal. A hidden card must stay unknown until it turns over. Even if destroyed immediately, it gets its own model and defense animation. A cancelled spell skips its work animation.

![Aged Cheddar appears after the attack is committed](pictures/defender-reveal.webp)

From top to bottom the rows show draw, dusk, equip, hush, mirror, pit and revive. In these 56 samples none hit the top or bottom of the central play area. The largest near-white area was 0.38% of a frame. The equipment sword and revive effect were reduced after the first run. These measurements cover the samples and exclude the two torch margins. Crowded rows can still overlap during a lunge.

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

Long figures can turn into clear space. A tall monster stands slightly farther back, with its stats below it. Track the piece by zone so its position and turn can change without affecting the attack target. Check the head and tail under the actual camera. The [head tap](pictures/dino-tap.webp) opened Regnath’s attack against Flame Patty even though that point is outside the card beneath it.

![Regnath next to an opposing stat label](pictures/dino-profile.webp)

## The Last Shore

![A route across the south to Cinder Steps](pictures/island-route.webp)

The Blender island covers 57,719 walkable cells, up from 17,123 on the first map. The 55 terrain tiles hold 330,080 triangles. Test the seven regions, seven outlying destinations and the routes between them after each terrain export. Separate **Regions** and **Sights** labels share the same touch points. Select a place to plot a path. A white dotted line shows the walk.

The blue line marks the current safe area. The broken gold line marks tomorrow’s. Daylight lasts 75 seconds unless a duel ends it sooner. Duels pause the tide. Each night the safe radius falls from 43 through 33.5, 24 and 14.5 to 5. The player has 12 seconds of grace outside and recovers it inside. The 20-bone player model and the island have reproducible [Blender exports](../unity/README.md).

The landscape browser test followed [eight duelists at dusk](pictures/shore-dusk.webp) into [day two with five survivors](pictures/shore-day2.webp). After moving, leaving and reloading, the same second day resumed.

## Every deck has a job

The deck drawing is unique. Its outline identifies the temporary summon method. F uses a circle, S a diamond, X a hexagon and R a shield. Each deck has its own colour, one-sentence joke and a practice hand. In Unity choose **Summon practice** and then **All 23 decks**. The four examples also work as direct shortcuts. Practice uses normal opening draws and replays valid moves without replacing a saved match.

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
