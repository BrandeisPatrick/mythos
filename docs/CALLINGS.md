# Calling the ace: four ideas for 23 decks

Every deck now lives for one great monster, and there are only four ways to bring it. Fusion: a card turns named monsters into one. Ritual: a card and an offering. Stack: equal ones lie down under the great one and are its fuel. Sum: a leader and others add up exactly. Each deck has its own word and picture, and the call takes the place of the deck's old rule. The great ones wait open beside the deck and can come from your second turn. I played the numbers in 4,554 computer duels on a test copy: every deck won between 43 and 58 percent. No person has played it, and nothing is built into the game yet.

Decided 26 December. This is the plan to build from: take out what is built (its rule then stands in PLAY.md and STORIES.md), delete the file when it is empty. All numbers come from the computer playing itself on a test copy; no person has played it.

## The four words

- Fusion. A card makes named ones into one. Violet #8a5cf0; sign: two dots that run into one rising arrow (built, 'fuse').
- Ritual. A card and an offering. Crimson #a8244e; sign: a ring of marks with one point rising from its middle, as many marks as the deck asks for.
- Stack. Equal ones lie down under the great one and are its fuel. Orange #e0601a; sign: two equal thin bars under one thick bar.
- Sum. One leads, the others follow, their levels add up exactly. Light blue #6cc4f5; sign: a row of dots, the first larger and raised.

## Rules for all

- ONE LINE FOR THE WHOLE GAME: the small ones you summon, the ace you call. STYLES.X.call is 'fusion', 'ritual', 'stack' or 'sum'; CALL[way] = { who, from, run } as built for fusion. Duel.recipe() stays the only place that says what is there, what is missing and whether it can be done.
- WHERE THE ACE WAITS: in all 23 decks open beside the deck (side.extra). The 19 new decks have two copies, and only one ace of a side may stand (or fly) at a time. A fallen ace goes to the graveyard. Sent back to hand or deck, it goes beside the deck again (stow), and its fuel goes to the graveyard.
- FIRST TURN: no ace before your own second turn (turn > 2). Until then it lies face-down beside the deck and turns over when that turn begins. In the fusion decks this holds only for Clubossus, Nodurath, Ashkarion, Glacendra and Aurorin; smaller dishes, knots and masks are free at once.
- WHEN: only in your own turn, before or after battle, as often as you can pay. It is not the summon of the turn. Called after the first attack of the turn, the ace fights only next turn (late); only Torquebull attacks at once. Not while The Stopped Hour bars you.
- ORDER: the price is paid first, then the ace stands face-up in attack on the place of the first one paid (for Sum: of the leader). If nobody leaves the table (Myth, Egypt, a gear from the hand) a free place is needed; without one the card is dark and says so.
- ANSWERS: the ace is answered like any summon (Maw of the Deep, Curtain of Dusk). Severed Word can stop only cards, so only Fusion and Ritual: the card is lost, nothing is paid. Kondorath, who comes down at the start of a turn, cannot be answered.
- WHO PAYS: own monsters on the table, face-up or face-down, also those that have already attacked. An ace never pays. Ink creatures pay only for Folianix. The program picks those that have attacked first, then the weakest; a tap on another changes the choice.
- WHAT GLOWS: nothing until the price is complete. Then the pieces and the ace glow in the colour of the idea, and one tap on the ace (or the card) calls.
- NO TRIBUTES in the 19 decks: Duel.cost() returns 0 there and the coin leaves their cards. The five other monsters are all small, the fifth simply the strongest. Dragon and Topology keep their tributes.
- LEVELS are shown only in the five Sum decks: as dots on the card and on the front edge of the zone. Stack and Ritual count monsters: one, two, three.
- RITUAL: a card (kind 'make', three copies, one in the first hand) with exactly one kind of offering per deck, never from the hand. If the price is not complete the card cannot be played.
- STACK: no card. The paid ones become m.parts of the ace. They are no monsters and cannot be hit. Once a turn, besides attacking, one is spent for his power and goes to the graveyard (Fish: back to the table). Without fuel he fights on without his power. If he leaves, the rest goes to the graveyard (Fish: they swim free in defence). Turned face-down he keeps the fuel but cannot use it. Revived from the graveyard he has none.
- SUM: no card. One leader, the others follow; the levels must add up exactly, never more. All paid ones go to the graveyard. A second leader may follow only in Shadow. In Clockwork the sum is gathered over several turns in side.count.
- THE POWER CARD ('way') leaves the 19 decks together with its rule. Its object (the relic) stands beside the deck from the first second, is what one taps, and plays its 'work' clip when the ace is called. The four fusion decks keep their power card for now.
- TEXT: the other monsters of the 19 decks have no text, except the teachers (a pupil comes) and three yokai (Chochinra, Sarakappa, Shizuren). The ace has one power, the deck one signature card.
- DECK: 32 cards. Ritual: 15 monsters (5 x 3), call card 3, signature 3, 11 common; Magician 12 monsters, 3, 3, 14. Stack and Sum: 15 monsters, signature 3, 14 common. The two aces lie beside it and do not count.
- FIRST HAND: a small monster for everybody (Sports: always Holdfast; Undead: always a teacher), and the call card in Fusion and Ritual decks.

## The decks

### Kitchen: Cook (fusion)

