# The Unity version · 28 December 2026

**Decided by the owner on 27 December 2026: the browser game goes on, and a full Unity version is built beside it.** This page is enough to start. Nothing of the Unity version exists yet except the preparation listed here. The owner's own steps on the Mac are in [STEPS](STEPS.md).

## What the game is

Mythos is a 3D card duel for a screen held sideways. Two players start with 8,000 life. Monsters rise from their cards on a table and fight. Each of the 23 decks has six monsters, one power, one battleground and one great monster, the ace, which it is built around. An ace is called by fusion, by ritual, by stacking equals or by adding levels. The rival is the computer or a friend. The browser version is live and is the reference for everything: <https://brandeispatrick.github.io/mythos/>.

**Principles.** [STYLE](../../STYLE.md) is the only page about taste and wins over this one. [LESSONS](../../LESSONS.md) says what went wrong before. In doubt, do what the browser game does. New looks are the owner's choice.

## How both stay in step

**The repository is the one source.** Rules, cards, texts, models, pictures and sounds are changed there and nowhere else. Unity gets them by a tool:

```
npm ci        # setup of the repository: see HANDOFF.md, Start
node tools/unity.mjs only=first out=unity/Assets/Mythos/Export    # first milestone: 363 files, 151 MB, seconds
node tools/unity.mjs out=unity/Assets/Mythos/Export               # everything: 1,623 files, 1.04 GB
node tools/unity.mjs check out=unity/Assets/Mythos/Export         # must end with ok
```

- The Unity project belongs in `unity/`. Commit its scripts, shaders, scenes, `Packages/`, `ProjectSettings/` and all `.meta` files. Do not commit `Library/`, `Temp/`, `Builds/` or the content of the export.
- Do not put the export into a folder called `Resources`: Unity would pack all of it into every build. Let an editor script list what a build needs.
- The six fonts need Python with `fonttools` and `brotli`. Without them the tool says so and exports the rest.
- Nothing in the export is edited by hand. `check` finds hand changes and anything older than the repository.
- After every change in the repository: `npm test`, export, `check`, the Unity tests. A change is finished when both versions pass.
- **Written twice, so kept in step by eye:** shaders, movement laid over the clips, camera, effects, screens. A change to one of these in the browser gets a line in the list of open work for Unity.

## Rules: our JavaScript runs in Unity

**Finding: use `game/rules.js` unchanged, through Jint**, a JavaScript engine written in C#. No second set of rules is needed.

| Checked on Linux, 28 December | Result |
|---|---|
| Same 253 seeded duels as Node, every pair of decks, state and events compared after each of 14,585 steps | equal, byte for byte |
| The same from the exported files, as Unity gets them | equal |
| The same compiled ahead of time by .NET, so no code can be made while running, with the library version Unity would use | equal |
| Rule tests of the repository run inside Jint | 401 of 416 pass, none fails. The other 15 test the browser's network, download and file checks |
| Slowest single step | 115–139 ms, against 12 ms in Node. On average 2.7 ms |

**Not checked:** Jint inside Unity, on an iPhone, or its speed there. iPhones forbid making code at run time. The third row imitates that, but Unity uses its own compiler (IL2CPP). Other people report that Jint works in Unity, sometimes with settings. Nobody confirms version 4 on an iPhone. **So this is the first test of all.**

- **How to connect it.** Give and take only JSON text. Keep one engine on one thread beside the picture, because the slowest step would be seen as a stutter. Load modules from `rules/*.txt`. [Program.cs](../../../tools/unity/jint/Program.cs) has a working loader.
- **If an iPhone build fails:** add a `link.xml` that keeps Jint and Acornima whole and set `TrackObjectWrapperIdentity` to false. Next try QuickJS through OneJS or PuerTS. Last, write the rules in C# and check them against `rules/duels.txt`.

