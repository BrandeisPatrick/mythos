# Mythos in Unity

Build every target from the Unity 6.7 project in [`Mythos/`](Mythos). The same Web build serves phone and desktop browsers. Windows and macOS run native players from the same revision. Keep gameplay in the shared C# runtime and use platform settings for touch, mouse, display resolution and frame pacing. Phone play is landscape. Native iOS and Android builds require the matching platform tools, device tests and signing before distribution.

## Play in the editor

The build command embeds a shared source identifier in each Unity player. It covers C# code, the scene, shaders, plug-ins, deck data, editor version and package manifests. The release check reads it back from the compiled resources and compares it to the working tree. It also checks actual streamed models, illustrations and embedded artwork. If gameplay inputs change, rebuild every target before packaging.

Use Node 24, Python 3 and Unity 6000.7.1f1. Run these commands at the repository root before opening the project. The Python environment converts the original fonts.

```sh
npm ci
python3 -m venv build/fonts
source build/fonts/bin/activate
python3 -m pip install fonttools brotli
npm run unity:export
```

Open `unity/Mythos`, select `Assets/Mythos/Duel.unity` and press Play. The empty scene creates the game at runtime. A missing export can leave the scene without cards or monsters. Export with the Editor closed.

## Build

After exporting the content, run `npm run unity:build -- Web Windows Mac iOS` with the game project closed. Omit any targets you do not need. The command runs one build at a time, prepares the Web page and verifies each player. Set `UNITY` to override the default Hub path.

You can also use the Mythos menu or the corresponding `Mythos.Editor.Build` method. Each target goes under `unity/builds`.

| Method | Build target | Result |
|---|---|---|
| Web | WebGL | Web player. Follow with `node unity/tools/web.mjs` for the responsive page. |
| Windows | StandaloneWindows64 | Win64 desktop folder |
| Mac | StandaloneOSX | Mac application |
| Apple | iOS | Xcode project for signing on a Mac |
| Android | Android | APK, requires Android SDK, NDK and JDK |

For example, after setting `UNITY` to your licensed Editor executable, run the following from the repository root.

```sh
"$UNITY" -projectPath "$PWD/unity/Mythos" -job-worker-count 2 -buildTarget WebGL -executeMethod Mythos.Editor.Build.Web -quit
node unity/tools/web.mjs
node unity/tools/play-web.mjs wide
node unity/tools/play-web.mjs phone
node unity/tools/play-web.mjs tablet
node unity/tools/play-web.mjs webkit
MYTHOS_ALBUM=1 MYTHOS_TIMING=1 node unity/tools/play-web.mjs desktop
MYTHOS_PRACTICE=FSXR MYTHOS_COMBAT=FR MYTHOS_STORY=night node unity/tools/play-web.mjs phone
MYTHOS_STORY=encounter MYTHOS_TIMING=1 node unity/tools/play-web.mjs wide
MYTHOS_LEARN=1 MYTHOS_SIGHTS=1 MYTHOS_STORY=encounter node unity/tools/play-web.mjs wide
MYTHOS_SIGHTS=1 MYTHOS_STORY=sights node unity/tools/play-web.mjs tablet
node unity/tools/lessons.mjs phone build/lessons
node unity/tools/edit-deck.mjs phone build/editor-phone
node unity/tools/edit-deck.mjs wide build/editor-wide
node unity/tools/lobby.mjs phone build/lobby-phone
node unity/tools/play-motion.mjs phone build/motion-phone
node unity/tools/play-continuity.mjs phone build/continuity
node unity/tools/play-touch.mjs phone build/taps
node unity/tools/play-fan.mjs phone build/read-fan
node unity/tools/play-fan.mjs wide build/read-fan-wide
MYTHOS_DPI=2 node unity/tools/play-resize.mjs webkit build/short-webkit
MYTHOS_DPI=2 node unity/tools/play-resize.mjs phone build/short-chromium
node unity/tools/play-late.mjs phone build/delayed-pieces
node unity/tools/play-drag.mjs phone build/drag
node unity/tools/play-tribute.mjs phone build/tribute
node unity/tools/play-kitchen.mjs phone build/kitchen
node unity/tools/play-kitchen.mjs phone build/covered --covered
node unity/tools/play-targets.mjs phone build/ally-touch
node unity/tools/play-targets.mjs wide build/ally-mouse
node unity/tools/play-targets.mjs tablet build/ally-tablet
node unity/tools/play-swipe.mjs phone build/late-cover
node unity/tools/play-clock.mjs wide build/clock
node unity/tools/play-tempo.mjs phone build/tempo
node unity/tools/play-needle.mjs phone build/needle
node unity/tools/play-route.mjs wide build/abandon --duel
MYTHOS_BOXES_ALL=1 node unity/tools/play-boxes.mjs phone build/boxes
node unity/tools/play-route.mjs phone build/fair --wheel
node unity/tools/play-route.mjs tablet build/gate --layers
MYTHOS_DPI=2 node unity/tools/smoothness.mjs phone build/frames-phone
node unity/tools/smoothness.mjs desktop build/frames-desktop
node unity/tools/smoothness.mjs webkit build/frames-webkit
node unity/tools/player-qa.mjs wide build/match-1
```