**Cook bread, meat and cheese from hand or table into a dish, and a dish into a bigger one.**

- Price: As built. House Burger = bun + patty. Cheeseburger = bun + patty + cheddar. Clubossus = bun + 2 patties + 2 cheddars. From hand or table; a smaller dish counts as its ingredients.
- Ace: clubossus, level 8, 3500/3100. When he comes, all cards behind the rival's monsters are destroyed (as built). Not before the second turn.
- A duel: Turn 1: bun and patty to House Burger. Turn 2: Order Up! brings what is missing. Turn 3: cheddar makes the Cheeseburger, two more ingredients make Clubossus. Clubossus had come by own turn 2/3/4 in 23/27/32 % of duels, ever 39 %. Won 53 %.
- Old rule: Stays as built: the power card takes a dish apart once a turn.
- Cards: Cook x3 (built). Order Up! x3: Three cards you still lack for a dish come from your deck to your hand. Common as built. Numbers 100 ATK up: bun 900/2000, cheddar 1700/1200, patty 1900/1100, burger 2500/2000, cheeseburger 3200/2600.
- What one sees: Built: ingredients fly up and fall as layers onto each other. The layers are the count.
- Differs: The only deck that climbs through smaller dishes, each useful by itself.

### Topology: Tie (fusion)

**Tie two or more dragons into one: their loops add up, and seven make the Great Knot.**

- Price: As built. Any dragons from hand or table whose loops add up to a dragon that waits: Torulon 1, Catenyx 2, Trefyrn 3, Tetranyx 4, Pentavyrn 5, Nodurath 7.
- Ace: nodurath, level 8, 3600/3000, power as built. Not before the second turn.
- A duel: Turn 1: Torulon. Turn 2: Catenyx from the hand, tied to Trefyrn. Turn 3: with a Torulon to Tetranyx. Turn 4: with Trefyrn to Nodurath. The computer ties too early: Nodurath came in only 6 % of duels. A tester measured 38 % when it waits for seven. Won 43 %.
- Old rule: Stays as built: the power card unties a knot.
- Cards: Tie x3 and the signature x3 as built. Common as built. Numbers 100 ATK up: torulon 1700/1600, catenyx 2000/1500, trefyrn 2200/1800, tetranyx 2700/2200, pentavyrn 3400/2700.
- What one sees: Built: two dragons fly round one another, one longer dragon flies on. The loops of the body are the count.
- Differs: No fixed list: any two that fit, and it can be untied again.

### Dragon: Bond (fusion)

**A rider and their own dragon become one; if it falls in battle, the rider still stands.**

- Price: As built. Dravenna + Cindermaw = Ashkarion. Rimelda + Frostvane = Glacendra. Each from hand or table.
- Ace: ashkarion, level 8, 3200/2500, and glacendra, level 8, 3000/2700, powers as built. Neither before the second turn.
- A duel: Turn 1: Dravenna. Turn 2: Call of the Elder Wyrm or the hand brings Cindermaw; Bond: Ashkarion. One of the two had come by own turn 2/3/4 in 66/76/81 % of duels, ever 85 %. Won 48 %.
- Old rule: Stays as built: a dragon beside its rider needs no tribute.
- Cards: Bond x3. Call of the Elder Wyrm x3: The dragon of your rider comes from your deck to his side. Common as built. Numbers 100 ATK up: dravenna 1700/1300, rimelda 1800/1400, frostvane 2300/2000, cindermaw 2800/2400.
- What one sees: As built: rider and dragon become the dragon rider.
- Differs: Two fixed pairs, two aces, and the rider survives.

### Hero: Quick Change (fusion)

**Your one hero changes into another form; when the form falls in battle, the hero still stands.**

- Price: As built. Masquerin on the table (or in a form) + the card. The form is chosen.
- Ace: aurorin, level 8, 2700/2400, power as built. Not before the second turn; the other four forms are free at once.
- A duel: Turn 1: Masquerin, Quick Change to Murarin. Turn 2: Quick Change to Aurorin. Aurorin had come by own turn 2/3/4 in 42/48/51 % of duels, ever 59 %. Won 47 %.
- Old rule: Stays as built: without a change in hand the hero draws one instead of the top card.
- Cards: Quick Change x3 (button: Change). Last Stand x3 as built. Common as built. Numbers 300 ATK up: masquerin 1900/1300, galerin 2000/1500, cinderin 2200/1600, murarin 2100/2700, lancerin 2600/1700.
- What one sees: As built: he takes a mask from the air and the cloak folds into the new shape.
- Differs: One monster only; the question is which form, not which pieces.

### Magician: Write (ritual)

**Every spell spills an ink creature; Write turns two of them into Folianix, the great book.**

