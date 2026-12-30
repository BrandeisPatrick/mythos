# Mythos handover

Mythos ships one Unity game. [Play on the web or a phone](https://brandeispatrick.github.io/mythos/) in landscape, or [download Windows and Apple silicon Mac builds](https://github.com/BrandeisPatrick/mythos/releases/latest). Both play links open [the Unity player](https://brandeispatrick.github.io/mythos/unity/). Preserve its directory so existing Unity saves stay accessible. The [art gallery](https://brandeispatrick.github.io/mythos/art/) is a separate review tool.

Read [CLAUDE.md](CLAUDE.md), [Style](docs/STYLE.md) and [Lessons](docs/LESSONS.md). [Earlier handover](docs/history/hand-off-before-unity.md) and the old plans record the pre-Unity game. Their branch names and revision numbers are historical.

## Current scope

- Persona 3, 4 and 5 are all suitable visual references for the current world and traveler work.

- Use Persona as a style reference for the original traveler and city detail.

- Keep the Blender open world and traveler detailed in the exported game. Check both close and overhead cameras and the avatar on the actual station.

- The owner picked finish E from eight alternatives for 3D units. Preserve the fine ink and reflective armour in the selector, during summons and in combat.

- Try a marked street duel station with full-size buildings on the actual island. Keep field encounters and the regular arena working.

- Use visually distinct unit styles for the comparison. Check both the lobby close-up and a crowded table.

- Compare actual 3D unit rendering treatments at identical game moments before choosing. Record the evidence and performance.

- Review graphics throughout the game at its normal playing size and measure the effect of higher detail. The building scale request applies to the island map.

- New direction for Story architecture. Check full-size buildings against the traveler on foot, plus overhead navigation and duel framing.

- Use headroom on capable hardware without splitting the Unity game. Monitor CPU, GPU and disk when building and testing.

- Test the Story platform anywhere a challenge can start, including a resumed duel. Preserve the walkable terrain outside a fight.

- For Story, the owner chose a marked duel platform on the island with the actual landscape and both characters around it. Add more detail to the island. Check the regular arena independently.

- The owner approved [all 227 illustrations](docs/qa/illustrations.tsv), including Dino, the three tokens and the additional Topology field. Keep [the art workflow](docs/CARD-ART.md), editable stages and original faces available. The game uses the approved prints. A personal gallery selection only changes that browser’s review notes. Use **My choices** to export a JSON backup, import it elsewhere or download a CSV.
- The ivory orbit lobby uses the active deck’s champion and a matching stripe on Duel. Open **Decks** to preview a 3D ace, swipe through the fan and choose **Edit cards**. Save, equip and adjust up to three custom lists per deck. The original starter always stays available.
- Check model detail in play and the cost of the export at phone and desktop sizes. Keep the 23 covers for this release. Future studies of camera, material and ink treatment stay separate from the playable game until reviewed.

- Read [Design checks](docs/DESIGN-CHECKS.md) with [Style](docs/STYLE.md). These cover the deck exceptions, finish textures, one-turn lessons, player-facing controls, measured sizes, simulation results and issues found in play. Test both the shared data and the Unity player after a rule change.
- The 23 opening positions in `Practice.cs` use real cards and seeds. A deck change can invalidate an opening. Verify that the player can still summon the ace through the visible options, including Bird’s delayed landing.
- Current Unity duels use save version 2. Keep version 1 playable. New passive triggers change both the AI choices and the replay hash. The tests exercise an earlier save for each deck.

- F, S, X and R are testing labels. The keys in saved rules remain fusion, sum, stack and ritual. The palette and emblem shapes come from `game/identity.js` and the existing drawings. Keep numbers and rules outside hand art.
- The earlier JavaScript player, friend rooms and match of eight are archived in source. The old save keys stay intact. Unity has its own save format. The retiring service worker clears only the former game cache and refreshes tabs at the old entry point.
- Before shipping native mobile builds, test on phones and arrange signing. Do not sign, submit to a store or accept new terms without the owner. An exported Xcode project is only a starting point.
- The [device checklist](docs/plans/DEVICES.md) covers real-device play. A simulated viewport cannot establish heat, battery use or comfort. Treat the remaining tasks in [Open](docs/OPEN.md) as a starting list.

## Duel motion

For the next release, give all 23 decks printed TCG boxes. Keep the ace and confirm the preview, equipped state and direct taps at phone size. The spell frame is open for discussion. Compare a circle around the art with different square corners. The latest round calls for a tighter half-height resting hand, on-demand pile counts and a more graphic duel interface. Check each summon and material decision against reference play. Increase transparency while keeping controls easy to read and touch. Test a tap on empty space to dismiss each optional layer. Review the change in speed from pickup through landing. Repeat the tests with different player goals on phone and web. Keep the approved lobby.

The owner rejected the second Dino preview’s timing and the fourth preview’s effects. Show the revised effects and sound together in one real duel. Keep the legible actions and distinctive hand frames. Rework the landing, rise, wind-up and strike. Start with independent players exploring the entire game and its UI without coaching. Record what they notice before checking individual frames. Check occluding stat plates, face-down responses and discard timing before shipping.

For footage, record a continuous play in the released game with the hand, decision, fight and result visible. Label practice footage separately. Keep preview footage distinct from release footage.

The [Unity release](https://github.com/BrandeisPatrick/mythos/releases/tag/game-bb06817f68f2) passed its release checks. Read the [in-play comparison](docs/LESSONS.md#watching-a-summon-in-play) before changing the movement. Compare the contextual action icons, a quick landing with a grounded rise and an attack in one play. The owner approved successive playable QA builds and publication of the strongest result after independent reviews and release checks. Keep the previous release available throughout.

- `Playback.cs` shows each event after the rules have resolved the move. Keep visible hands, stats, response timing and grave counts separate from the saved state. A hidden defender must remain anonymous until the turn of the card.
- `CardFlight.cs` moves the card from its actual hand slot, pile or grave. `Board.cs` retires the print when the correct rig arrives. Preserve the tap area and stat plate after the print goes away. An empty zone and a visible figure must never share a stale counter.
- `Combat.cs` reads attack timing, measured reaches and guard windows from the shared data. Preserve the distinct launch, turn, recovery and fall of each body. Review on the full table from both seats and measure frame timing in a separate run without screenshots.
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
