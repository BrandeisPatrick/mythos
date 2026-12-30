# Mythos handover

Mythos ships one Unity game. [Play on the web or a phone](https://brandeispatrick.github.io/mythos/) in landscape, or [download Windows and Apple silicon Mac builds](https://github.com/BrandeisPatrick/mythos/releases/latest). Both play links open [the Unity player](https://brandeispatrick.github.io/mythos/unity/). Preserve its directory so existing Unity saves stay accessible. The [art gallery](https://brandeispatrick.github.io/mythos/art/) is a separate review tool.

Read [CLAUDE.md](CLAUDE.md), [Style](docs/STYLE.md) and [Lessons](docs/LESSONS.md). [Earlier handover](docs/history/hand-off-before-unity.md) and the old plans record the pre-Unity game. Their branch names and revision numbers are historical.

## Current scope

- Persona 3, 4 and 5 inform the original traveler, city silhouettes, lighting and graphic accents. The island, people and street platform come from Blender. Check the 1.76 m traveler against doors and counters, the overhead path and the approach to a duel.
- **Story → Map → Duel station** leads to Market Street while Neon City is safe. The platform sits on the island and keeps the two characters in view. Nearby challenges also work in the field. Keep saves on their encounter coordinates. Regular Duel has its own arena.
- After a change to the landscape, test the routes, camera and silhouettes at both zoom levels, at dusk, near buildings and on a resumed fight. Rebuild the exported camera data when geometry changes.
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
- Before shipping native mobile builds, test on phones and arrange signing. Do not sign, submit to a store or accept new terms without the owner. An exported Xcode project is only a starting point.
- The [device checklist](docs/plans/DEVICES.md) covers real-device play. A simulated viewport cannot establish heat, battery use or comfort. Treat the remaining tasks in [Open](docs/OPEN.md) as a starting list.

## Duel motion

The ivory lobby and deck stripe remain. All 23 decks have printed boxes. In a duel the hand rests half exposed. Select a card for its effect, hold for a read, or drag to aim. Tapping open table space closes optional controls. Pile counts appear on inspection. The arched spell frame is a working version of the owner's circle-and-square idea. Its final shape remains open for review. Rarity changes the finish within each type.

Read the [player sessions](docs/qa/PLAYER-SESSIONS.md) and [earlier in-play comparison](docs/LESSONS.md#watching-a-summon-in-play) before retiming a play. The owner found the old landing weightless and the hit too fast. Review pickup, acceleration, printed contact, emergence, anticipation, strike and recovery with sound. Test a slow rig download and a set payment. A print should yield to the model in the same lane. Check both a normal duel and the four practice routes.

Use first-time players without coaching, then reproduce their findings with controlled gestures. Distinguish continuous duel footage from practice. Keep the [prior release](https://github.com/BrandeisPatrick/mythos/releases/tag/game-bb06817f68f2) available. The owner approved publishing the strongest version after independent reviews and release tests.

In the practice walkthrough, compare the inspector and summoned figure separately. Check the full turn from a tap on Regnath's head to closing the details. In Topology, Trefyrn can enter the same space as its material and change very little of the overall screen.

- `Playback.cs` shows each event after the rules have resolved the move. Keep visible hands, stats, response timing and grave counts separate from the saved state. A hidden defender must remain anonymous until the turn of the card.
- `CardFlight.cs` moves the card from its actual hand slot, pile or grave. `Board.cs` retires the print when the correct rig arrives. Preserve the tap area and stat plate after the print goes away. An empty zone and a visible figure must never share a stale counter.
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
