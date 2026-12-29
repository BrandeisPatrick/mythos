# Private app builds and native testing

**State on 29 December 2026.** The Home Screen version is live ([HOME](../HOME.md)). The real Mac app waits for the Unity version, by the owner's word. The kits named below were private and are not handed over: use this page as a guide and build them again.

**Goal 6 on 27 December 2026, evening.** Make the Mac, iOS and Android builds again from this repository, on the route chosen in goal 1, with this page as a guide. The earlier kits are not handed over. The owner does the installs. An iPhone app needs signing, so start with the Home Screen web version. Then a Steam build for Mac. List what stores need. Submit nothing.

**Built privately from the browser game on `bp/confident-ride-y6ram9` at `56faf8b046de75238973c65363395824de8a8a2a`.** Friend protocol 37. Kit ID `20ccab4974c5cc09462c3eb5e90c010f744e6f6bb5da51410fceafee7b4d9ece`. This is a development kit. The public checkout contains the browser source and this plan. Ask the owner for the private files listed below. The source archive contains the wrapper code, tests, lockfile, screenshots and reports.

| File in the owner's Library | What is ready | What needs a real test |
|---|---|---|
| `Mythos-app-sources.zip` | Electron shell, Capacitor generator, offline installer, launch layout, 32 passing unit tests and evidence | Rebuild from the pinned game, verify the intended runtimes |
| `Mythos-Mac-Apple-silicon.zip` | Unsigned arm64 development bundle | Startup, save, quit, resume and full screen on an Apple silicon Mac |
| `Mythos-Mac-Intel.zip` | Unsigned x86_64 development bundle | Repeat on an Intel Mac |
| `Mythos-mobile-projects.zip` | iOS and Android project sources with one shared `www` payload | Sync, compile, launch and test each native WebView |
| `Mythos-offline-web.zip` | Browser installer, local game and service worker | Home screen installation, storage and recovery on chosen phones |
| `Mythos-apps.html` | Private tap questions with copy-back text | The owner chooses devices, distribution route, store if relevant, and available Mac |

**No distribution approval.** The identifier `game.mythos.duel.prototype` is provisional. No store target, purchase, fee, signing credential, notarization, certificate, listing, depot upload or delivery to testers is authorized. Stop before any step that needs one. Leave operating system security settings intact. No Steam account, client integration, achievements, cloud saves or overlay has been tested. A local launch layout is the only Steam work to date.

## Evidence and limitations

- `results/app-build.json` pins source hashes and the exact game. `results/platforms.json` compares every one of 901 assets and the network code in iOS, Android and both Mac bundles. It checks 18 Mac executable headers, 28 framework links and the mobile launch files. These checks ran in Linux. No Xcode, Android SDK build, physical phone or native Mac runtime was used.
- `results/desktop.json` records a packaged Linux window that began Dragon, quit, carried only the save file into a new profile, resumed, finished and closed. The shell denied an invalid save. The simulated controller and keyboard checks cannot establish hardware support. The desktop close and Quit handlers each allow bounded time for the final game state and file write. A crash can still interrupt a write.
- `results/offline.json` records a phone-sized Chromium session. It resumed Kitchen and finished without the server. `results/installer-update.json` covers two 970-file generations, a missing entry, refusal of mismatched content and activation after the last old game window closed. Browser storage can be cleared or evicted.
- `results/kit-pair.json` and `results/kit-pair-web.json` each use separate profiles. A web invite was entered into a phone-sized client. The starting state, two summons and the turn change agreed. The test uses a local message relay. It does not exercise the public meeting service, a native WebView, a real share sheet or a full remote duel.
- The ordinary browser keeps one active solo file. App storage mirrors it. Another duel can still overwrite a save. Recheck separate slots before adding Island.

## Reproduce the kit

1. Use the [shallow game setup](../history/WORK_INDEX.md) with Node 22. For the recorded build, use a separate detached worktree at the exact game revision and run `npm ci` there. Set `MYTHOS_ROOT` to its absolute path. No edits to the checkout are needed.
2. Unpack the sources into a separate private directory. Switch to Node 24 for the wrapper. Use Python 3 and Playwright Chromium. Run these from the extracted source root. The Linux desktop test needs a usable display or headless desktop. Generated folders under `work` are replaced during rebuilds. Keep projects with manual edits elsewhere.