```
dotnet run -c Release --project tools/unity/jint -- duels . /tmp/a.txt     # 40 s
node tools/unity/duels.mjs /tmp/b.txt && cmp /tmp/a.txt /tmp/b.txt         # silent = equal
dotnet run -c Release --project tools/unity/jint -- tests .                # 5 min, needs .NET 8
```

The test program ends with an error for the three files it cannot run: `net`, `files` and `read`. That is expected.

## What there is to rebuild

| | Count | Comes from the export | To be made in Unity |
|---|---|---|---|
| Rules | 1,393 lines, 30 kinds of effects, 416 tests | all | the bridge |
| Decks, cards, texts | 23 decks, 138 monsters, 72 spell pictures | all | the card as an object |
| Monsters | 138, with 679 parts, 11,376 bones, 4.16 million triangles | shapes, bones, pictures, far bodies | shaders for 10 materials, ink line |
| Clips | 616, together 27 minutes. All have idle, attack, defend and summon | all | the player and the blending |
| Attacks | 138, each its own | clip, moment of the blow, tables of `acts.js` | who moves where, answer of the struck |
| Movement over the clips | `motion.js`, 290 lines | – | springs, feet, breathing, timing |
| Grounds | 23 decks and a neutral one, with skies | shapes, pictures, light values | moving lava, water, plants |
| Objects | 23 monuments, 7 for spells, 23 graveyards | shapes, clips | when they appear |
| Effects | 8 basic shapes of particles, ribbons, 4 ways of calling | – | all |
| Screens | home, decks, deck, card, rivals, match-up, loading, duel, end, settings, how to play, friend | pictures, texts | all |
| Sounds | 55 effects, 15 pieces of music | all | when they play |
| Friend play, saves, quality levels | `net.js`, `table.js`, `tier.js` | – | all |

The browser's drawing and screen code to replace is about 5,300 lines. Read each file before you replace it. They say at the top what they do.

## What the export contains, and what it had to change

Unity's glTF importer (glTFast 6.22) was compared with our 219 model files on paper. **No file has been opened in Unity.**

| In our files | Importer | Export |
|---|---|---|
| Pictures in webp (all but 2 files) | not supported | PNG beside the model |
| meshopt packing (all but 2 files) | only with an extra package marked "not ready for production" | unpacked |
| Far body: a lighter list of triangles for the table | would be lost | its own mesh, `<name>__far`. **Show only one of the two** |
| Own numbers at the points (`_W`, `_TILE`) | would be lost | in the second texture coordinates |
| Strength of the glow, notes on moving parts | would be lost | `data/models.json` |
| Skins, clips, vertex colours, names | supported | unchanged |

All 217 exported models pass the official glTF validator without an error. Triangles, bones, clips, materials and a sample of the points, weights, tracks and pictures were compared with the originals: no difference. `COLOR_0` of 374 painted monster parts is not a colour but material data. See `game/surface.js`.

## The project

| | |
|---|---|
| Editor | **Unity 6.7 LTS, 6000.7.1f1**, Apple silicon, 17 December 2026. Unity marks it as recommended. More cautious choice: 6000.3.31f1 |
| Modules | iOS and Mac IL2CPP. Both need Xcode (26 or newer); until it is there, work with Mono. **Not Web**: the browser game is the web version. Android later |
| Drawing | URP. The old built-in pipeline is being retired. Linear colour, Metal |
| Tone | the browser uses the ACES curve of three.js with an exposure for each ground (`game/world.js`). Match it before judging colours |
| Script | .NET Standard 2.1. Mono for quick work on the Mac, IL2CPP for iPhone and for every final check |
| Screen | sideways only, 60 pictures a second at most, 30 at rest. iOS 16 or later |
| Import | clips as *Legacy*, no compression of clips (many keys hold still and then jump), pictures ASTC on iPhone, at most 1,536 for great monsters and 1,024 for the others |