- Price: Two ink creatures (Blottle, level 1, 500/500, servants) from your table. Write itself spills none. Traps spill none, as today.
- Ace: folianix, level 8, 2800/2300. Once a turn, give up an ink creature: draw a card (effect 'main draw 1 give 2').
- A duel: Turn 1: Quartowl and one spell: one Blottle. Turn 2: Falling Constellation, then Write: Folianix. He had come by own turn 2/3/4 in 75/85/90 % of duels, ever 96 %. Won 58 % with 2900/2400, therefore 100 less now.
- Old rule: Spilled Ink melts into the call: the ink is the offering. No power card any more.
- Cards: Write x3: Two of your ink creatures become Folianix. Falling Constellation x3, new text: Two ink creatures rise at your side (one by the card, one by its spill). Common: field 2, burn 2, draw 2, mend 2, gale, mirror, dusk, equip, bolt, revive. Small, all x3: arcanthe L4 1900/2100, snaptome L4 1800/1500, markadder L4 1700/1000, quartowl L3 900/1800.
- What one sees: The two creatures melt to ink and run across the table to the inkwell; Folianix opens out of the spot with 'summon'. 1.6 s. The offering are the creatures themselves.
- Differs: The only offering that is made by playing cards, not by monsters you summon.

### Egypt: Unseal (ritual)

**When two of your insects have fallen, break the seal: the pharaoh Khepharon rises from the tomb.**

- Price: Two monsters (not Khepharon) from your own graveyard; they are shuffled into your deck. The weakest first, a tap changes it. Needs a free place.
- Ace: khepharon, level 8, 2700/2200. What he destroys in battle, in attack or defence, is wrapped and its place is blocked, three at most (wrap() as built, only for him).
- A duel: Turn 1: Akridos. Turn 2: Mantepher; one falls. Turn 3: The Weighing or a fight lets the second fall; Unseal: Khepharon. He had come by own turn 2/3/4 in 9/57/82 % of duels, ever 92 %. Won 49 %.
- Old rule: Sleeper's Curse moves from all insects to the pharaoh alone. The 200 ATK for each mummy go.
- Cards: Unseal x3: Two of your fallen insects go back into the deck, and Khepharon rises. The Weighing x3 as today: The strongest face-up monster on each side is destroyed; a side without one loses 1000 life. Common: field 2, draw 2, revive 2, pit, mirror, burn, equip, bolt. Small, all L4 x3: papyrath 1800/1900, mantepher 1600/1400, akridos 1500/1200, selkarth 1400/1500, khepsol 1200/2000.
- What one sees: The two cards fly out of the mouth of the graveyard onto the deck, the relic opens its lid, he stands with 'summon'. 1.8 s. The graveyard itself glows as soon as two lie there; mummies stand in linen as today.
- Differs: Losing monsters is the way to the ace; nothing on the table is given.

### Myth: Sunrise (ritual)

**Two of your statues become columns, and between them rises Heliantheon, who cannot fall in battle while one stands.**

- Price: Two statues of your table, open or set, best defence first. They stay: turned open to defence, marked column. A column cannot attack or turn. Needs a free place.
- Ace: heliantheon, level 8, 2600/2900. While a column stands he cannot be destroyed in battle; life is lost as usual, spells and traps can destroy him. When he is gone the columns are statues again as your next turn begins.
- A duel: Turn 1: Amphorax set. Turn 2: Strixaspis, Sunrise: Heliantheon between them. He had come by own turn 2/3/4 in 69/80/87 % of duels, ever 90 %. Won 48 %.
- Old rule: Waking Marble is replaced: the stones no longer wake, they carry.
- Cards: Sunrise x3: Two of your statues become columns, and Heliantheon rises. First Light x3, new text: Two of your fallen statues stand again in defence. Common: field 2, equip 2, draw 2, mirror, pit, smite, bolt, mend. Small, all L4 x3: stylodrax 1800/2300, trileon 1700/1800, aurippos 1600/1400, amphorax 1400/2200, strixaspis 1400/1700.
- What one sees: Both statues play 'defend' and hold still, a band of gold light joins them, he rises with 'summon'. 1.6 s. The columns are the statues themselves; the band stays while he is protected.
- Differs: The offering stays on the table and is his wall; the rival must break the columns first.

### Norse: Wake (ritual)

**Give two beasts to wake the dragon ship Drakhavn; after losing 4000 life, one is enough.**

- Price: Two beasts of your table, open or set. One, if you have 4000 life or less.
- Ace: drakhavn, level 8, 3000/2700. Once a turn, pay 1000 life: a face-up rival monster with 2400 ATK or less is destroyed ('main kill 2400 life 1000', as built).
- A duel: Turn 1: Skaldvegg. Turn 2: Hrafnor, Wake if both still stand. Turn 3 or 4: with 4000 life or less Vargrim alone is enough. He had come by own turn 2/3/4 in 30/49/66 % of duels, ever 87 %. Won 50 %.
- Old rule: Blood of Winter melts into the price: lost life makes the call cheaper, no longer every beast stronger.
- Cards: Wake x3: Two of your beasts wake Drakhavn; with 4000 life or less, one. The Long Winter x3 as today: All monsters on the field are destroyed, also your own. Common: draw 3, field 2, burn 2, bolt, hush, mend, equip. Small, all L4 x3: verdorm 2000/1800, hrafnor 1800/1000, vargrim 1800/1300, skvaldur 1400/1700, skaldvegg 1200/2000.
- What one sees: The beasts turn to cold breath that runs into the rune stone, the ship breaks out of the ground with 'summon'. 1.8 s. One rune of the stone lights for each 1000 life lost; at the fourth, one of the two marks on the card goes out.
- Differs: The worse you stand, the cheaper it gets; the only ace that is paid for with life.

### Garden: Bloom (ritual)

