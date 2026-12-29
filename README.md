# Mythos

A 3D card duel with 154 monsters and 23 decks. Each deck has a story, a color and an emblem. The shape of that emblem tells you how the deck summons its ace.

**[Play in Unity](https://brandeispatrick.github.io/mythos/unity/)** · **[Browser edition](https://brandeispatrick.github.io/mythos/)** · **[Windows and Mac downloads](https://github.com/BrandeisPatrick/mythos/releases/latest)**

Use touch on a phone or a mouse on a computer. Hold the phone sideways to play. In Unity, select a card to read its effect and stats. Open **Summon practice** for a guided first duel, four quick examples and a ready hand for any of the 23 decks. Your saved duel stays untouched. In Story mode, tap a destination or walk with the arrow keys or WASD. Find a rival and duel before the tide rises.

[Deck strategies, design rules and playtests](docs/DESIGN-CHECKS.md) · [Unit scale](docs/pictures/units-table.webp) · [Card finishes](docs/pictures/card-finishes.webp)

![The Dragon home screen in Unity](docs/pictures/unity-home.webp)

![A duel after an F Summon](docs/pictures/unity-board.webp)

[See all 223 card faces](docs/pictures/hand-faces.webp) · [Read a card and choose a target](docs/pictures/unity-attack.webp) · [Review the fusion materials](docs/pictures/unity-fusion.webp)

| Summon | Emblem | How it works |
|---|---|---|
| F | Circle | Play the fusion spell. Choose an Extra Deck monster, then choose its materials and confirm. |
| S | Diamond | Reach the exact level total. |
| X | Hexagon | Stack the required units beneath your ace. |
| R | Shield | Play a ritual spell and offer the required units. |

![The Last Shore with a deck-coloured adventurer](docs/pictures/wayfarer.png)
![Seven regions and the shrinking safe zone](docs/pictures/last-shore.png)
![Glacendra entering the duel through an F Summon](docs/pictures/f-summon.png)

## Pick an edition

- **Unity** has single-player duels, a card collection and The Last Shore, a solo story on a Blender island. Explore seven regions and seven outlying landmarks, from the glacial cirque of Night Hollow to the volcanic crater at Ember Peak. Each day the safe circle shrinks. Defeat the last rival to take the Crown. Story and quick duels save separately on the device.
- **Browser edition** includes duels against a friend by link and the classic match of eight, solo or with friends. Add it to the Home Screen for offline play once the game reports it is ready. The Unity Friends button opens this edition. Saves stay in the edition where they started.

![Browser edition with the painted Dragon ace](docs/pictures/home.webp)
![A duel of two Shark decks on the table](docs/pictures/duel.webp)

![Eight duelists on seven lands](docs/pictures/match.webp)

## Start

Use Node 24, Python 3 and Git. The source and art occupy several GB.

```sh
git clone https://github.com/BrandeisPatrick/mythos
cd mythos
npm ci
npm test
npm run build
python3 -m http.server 8000 --bind 127.0.0.1 --directory build/site
```

Open [the local browser game](http://127.0.0.1:8000). For Unity use the [player build guide](unity/README.md). [HANDOFF.md](HANDOFF.md) explains the release checks.

## Where things are
| Folder | What |
|---|---|
| [`unity/`](unity) | Unity 6 project, C# duel engine, story, builds and tests |
| [`game/`](game) | rules, table, pages, match of eight, play with a friend; the tests lie beside the code |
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
The code is public to read. No licence has been chosen, so all rights stay with the owner. Names, monsters, pictures, sounds and texts were made for this game. The card pictures were painted with an openly licensed picture model from our own 3D models. Libraries and fonts keep their own licences: three.js, PeerJS and meshoptimizer (MIT), the letters under the Open Font License ([`assets/fonts`](assets/fonts)).
