# Mythos

A 3D card duel in the browser. Monsters rise from their cards on a table and fight. 23 decks, 154 monsters, each deck built around one great monster, its ace.

**[Play](https://brandeispatrick.github.io/mythos/)** · best on a phone held sideways, also on a computer. No account, nothing to install.

![The home screen with the painted ace of the Dragon deck](docs/pictures/home.webp)
![A duel of two Shark decks on the table](docs/pictures/duel.webp)
![Six cards whose monsters climb out of the frame](docs/pictures/cards.webp)

## What is in it
- **Duel** against the computer or against a friend by link.
- **Match of eight:** eight duelists on seven lands, alone or with friends, points at stake, the last one standing wins.
- **Four ways to call an ace:** fusion, ritual, stack and sum. Every deck has its own way of play.
- It runs without a server and without a build step: three.js, plain JavaScript modules, static files. It can go onto the Home Screen of a phone and then starts without a network.

![The match of eight: a volcano island with a rival on it](docs/pictures/match.webp)

## Start
Node 22, Python 3 and git. The shallow copy is about 4 GB, the whole history several GB more.
```sh
git clone --depth 1 --branch bp/confident-ride-y6ram9 https://github.com/BrandeisPatrick/mythos
cd mythos && npm ci
npm test                        # every rule of the game
python3 -m http.server 8000     # then open http://localhost:8000
```
All work is on the branch `bp/confident-ride-y6ram9`; the website is on `gh-pages`. How to test everything and release: [HANDOFF.md](HANDOFF.md#test-and-release).

## Where things are
| Folder | What |
|---|---|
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