The browser opens the WebAssembly player and streams animated models from `StreamingAssets/Mythos`. Serve that folder unchanged. The game uses the small card paintings immediately. It requests the larger paintings for the current cover and any card opened for inspection or summoned from the Extra Deck. The separate detail cache holds a maximum of 4.5 million source pixels. The seven-million-pixel preview cache also covers temporary deck skies, lobbies, hand art and overlays. The board retains its live materials. Both public addresses use this Unity player. The launcher opens the [personal gallery](https://brandeispatrick.github.io/mythos/art/) in a browser.

Install the test engines with `npx playwright install chromium webkit`. The `night` test follows the day transition, then reloads a saved run. The `encounter` test approaches a duelist, starts a match and resumes it from storage. Timing counts browser frames containing WebGL draws. A desktop browser with a phone viewport can check touch controls but cannot measure a phone’s battery use or frame rate.

The lesson walkthrough opens every deck through the actual picker. For each of the four F decks the test picks an Extra Deck result, goes back, removes a chosen material, selects it again and confirms the summon. The player QA console displays the current board in `last.png` with a fixed width of 800 pixels. Type a coordinate pair like `345,200` to tap, a number to wait in milliseconds, or `done` to exit. It records the visible frames and choices in the requested folder. Use a new directory for each session.

For native desktop verification, run the player executable with `-batchmode -nographics -mythosVerify -logFile <path>`. It checks the shipped roster and island, plays opening sequences with all 23 decks, replays each saved duel and exits. It leaves player preferences alone. The Pages workflow also runs this on Windows. Use `node unity/tools/verify-players.mjs Web Mac Windows iOS` to compare all packaged models and streamed paintings with the source export.

The hand test compares a sideways scan with each card’s individual preview. It crosses tilted edges, moves over End turn, cancels, then checks that a deliberate upward drag can still aim. On the shark board it switches between neighbours by tapping their figures and stats. Repeat the Kitchen split with `--covered` to delay two returning pieces and inspect the transfer on the table.

Each street test checks compact icons, expanded labels and the effect of tapping the scenery. The thumbstick must move, cancel, recentre, disappear and respond on the next drag. Repeat on a desktop with Help open and keyboard movement active. Use `--duel` to save a quick duel, enter Island, resume a fight and abandon the island run. Confirm the original duel still has its Resume label. Keep these tests in a fresh browser profile.

The street tests cover different trips. Follow the fairground path and return by the towers with `--wheel`. Use `--layers` to check that switching between Regions and Sights keeps the destination, arrival estimate and automatic invitation at the station. Run `node unity/tools/play-route.mjs tablet build/ticket --layers --visits` to take the ticket, choose the bakery by name, reload and check the invitation and spent ticket. The phone version of `--visits` taps the loaf on foot, then again in the same place on the map. Use `--markers` on the phone layout to check that a tap on a rival at the edge or on the map briefly identifies them without moving the traveler. `webkit` checks touchscreen taps and uses a mouse for dragging. The phone and tablet profiles in Chromium dispatch touch starts, moves, cancellations and releases.

Allow four minutes for `node unity/tools/play-route.mjs phone build/tide --tide`. The test lets two nights pass, selects Signal Bluffs, backs out at the warning, returns to the route and walks to safety on the real countdown.

The tempo check uses the Ritual lesson twice. It compares the order and timing of the Web player's sound cues across a concealed defender at 1× and 1.5×. The attack should reach contact earlier on the second pass. The summon should take the same time. The test observes the cues sent to the mixer. It cannot measure when they reach a speaker.

## Keep the versions together

The build entry point runs `node unity/tools/check-cutouts.mjs` on the exported card layers. It measures visible pixels outside the frame for the full playable roster. Use `game/folio.js` for the registered artwork coordinates and `game/frames.js` for rim profiles and texture levels. The player uses Oxanium, Alegreya and Asap.

- The canonical game data is in `game/`, `viewer/` and `assets/`. After changing cards or effects, run `node unity/tools/export-data.mjs` and `node unity/tools/golden.mjs`, then test and export. Keep the generated JSON and reference duels in Git.
- `npm run unity:test` requires the .NET 10 SDK. It compiles the rules for .NET Standard 2.1. It also replays the browser results and checks the menu, save and campaign rules. The same tests are available in Unity's Edit Mode runner.
- The Blender island and its collision grid share a generator. Run `blender -b -t 2 --python-exit-code 1 -P blender/island.py` from the root with Blender 5.3. It saves `build/LastShore.blend` and the committed runtime map and lighting. Run `python3 unity/tools/check-map.py` to check connectivity across the five safe zones.
- The traveler uses a 20-bone rig with a deck case, a chest badge, a cape, a trailing scarf and articulated eyelids. Run `blender -b -t 2 --python-exit-code 1 -P blender/wayfarer.py` to regenerate `build/Wayfarer.blend` and its compressed mesh. Run `python3 unity/tools/check-avatar.py` to check the joints, soles and crest surfaces. The game needs no Blender installation.
- Rebuild the seven souvenirs with `blender --factory-startup -b -t 1 --python-exit-code 1 -P blender/shore_props.py`. It saves `build/ShoreProps.blend` and packs the coloured meshes into `ShoreProps.bytes`. Check the packing, dimensions and indices with `python3 unity/tools/check-map.py`. View both the lifted object and the traveler's gesture in the running game.
- Rebuild the two civilian rigs with `blender -b -t 2 --python-exit-code 1 -P blender/townsfolk.py`. Regenerate the marked platform with `blender -b -t 2 --python-exit-code 1 -P blender/duel_platform.py` and its regional inlays with `node blender/duel_inlay.mjs`. Keep the shared street coordinates in `blender/island.py` and `Runtime/Encounter.cs` aligned.
- Reprint the boxes with `node blender/box-prints.mjs`, then `blender -b --factory-startup -t 1 --python-exit-code 1 -P blender/deckbox.py -- 32` and `node unity/tools/prepare-lobby.mjs --boxes`. Run the usual Unity export after changing the plates.
- Capture street encounters with `-screen-width 844 -screen-height 390 -screen-fullscreen 0 -mythosEncounters` in the development player. Supply an empty `MYTHOS_SHOTS` directory and keep the rendered window available for screen capture. On macOS the headless run had no image at the end of a frame. Check the route, street-level clearance, platform, real summons, revisited positions and avatar poses. The walkthrough sets up each site and simulates a victory to test camera restoration. The Web player runs a separate check with ordinary inputs through `MYTHOS_STORY=encounter node unity/tools/play-web.mjs wide build/street`.
- `Mythos.Editor.Build.Check` makes a development-only Mac player. Set `MYTHOS_SHOTS` to an empty absolute directory and run the preview executable with `-mythosCheck` to capture a duel or `-mythosScan` to render every monster clip. Add `-props` to scan spell objects into a separate directory. Add `-tableAngle` for the 44-degree playing angle. Run `-batchmode -mythosScale` for the common-camera deck rows, then `node unity/tools/check-scale.mjs <directory> --publish` to update the two comparison sheets and unit measurements. Use `-batchmode -mythosPlaces` for the full map, seventeen close-ups and ten character angles. Run `node unity/tools/review.mjs <directory>` or append `--props`. The HTML gallery, JSON observations and original strips stay local. A border contact can be a projectile or an intentional entrance. Review those poses in context.

Launch the preview with `-batchmode -mythosType` for the text check. It measures deck headings, card names, effect descriptions, actions in the practice positions and counter messages at the minimum side panel width. It uses the same fonts, wrapping and size limits as the player. The log reports the number checked and any text still clipped at the minimum size.

For the spell check launch the same preview at `-screen-width 768 -screen-height 432 -batchmode -mythosField` with `MYTHOS_SHOTS` set. Run `node unity/tools/check-field.mjs <directory>` on the results. It compares the central playing area with an empty arena at eight times per spell. A missing spell, contact with the top or bottom of the view, or a bright area over 1% of the frame fails the check. Torches outside the sampled area keep moving in the empty scene.

Blender traces the view of a standing traveler through the actual scene. It saves a one-byte camera angle beside each navigation sample inside `LastShore.bytes`. Run `python3 unity/tools/check-map.py` after changing the mesh. Check both zoom levels, the station disk, steps and a roof from behind. Keep the camera steady while walking, including when switching from the map.

## Review movement

Run `node unity/tools/play-clock.mjs phone` and repeat with `wide`. Check the selected payment in the opening lesson, the reminder before ending, cancellation through the dial and Wind, all twelve lamps, the cleared field, the reset and the direct attack. Compare the normal Summon and Wind labels while holding a Level 4 at 8.

In `play-downloads.mjs`, try `wide`, `phone` and `webkit`. Each run intercepts the two ZIP responses locally after clicking the links. Verify both public release URLs and archive checksums separately. Confirm the key is absent while playing and returns in the lobby.

Run `play-motion.mjs` with a fresh profile. It plays a monster, all four summon methods, a damaging attack and a face-down defender through the visible practice controls. Each action produces a frame strip and timestamped images. Capture time contributes to the timestamps. Use `smoothness.mjs` separately for frame pacing. It counts browser refreshes with a WebGL draw and reports the median, p95, p99 and worst frame gaps. A touch viewport on a computer cannot establish a phone’s thermal or battery behaviour.

`play-continuity.mjs` holds the first arena request for 950 ms and checks that the opening cards wait for a surface. It then sets a monster, checks that it stays concealed and repeats the public play with a 2.05 second delay on the figure. It checks the visible handoff and the next inspection during recovery. Only the response times change. The same game code and normal player controls run throughout.

Use `play-kitchen.mjs --covered` with the arguments above to set a material before fusing. The test delays two models after a split. It checks that five occupied lanes become visible before the response and that exactly two prints give way to figures after it arrives. `play-targets.mjs` compares the numbers over both legal allies before and after payment and checks a set spell through inspection, dismissal and activation. `play-swipe.mjs` delays both pieces of the old cover until after a swipe.

The pacing run samples all four summon methods, a play from the hand, an attack, a hidden defender and movement on the island. `report.json` includes individual gaps over 40 ms and the completion times of model requests. `MYTHOS_FRAME_BUDGET=35` also fails an animation sample if its p95 draw interval exceeds 35 ms or any gap exceeds 100 ms. Test on hardware with a working GPU and a visible page. Software rendering can give very different results.

Build the development player with `npm run unity:build -- Check`. On Apple silicon the following commands render the two seats separately. Each roster member attacks once and defends once per pass. The second pass swaps both seats and whether the defender survives. The fixture records the real camera and animation code at a fixed simulation step of 1/24 second. These are controlled visual tests, separate from network play and frame-rate measurement.

```sh
preview="unity/builds/Check/Mythos.app/Contents/MacOS/Mythos Preview"
for seat in front reverse
do
  out="$PWD/build/cast-$seat"
  mkdir -p "$out"
  set -- -mythosMotion
  if [ "$seat" = reverse ]; then set -- "$@" -reverseSeats; fi
  MYTHOS_SHOTS="$out" "$preview" -batchmode -job-worker-count 2 -screen-width 768 -screen-height 432 -logFile "$out/scan.log" "$@"
  node unity/tools/review-plays.mjs "$out"
done
node unity/tools/compare-motion.mjs build/cast-front build/cast-reverse build/animation-timing.tsv
```

To check the exact transition between print and model, set both `MYTHOS_FOCUS` and `MYTHOS_FILM=1`. The development player then writes numbered JPEGs for every simulation step, one folder per unit at 60 frames per game second. Repeat with `-reverseSeats` in a new empty folder. Compare with the same moves under normal touch input to check pacing and sound.

```sh
focus=campanorex,polarion,hrafnor,trochelios,skvaldur,tytonelle,clepsamir,coilopter,salvard,quadrixel,catafalco
for seat in front reverse
do
  out="$PWD/build/entry-$seat"
  mkdir -p "$out"
  set -- -mythosMotion
  if [ "$seat" = reverse ]; then set -- "$@" -reverseSeats; fi
  MYTHOS_FILM=1 MYTHOS_FOCUS="$focus" MYTHOS_SHOTS="$out" "$preview" -batchmode -job-worker-count 1 -screen-width 768 -screen-height 432 -logFile "$out/scan.log" "$@"
done
node unity/tools/check-ink.mjs build/entry-front build/entry-reverse
```

### Check a crowded field

Run `node unity/tools/play-gap.mjs phone` and repeat with `wide`. Switch between the middle and each end by the body and stat plates. The selected unit changes and the life counters stay put until the deliberate attack. Run `node unity/tools/play-kitchen.mjs phone` to check the top edge of the third ingredient’s label, then repeat with `--covered` to delay one returning model.

### Replay a saved effect

Build the Check player above and run it from the repository root. Choose a case name from [the saved decisions](Mythos/Assets/Mythos/Rules.Tests/Golden/effects.json). Use a new, empty directory for each run. Keep the log outside it. The player needs a visible window to capture the controls.

```sh
app="$PWD/unity/builds/Check/Mythos.app/Contents/MacOS/Mythos Preview"
mkdir -p build
take=$(mktemp -d "$PWD/build/effect.XXXXXX")
MYTHOS_SHOTS="$take" MYTHOS_CASE=mirror-shield \
MYTHOS_CASES="$PWD/unity/Mythos/Assets/Mythos/Rules.Tests/Golden/effects.json" \
"$app" -screen-fullscreen 0 -screen-width 844 -screen-height 390 \
  -job-worker-count 1 -mythosEffect -logFile "$take.log"
cat "$take/events.txt" "$take/sounds.txt"
```

Compare the opening, prompt, impact and recovery in the numbered frames. The run records 30 frames per game second. The player verifies the saved opening, chosen move, result, life counters and board alignment. Check the cue times against the contact frames. Measure live Web playback separately.

### Inspect the two seats

Open `index.html` for links to the full camera views. Review potential model cuts and low movement first, then expand the card travel group. The first two samples follow the flying card and the third shows its landing. The last five show the figure. Check the fixed view in `scan.log`. The camera and board transforms, projection, viewport and projected board corners must stay put through entry, contact and recovery. `review.json` retains every flag with separate maximum border changes for travel and emergence. Check the times against `duels.tsv`. For a narrow rerun set `MYTHOS_FOCUS` to a comma-separated list of slugs. The next check places two Alcyrix figures across from Aged Cheddar. It verifies that the three prints stay hidden through a board refresh and a nonlethal attack. Run this one in a window so Unity can photograph the HUD. All these test switches are excluded from production builds.

```sh
mkdir -p build/birds
MYTHOS_SHOTS="$PWD/build/birds" "$preview" -mythosBirds -screen-fullscreen 0 -screen-width 1280 -screen-height 720 -logFile "$PWD/build/birds/scan.log"
grep 'BIRD CHECK figures and printed surfaces True' build/birds/scan.log
ls build/birds/{birds,refreshed,after-guard}.png
```

After checking the two clip scans with `review.mjs`, combine those results and the browser reports with the following command. The five input folders should all come from the same revision. Each clip needs eight samples, visible movement and at least one nonempty pose.

```sh
node unity/tools/qa-report.mjs build/results build/poses build/objects build/frames-phone build/frames-desktop build/frames-webkit
```

### Audit a fixed duel view

Run the full motion scans once per seat. Save each effect in a folder named after its case, including `events.txt`. For each of the three landscape layouts, use `-mythosEncounters` with `-logFile "$MYTHOS_SHOTS/Player.log"`. Keep the arrival screenshot in each folder. The camera test compares both matrices, the viewport, the platform, its surface and four projected corners. The roster and street runs also sample during deployment and recovery.

```sh
node unity/tools/check-views.mjs build/board-camera.tsv \
  build/cast-front build/cast-reverse build/effects \
  build/shore-phone build/shore-wide build/shore-tablet
```

Compare the result with [the release measurements](../docs/qa/board-camera.tsv). The sample count includes a check before the camera draws and can vary. Any measured drift or missing case fails the report.

## Controls

After editing the island glyphs, refresh both the source preview and Unity texture. The test checks the C# order, gutters and all 24 drawings.

```sh
node --input-type=module -e "import fs from 'node:fs'; import {shoreSVG} from './unity/tools/shore-icons.mjs'; fs.writeFileSync('docs/pictures/shore-icons.svg',shoreSVG())"
node unity/tools/interface-art.mjs
node --test game/design.test.js
```

Choose a deck and a rival, then press Duel. For a guided start, choose **Practice**. Choose **First duel** to fuse and attack in a protected turn, **All 23 decks** to try a specific strategy, or one of the four shortcuts for Dragon, Racer, Shark and Norse. Practice keeps your saved match and selected deck intact.

A muted card has no available play. Tap to lift it, read the restriction and view its stats. The example in Dragon practice keeps the second copy of Rimelda visible after the first summon. A card with Set available stays in colour.

Tap a card to see its stats, effect and legal actions. Tap a different card to compare it, and tap a unit to choose a target. The predicted result assumes no response. Opposing cards that are still unknown stay hidden. Extra opens the cards beside the deck. For fusion, activate the spell, select a result, then select the exact materials. Tapping the other copy swaps it in. Check the hand numbers and field zones before confirming. Use Back or Cancel to revise the plan. A second tap on a selected material deselects it. Press Escape or right-click to go back. The duel log remains available after the last move.

The island run saves separately from a quick duel. Drag in the lower left to move. The thumbstick appears while you drag and fades at rest. WASD or arrow keys leave it hidden. Tap **?** or press **H** to show labels. Tap empty ground or press Escape to close them. Touching a landmark or another character in the landscape leaves the player still. Press M or use Map to survey the whole island, Follow to return, and Zoom for a close view. Switch between Regions and Sights on the map and select a name to plot a route. The blue ring is the safe area and the dashed gold ring forecasts the next one. Approach a rival or walk to **Duel station** and invite one while Market Street is safe. Winning advances the day. Losing a duel or staying outside for twelve seconds ends the run. Use **Save & exit** to keep playing later. **Abandon run** on the island or in the island duel menu asks for confirmation before clearing that run. The quick duel and edited decks stay available.
