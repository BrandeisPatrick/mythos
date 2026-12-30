# Mythos

Mythos is one Unity game with 154 monsters and 23 decks. Web, phone and desktop players share the same cards, rules, illustrations and animations. Each deck has a story, a color and an emblem. Its shape tells you how the deck summons its ace.

**[Play on web or phone](https://brandeispatrick.github.io/mythos/unity/)** · **[Windows and Mac](https://github.com/BrandeisPatrick/mythos/releases/latest)** · **[Compare all 227 illustrations](https://brandeispatrick.github.io/mythos/art/)**

Play in landscape with touch or a mouse. Open **Decks** to turn through the 23 printed boxes. Tap a box for its champion and summon recipe. Switch decks or change individual card counts in **Edit cards**. Each deck has a starter and three custom slots.

In a duel, tap a card for its effect and stats. Use the controls beside the card or drag it to an open spot. Tap empty space to back out. **Practice** offers a guided first duel, four quick examples and a ready hand for every deck. Your saved duel stays untouched.

[Deck strategies, design rules and playtests](docs/DESIGN-CHECKS.md) · [Unit scale](docs/pictures/units-table.webp) · [Card finishes](docs/pictures/card-finishes.webp)

![The Dragon home screen in Unity](docs/pictures/unity-home.webp)

[Yokai on a phone](docs/pictures/unity-yokai.webp) · [Deck boxes](docs/pictures/deck-picker.webp) · [Inside the Dragon box](docs/pictures/deck-case.webp) · [Edit card counts](docs/pictures/deck-editor.webp) · [Art gallery](docs/pictures/art-gallery.webp)

![A duel after an F Summon](docs/pictures/unity-board.webp)

[Dragon vs Dino in a real duel](https://brandeispatrick.github.io/mythos/duel.mp4) · [Four summons and two attacks in Practice](https://brandeispatrick.github.io/mythos/card-play.mp4) · [Preview an attack](docs/pictures/unity-attack.webp) · [Review the fusion materials](docs/pictures/unity-fusion.webp)

| Summon | Emblem | How it works |
|---|---|---|
| F | Circle | Play the fusion spell. Choose an Extra Deck monster, then choose its materials and confirm. |
| S | Diamond | Reach the exact level total. |
| X | Hexagon | Stack the required units beneath your ace. |
| R | Shield | Play a ritual spell and offer the required units. |

![The Last Shore with a deck-coloured adventurer](docs/pictures/wayfarer.png)
![Seven regions and the shrinking safe zone](docs/pictures/last-shore.png)
![Glacendra entering the duel through an F Summon](docs/pictures/f-summon.png)

## The Last Shore

Open **Story** to explore seven regions and seven outlying landmarks. Tap the ground, use WASD or choose a destination under **Map**. The safe circle shrinks each day. Defeat the last rival to take the Crown.

Try **Map → Duel station** during the first three days. Follow the path to Neon City, choose a rival and watch the platform open on Market Street. You can also challenge a nearby rival anywhere on the island. The landscape stays in view during the fight. Story and quick duels save separately on the device.

![The two duelists on Market Street](docs/pictures/market-duel.webp)

[Walk to Market Street and duel Plant](https://brandeispatrick.github.io/mythos/market-street.mp4) · [Read the player and rendering reviews](docs/qa/PLAYER-SESSIONS.md)

## Art gallery

Choose **Gallery** to compare the earlier and approved art, flag a redraw and keep a note on each card. The gallery remembers this browser’s place. Use **My choices** to back up your review or move it to another device. Personal choices leave the game art unchanged.

## Start

All game builds come from [one Unity project](unity/Mythos). Each release is tied to a single Git revision.

| Device | What to open | Controls |
|---|---|---|
| Phone or tablet | [Unity Web](https://brandeispatrick.github.io/mythos/unity/) | Landscape touch |
| Desktop browser | [Same Unity Web player](https://brandeispatrick.github.io/mythos/) | Mouse and keyboard |
| Windows or Apple silicon Mac | [Native player downloads](https://github.com/BrandeisPatrick/mythos/releases/latest) | Mouse and keyboard |

The native phone targets use this project too. They need device checks and signing before distribution. Progress stays on the device or browser that saved it.

Follow the [Unity setup guide](unity/README.md) to install the editor, Python tools and Node dependencies. Build and serve the WebGL player from the repository root.

```sh
npm test
npm run unity:export
npm run build
python3 -m http.server 8000 --bind 127.0.0.1 --directory unity/builds/Web
```

Open [Mythos locally](http://127.0.0.1:8000). The [handover](HANDOFF.md) covers release checks. The two public play URLs share the same Unity player and save path. The former JavaScript player and its friend rooms and match of eight remain in the source archive. The old browser saves are separate from Unity saves.

## Where things are
| Folder | What |
|---|---|
| [`unity/`](unity) | Unity 6 project, C# duel engine, story, builds and tests |
| [`game/`](game) | card data, reference rules, regression tests and historical source |
| [`docs/history/browser/`](docs/history/browser) | archived launcher, cache and packaging fixtures |
| [`viewer/`](viewer) | what a card looks like, names and colours of the decks |
| [`assets/`](assets) | models, card pictures, battlegrounds, sounds: everything the game loads |
| [`blender/`](blender) | one script for each monster and the kits of the decks: [how they are built](blender/README.md) |
| [`audio/`](audio) | how the sounds and the music are made |
| [`tools/`](tools) | robots that play the game, films of the movements, packing, release |
| [`docs/`](docs) | taste, rules, lessons, plans and history: [the index](docs/README.md) |

## The decks
An ace waits beside its deck and is called, never drawn. In brackets: the name in the code where it differs.

| Deck | Called by | Ace | The others |
|---|---|---|---|
| **Bird** | stack · Take Off | Kondorath | Tytonelle, Balaenor, Alcyrix, Rondivane, Pavorion |
| **Cake** (`Candy`) | stack · Layer Cake | Marchipane | Macarella, Cupalier, Crostaceus, Krullor, Slicerath |
| **Clockwork** | sum · Wind Up | Campanorex | Pendulux, Engrenix, Tickit, Clepsamir, Cuculore, Tintamar |
| **Dino** | ritual · Feeding Time | Regnath | Stegorin, Ankylord, Domelet, Pipraptor, Tricerion |
| **Dragon** | fusion · Riders | Glacendra, Ashkarion | Ovember, Kindrake, Dravenna, Rimelda, Frostvane, Cindermaw |
| **Egypt** | ritual · Unseal | Khepharon | Khepsol, Selkarth, Benbenor, Akridos, Mantepher, Papyrath |
| **Greek** (`Myth`) | ritual · Sunrise | Heliantheon | Amphorax, Strixaspis, Trochelios, Aurippos, Trileon, Stylodrax |
| **Hero** | fusion · Many faces | Aurorin | Masquerin, Galerin, Cinderin, Murarin, Lancerin |
| **Kitchen** | fusion · Recipes | Clubossus | Golden Bun, Aged Cheddar, Flame Patty, House Burger, Cheeseburger |
| **Magician** | ritual · Write | Folianix | Blottle, Quartowl, Markadder, Snaptome, Arcanthe |
| **Norse** | ritual · Wake | Drakhavn | Skaldvegg, Skvaldur, Ursvald, Hrafnor, Vargrim, Verdorm |
| **Pixel** | stack · Match Three | Draxelor | Gelbit, Tesserax, Cabochip, Quadrixel, Rotorix, Pinxel, Voxalier |
| **Plant** (`Garden`) | ritual · Bloom | Sylvagrand | Girasolde, Akenelle, Snaptrix, Amanitor, Boutonelle, Nepelikar, Verdantis |
| **Puppet** | stack · Curtain Up | Maestrigon | Matronyx, Gantodile, Filandrel, Springald, Umbrelace, Kernelith |
| **Racer** | sum · Slipstream | Torquebull | Kartouche, Driftara, Rimbolo, Quartermane, Behemotor, Endurion |
| **Shark** (`Fish`) | stack · Swallow | Megalorn | Gobrilith, Finnarel, Malleor, Lamnette, Serrath, Carcharion, Rhincora |
| **Sports** | sum · Line-Up | Overtime | Holdfast, Quickstep, Hardknock, Kickstar, Skyhook |
| **Starship** | sum · Jump In | Dawnkeel | Vigilette, Corvantis, Bombarque, Sondelle, Velocyne, Hangarde |
| **Tech** | stack · Snap | Axivorn | Medusync, Gaussel, Coilopter, Lodegar, Solenake, Fluxara |
| **Topology** | fusion · Loops | Nodurath | Torulon, Catenyx, Trefyrn, Tetranyx, Pentavyrn |
| **Trooper** | stack · All Aboard | Bastigon | Salvard, Skirrow, Vexillor, Arcwright, Meteorn |
| **Undead** | stack · Roll Call | Obsequia | Taperling, Hushby, Foliander, Catafalco, Umbrisse |
| **Yokai** (`Shadow`) | sum · Parade | Kohakura | Chochinra, Sarakappa, Origamune, Shizuren, Kurohane |

## Take over the work
Read [HANDOFF.md](HANDOFF.md) first: what is live, what is open, what waits for the owner. Then [CLAUDE.md](CLAUDE.md) (rules of work), [docs/STYLE.md](docs/STYLE.md) (the taste of the owner, it wins over everything) and [docs/LESSONS.md](docs/LESSONS.md). Every pick of the owner is listed in [docs/PICKS.md](docs/PICKS.md).

## Rights
The code is public to read. No licence has been chosen, so all rights stay with the owner. Names, monsters, pictures, sounds and texts were made for this game. The card art uses the game’s original Blender models and scenes with AI-assisted painting. Libraries and fonts keep their own licences: three.js, PeerJS and meshoptimizer (MIT), the letters under the Open Font License ([`assets/fonts`](assets/fonts)).