```sh
npm ci --ignore-scripts
npm run test:apps
npm run build:apps
npm run build:mobile
node apps/desktop.mjs linux-x64,darwin-arm64,darwin-x64
node apps/steam.mjs
python3 apps/check-platforms.py
node tests/web.mjs
node tests/desktop.mjs
node tests/installer-update.mjs
node tests/kit-pair.mjs --protocol=37
node tests/kit-pair.mjs --protocol=37 --web
python3 apps/archive.py exports
```

3. If reusing local Electron downloads, `MYTHOS_ELECTRON_ZIPS` names the directory holding the matching archives for all requested targets. Use the exact dependency versions from the lockfile. See `apps/README.md` for the supported layout and platform references. Keep installer files, unzipped apps and the project outside the public website. Budget several GB of scratch space. Run browser and desktop checks one at a time on shared software graphics.
4. Confirm each recorded report has the same revision and kit. The builder fingerprints both tests and wrapper sources. A stale archive is evidence for its own build only. When the game network version changes, stage a matching web and app pair and update both test expectations. Never accept a mismatched invite just to make the test connect.

## Independent work packages

**Common staging and saves.** One maintainer owns `apps/build.mjs`, `source.mjs`, `apps/client/profile.js`, `apps/client/input.js` and `apps/client/native-files.js`. The site packer must still provide the live assets. Local copies of three.js, PeerJS, fonts and audio must work with networking disabled for solo play. Play through the normal Home and deck picker, cancel a move, pay a cost and interrupt the app. Verify the exact field, life, hand, turn and spent cards on return. Reject a corrupt backup, reproduce quota failure and test completion clears the old game. Protect the normal browser save before adding a second mode.

**Mac and Steam.** A second worker owns `apps/desktop.mjs`, `apps/desktop/` and `apps/steam.mjs`. Compare the launch map with `results/launch-layout.json`. Target the `Mythos.app` bundle at the staged root. The inner binary is `Mythos.app/Contents/MacOS/Mythos`. On an approved test Mac build a local development copy from source. Check launch under normal system controls. Record any signature or launch blocker and stop at the approval boundary. Test both window close and Quit, restart without network, a controller disconnect, fullscreen transitions, keyboard focus and a complete rematch. Test the Steam client only in a separately approved phase. Check [Valve’s launch notes](https://partner.steamgames.com/doc/sdk/uploading) and [Mac platform notes](https://partner.steamgames.com/doc/store/application/platforms) again before any distribution work.

**iOS.** Start with a private copy of the mobile archive. Run `npm ci --ignore-scripts` then `npm run sync` there. Check `ios/App/App/public/app/revision.json`, `Info.plist`, the filesystem plugin and privacy manifest. Open the generated project on a Mac with `npm run ios`. Start with a simulator if available and no account is needed. Recheck the physical device separately when authorized. Rotate in both directions, start audio with a tap, use a notch-side hand card, lock the device during a reply and reopen it. Verify safe areas, saved payments, no clipped exits and correct invitation handling. Review [Capacitor setup](https://capacitorjs.com/docs/getting-started/environment-setup) and [filesystem guidance](https://capacitorjs.com/docs/apis/filesystem).

**Android.** Use a different extracted mobile copy, install and sync as above, then `npm run android`. Check `android/app/src/main/assets/public/app/revision.json`, `AndroidManifest.xml` and the generated `MainActivity.java`. Rehearse Back from a picker, a card, a pending question, a duel and Home. Confirm navigation inside the WebView occurs before system fallback. Check edge-to-edge layout, resume after process eviction and offline saves. No store keys or signing changes. The iOS and Android owners report generator edits to one maintainer of `apps/mobile.mjs` so regeneration keeps both fixes.

**Browser offline.** Use a dedicated origin, for example `python3 -m http.server 8181 --bind 127.0.0.1 --directory web` in the offline archive. Open `http://127.0.0.1:8181/install.html` on that machine, tap Save offline and wait for all decks. Keep that address and port. Close all windows, stop the server, reopen from that address, finish Kitchen and try another deck. Test bad network midway, insufficient space, replacement of one missing file and an update with a previous game open. For phone tests use an approved private secure origin. Do not deploy to the play link.

## Device acceptance and next review

On each chosen device, record OS, model, runtime, graphics tier and whether the check was emulated or physical. Start from the real icon. Play three consecutive solo duels, log frame pacing, memory, heat, audio and recovery. Compare with [the phone budgets](../PERFORMANCE.md). Then run a friend duel on two authorized devices, including invite, turn handoff, reconnection, end and rematch. Friend play requires a connection. A commercial version needs a plan for the current free meeting service.

Show the owner the real launch, landscape table and resumed move side by side with the browser version. Ask one device or store question at a time. Device preferences never authorize money or publication.