**A plant that has stood since your last turn is in bloom: give it up for Sylvagrand, which keeps growing.**

- Price: Exactly one plant of your table, open or set, that already stood there when your turn began (m.leaf = 1).
- Ace: sylvagrand, level 8, 2600/2800. Gains 300 ATK each time your turn begins ('turn grow 300').
- A duel: Turn 1: Girasolde set. Turn 2: it is in bloom, Bloom: Sylvagrand, then Nepelikar as the summon of the turn. It had come by own turn 2/3/4 in 79/86/90 % of duels, ever 91 %. Won 46 %.
- Old rule: Deep Roots is reduced to bloom (yes or no) for the small ones and to growth for Sylvagrand. Seeds go.
- Cards: Bloom x3: One of your plants in bloom becomes Sylvagrand. Crimson Harvest x3, new text: Your strongest fallen plant grows back in defence, already in bloom. Common: field 2, mend 2, pit 2, mirror 2, draw 2, gale. Small, all L4 x3: verdantis 1900/2000, nepelikar 1800/1700, amanitor 1700/1300, snaptrix 1600/2100, girasolde 1500/1700.
- What one sees: The flower on the plant opens wide, roots run from it, Sylvagrand breaks through the ground with 'summon'. 1.6 s. A plant in bloom carries an open flower at its feet, for a set one it lies on the card.
- Differs: Needs only one, but that one must survive the rival's turn.

### Dino: Feeding Time (ritual)

**One of your dinosaurs eats a fallen rival monster and grows into the great Regnath.**

- Price: One dinosaur of your table, open or set, and one monster from the rival's graveyard (no ace, no fused one, the weakest first). The eaten one goes under the rival's deck.
- Ace: regnath, level 8, 3000/1600. Gains 500 ATK for each monster he destroys in battle ('win grow 500').
- A duel: Turn 1: Stegorin set. Turn 2: Pipraptor beats a small one, Feeding Time after battle: Regnath, who fights from turn 3. He had come by own turn 2/3/4 in 62/79/85 % of duels, ever 87 %. Won 54 %.
- Old rule: Law of the Valley melts into the call: winning a fight still feeds the young one, but it grows straight into Regnath.
- Cards: Feeding Time x3: One of your dinosaurs eats a fallen rival monster and becomes Regnath. Primal Fury x3 as today: One of your monsters may attack twice this turn. Common: field 3, revive 2, smite, bolt, pit, mirror, draw, equip. Small, all L4 x3: tricerion 1900/2000, pipraptor 1800/900, domelet 1700/1400, ankylord 1300/2100, stegorin 1200/2000.
- What one sees: The fallen card flies out of the rival's graveyard into the jaws ('attack' clip), the dinosaur grows by a third and dissolves into Regnath's 'summon'. 1.9 s. The rival's graveyard glows as soon as food lies in it.
- Differs: The only deck that needs something of the rival's: first a won fight, then the meal.

### Fish: Swallow (stack)

**The giant shark Megalorn swallows two small sharks; each turn he can spit one out to hunt beside him.**

- Price: Two small sharks of your table, open or set. They lie in his belly.
- Ace: megalorn, level 8, 2500/2200. Once a turn he spits a shark out: it stands beside him in attack and may attack next turn; needs a free place. If he leaves the table, the rest swim free in defence.
- A duel: Turn 1: Rhincora. Turn 2: Serrath, Swallow: Megalorn. Turn 3: he spits Rhincora out. He had come by own turn 2/3/4 in 53/68/74 % of duels, ever 82 %. Won 45 %.
- Old rule: Endless Tide is the call: swallowed sharks are fuel, no longer 500 ATK each.
- Cards: Drowning Current x3, weaker: A face-up rival monster with 2000 ATK or less returns to the hand. Without the limit the deck won about 70 %. Common: field 2, bolt 2, draw 2, equip 2, mirror 2, pit 2, dusk, revive. Small, all L4 x3: rhincora 1700/1900, carcharion 1600/1000, serrath 1500/1000, malleor 1400/1300, gobrilith 1200/1500.
- What one sees: Two fins circle, Megalorn comes up from below with 'summon' and both are gone. 1.7 s. One fin circles his feet for each shark inside (token kind Fish, built).
- Differs: The fuel comes back alive; killing him gives two sharks back.

### Candy: Layer Cake (stack)

**Two cakes become the castle Marchipane; each turn another cake on top makes it stronger.**

- Price: Two small cakes of your table, open or set. They become its first two tiers.
- Ace: torteron (Marchipane), level 7, 1900/1900 and 300/300 for each tier, so 2500/2500 when it comes. Once a turn a small cake from your hand goes on top, five tiers at most. A lost battle costs only the top tier; without tiers it falls.
- A duel: Turn 1: Crostaceus set. Turn 2: Slicerath, Layer Cake: 2500/2500. Turn 3: Cupalier from the hand on top: 2800/2800. It had come by own turn 2/3/4 in 59/74/83 % of duels, ever 88 %. Won 50 %.
- Old rule: Tier upon Tier is the call and Marchipane's power; no other cake carries tiers.
- Cards: Melting Crown x3 as today: All rival monsters lose 300 ATK and DEF. Common: field 2, equip 2, dusk 2, draw 2, mirror 2, pit 2, gale, revive. Small, all L4 x3: slicerath 1800/1600, krullor 1700/1200, crostaceus 1500/1900, cupalier 1400/1800, macarella 1300/1800.
- What one sees: Both cakes jump up and land as tiers, the icing runs down, the castle stands with 'summon'. 1.7 s. The tiers stand as small cakes at its feet (token kind Candy, built).
- Differs: The only stack that is refilled; its fuel is armour, not a shot.

