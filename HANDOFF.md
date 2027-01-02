# Mythos handover

Mythos ships one Unity game. [Play on the web or a phone](https://brandeispatrick.github.io/mythos/) in landscape, or [download Windows and Apple silicon Mac builds](https://github.com/BrandeisPatrick/mythos/releases/latest). Both play links open [the Unity player](https://brandeispatrick.github.io/mythos/unity/). Preserve its directory so existing Unity saves stay accessible. The [art gallery](https://brandeispatrick.github.io/mythos/art/) is a separate review tool.

Read [CLAUDE.md](CLAUDE.md), [Style](docs/STYLE.md) and [Lessons](docs/LESSONS.md). [Earlier handover](docs/history/hand-off-before-unity.md) and the old plans record the pre-Unity game. Their branch names and revision numbers are historical.

## Release checkpoint

The [Clockwork walkthrough](https://brandeispatrick.github.io/mythos/clockwork.mp4) shows the payment, the boss, the reset and a direct attack. See [updated spell prints](https://brandeispatrick.github.io/mythos/spell-frames-phone.webp) and [player feedback](docs/qa/PLAYER-SESSIONS.md). Keep the exact-12 rule. The next device check is a first visit to F Practice on mobile Safari. WebKit paused for 198 ms once on entry, with three repeats under 75 ms. Native mobile signing remains open.

## Waiting for the owner: four factions

The owner wants the game rebuilt around four factions. [FACTIONS](docs/FACTIONS.md) holds what is decided and what is open. The direction is picked: colours, masks, summons, the way of drawing, and Freedom as the first faction to be built. **A prototype in Unity** is in work, in a project of its own that is not on GitHub yet: one open world of about two kilometres with all four lands, four heroes, moving people, and the game's own duel on the ground of the land. The monster cards, deck boxes and eight monsters there wear the colours of their factions, all drawn from our own 3D; the spell cards and the other monsters still show the old look. The prototype links the game's code instead of copying it; a small hook for it, `Venue.cs`, waits beside it on the prototype's branch. How a whole game will go, a run of days from the edge of the map to the centre, is in [RUN](docs/RUN.md); only its duel is in work. **The Mac app runs** (1 January): a white home screen with Duel, Story, Decks and Tutorial; a duel against the computer; a story that starts in the chosen land, where one walks, rides a light bike, takes the subway or the sky lift, opens the whole map with M and challenges a rival at six duel stations. **Half done:** the duel against a friend waits for its relay (below); the picture of the home screen is one of three the owner can pick from (the Ruler with the Night Crow is built in, the four together and the racer are the others); the spell cards show old paintings; sizes of a phone were only tried in pictures; there is no phone build, because the modules for iPhone and Android are not installed. Winning a duel in the story gives nothing yet. The land between the cities has villages, mills, harbours, lighthouses and rings for a duel; a duel cannot be started in those rings yet. **The web version** has the same world, one land at a time: a ride in a tunnel or the subway lasts as long as the next land needs, and the other lands stand on the horizon as coarse shapes. It runs on this machine only and is not on the play link. Each land has one dense street as the measure of detail: Curtain Street, Sunrise Street, the night camp and the sky islands. Scenes are made in Blender, never by a picture generator. Faces are covered and no eyes are shown until there is a detailed human model. On 1 January the owner sent references: Dominance becomes a citadel over an old canal town, Freedom a square retro-tech city in the sea, Resistance gets a camp in a dead city, and Sacred must not look Japanese. These lands are built and can be walked in the prototype. Still open: where the mark of Freedom's speed meter lies, and the final pose of the racer. The pictures in [design/](design/README.md) are our own 3D; its first table says what is being built again. A new size for every monster is proposed in [sizes_proposal.csv](docs/sizes_proposal.csv); the game still uses the old ones. No model, rule, card or screen in the game has changed. **The owner played the third build on the night of 1 January and was not content.** What is missing, point by point: the four redesigned summons exist only as films, the duel plays the old shared sign (`Summon.cs`, `Arrival`); the 19 ace scenes of the old web game (`game/story.js`) were never carried over to Unity; monsters stand up to 52 degrees off the line to the opponent (`Board.cs`, `pose.turn`) and their resting movement is too small to see; the open world is plain outside one street per land and does not match the owner's pictures; the synchro city has to become dark gray, retro tech, on the ocean, with neon at night, a race ring and a show district; the subway and the lift cut instead of showing the way, and the map does not let the hero walk; the map has to be round and much bigger. The rules are 73 to 84 in [FACTIONS](docs/FACTIONS.md). The work moves to another Mac; the full list with the owner's words and pictures travels beside the repo, not in it. Wait for the owner's go before building Freedom into the game. Until then the scope below stays as it is.

## Current scope

- This is a gameplay demo. Keep backstory out of the player, including the deck boxes, Collection, card details, island introduction and visits. The **Island** menu opens the existing run. Preserve its save key. Plot and character histories remain open.
- Keep the battle camera fixed from the first view of the platform through the last impact. Reserve space for the largest opposing stance before any cards appear. Recheck attacks from both ends, the first street encounter, an island save and screen resizing. The camera follows the traveler only during exploration.

- Persona 3, 4 and 5 inform the original traveler, city silhouettes, lighting and graphic accents. The island, people and street platform come from Blender. Check the 1.76 m traveler against doors and counters, the overhead path and the approach to a duel.
- When a map icon changes, check the ten-pixel margins in the exported sheet and the vector drawing together. `node unity/tools/check-cutouts.mjs` verifies the rasterized icons before Unity opens.
- Drag at lower left to steer on the island. Check that the stick recenters and fades, stays hidden on keyboard and wakes on the next drag. Check Help with **?** and **H**. Close it on the landscape and with **Escape**. Try WASD and the arrow keys. Tap a rival on the street or map for a brief location hint. The tap must leave the route alone. Map labels and Return to safety can start an assisted walk. Verify release, cancellation, focus loss and both zoom levels. Confirming Abandon run removes just the island save. Repeat from the street and inside a resumed island fight with a quick duel already saved.
- **Island → Map → Duel station** leads to Market Street while Neon City is safe. The platform sits on the island and keeps the two characters in view. Nearby challenges also work in the field. Keep saves on their encounter coordinates. Regular Duel has its own arena.
- **Map → Fairground → Take ticket** starts a short detour. Take it to the bakery beside the duel station. Keep the visit on the left and Duel on the right, even when the nearest rival changes. All seven regions and their outer sights have short optional encounters. The clock keeps running. Older saves begin with no visits recorded. Recheck the destination, visits and ticket after a reload.
- Check **Outside ring** and **Tide closing** from the map. Cancel once before accepting a risky route. **Return to safety** starts a walk and uses the remaining time outside. Repeat a station choice across midnight when a rival disappears.
- After a change to the landscape, test the routes, camera and silhouettes at both zoom levels, at dusk, near buildings and on a resumed fight. Rebuild the exported camera data when geometry changes.
- Compare the [shielded Mirror decision](docs/pictures/mirror-warning.webp) with the [46 saved plays](docs/qa/effect-plays.tsv). The generic rules stay visible. A gold line identifies the protected monster. If the attack continues, both Use and Pass identify the threatened defender and life loss. The warning also explains what using Mirror costs.
- The Web lobby’s Download menu opens both ZIP links. Check it in Chromium and WebKit, on keyboard and touch, then enter Practice and make sure the links leave the screen. Both links track the latest public release.
- In Clockwork, open Wind without selecting a card. Compare the list with the clock. Cancel, inspect a different gear, test going past 12 and reach it exactly. Check the reason after paying. Try 10 plus 3, the Extra Deck choice, a field with five fighters and a second tap after the boss lands. Opening the same fighter for attack must leave the clock alone.
- Check the two kinds of permanent spell in play. Inspect a field medallion and a continuous spell in its original slot. Watch removal and a delayed model. The printed card should give way to the object as it appears.
- Keep the hand tucked and free of bars. Verify one copy of Rimelda becomes half grey and half transparent after summoning the other. Tap it to see the full print and the reason. With that inspector open, drag a visible monster onto its target. Confirm that the inspector gives way to an aim preview and LP stays unchanged until confirmation. A set-only trap should remain in colour. Try the same sequence with mouse and touch.
- Use the [23 emblems](docs/pictures/deck-emblems.webp) on the boxes, life plates, deck selector and gallery. Rebuild the boxes when a design changes. Check an emblem at playing size as well as in the source SVG.
- The owner picked finish E after comparing eight treatments. Keep fine ink and reflective armour in the deck selector and during summons and combat. Check the same pose from both seats and at different playing sizes.
- Monitor CPU, GPU, thermal state and free space. Use one Unity project and adjust rendering to the hardware. Measure play separately from screen capture.

- The owner approved [all 227 illustrations](docs/qa/illustrations.tsv), including Dino, the three tokens and the additional Topology field. Keep [the art workflow](docs/CARD-ART.md), editable stages and original faces available. The game uses the approved prints. A personal gallery selection only changes that browser’s review notes. Use **My choices** to export a JSON backup, import it elsewhere or download a CSV.
- The ivory orbit lobby uses the active deck’s champion and a matching stripe on Duel. Open **Decks** to preview a 3D ace, swipe through the fan and choose **Edit cards**. Save, equip and adjust up to three custom lists per deck. The original starter always stays available.
- Check model detail in play and the cost of the export at phone and desktop sizes. Keep the 23 covers for this release. Future studies of camera, material and ink treatment stay separate from the playable game until reviewed.

- Read [Design checks](docs/DESIGN-CHECKS.md) with [Style](docs/STYLE.md). These cover the deck exceptions, finish textures, one-turn lessons, player-facing controls, measured sizes, simulation results and issues found in play. Test both the shared data and the Unity player after a rule change.
- The 23 opening positions in `Practice.cs` use real cards and seeds. A deck change can invalidate an opening. Verify that the player can still summon the ace through the visible options, including Bird’s delayed landing.
- Starter duels use save version 2 and edited decks use version 3. Keep version 1 playable. New passive triggers change both the AI choices and the replay hash. The tests exercise an earlier save for each deck.

- F, S, X and R are testing labels. The keys in saved rules remain fusion, sum, stack and ritual. The palette and emblem shapes come from `game/identity.js` and the existing drawings. Keep numbers and rules outside hand art.
- The earlier JavaScript player, friend rooms and match of eight are archived in source. The old save keys stay intact. Unity has its own save format. The retiring service worker clears only the former game cache and refreshes tabs at the old entry point.
- **A duel against a friend by room code** is built for the prototype and switched off: the relay in [server/room](server/room/README.md) is not online, that waits for the owner. Each device plays the whole duel from the same seed and moves (`Session.Friend`), `Talk.cs` holds the conversation, `Runtime/Friend.cs` is the hook in the game. Starter decks only. Keep `Talk.Protocol` in step with every change of the rules that old and new versions could not play together.
- Before shipping native mobile builds, test on phones and arrange signing. Do not sign, submit to a store or accept new terms without the owner. An exported Xcode project is only a starting point.
- The [device checklist](docs/plans/DEVICES.md) covers real-device play. A simulated viewport cannot establish heat, battery use or comfort. Treat the remaining tasks in [Open](docs/OPEN.md) as a starting list.

## Duel motion

- Press and hold or slide across the hand to read. A sweep that reaches a neighbour ends with a read, including a release over End turn. Drag up from the original card to aim. With Summon and Set open, try reading a second card and returning to the first choice.
- On a crowded row, select the next fighter at the height of Attack, then by its stats. Check both directions and the cost of the alternate skill. In F Summon, tap a different copy of a material to replace it and check the hand numbers before confirming.
- Watch a Kitchen split from both seats. The first ingredient should appear as the dish opens. Its origin and the lane it lands in must stay clear even with a delayed download. Check the attack comparison during the windup and again at contact. Keep hidden monsters private through the start of a reveal.

Tap a hand card while your own play is resolving. The preview can be dismissed. If left open it should lead to the same card’s actions once, with a single lift. A second press during recovery must never play the next card.

While the rival plays, pressing a visible hand card opens a read-only view of its printed stats and effect. A response takes priority. A press that began on a hand card must never answer an incoming prompt on release. Check it at both speeds with mouse and touch.

The ivory lobby and deck stripe remain. All 23 decks have printed boxes. In a duel the hand rests half exposed. Select a card for its effect, hold for a read, or drag to aim. Tapping open table space closes optional controls. Pile counts appear on inspection. The owner chose spell frame C, a complete round teal art window above a narrow square base. Monsters and traps keep the art over the rim. Keep all four rarity finishes for this release. The owner wants a later redesign to make the grades more distinct.

Read the [player sessions](docs/qa/PLAYER-SESSIONS.md) and [earlier in-play comparison](docs/LESSONS.md#watching-a-summon-in-play) before retiming a play. The owner found the old landing weightless and the hit too fast. Review pickup, acceleration, printed contact, emergence, anticipation, strike and recovery with sound. Test a slow rig download and a set payment. A print should yield to the model in the same lane. Check both a normal duel and the four practice routes.

Use first-time players without coaching, then reproduce their findings with controlled gestures. Distinguish continuous duel footage from practice. Keep the [prior release](https://github.com/BrandeisPatrick/mythos/releases/tag/game-90e85d3d6ea1) available. The owner approved publishing the strongest version after independent reviews and release tests.

In the practice walkthrough, compare the inspector and summoned figure separately. Check the full turn from a tap on Regnath's head to closing the details. In Topology, Trefyrn can enter the same space as its material and change very little of the overall screen.

- `Playback.cs` shows each event after the rules have resolved the move. Keep visible hands, stats, response timing and grave counts separate from the saved state. A hidden defender must remain anonymous until the turn of the card.
- The print in the inspector speaks to its owner. `EffectText.cs` and `LogLine.cs` put live and restored effects in the viewer’s terms. Test buffs, attacks, recovery and the comeback draw through the change of turn. Keep a face-down target private in every view.
- Drag an attacker to the rival’s crest or life total, inspect the proposed attack and cancel it. Repeat with a defender in the way. Also pause during a rival move, restart and confirm the interrupted move stays gone.
- Keep Attack on the right of a selected fighter as neighbours arrive. Check the other action on the left and read both stat values. Use **Menu → My attack animations** to repeat a hidden defender at 1× and 1.5×. The personal setting leaves summoning and the rival’s own speed alone.
- `CardFlight.cs` moves the card from its actual hand slot, pile or grave. `Board.cs` retires the print when the correct rig arrives. Preserve the tap area and stat plate after the print goes away. An empty zone and a visible figure must never share a stale counter.
- In a Mirror response, a stopped trap gets only the counter seal. Watch the lance from both seats. A shielded attacker should survive and follow through. In a Pit response the jaws carry the defeated unit below the floor. Verify both outcomes after saving during a response.
- `Combat.cs` reads attack timing, measured reaches and guard windows from the shared data. Preserve the distinct launch, turn, recovery and fall of each body. Review on the full table from both seats and measure frame timing in a separate run without screenshots.
- `SolidShot.cs` moves the painted parts of a ranged shot separately from its transparent trail. The export names the joints and the grounded attack centres. Rerun the [continuous outline check](unity/README.md#review-movement) for changes to the figure shaders. A single stray triangle can escape an eight-pose review.
- [How to repeat the checks](unity/README.md#review-movement) covers loaded rigs, a slow connection, two identical birds, face-down cards and the 154 pairings.

## Test and release

Every target uses `unity/Mythos/` at the release revision. Hardware changes the input, display and packaging. Saves are local to the player or browser. Test the launch paths with `tools/test-unity-links.mjs`.

1. Follow the [Unity build guide](unity/README.md). Install the .NET 10 SDK, Node 24, Chromium, WebKit and the matching Unity modules. Run `npm run unity:export` when content changes, then `npm run unity:build -- Web Windows Mac`. An additional iOS export needs Xcode for native testing. Native Android needs the Hub module, SDK, NDK and JDK.
2. Commit the source and run `npm run check` on a clean checkout. The release gate checks shared data, C# rules, reference duels, map, printed layers and each built player. It exercises touch, mouse, editor, summons, save and reload, WebKit and frame pacing. It packages the desktop and web builds, stages Pages, opens the player and gallery, and tests migration from the old address. Logs and the tested revision are under `build/chain/`. The [old launcher and scripts](docs/history/browser) are text fixtures.
3. Push that revision to `main` and run `bash tools/release.sh` with a GitHub CLI account able to create a release and dispatch Pages. The workflow verifies the Web and Windows archives, runs the Windows player, builds the gallery from the same revision and deploys the site.
4. After **Publish Mythos** succeeds, run `bash tools/online.sh HEAD --site "$(cat build/chain/site-path)" --all`. Open the public game from both URLs and test the gallery. Keep the last good release available until the new version has passed.

## Where things are
| Place | What |
|---|---|
| `unity/Mythos/Assets/Mythos/` | current Unity runtime, rules, campaign, editor and tests |
| `assets/folio/`, `assets/lobby/`, `game/folio.js`, `game/crests.js` | selected prints, overlays, covers, registration and deck emblems |
| `tools/art-review/` | gallery controls, local decisions, filters, import and export |
| `game/rules.js`, `game/*.test.js` | reference deck rules and regression tests for the Unity export |
| `game/identity.js`, `frames.js`, `skills.js` | deck identities, frame grades and ability data |
| `game/table.js`, `world.js`, `lobby.js`, `royale.js`, `net.js` | archived JavaScript presentation, story and networking reference |
| `index.html`, `sw.js`, `unity/tools/package.sh` | one Unity redirect, retirement of the previous cache and release packaging |
| `viewer/look.js`, `print.js`, `toon.js`, `over.js` | names, colours, pictures; what is printed on a card; how a monster is dressed; the part over the frame |
| `assets/monsters/index.json` | the monsters of the game. The other folders beside them are put away, not deleted (the owner wants it so, `tools/rest.txt`) |
| `blender/monsters/`, `blender/decks/` | one script for each monster; the kits and rules of the decks |
| `tools/` | robots, films, measuring, packing, release; each file says at its top what it does |

Archived JavaScript test switches include `?tier=weak|middle|strong`, `?look=0` (the look before this one), `?drawer=0`, `?match=1`, `?royale`, `?phonetest`, `?home`.

## Words used here
| Word | Meaning |
|---|---|
| **Owner** | whose game this is; decides taste and money |
| **Ace** | the great monster of a deck; waits face-up beside it and is *called*, never drawn |
| **Calling** | **fusion** (a spell turns monsters into a greater one), **ritual** (a spell and monsters given up), **stack** (equal monsters lie under the ace), **sum** (levels add up exactly). Rules: [PLAY](docs/PLAY.md) |
| **Slug** | the short name of a monster in files: `cindermaw`. Three differ from the name on the card: Marchipane is `torteron`, Axivorn `polarion`, the card Feeding Time `make_dino` |
| **Deck names** | five differ in the code: Greek `Myth`, Shark `Fish`, Cake `Candy`, Plant `Garden`, Yokai `Shadow`. `Arcade`, `Band`, `Western`, `Puppy` are old decks nobody can choose |
| **Robot** | a script in `tools/` that plays in a real browser; one line beginning with `ok` for each check |
| **Chain** | `tools/chain.sh`, every test |
