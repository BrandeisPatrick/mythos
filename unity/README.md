# Mythos in Unity

The Unity 6.7 project is in `Mythos/`. It targets the web, Windows, macOS, iOS and Android. Web builds can also run in a phone browser. Hold the device in landscape orientation. Native builds need the matching platform module and an activated Editor. Only build a store package after setting up signing.

## Play in the editor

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
MYTHOS_DPI=1.5 node unity/tools/lessons.mjs phone build/lessons
node unity/tools/player-qa.mjs wide build/match-1
```

The browser opens the WebAssembly player and streams animated models from `StreamingAssets/Mythos`. Serve that folder unchanged. The game uses the small card paintings immediately. It requests the larger paintings for the current cover and any card opened for inspection or summoned from the Extra Deck. The separate detail cache holds a maximum of 4.5 million source pixels. The original browser player and online rooms stay available at the parent URL.

Install the test engines with `npx playwright install chromium webkit`. The `night` test follows the day transition, then reloads a saved run. The `encounter` test approaches a duelist, starts a match and resumes it from storage. Timing counts browser frames containing WebGL draws. A desktop browser with a phone viewport can check touch controls but cannot measure a phone’s battery use or frame rate.

The lesson walkthrough opens every deck through the actual picker. For the four F decks it checks the Extra Deck selection and cancels. A separate test commits each summon through the rules engine. The player QA console displays the current board in `last.png` with a fixed width of 800 pixels. Type a coordinate pair like `345,200` to tap, a number to wait in milliseconds, or `done` to exit. It records the visible frames and choices in the requested folder. Use a new directory for each session.

For native desktop verification, run the player executable with `-batchmode -nographics -mythosVerify -logFile <path>`. It checks the shipped roster and island, plays opening sequences with all 23 decks, replays each saved duel and exits. It leaves player preferences alone. The Pages workflow also runs this on Windows. Use `node unity/tools/verify-players.mjs Web Mac Windows iOS` to compare all packaged models and streamed paintings with the source export.

## Keep the versions together

The build entry point runs `node unity/tools/check-cutouts.mjs` on the exported card layers. It measures visible pixels outside the frame for the full playable roster. Use `game/cutouts.js` for the shared artwork coordinates and `game/frames.js` for rim profiles and texture levels. The player and its Web loading screen use the same two font families.

- The canonical game data is in `game/`, `viewer/` and `assets/`. After changing cards or effects, run `node unity/tools/export-data.mjs` and `node unity/tools/golden.mjs`, then test and export. Keep the generated JSON and reference duels in Git.
- `npm run unity:test` requires the .NET 10 SDK. It compiles the rules for .NET Standard 2.1. It also replays the browser results and checks the menu, save and campaign rules. The same tests are available in Unity's Edit Mode runner.
- The Blender island and its collision grid share a generator. Run `blender -b -t 2 --python-exit-code 1 -P blender/island.py` from the root with Blender 5.3. It saves `build/LastShore.blend` and the committed runtime map and lighting. Run `python3 unity/tools/check-map.py` to check connectivity across the five safe zones.
- The playable character uses a 20-bone rig with articulated eyelids. Run `blender -b -t 2 --python-exit-code 1 -P blender/wayfarer.py` to regenerate `build/Wayfarer.blend` and its compressed mesh. No Blender install is needed to play.
- `Mythos.Editor.Build.Check` makes a development-only Mac player. Set `MYTHOS_SHOTS` to an empty absolute directory and run the preview executable with `-mythosCheck` to capture a duel or `-mythosScan` to render every monster clip. Add `-props` to scan spell objects into a separate directory. Add `-tableAngle` for the 44-degree playing angle. Run `-batchmode -mythosScale` for the common-camera deck rows, then `node unity/tools/check-scale.mjs <directory> --publish` to update the two comparison sheets and unit measurements. Use `-batchmode -mythosPlaces` for the full map, seventeen close-ups and ten character angles. Run `node unity/tools/review.mjs <directory>` or append `--props`. The HTML gallery, JSON observations and original strips stay local. A border contact can be a projectile or an intentional entrance. Review those poses in context.

Launch the preview with `-batchmode -mythosType` for the text check. It measures deck headings, card names, effect descriptions and actions in the practice positions. It uses the same fonts, wrapping and size limits as the player. The log reports the number checked and any text still clipped at the minimum size.

For the spell check launch the same preview at `-screen-width 768 -screen-height 432 -batchmode -mythosField` with `MYTHOS_SHOTS` set. Run `node unity/tools/check-field.mjs <directory>` on the results. It compares the central playing area with an empty arena at eight times per spell. A missing spell, contact with the top or bottom of the view, or a bright area over 1% of the frame fails the check. Torches outside the sampled area keep moving in the empty scene.

## Controls

Choose a deck and a rival, then press Duel. For a guided start, choose **Summon practice**. Choose **First duel** to fuse and attack in a protected turn, **All 23 decks** to try a specific strategy, or one of the four shortcuts for Dragon, Racer, Shark and Norse. Practice keeps your saved match and selected deck intact.

Tap a card to see its stats, effect and legal actions. Tap a different card to compare it, and tap a unit to choose a target. The predicted result assumes no response. Opposing cards that are still unknown stay hidden. Extra opens the cards beside the deck. For fusion, activate the spell, select a result, then select the exact materials. Use Back or Cancel to revise the plan. A second tap on a selected material deselects it. Press Escape or right-click to go back. The duel log remains available after the last move.

The Last Shore saves separately from a quick duel. Move with WASD, arrows or a tap on the ground. Press M or use Map to survey the whole island, Follow to return, and Zoom for a close view. Switch between Regions and Sights on the map and select a name to plot a route. The blue ring is the safe area and the dashed gold ring forecasts the next one. Approach another duelist and select Duel. Winning advances the day. Losing a duel or staying outside for twelve seconds ends the run.