### Tech: Snap (stack)

**Each turn a machine from your hand snaps onto one on the table; three together become the dragon Axivorn.**

- Price: Once a turn one machine from the hand onto an open one that stands. The two become a cluster without extra ATK. With the third the cluster is Axivorn at once; all three are his parts.
- Ace: polarion (Axivorn), level 8, 2800/2600. Once a turn he throws off a part: a rival monster goes back to the hand ('main return 0 part 1').
- A duel: Turn 1: Fluxara. Turn 2: Medusync snaps on, Core Salvage adds a third: Axivorn. Without it: turn 3. He had come by own turn 2/3/4 in 38/50/54 % of duels, ever 58 %. Won 46 %.
- Old rule: Iron Ascent is the call: three parts instead of four, and a part no longer adds ATK.
- Cards: Core Salvage x3, new text: A machine from your graveyard or deck snaps onto one of yours. Common: field 2, revive 2, draw 2, mirror 2, deny, hush, dusk, burn, smite, pit. Small, all L4 x3: fluxara 2100/1900, lodegar 1800/1200, solenake 1700/1300, coilopter 1700/1700, medusync 1400/1900.
- What one sees: The part turns to its pole and clicks on (built); at the third the machine shivers and unfolds as Axivorn with 'summon'. 1.5 s. The parts hang on the machine and later hover round him.
- Differs: Built on one single body, mostly from the hand; if it falls, all is lost.

### Arcade: Match Three (stack)

**Three small monsters, one may come from your hand, become three cubes under the boss Draxelor.**

- Price: Three small monsters: at least two of your table, open or set, and at most one from the hand.
- Ace: draxelor, level 8, 2900/2300. Once a turn he spends a cube: this turn he may attack twice ('main twice 0 part 1').
- A duel: Turn 1: Tesserax. Turn 2: Insert Coin brings Gelbit, Pinxel from the hand: Draxelor. He had come by own turn 2/3/4 in 67/77/81 % of duels, ever 88 %. Without the one from the hand it was about half. Won 55 %.
- Old rule: Level Up is replaced: cubes are no longer levels but the fuel of the boss.
- Cards: Insert Coin x3 (in place of Secret Level): A small monster from your deck comes to your side, ready to attack. Common: field 2, mirror 2, dusk 2, draw 2, equip 2, gale, burn, bolt, pit. Small, all L4 x3: voxalier 1800/1700, pinxel 1700/1200, rotorix 1600/1400, tesserax 1300/1700, gelbit 1300/1700.
- What one sees: The three burst into cubes that line up, blink twice and build Draxelor in hard steps with 'summon'. 1.6 s. Three gold cubes stand at his feet (token kind Pixel, built).
- Differs: Three at once, the dearest price, for an ace that strikes twice.

### Puppet: Curtain Up (stack)

**Two puppets lift the curtain for Maestrigon; each turn he cuts a string, and a rival monster strikes its own side.**

- Price: Two puppets of your table, open or set. They hang on his strings.
- Ace: maestrigon, level 8, 2700/2500. Once a turn he cuts a string: a face-up rival monster strikes the strongest other one on its side or, alone there, its own player ('main feud 0 part 1').
- A duel: Turn 1: Matronyx set. Turn 2: Umbrelace, Curtain Up: Maestrigon cuts the first string at once. He had come by own turn 2/3/4 in 55/67/72 % of duels, ever 78 %. Won 51 %.
- Old rule: Pulled Strings moves from all puppets to Maestrigon and costs a string each time.
- Cards: The Show Goes On x3 as today: A face-up rival monster strikes the strongest other one on its side or, alone there, its own player. If set, you may open it when a rival monster attacks. Common: field 2, equip 2, mirror 2, bolt 2, pit 2, draw 2, deny, dusk. Small, all L4 x3: kernelith 1800/2300, umbrelace 1600/1600, springald 1500/1500, gantodile 1400/1600, matronyx 1100/2100.
- What one sees: Strings pull both puppets up out of the light, the curtain relic opens, Maestrigon is let down with 'summon'. 1.8 s. The two hang small on strings beside him (new token kind Puppet).
- Differs: The only ace that lets the rival's monsters do the fighting.

### Trooper: All Aboard (stack)

**As long as one soldier stands, another lands each turn; three climb into the tank Bastigon.**

