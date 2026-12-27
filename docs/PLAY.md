# Play styles: every deck plays as differently as it looks

> The play styles below were the second step. Since then every deck follows its own story: `docs/STORIES.md` has the rules as they are now, `STYLES` in `game/rules.js` their numbers.

The owner: "Get inspired from all yugioh deck and unique deck playstyle and start editing existing deck playstyle." Research and proposal below; this first part is what is decided.

**The rule: one effect, one owner.** An effect that is the heart of a deck belongs to that deck alone. "Counts as two" (21 decks today), "tough" (16), burn, pierce and draw (13 each) disappear from everywhere they are only filler. A simple monster without any effect is fine.

## Order of work (each step tested, balanced, released on its own)
1. **Owners + three new ways:** life payments to Norse, servant payments to Undead, runes to Magician, hiding to Shadow, piercing to Dino; Racer = gears, Egypt = mummies, Fish = tide.
2. **One new kind of moment for three decks** (from the bench: Sports; stacked: Kitchen; given up: Dragon), then the medium changes of Trooper, Clockwork, Candy, Pixel, Puppet, Hero, Myth.
3. **The big pictures:** Garden seeds, Tech docking, Bird take-off, Starship aim, Topology facing.

**Step 1 as built** (the rest of this page is the plan it came from): Racer 400 ATK per gear, Topology 100 per neighbour, Clockwork 800 per notch and no longer piercing. "Tough" belongs to Myth, "counts as two" to Tech, burn to Starship (and one of Egypt), draw to Magician and Kitchen. Changed after trying it: a fish that swims back takes a card from the rival's hand (its own prey was mostly gone by then), Threnold brings a servant (mourning servants fired in 1 of 100 duels), Hero's last form costs a card instead of life.

**Step 2 as built.** New moments: from the bench (Helikar draws, Fairquill stands 600 stronger), stacked (cheese and bacon strengthen the sandwich, the tomato draws; two sandwiches that fall give an ingredient back), given up for a giant (Scorvane and Quarrix feed it), the hero leaves a form (Lancerin draws), withstanding an attack (Tholodon and Strixaspis light a seal; Trileon puts one out to raise a fallen one). Trooper: Vexillor strengthens who drops in, Salvard calls a second one; calling from the deck belongs to Trooper and to Starship's hangar. Clockwork: Pendulux winds another, Chronomarch arrives with two notches, Campanorex strikes twice when fully wound. Pixel: a victory gives a life (Rotorix, Voxalier), Draxelor gives one away, Pinxel leaves one behind; small squares at the ATK number count them. Puppet: whoever is turned loses 500 (Gantodile), two strings a turn (Kernelith), Matronyx takes her slayer along. Candy: Crostaceus glues two.

