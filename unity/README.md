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

The street tests cover different trips. Follow the fairground path and return by the towers with `--wheel`. Use `--layers` to check that switching between Regions and Sights keeps the destination, arrival estimate and automatic invitation at the station.

## Keep the versions together

The build entry point runs `node unity/tools/check-cutouts.mjs` on the exported card layers. It measures visible pixels outside the frame for the full playable roster. Use `game/folio.js` for the registered artwork coordinates and `game/frames.js` for rim profiles and texture levels. The player uses Oxanium, Alegreya and Asap.

- The canonical game data is in `game/`, `viewer/` and `assets/`. After changing cards or effects, run `node unity/tools/export-data.mjs` and `node unity/tools/golden.mjs`, then test and export. Keep the generated JSON and reference duels in Git.
- `npm run unity:test` requires the .NET 10 SDK. It compiles the rules for .NET Standard 2.1. It also replays the browser results and checks the menu, save and campaign rules. The same tests are available in Unity's Edit Mode runner.
- The Blender island and its collision grid share a generator. Run `blender -b -t 2 --python-exit-code 1 -P blender/island.py` from the root with Blender 5.3. It saves `build/LastShore.blend` and the committed runtime map and lighting. Run `python3 unity/tools/check-map.py` to check connectivity across the five safe zones.
- The traveler uses a 20-bone rig with a deck case, a chest badge, a cape, a trailing scarf and articulated eyelids. Run `blender -b -t 2 --python-exit-code 1 -P blender/wayfarer.py` to regenerate `build/Wayfarer.blend` and its compressed mesh. Run `python3 unity/tools/check-avatar.py` to check the joints, soles and crest surfaces. The game needs no Blender installation.
- Rebuild the two civilian rigs with `blender -b -t 2 --python-exit-code 1 -P blender/townsfolk.py`. Regenerate the marked platform with `blender -b -t 2 --python-exit-code 1 -P blender/duel_platform.py` and its regional inlays with `node blender/duel_inlay.mjs`. Keep the shared street coordinates in `blender/island.py` and `Runtime/Encounter.cs` aligned.
- Reprint the boxes with `node blender/box-prints.mjs`, then `blender -b --factory-startup -t 1 --python-exit-code 1 -P blender/deckbox.py -- 32` and `node unity/tools/prepare-lobby.mjs --boxes`. Run the usual Unity export after changing the plates.
- Capture street encounters with `-mythosEncounters` in the development player. Supply an empty `MYTHOS_SHOTS` directory. Check the route, street-level clearance, platform, real summons, revisited positions and avatar poses. The walkthrough sets up each site and simulates a victory to test camera restoration. The Web player runs a separate check with ordinary inputs through `MYTHOS_STORY=encounter node unity/tools/play-web.mjs wide build/street`.
- `Mythos.Editor.Build.Check` makes a development-only Mac player. Set `MYTHOS_SHOTS` to an empty absolute directory and run the preview executable with `-mythosCheck` to capture a duel or `-mythosScan` to render every monster clip. Add `-props` to scan spell objects into a separate directory. Add `-tableAngle` for the 44-degree playing angle. Run `-batchmode -mythosScale` for the common-camera deck rows, then `node unity/tools/check-scale.mjs <directory> --publish` to update the two comparison sheets and unit measurements. Use `-batchmode -mythosPlaces` for the full map, seventeen close-ups and ten character angles. Run `node unity/tools/review.mjs <directory>` or append `--props`. The HTML gallery, JSON observations and original strips stay local. A border contact can be a projectile or an intentional entrance. Review those poses in context.

Launch the preview with `-batchmode -mythosType` for the text check. It measures deck headings, card names, effect descriptions and actions in the practice positions. It uses the same fonts, wrapping and size limits as the player. The log reports the number checked and any text still clipped at the minimum size.

For the spell check launch the same preview at `-screen-width 768 -screen-height 432 -batchmode -mythosField` with `MYTHOS_SHOTS` set. Run `node unity/tools/check-field.mjs <directory>` on the results. It compares the central playing area with an empty arena at eight times per spell. A missing spell, contact with the top or bottom of the view, or a bright area over 1% of the frame fails the check. Torches outside the sampled area keep moving in the empty scene.

Blender traces the view of a standing traveler through the actual scene. It saves a one-byte camera angle beside each navigation sample inside `LastShore.bytes`. Run `python3 unity/tools/check-map.py` after changing the mesh. Check both zoom levels, the station disk, steps and a roof from behind. Keep the camera steady while walking, including when switching from the map.

## Review movement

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

Check `duels.tsv`, `review.json`, the deck sheets and the full-width images for any clips near the border. For a narrow rerun set `MYTHOS_FOCUS` to a comma-separated list of slugs. The next check places two Alcyrix figures across from Aged Cheddar. It verifies that the three prints stay hidden through a board refresh and a nonlethal attack. Run this one in a window so Unity can photograph the HUD. All these test switches are excluded from production builds.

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

## Controls

Choose a deck and a rival, then press Duel. For a guided start, choose **Practice**. Choose **First duel** to fuse and attack in a protected turn, **All 23 decks** to try a specific strategy, or one of the four shortcuts for Dragon, Racer, Shark and Norse. Practice keeps your saved match and selected deck intact.

Tap a card to see its stats, effect and legal actions. Tap a different card to compare it, and tap a unit to choose a target. The predicted result assumes no response. Opposing cards that are still unknown stay hidden. Extra opens the cards beside the deck. For fusion, activate the spell, select a result, then select the exact materials. Use Back or Cancel to revise the plan. A second tap on a selected material deselects it. Press Escape or right-click to go back. The duel log remains available after the last move.

The Last Shore saves separately from a quick duel. Move with WASD, arrows or a tap on the ground. Press M or use Map to survey the whole island, Follow to return, and Zoom for a close view. Switch between Regions and Sights on the map and select a name to plot a route. The blue ring is the safe area and the dashed gold ring forecasts the next one. Approach a rival or walk to **Duel station** and invite one while Market Street is safe. Winning advances the day. Losing a duel or staying outside for twelve seconds ends the run.