- Price: Three soldiers of your table, open or set. As your turn begins and one of yours stands, the strongest small one from your deck lands in defence, not while Bastigon stands.
- Ace: bastigon, level 8, 2500/2700. Once a turn he spends a soldier as a shot: a face-up rival monster is destroyed ('main kill 9999 part 1'). He may attack as well.
- A duel: Turn 1: Salvard set. Turn 2: Meteorn lands, Vexillor is summoned, All Aboard: Bastigon. He had come by own turn 2/3/4 in 38/53/63 % of duels, ever 79 %. Won 50 %.
- Old rule: Hold the Line is the way to three; the strike from orbit at the third landing becomes the tank's three shots.
- Cards: Fire from Orbit x3 as today: Give up one of your monsters; your rival's two strongest face-up monsters are destroyed. Common: field 2, equip 2, pit 2, deny 2, draw 2, gale, revive, smite, mirror. Small, all L4 x3: meteorn 1600/1700, arcwright 1300/1400, vexillor 1200/1500, skirrow 1000/1200, salvard 900/1800.
- What one sees: They salute and run into the light, the tank drops from above with 'summon'. 1.8 s. Three lamps burn at his feet, one goes out with each shot (new token kind Trooper).
- Differs: The soldiers come by themselves; the task is to keep one alive.

### Undead: Roll Call (stack)

**Every teacher brings a pupil; when three pupils stand in line, the headmistress Obsequia takes them in.**

- Price: Three pupils (level 1) of your table. Each time you summon a teacher (level 4), a pupil comes from your hand, else from your deck, in defence.
- Ace: obsequia, level 8, 2900/2600. Once a turn she sends a pupil home: a face-up rival monster with 2000 ATK or less is destroyed ('main kill 2000 part 1').
- A duel: Turn 1: Foliander brings Taperling. Turn 2: Umbrisse brings Hushby, Raise the Yard brings a third: Roll Call: Obsequia. She had come by own turn 2/3/4 in 44/55/63 % of duels, ever 74 %. Won 52 %.
- Old rule: Night Class stays as it was told, but the three pupils now go under her instead of only being there. Pupils are real cards, no servants.
- Cards: Raise the Yard x3, new text: Two pupils rise in defence from your graveyard or deck. Common: mend 2, mirror 2, burn 2, draw 2, hush, bolt, gale, field, pit, equip. Small, all x3: catafalco L4 1800/1900, umbrisse L4 1800/1200, foliander L4 1700/1900, taperling L1 300/600, hushby L1 500/300.
- What one sees: The bell relic rings, the pupils line up and fade into her cloak, she steps forward with 'summon'. 1.8 s. The pupils stand small in line beside her, one leaves with each use (new token kind Undead).
- Differs: Only the pupils pay, the teachers stay and fight on.

### Bird: Take Off (stack)

**Two birds fly up together; when your next turn begins, they come down as the condor Kondorath.**

- Price: Two birds of your table, open or set, from your second turn on. They are in the sky (side.sky) until your next turn begins; nobody can reach them and they guard nobody. Then he lands on the place of the first, else on the next free one, else he waits. Only one take-off at a time.
- Ace: kondorath, level 8, 2500/2100. He may attack in the turn he lands. Each of the two birds can lift him once, also after his attack: out of reach until your next turn begins.
- A duel: Turn 1: Balaenor set. Turn 2: Alcyrix, Take Off. Turn 3: Kondorath lands and attacks, then rises again. He had come by own turn 2/3/4 in 0/46/65 % of duels, ever 84 %. Won 50 %.
- Old rule: Above the Storm is the call: only this take-off and Kondorath fly, and landing adds no ATK.
- Cards: Feather Storm x3 as today: All face-up rival monsters turn to defence; your rival cannot attack next turn. It covers the turn in the air. Common: field 2, equip 2, mirror 2, dusk 2, draw 2, pit 2, gale, smite. Small, all L4 x3: pavorion 1700/1900, rondivane 1500/1200, alcyrix 1300/1400, balaenor 1100/2000, tytonelle 900/2000.
- What one sees: Both rise and circle over the table (built, circling); at the next turn they cross and Kondorath comes down talons first with 'summon'. 1.2 s and 1.4 s. Two small birds circle over him, one leaves with each flight (new token kind Bird).
- Differs: The only call that takes a turn: strong, but you stand open for one.

### Clockwork: Wind Up (sum)

**Once a turn a gear moves the clock by its level; at exactly twelve the tower dragon Campanorex comes.**

- Price: Once a turn one gear from hand or table goes to the graveyard and side.count grows by its level. Past twelve the hand runs on: ten and four is two. At exactly twelve he comes, on the place of the last gear or a free one, and the clock is at nought. Not while he stands or while you are barred.
- Ace: campanorex, level 12, 3100/2700. When he comes the bell strikes: all face-up rival monsters are destroyed ('come bell').
- A duel: Turn 1: Tickit, 3. Turn 2: Cuculore, 7. Turn 3: Tintamar, 12: he comes. Never earlier. He had come by own turn 2/3/4 in 0/37/49 % of duels, ever 69 %. Won 52 %.
- Old rule: Gathering Hour is the call: the hand moves by gears, no longer by every card or loss, and the bell strikes through him.
- Cards: The Stopped Hour x3 as today: Next turn your rival can only set monsters, not summon them face-up. Common: field 3, equip 2, mirror 2, draw 2, gale, revive, dusk, bolt, pit. Small, all x3: pendulux L3 1300/2200, tickit L3 1500/1700, clepsamir L4 1800/1400, cuculore L4 1900/1100, tintamar L5 2000/1500.
- What one sees: The gear flies into the clock, the hand turns with ticks; at twelve everything stops for a blink, the bell strikes, he comes with 'summon'. 0.7 s, at twelve 1.9 s. The hour is read on the clock beside the deck, a tap on a gear shows where the hand would stand.
- Differs: The sum is saved over turns; nothing on the table can be taken from it.

