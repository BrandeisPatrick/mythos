# Mythos

Mythos is one Unity game with 154 monsters and 23 decks. Web, phone and desktop players share the same cards, rules, illustrations and animations. Each deck has its own strategy and colour. The shape of its emblem tells you how to summon its ace.

**[Play on web or phone](https://brandeispatrick.github.io/mythos/unity/)** · **[Mac, Apple silicon](https://github.com/BrandeisPatrick/mythos/releases/latest/download/Mythos-Mac.zip)** · **[Windows, 64-bit](https://github.com/BrandeisPatrick/mythos/releases/latest/download/Mythos-Windows.zip)** · **[Compare all 227 illustrations](https://brandeispatrick.github.io/mythos/art/)**

Play in landscape with touch or a mouse. Open **Download** in the Web lobby to install a desktop copy. Browser saves stay in that browser. [Release notes and checksums](https://github.com/BrandeisPatrick/mythos/releases/latest).

Open **Decks** to turn through the 23 printed boxes. Tap a box for its champion and summon recipe. Switch decks or change individual card counts in **Edit cards**. Each deck has a starter and three custom slots.

Copper corners mark monsters, a teal circle marks spells and a pink notch marks traps. A faded card has no legal play right now. Tap it to see why. A trap you can set stays in colour. [See all 70 fitted spell windows](docs/pictures/spell-frames.webp).

The battle camera stays fixed through summons and attacks. Hold a card and slide across your hand to read the next one. Let go to put it back. Tap a card for its effect and stats. During the rival’s turn, [tap a card in your hand](docs/pictures/rival-reading.webp) to read it without committing a move. Use the controls beside the card or drag it to an open spot. Tap empty space to back out. **Practice** offers a guided first duel, four quick examples and a ready hand for every deck. Your saved duel stays untouched.

For **F Summon**, activate the spell, choose the monster and check which cards it needs. Tap another copy to swap it in. Review the hand numbers and field zones before you press **Summon**.

For **Clockwork**, tap **Wind** or the clock, then pick a monster from your hand or field. Review the math before confirming. Each turn you can spend one monster to advance the clock by its level. At 8, a Level 4 summons Campanorex immediately. A Level 5 wraps the clock to 1. Close the preview to keep the card. Tap a locked **Wind** to see when you can use it again. [Watch the clock reach 12 and reset](https://brandeispatrick.github.io/mythos/clockwork.mp4).

When a spell stays on the table, tap the object in its slot to read it. A trap dragged to an open back-row slot stays there after you choose **Set**.

To speed up repeated attacks, open **Menu → My attack animations** and choose **1.5×**. Summons keep their usual timing. **Rival speed** controls the other side separately. Both start at **1×**.

[Deck strategies, design rules and playtests](docs/DESIGN-CHECKS.md) · [Unit scale](docs/pictures/units-table.webp) · [23 emblems](docs/pictures/deck-emblems.webp) · [SVG files](docs/pictures/mythos-deck-emblems.zip) · [Card finishes](docs/pictures/card-finishes.webp)

![The Dragon home screen in Unity](docs/pictures/unity-home.webp)

[Yokai on a phone](docs/pictures/unity-yokai.webp) · [Deck boxes](docs/pictures/deck-picker.webp) · [Inside the Dragon box](docs/pictures/deck-case.webp) · [Edit card counts](docs/pictures/deck-editor.webp) · [Art gallery](docs/pictures/art-gallery.webp)

![A duel after an F Summon](docs/pictures/unity-board.webp)

[Four rival Fusion payments](https://brandeispatrick.github.io/mythos/rival-payments.mp4) · [Kitchen fuses and attacks in 33 seconds](https://brandeispatrick.github.io/mythos/duel-fusion.mp4) · [The Dragon rematch](https://brandeispatrick.github.io/mythos/duel.mp4) · [Four summons and two attacks in Practice](https://brandeispatrick.github.io/mythos/card-play.mp4) · [Mirror, shields and traps](https://brandeispatrick.github.io/mythos/effects.mp4) · [Preview an attack](docs/pictures/unity-attack.webp) · [Review the fusion materials](docs/pictures/unity-fusion.webp)

| Summon | Emblem | How it works |
|---|---|---|
| F | Circle | Play the fusion spell. Choose an Extra Deck monster, then choose its materials and confirm. |
| S | Diamond | Reach the exact level total. |
| X | Hexagon | Stack the required units beneath your ace. |
| R | Shield | Play a ritual spell and offer the required units. |

![The island run and the selected deck’s adventurer](docs/pictures/wayfarer.png)
![Seven regions and the shrinking safe zone](docs/pictures/last-shore.png)
![Glacendra entering the duel through an F Summon](docs/pictures/f-summon.png)

## Island run

Open **Island** to explore seven regions and seven outlying landmarks. Drag at the lower left to steer. The thumbstick fades when you stop and stays hidden when you use WASD or the arrow keys. Tap [**?**](docs/pictures/story-help.webp) or press **H** to see what the icons mean. Tap the scenery or press Escape to close the labels. You can also follow a route by choosing a name under **Map**. Tap a [rival emblem](docs/pictures/story-rival.webp) to identify a rival without changing your route. To choose that opponent at the duel station, use the arrows beside the name. The safe circle shrinks each day. Defeat the last rival to win.

Watch the blue ring and tomorrow’s broken gold line. The map warns you before a risky trip. If the tide catches you outside, tap **Return to safety** to start walking back. The countdown keeps running.

For a short detour, choose **Fairground** on the map. Tap the ticket on the left, then **Find baker**. Show your ticket at the bakery beside the duel station. The crossed swords on the right start a fight. You can take a closer look at regional souvenirs with **Zoom** and **Look again**. Keep an eye on the tide while you explore.

Try **Map → Duel station** during the first three days. Follow the path to Neon City, choose a rival and watch the platform open on Market Street. You can also challenge a nearby rival anywhere on the island. The landscape stays in view during the fight. Island runs and quick duels save separately on the device.

**Save & exit** keeps the run. To start over, choose **Abandon run** on the island or from **Menu** during an island duel. Confirming erases only the current island run. **Keep run** takes you back.

![The two duelists on Market Street](docs/pictures/market-duel.webp)

[Touch and keyboard movement](https://brandeispatrick.github.io/mythos/steering.mp4) · [Take a ticket to the bakery](https://brandeispatrick.github.io/mythos/ticket.mp4) · [Walk to Market Street](https://brandeispatrick.github.io/mythos/market-street.mp4) · [Read the player and rendering reviews](docs/qa/PLAYER-SESSIONS.md)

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
| [`unity/`](unity) | Unity 6 project, C# duel engine, island, builds and tests |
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