Tried and taken out: "falls instead of your giant" (happened in 1 of 100 duels), "eats a monster that is stuck" (a stuck one is weakened, so a plain attack does the same), "from the bench: the rival's strongest loses 600" and "last life: 600 more ATK" (hardly ever met). Not built: the sugar lump (needs a figure of its own, and shields the rival), "must attack next turn" and "Quick Change answers an attack" (both act in the rival's turn).

**Step 3 as built.** Garden: a small plant from the deck lies behind as a seed, grows each turn and rises by itself when there is room. Tech: a small machine from the hand docks onto one that stands. Bird: it takes off for free, is out of reach until your next turn and lands again. Starship: a ship rests and takes aim; if the target still stands open when your next turn begins, it is destroyed. The aim stays with the target, not with the ship: when both had to stand, only 36 of 196 aims led to a shot, now 97 of 203. Topology: whoever faces Strophane or Trefyrn cannot attack, which bars a monster in about one rival turn of ten; a braid runs to it, a ring lies round its feet, and its number shows the lock. Its deck has a Hush in place of the drawing spell.

Tried and taken out: Topology's slide to a free place (used in 7 of 100 duels, even on three copies: dull).

**How a deck calls its great ones.** `STYLES.X.call` names the way of the deck; the first of four is `fusion` (Dragon *Bond*, Topology *Tie*, Kitchen *Cook*, Hero *Quick Change*). The card for it is the spell kind `make`: three copies, one always in the first five cards, nothing is called without it. `CALL` in game/rules.js holds one line for each way: `who` could come, `from` which cards (or what is missing), `run` what happens. `duel.calls()` answers it for the table, the computer and the tests alike: a list of { card, of, missing, ok }. The edge, sign and word of a way stand in `CALLING` in viewer/print.js.

**At the table.** Touch the calling spell for the results you can make. If nothing is ready, the missing pieces and the turn limit appear. Touch the waiting pile to see all the choices, including those still out of reach. Touch the name or picture of a missing ingredient to see the card and where to find it. When several recipes are ready, the cards they all use light up together. Touch a result picture to inspect its payment. The named move under the picture pays the shown cost. Changing the selection, reading a card or closing the row spends nothing.

**Two special cases.** Clubossus can take a Golden Bun, two Flame Patties, two Aged Cheddars and one Cook in a single move. Smaller burgers can replace their ingredients. When Clockwork reaches twelve with all five zones full, use a matching gear already on the table to make room. A gear from the hand needs a free place.

**Decks that live for one ace** (`STYLES.X.ace`). All decks but the four with a fusion are built like this: 32 cards, two aces beside the deck, never more than one of them on the table, five small kinds without an effect of their own and without tributes, no power card. `text` in STYLES says how the ace is called, `OFFER` in game/rules.js what it costs (seats, and how many of them may come from the hand). `Duel.offer()` chooses who pays: whoever has attacked, then the hand, then the weakest; `trade()` lets another one pay. An ace comes from its owner's second turn on. For a stack and a sum no card is needed: the move is `{ a: 'call', as, tributes, ids }`, and those who pay stay under the ace as its fuel (`m.parts`) or go to the graveyard. The ace waits face-up from the start. Once it is ready the pile glows. Tap the pile to see who will pay, then tap the named move to call it. A tap on the picture only opens it for reading. The relic of the deck stands at the head of its pile from the first second. How they leave and how it comes: `SCENES` in game/story.js. Every deck has its row in game/aces.test.js.

**Sums** (`CALL.sum`). No card: one leads from the table, the others follow, and their levels add up exactly; all of them go to the graveyard. Levels are shown only in these five decks, as dots on the card and at the zone. Racer 3 + 4, and the ace strikes in the same battle (`quick`). Sports 3 + 4 + 4, the goalkeeper leads, one may come from the hand. Starship 2 + 3 + 3, the scout leads, two may come from the hand. Shadow 3 + 3 + 3 behind the lantern, face-down ones turn over first and do their tricks (`Duel.parade()`). Clockwork saves its sum over turns: `{ a: 'wind', z or id }` once a turn, `side.count` is the hour, past twelve it runs on, at exactly twelve the ace comes.

**The first turn.** No ace comes before its owner's second turn. In the fusion decks this holds for the greatest only (`great` in STYLES: Clubossus, Nodurath, Ashkarion, Glacendra, Aurorin); the computer saves up for Clubossus and Nodurath once a single piece is missing, and in its first turn the hero takes no form but the guard.

**Balance evidence.** In the 26 December computer sample using `node tools/balance.mjs n=70 seed=77`, every deck played 3,080 duels. Overall win rates rounded to 46–54% and the ace came in 66–95%. The two historical outliers reproduced at 110/140 for Trooper over Cake and 101/140 for Sports over Dragon. Fire from Orbit removed Marchipane in 86 duels, Star of Ruin in 41 and Bastigon’s shot in nine. These counts can overlap. Sports brought out Overtime in 108 games and won 92 of those. These results alone do not identify a single cause.

On a different 35,420 ordinary deals, seven pairs exceeded 70% and Dragon and Hero fell below 45% overall. See [the test settings](plans/handoff/BACKLOG.md) before comparing results. The [Island trials](plans/handoff/ISLAND.md) use a separate copy of the rules and different life and field settings. The normal game stays at 8,000 life.

Earlier, Greek won 92% against Kitchen and duels ran to 24 turns behind the statues. Lower defence and a willingness to attack brought that sample to 48% and 14 turns. Check with real players whether one trap against an ace decides too much. Shark, Cake and Puppet pay two monsters. The power cards of the four fusion decks are a second rule beside the call. Later they could move onto the monsters themselves.

**Rituals** (`CALL.ritual`). A card and one kind of offering for each deck: three copies, one in the first hand, and it cannot be played before the offering is complete. `OFFER` in game/rules.js has the seats of the price as for the others, and with it `first` (who is taken first) and `stay` (nobody leaves, so the ace needs a free place); `RITE` does what is special about an offering, without a line there those who pay simply go to the graveyard. Who is to pay goes along with the move: `{ a: 'play', id, as, tributes, ids }`. With the card in the hand a tap on the ace works as in a stack, a tap on the card does too. `game/rites.js` draws what a ritual leaves on the table.

Myth: two statues, open or set, turn to defence and become columns (`m.column`): they cannot attack or turn. While one of them stands Heliantheon cannot fall in battle; life is lost, and cards still reach him. As the turn of their owner begins without him they are statues again.

Garden: whoever stands there as its owner's turn begins is in bloom (`m.leaf`), open or set; one of those is the whole price. Sylvagrand gains 300 ATK as each of its owner's turns begins. The flower at the feet, or on the card, is a token (`KIND.Garden`).

Norse: two beasts, one with 4000 life or less (`STYLES.Norse.n`). The four rune stones before the relic stand in game/rites.js.

Magician: every spell but Write spills an ink creature, always, without a card on the table; two of them are the price (`tokens` in OFFER).

Egypt and Dino take cards out of a graveyard: `yard` in OFFER says whose, `fallen()` makes a seat for one, `unearth()` puts it back under its owner's deck. The graveyard glows as soon as the whole price is there; with the ace shown large a tap on another card in it lets that one pay. Egypt gives two of its own and needs a free place; only Khepharon wraps what he beats. Dino gives a dinosaur of the table and a rival monster that was no ace and not fused.

**The stories as built** (docs/STORIES.md). Dragon: Rimelda and Frostvane become Glacendra, Kaivorn and Shenlao Kaishenar, Dravenna and Cindermaw Ashkarion (`NEEDS` in game/rules.js). The card Bond joins the two, from the table or the hand. Beside his rider a dragon needs no tribute; the signature card calls him from the deck. Whatever brings a dragon rider down, not only a battle, the rider lands on his feet: kept to battles it was seen once in ten duels.

Kitchen: three ingredients, three dishes. The card Cook makes one of them out of what lies on the table and in the hand; all dishes that are possible are on offer. A dish holds its ingredients until it falls. A smaller dish on the table goes into a greater one whole, so cheddar makes a burger a cheeseburger. The power card: once a turn a dish may be taken apart, and all its ingredients are back on the table (who finds no place goes to the hand). The signature card, Order Up!, brings three cards that are still lacking, Cook first if none is held. A computer cooks 2.1 dishes a duel; it keeps its only Cook back while one single piece of a much greater dish is missing and nothing presses.

Topology: loops add up (`LOOPS` in game/rules.js). Torulon and Strophane have one, Catenyx two, Trefyrn three, Tetranyx (the figure eight) four, Pentavyrn (the fivefold knot) five, Nodurath seven. The card Tie joins any number of them, from the table or the hand, when their loops add up exactly; it uses as few as it can. From two loops on each waits beside the deck; Catenyx and Trefyrn are in the deck as well, the three small ones four times each. The power card: once a turn a dragon comes apart into the two again, also a knot of knots. The signature card, Loose Ends, brings two one-loop dragons side by side: without it six duels of ten passed without a tie, with it one of three. Whoever faces Strophane or Trefyrn still cannot attack. Gone: the bonus for neighbours, the extra set monster, the swap of ATK and DEF.

Sports: at the start of the turn three different players of the deck are on offer; the manager takes one instead of drawing, the others go under the deck and come round again. Beside the drawn card it was far too strong (88 %). So the deck finds its spells only in the opening hand and through whatever draws a card. The goalkeeper lies in every first hand (`first` in STYLES), the draft finds the rest.

## Must hold
- At most 20 words per rule, and the sign on the card must say it without the text. No new windows, badges or arrows ("too much guidance").
- A turn stays short; nothing happens in the rival's turn that needs a tap.
- The computer rival plays every new deed sensibly; each new deed gets its own line of value.
- Balance after each step: every deck 45 to 55 %, no pairing beyond 70 : 30 (today nine are).
- Slugs, levels and pictures stay. ATK and DEF may move in small steps for balance.
- Mechanics only: no names or texts of other games.

## 1. Mechanical ideas
* = deck or detail from memory, not from a source. The phone column is my judgement.

| Idea | Decks | Loved / hated | Phone |
|---|---|---|---|
| Flip down and up again | Ghostrick, Empty Jar | tricky / slow | yes |
| Attackers return to hand | Yosenju | hit and run / empty table | yes |
| Attackers swap with deck | Gladiator Beasts | right fighter / needs battle | yes |
| Monsters in spell row | Crystal Beasts | nothing lost / clogs* | yes |
| Own deck as fuel | Lightsworn | explosive / decks out | no, 30 cards |
| Counters, then spent | Six Samurai, Endymion | visible growth / bookkeeping* | one kind |
| Coins, dice | Arcana Force | drama / weak payoff | yes |
| Monsters as equipment | Plunder Patroll | stacking / all in one* | yes |
| The beaten serve you | Vampires, Hecahands | theft / inconsistent | yes |
| Rival's monsters as payment | Lair of Darkness | rude / helpless* | rarely |
| Gifts to rival's field | Kaiju* | solves giants / odd | small ones |
| Away, then back | Floowandereeze | elusive / plays in your turn | own turn only |
| One ace, many forms | Sky Striker | clear star / repetitive* | yes |
| Columns matter | Mekk-Knight | like chess* / hard to read* | one sign |
| Turning positions, forced attacks | Karakuri | control / backfires* | yes |
| Less life, more power | Dinomorphia | high stakes / self-defeat | yes |
| Locking places | Kashtira | power / rival only watches | no |
| Emptying rival's deck | Runick | different win / no battle | no |
| Burn for every action | Trickstar | constant / punishes playing | small doses |
| Growing chains | Chain Burn | payoff / sums* | simplified |
| Other ways to win | Exodia, Final Countdown | story* / little interaction | one deck |
| Destroying your own | Fire King | pays twice / fiddly* | yes |
| Reflected damage | Mikanko | weak beats strong* / sudden kills | no |
| Trap timing | Labrynth | skill / waiting* | few |
| Tokens as fuel | Goat Control | flexible / long games | yes |

## 2. The 23 decks
S / M / L = small, medium, large. "Rule stays" = today's text already fits 20 words.

**Dragon**: One great dragon rules all. Keep: cheap giants. Rule stays. Only here: "Given up for a giant: it gains 600 ATK." "Falls instead of your giant when a card would destroy it." 3D: small dragon burns into the giant. Weak: return to hand. M

**Magician**: Living books burn their runes. Sharpen: counters as fuel. "Every spell leaves a rune: 100 ATK each for your monsters, and the fuel of their powers." Only here: "1 rune: draw." "2 runes: a spell returns from your graveyard." "3 runes: destroy up to 2400 ATK." 3D: runes fly into the book. Weak: early attacks. S–M

**Fish**: Sharks strike, the tide withdraws. Replace: back to hand. "Summon two small fish a turn. Each one that attacked swims back to your hand at turn's end." Only here: "Swims back: a small rival monster goes too." "Second fish this turn: 600 more ATK." 3D: wave drags them off. Weak: empty table. M

**Tech**: Magnets snap machines into one. Replace: docking. "Once a turn, dock a small machine from your hand onto yours: half its ATK is added." Only here: "Docked: pulls the strongest defender into attack." "Throw off a part: destroy up to 2000 ATK." 3D: parts orbit, then snap on. Weak: all in one body. L

**Sports**: Attack, tag out, fresh legs. Keep: the bench. "At turn's end, each attacker swaps with a same-size teammate from the deck, defending with 800 more." Only here: "From the bench: draw." "From the bench: rival's strongest loses 600 ATK." 3D: hand-slap in passing. Weak: walls. M

**Myth**: Hold the temple until dawn. Keep: the only other win (five seals). Rule stays. Only here: "Withstands an attack: lights a seal." "Put out a seal: a fallen defender returns." 3D: seals light one by one. Weak: losing defenders. M

**Undead**: Ghost pupils serve their headmistress. Sharpen: servants as currency. Rule stays. Only here: "Give up a servant: destroy up to 2000 ATK." "Give up a servant: a small fallen one returns." "Servant falls in battle: rival loses 400." 3D: a ghost dissolves into the spell. Weak: piercing. S

**Garden**: Cut it, it grows again. Replace: seeds in the spell row. "When a plant falls in battle, it lies behind as a seed. Two turns later it grows back." Only here: "Sprouts with 500 more ATK." "Summoned: plant a small one from your deck." "Give up a seed: gain 1000 life." 3D: shoot breaks through the card. Weak: cards that clear the back row. L

**Dino**: Nothing stops the great stampede. Keep; becomes the only piercing deck. Rule stays. Only here: "Breaks through: also crushes a card behind." "Boss: attacks every rival monster once." 3D: shockwave to the back row. Weak: traps. M

**Shadow**: Unmask, strike, vanish, strike again. Sharpen: turning over repeatedly. Rule stays. Only here: "Instead of attacking: turns face-down again" (exists; two more should have it). "Turned over: rival loses a hand card." 3D: smoke, only the card remains. Weak: giants. S

**Candy**: Sweet presents that glue you. Sharpen: glue. Rule stays. Only here: "Summoned: a sugar lump with 0 ATK blocks a free rival place." "Glues two monsters." 3D: ribbon opens on the rival's side. Weak: spells. M

**Clockwork**: Wind, wait, strike the hour. Keep: patience. "At turn's end, each monster that rested gains a notch: 600 ATK for its next blow, three at most." Only here: "Turn begins: winds another." "Three notches: strikes twice." 3D: hands race to twelve. Weak: early pressure. M

**Pixel**: Lose, press continue, come back. Keep: lives. Rule stays. Only here: "Victory: one more life." "Last life: 600 more ATK." "Gives a life to another." 3D: falls into blocks, reassembles. Weak: spells. M

**Racer**: Never brake, always another gear. Replace: momentum, the opposite of Clockwork. "Racers start in first gear; each attack shifts up one: 500 ATK per gear, three at most. Resting resets." Only here: "Starts one gear higher." "Third gear: may slip past defenders." 3D: exhaust changes colour per gear. Weak: anything that stops one attack. M

**Topology**: Knotted dragons tie the table. Sharpen: places. "150 more ATK for each neighbour. With only one monster, you may set a small one beside it." Only here: "The monster facing it cannot attack." "Slides to a free place." 3D: necks interlock. Weak: a gap. M

**Trooper**: Another one drops from orbit. Keep: reserves (unique once Fish changes). "When one falls in battle, your deck's strongest small one drops in, in attack. Once a turn." Only here: "Whoever drops in gains 500 ATK." "Fallen: a second one drops, in defence." 3D: drop pod lands. Weak: spells. S–M

**Starship**: Anchored fleet, guns never silent. Keep: broadside; the burn deck. Rule stays. Only here: "Takes aim: destroys that monster next turn if still there." "Instead of attacking: 800 damage." 3D: aiming beam stays for a turn. Weak: losing ships. M

**Bird**: Above walls, out of reach. Keep: flight. Rule stays. Only here: "Takes off: away and untouchable until your next turn." "Returns: carries off a card behind." 3D: only a circling shadow remains. Weak: anything that strikes back. L

**Egypt**: The beaten serve the pharaoh. Replace: mummies. "Once a turn, a monster you destroy in battle rises on your side in defence, half as strong." Only here: "Your mummies keep full strength." "Falls in battle: rival loses 600" (old way). 3D: scarabs wrap the rival's own monster. Weak: walls. M

**Norse**: Bleeding makes the north stronger. Sharpen: only deck paying life. Rule stays. Only here: "Pay 1000: destroy up to 2400 ATK." "Pay 800: attack twice." 3D: frost spreads as life falls. Weak: burn. S

**Puppet**: You dance on my strings. Keep: turning positions. Rule stays. Only here: "Whoever you turn loses 500 ATK." "Rival's strongest must attack next turn." 3D: strings yank it round. Weak: one all-round monster. M

**Hero**: One hero, a new mask. Keep: forms. "While your hero stands and you hold no Quick Change, draw one instead of the top card." Only here: "Leaving this form: draw." "Quick Change may answer an attack." 3D: change in mid-blow. Weak: spells. M

**Kitchen**: Gather, stack, serve bigger sandwiches. Keep: recipes. "Once a turn, swap a hand card for a missing ingredient or recipe." Only here: "Stacked: the sandwich gains 500 ATK." "Stacked: draw." "Sandwich falls: one ingredient returns to hand." 3D: layers drop, then bite. Weak: first turns. M

## 3. Most fun for least work
Items 2, 3, 4 and 6 were tried with the way only, not the new effects.
1. **Give effects owners.** Life payments to Norse, servant payments to Undead, runes to Magician, hiding to Shadow, piercing to Dino. Mostly data; `balance.mjs try=` can test it. Norse trial: 56 to 54%, duels 17 to 14 turns. Shadow: unchanged at 48%.
2. **Racer momentum.** 52 to 55%. My first idea, each further attack stronger, collapsed to 26%: too few racers stand at once (my reading).
3. **Egypt's mummies.** Reuses the servant code. 56 to 59%, so slightly too strong.
4. **Fish tide.** Reuses returning to hand and the extra summon (my trial allowed level 6). 53 to 55%, without new thinking for the computer.
5. **One new kind of moment** for three decks: from the bench, stacked, given up.
6. **Garden seeds.** The most work, but the best picture. 48 to 55% without the drain; 61% with both, so drop the drain.

The other decks are untested guesses.

## 4. Risks
- **Fish** empties its own table and so collects today's extra comeback card. Exclude it.
- **Mummies** must lose their own effects; servants must not become mummies.
- **Magician:** returning a spell only once a turn, or it loops.
- **Garden:** seeds need places the way card and traps also use.
- **Sugar lumps** shield the rival from direct attacks and must not count for his way.
- **Closest pairs:** Fish and Sports, Pixel and Garden. Watch whether players confuse them.
- **Computer:** a power it does not know gets one flat value, so each new deed needs its own line. Hardest: Topology's places, Starship's aim, forced attacks, when to dock.
- **Leave out:** acting in the rival's turn, more column rules, locks, self-milling, reflected damage, day/night. Keep coins for Western and combos for Band; neither is ready.