### Starship: Jump In (sum)

**A scout on the table and two ships, together exactly eight, bring in the flagship Dawnkeel.**

- Price: One scout of your table (level 2: Vigilette or Corvantis) and two ships of level 3 (Bombarque, Velocyne, Hangarde), each from hand or table. 2 + 3 + 3 = 8.
- Ace: dawnkeel, level 8, 2700/2400. Once a turn, mark a rival monster: it has 300 less ATK and DEF for each monster on your side, her included, as long as she stands (marked() as built).
- A duel: Turn 1: Corvantis set. Turn 2: Hangarde and Bombarque from the hand jump in: Dawnkeel, Velocyne as the summon of the turn. She had come by own turn 2/3/4 in 55/69/75 % of duels, ever 84 %. Won 49 %.
- Old rule: Locked On is reduced to Dawnkeel's own power.
- Cards: Shields Up x3 as today: None of your monsters can be destroyed until your next turn begins. Common: field 2, mirror 2, pit 2, draw 2, mend 2, smite, gale, equip, dusk. Small, all x3: hangarde L3 1900/1900, velocyne L3 1600/1100, bombarque L3 1500/1100, corvantis L2 1300/1700, vigilette L2 1100/1500.
- What one sees: The scout sends up a beam, two ships drop out of the light beside it, all three draw together into one streak, Dawnkeel slides out with 'summon'. 1.8 s. Levels as dots of light on the zone edge.
- Differs: Most of the price comes straight from the hand; the scout only has to survive.

### Racer: Slipstream (sum)

**A three drives ahead, a four follows: together seven, they become the racer Torquebull, who attacks at once.**

- Price: One leader of level 3 (Kartouche or Driftara) and one follower of level 4 (Quartermane, Monopard or Endurion), both of your table, also if they have already attacked. 3 + 4 = 7.
- Ace: torquebull, level 7, 2900/1800. Attacks at once, also when called during battle. What his attack has more than the defence of a defender is lost as life ('stand pierce', as built).
- A duel: Turn 1: Driftara. Turn 2: Monopard, both attack, Slipstream: Torquebull attacks as the third. He had come by own turn 2/3/4 in 37/53/59 % of duels, ever 69 %. Won 53 %.
- Old rule: First Blood is replaced: no gears and arrows, the speed lies in the call during battle.
- Cards: Overtake x3 as today: One of your monsters may attack past the defenders this turn. Common: field 2, smite 2, draw 2, equip 2, gale, hush, bolt, mirror, pit, dusk. Small, all x3: endurion L4 1900/1700, monopard L4 1800/700, quartermane L4 1700/1100, driftara L3 1500/1300, kartouche L3 1300/1500.
- What one sees: The follower pulls in behind the leader, both race once along your row and melt into one line of light, Torquebull bursts out with 'summon'. 1.4 s. Levels as dots on the zone edge.
- Differs: The only ace that comes in the middle of the battle and strikes in the same breath.

### Sports: Line-Up (sum)

**Your goalkeeper and two players, three and four and four, make eleven: the captain Overtime runs on.**

- Price: The goalkeeper Holdfast (level 3) of your table and two players of level 4 (Quickstep, Hardknock, Kickstar, Skyhook), at most one of them from the hand. 3 + 4 + 4 = 11.
- Ace: overtime, level 11, 3400/3000. When he comes, a player from your deck runs on beside him ('come call 9999').
- A duel: Turn 1: Holdfast set. Turn 2: Hardknock on the table, Quickstep from the hand: Overtime, and Skyhook runs on. He had come by own turn 2/3/4 in 49/62/69 % of duels, ever 76 %. Won 52 %.
- Old rule: Fresh Legs goes. The draft of three stays: it is how this deck draws a card.
- Cards: Substitution x3 (picture of Call the Champion): One of your players changes places with one from your deck, ready to attack: the goalkeeper if he is missing, else another player. Common: field 2, draw 2, mirror 2, equip 2, pit 2, revive, dusk, smite, burn. Small, all x3: holdfast L3 1300/2000, quickstep L4 1800/900, hardknock L4 2000/1200, kickstar L4 2000/1000, skyhook L4 2100/1700.
- What one sees: The three run together, hands in, a clap, Overtime comes out of the tunnel with 'summon'. 1.7 s. Levels as shirt dots on the zone edge; the board beside the deck shows the sum of those that count.
- Differs: The leader is one certain player, who lies in the first hand; the draft finds the rest.

### Shadow: Night Parade (sum)

**The lantern leads two others, all level three: nine in all wake Kohakura, the fox with nine tails.**

