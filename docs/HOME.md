# Earlier Home Screen cache

This page records the retired browser game. The live root redirects to the [Unity Web player](https://brandeispatrick.github.io/mythos/unity/). Its [migration worker](../sw.js) clears the old game cache and preserves saved data. Refer to [the current release procedure](../HANDOFF.md#test-and-release).

## Historical behaviour

*Share → Add to Home Screen* gives a game with its own icon, name and start picture, without the bars of the browser. It starts without a network and takes a new version whole or not at all. Whoever only opens the link meets nothing of this: no file more is loaded, nothing is kept.

| File | What it does |
|---|---|
| `manifest.webmanifest`, lines in `index.html` | name, icons, full screen, lying wide, start pictures |
| `assets/home/` | 4 icons and 22 start pictures, made by `node tools/home-art.mjs` |
| `game/home.js` | brings the game to the device and makes a new version ready. `index.html` loads it only from the Home Screen, or with `?home` in the address |
| `sw.js` | the service worker: hands the files out |
| `kept.json` | the list of a version, written by `tools/site.mjs`: every file, the number of its content, its size |
| `tools/home.mjs` | the robot that tries all of this |

## What is kept
- 1176 files, 166 MB: everything the game loads, with the 16 files of three.js from the public address. Not kept: icons, start pictures, the picture for shared links, PeerJS (a duel with a friend needs a network anyway).
- First 401 files with 14 MB, which every start needs. Then pictures, spells, tables, monsters, music. At home three at a time, during a duel one at a time.
- The settings show how far it is: `Offline 43 %`, then `Offline ready`. Only there, and only on the Home Screen.
- `game/read.js` keeps no monsters of its own there, so nothing lies on the device twice.

## Why a service worker after all
For the link alone it is still not needed. Without one, an icon on the Home Screen shows an empty page when there is no network. An iPhone offers no other way.

## A new version
1. After each start, and every hour, the game reads `kept.json`. When the version is another one, it fetches only the files whose content has changed.
2. Every file is checked against its number. A file that does not fit is not taken.
3. Only when the new version has all that the present one had on the device is it marked as next. The **next start** plays it. Coming back after half a minute away, at home with nothing open, counts as a start.
4. A page plays one version from its first file to its last. `sw.js` writes the version into the address of every script and style (`?v=`) in the start page it hands out: after a reload Safari's engine takes a script that it still has in its own memory without asking, and the new page would run the old rules. Pictures have no such mark, after such a reload one may still be the old one until the next start. Files of the old version go at a later start.
5. If the website has moved on and a file of the old version was never fetched, the game refuses the wrong file, fetches the start of the new version and starts anew by itself. The saved duel goes on.
6. If the website no longer has `kept.json` and no longer names the manifest, the keeper and its files are removed. In Safari's engine the keeper may stay signed on, with nothing left to hand out. Better is the switch:

## The way back
`HOME_STOP=1 bash tools/release.sh` switches it off for everybody. It releases the same commit, with `tools/home-stop.js` in the place of `sw.js` and without `kept.json`. `sw.js` looks for its successor at every start, so each phone meets the switch at its next start with a network: the kept files go, the keeper signs off, the page opens once more, plain from the website. The saved duel stays, and even a kept version that does not start at all is freed. The next release without `HOME_STOP` switches it on again.

## What iOS does
- The Home Screen version has a memory of its own. A duel begun in Safari is not there, and the first start needs a network.
- iOS may throw the files away when the device runs out of space, all at once. `game/home.js` asks for lasting storage. Afterwards the next start needs a network and everything is fetched again. The saved duel lies in the same place and can be lost with it.
- iOS does not follow the wish to lie wide. The page that asks to turn the phone stays. Android follows it.
- A start picture is shown only when one fits the screen dot for dot. For another screen add its size in `tools/home-art.mjs` and copy the printed lines into `index.html`.
- A link from a friend opens in Safari, not in the Home Screen version. There: *Friend → I have a code*.

## Testing
`node tools/site.mjs`, then `node tools/home.mjs part=main` (without a network), `part=swap` (a new version), `half`, `cut`, `link`, `away` (back from another app), `lost` (the phone threw everything away), `before` (the game as it was before is open; `before=<folder>` takes a real old website), `stop` (the way back). `size=951x585` for another screen. `tools/site.mjs` reads the last commit.