| Package | Version | Licence |
|---|---|---|
| Universal Render Pipeline, Test Framework, Input System | the ones the editor brings (URP 17.7.0, tests 1.7.0) | Unity Companion |
| `com.unity.cloud.gltfast` | **6.22.0**, pin it: "latest" is an experimental 7 | Apache 2.0 |
| Jint · Acornima · System.Runtime.CompilerServices.Unsafe | 4.19.0 · 1.9.3 · 6.0.0, the `netstandard2.1` files from NuGet | BSD 2 · BSD 3 · MIT |

meshopt, KTX and Newtonsoft packages are not needed. Put the notices of the BSD and Apache parts into the game's credits. glTFast is known to need its shaders included in a build, or models turn pink. Our own shaders avoid that.

**An agent starts Unity only with Unity's command line tool** (`unity test`, `unity build`, `unity run`), never by starting the editor program itself. Unity's terms of 16 November 2026 allow agents through that tool. The owner alone signs in, accepts terms and answers licence questions. Unclear: Unity's separate Build Server licence, which covers unattended builds, is not part of Personal. So build with the owner signed in on the Mac and ask before setting up anything that runs without them.

## Order of work

Do not rebuild the screens outside the duel before the owner has picked the new design (goal 2 in [HANDOFF](../../../HANDOFF.md)). Models and card pictures may still change; they arrive with the next export.

| Step | Done when |
|---|---|
| **0 · Smallest proof** One screen, Jint, one monster. Mac first, the iPhone as soon as Xcode is there | `unity test` plays `rules/duels.txt` with no difference, on the Mac **and in an iPhone build**. Slowest step written down |
| **1 · First milestone** Dragon's ground, ten monsters, one whole fight | see below |
| **2 · A whole duel** Dragon against Kitchen, all moves, sound, save, computer rival | 100 seeded duels run by themselves to the same end as in Node; quitting and starting again brings the same `check()` |
| **3 · Deck by deck** in the order of `order.rivals` in `data/game.json` | for every monster: four clips play, nothing pink, no error, film strip beside the browser's. For every deck: 20 seeded duels as in Node |
| **4 · Screens** after the owner's pick | a robot walks through every screen at 844 × 390 and 1920 × 1080, no text cut off |
| **5 · Friend, quality levels** | two copies finish a duel with equal `check()` after every move |
| **6 · Devices** Mac, iPhone, then others | three duels in a row: no crash, speed and heat written down |

**First milestone.** The ten are Ashkarion, Cindermaw, Glacendra, Rimelda and Frostvane against Clubossus, Cheeseburger, Burger, Bun and Cheddar. The browser shows exactly this table with

`node tools/cost.mjs n=10 decks=Dragon,Kitchen heavy=1 ground=dragon tier=middle`

It needs 136 drawings, 659,000 triangles and 223 MB of textures (counted, middle level). Done when:
1. a Unity test loads all ten with their clips, finds no pink material and no error, and writes drawings, triangles, texture memory and time per picture to a file;
2. Cindermaw attacks Cheeseburger from start to fall, filmed at the same moments as `node tools/motion.mjs` films the browser;
3. both strips and both measurements lie side by side for the owner, who judges the look. No later step starts before that.

Guess: 25–40 hours of agent work for steps 0 and 1, 250–520 for everything.

## Risks

- **Nobody has run any of this in Unity.** The importer, Jint on an iPhone, clip playback and the first look are all open.
- **The look.** Two-step light, ink and painted metal are our own shader code. Start with one monster beside its browser picture.
- **Left and right.** Unity mirrors one axis of glTF files. Check facing, clips and camera on a monster that is not symmetrical before copying any number from `world.js`.
- **Two games to keep up.** Anything outside the export costs twice.
- **Memory of the Mac.** It has 16 GB. Import ten monsters first and keep the scene small.
- **Licence.** Unity's free version is for up to $200,000 in twelve months. Its terms changed several times in 2026. Read them again before selling anything.