- Price: The lantern Chochinra (level 3) and two other small ones (level 3, a second Chochinra too) of your table. Face-down ones turn over first, from left to right, and each does its trick; if that ends the duel, stop. 3 + 3 + 3 = 9.
- Ace: kohakura, level 9, 2700/2000. Instead of attacking she may turn face-down in defence ('main hide 0 rest').
- A duel: Turn 1: Chochinra set. Turn 2: Moonless Arrival sets Shizuren, Sarakappa is set as the summon: Night Parade, three tricks and Kohakura. She had come by own turn 2/3/4 in 46/58/65 % of duels, ever 79 %. Won 48 %.
- Old rule: Night Parade is the call: the chain happens once, when the lantern leads. When one is turned over alone, only its own trick works.
- Cards: Moonless Arrival x3: A small monster from your deck is set face-down on your side, the lantern first if you have none on the table; it may turn over this turn. Tricks when turned over: Chochinra: your rival loses a card from the hand. Shizuren: draw a card. Sarakappa: a face-up rival monster cannot attack next turn. Common: mirror 2, pit 2, equip 2, draw 2, dusk 2, smite, field, gale, burn. Small, all L3 x3: kurohane 1600/1700, origamune 1400/1400, shizuren 1400/1300, sarakappa 1300/1700, chochinra 1000/1900.
- What one sees: The lantern lights up, the others turn one after another in smoke and walk behind it, the smoke becomes the fox with 'summon'; her tails light up. At most 2 s with three tricks. Levels as small flames on the zone edge.
- Differs: Paid for face-down, and the price itself does something on the way.

## Order of building

1. Finish fusion first: merge the built branch (worktree count) into lab, then add the first-turn rule in game/rules.js recipe() for the five great ones and the face-down card in game/world.js pile().
2. Common part in game/rules.js: CALL.ritual, CALL.stack, CALL.sum as { who, from, run }; one price function per deck beside CALL; callable(), call(as), put(), pile(), offer(), lead(); cost() = 0 and buildDeck() for the 19 decks; first hand in the constructor; begin(), stow() and destroy() for fuel, columns and flight. Change one deck at a time by setting STYLES.X.call, so the others play on as today.
3. New moves 'call' and 'wind' in Duel.do(), game/net.js (ACTIONS, cleanAction, raise VERSION) and game/cast.js (SENT). renew() for saved duels: a deck that has changed its way starts anew instead of being repaired.
4. Tests: rewrite what counts 30 or 32 cards or expects a power card, LIFT, gears, levels or seeds. For each deck one test: price missing, price complete, paid, ace falls, ace sent back, called after the first attack, first turn.
5. The look of the four ideas once: viewer/print.js CALLING (colour, word, sign), viewer/icons.css, tools/icons.mjs. Then game/table.js waits(), serve(), parts(), fan(): one screen for all, opened by a tap on the ace or its relic, with a reason on the dark card.
6. Relics beside the deck: game/world.js (the line that calls props.sync from the open power card) and game/props.js sync(); also upright on a phone, where the pile beside the deck is not drawn today (rests(), shown()).
7. Stacks, as spending a part is built already: Fish, Candy, Tech, Arcade, then Puppet, Trooper, Undead, Bird last (alight() lands him). New token kinds in game/tokens.js KIND: Puppet, Trooper, Undead, Bird.
8. Sums: Racer, Sports, Starship, Shadow (reveal() without the old chain), then Clockwork (wind(), clock hand in props.js count). Level dots on the zone edge as one token kind with 'lie'.
9. Rituals: Norse, Garden, Magician, then Myth (columns: destroy, turn, attack), Egypt and Dino (graveyards that glow and give cards: game/graves.js).
10. The computer player: think() must save up for the price (keep the leader, do not spend the pupils, wait for seven loops), reply() must know the new aces. Testers measured up to 50 points more aces from this alone.
11. Movement: game/story.js join() gets one short scene per deck from 'seen', with the clips there are; film each with tools/motion.mjs and look at it.
12. Texts: STYLES, docs/STORIES.md, docs/PLAY.md, deck page and tutorial. Remove the old rules from code and text in the same commit as the new one of that deck.
13. Balance last with tools/balance.mjs, at least 400 duels per deck. Order of the levers: small ones by 100, ace by 100 to 200, signature, price only at the end.

## Open

- What the numbers are: computer against itself with the real rules in a scratch copy, 4,554 duels in the last run, about 400 per deck, so each share can be off by about 5 points. They were tuned over several runs of the same kind. No person has played this.
- Changed after the last run and not measured: Folianix 100 weaker, Tintamar without a tribute, Marchipane and all pictures as described.
- The four fusion decks needed more ATK (100, Hero 300) to keep up with the first-turn rule and the new decks. If they must stay exactly as they are, the other 19 have to come down instead.
- Topology won only 43 % and its Nodurath came in 6 % of duels; the computer has to learn to wait. Clubossus came in 39 %. Both miss the aim that every deck brings its ace.
- Magician was the strongest with 58 % and calls in the second turn in 75 % of duels. If it stays too fast, three ink creatures are the next lever.
- Many decks win hardly ever without their ace (Candy, Fish, Bird, Puppet 0 to 5 %). That fits the wish, but one trap against the ace may decide the duel. To be watched with real players.
- Fish, Candy and Puppet all pay two monsters. They differ by what the fuel does. If players mix them up, Puppet is the one to change.
- The power cards of the four fusion decks (take apart, untie, draw a change, no tribute) are a second rule beside the call. Later they could move onto the monsters themselves.
- Small monsters of the 19 decks lose their single effects. It makes the decks easy to read, but some players may miss them.
- Decided: every ace waits open beside the deck, the ritual ones too. One place is easier to learn.
