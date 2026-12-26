## summary
The rules themselves mostly work, but the table hides them: today our five test players solved about 14 of 18 small tasks, and almost none could say why a monster can do nothing. All three new drafts lifted that to 17 or 18 of 18, so I joined their best proven parts into one design. Your life sits bottom left and the rival's top right with face, heart and number, close to what a Master Duel player expects, and before a blow it shows what would be left. One square button at the right edge ends your turn, changes its shape while the rival plays, and asks once if you would waste an attack; a card that cannot be played now keeps its buttons and says why. The test players were AI agents looking at still pictures and nobody has tested this joined version yet, so it needs a new blind test, best with a few real people on a phone.

## life
All sizes are CSS px at 844x390.

PLACE. Fixed corners, no longer laid on the table floor. Mine: left 10 plus notch, bottom 6. Rival: right 10 plus notch, top 8, mirrored. In the drawing mine leaves the golden card's 3000/2700 readable, which today's plate covers.

PLATE. 42 high, radius 13, ink glass rgb(17 21 42/.8), blur 8, the skin's thin rim. From the outer side: face of the deck's great monster 42x42 (radius 12), full white heart 20, number 28 px Asap 700, tabular figures. No "LP", no bar, no emptying heart (it looked odd at 5200).

RIVAL'S HAND. Card backs 15x21 under his plate (right 12, top 55), one per card. A digit appears only when his plate is tapped.

STATES
- Rest: as above.
- Whose turn: white ring 2.5 px round the face (see turns).
- Low, 2000 or less: plate red (#e2362a to #b81c17), 2 px white edge, broken heart. It stands still.
- Would happen: the plate opens towards the middle in 160 ms and reads "5200 > 2500", the coming number 24 px in coral #ffb3a8; at 0 a broken heart. Shown only while a target is touched, for a direct attack, or while a trap question is open.
- Has happened: one number only, never an arrow. During a blow the plate grows to 52 high and 35 px digits, then returns (times in battle).
- Tapped: a pane above it says "Your life. At 0 you lose." and shows the deck's own rule with its picture, grey while its card is not on the table. Counts appear at both decks and at his hand. Any tap closes it.

UPRIGHT: rival top right, mine directly above the hand at the left. LARGE SCREENS (from 1001x561): plate 58 high, digits 36, same corners.

## turn_button
One place, always: right 12 plus notch, top 161 (vertically centred), 68x68, radius 17, 18 px bold in two lines. The touch area reaches 12 px further on every side. It is never hidden while a card or monster is open.

STATES
1. CAN: clear glass with a bright white rim, "End turn". The rim matters: without one, testers read dark glass as switched off.
2. NOTHING LEFT: white filled, ink letters #151b34, "End turn". Fades over once in 300 ms, no pulse, no glow.
3. ASKS (new, not blind tested): first tap while one of my monsters still has an attack that would cost me nothing. The button turns white and says "End turn?", whole white rings appear under those monsters. A second tap ends the turn. After 3000 ms, or a tap anywhere else, it is back to CAN. With no such attack one tap is enough.
4. RIVAL PLAYS: a flat tab stuck to the edge, right 0, top 161, 64x68, radius 17 on the left side only, rgb(15 20 44/.56), no rim, "Rival's turn" 16 px at 86 % white. Not touchable. Neutral colour: blue read as "me" to the Master Duel player.
5. HE WAITS FOR ME: the same tab, "Rival waits".
6. DUEL OVER: white, "Next rival" or "Rematch".

SAFETY: after every change of word or shape no tap counts for 400 ms, 800 ms at the end of the duel. Tapping End turn while a move is still being shown is remembered as today, but it must pass state 3 too.

WAY BACK is not this button. It is an X of its own beside the moves (see moves), so that a double tap on "cancel" can never end the turn.

UPRIGHT: bottom right directly above the hand. LARGE SCREENS: 84x84, radius 21, 21 px; the tab 80x84.

## moves
GRAMMAR. White filled = the normal next step, at most one in the picture, never on a bad trade. Glass with bright rim = also possible. Dim without rim = cannot, the reason beside it. Whole white ring on the ground = meant or touchable. Broken gold ring = will be given up, and nothing else. Skull = falls. Red pill = attack value, blue pill = defence value.

BUTTON. 58x72 ("Set face-down" 72x72), radius 14, 6 apart. Sign 23, word 14 bold, at the foot a pill 18 high with a small sign and the value 13 px (red #cf4338 with sword, blue #2f62c9 with shield). "Set face-down" stands centred in two lines, 13 px, sign 18. The row comes in 160 ms (6 px rise) and goes in 100 ms. A name alone in a pill is never shown, because it looked like a third button.

X. Every row ends with a glass X, 44x44. It lets go of the card or monster. A tap on the empty table does the same.

HAND CARD. The card rises. The row stands beside it, lower edge about 46 above the screen edge: right of the card, or left of it for cards in the right half of the hand (then X is outermost). If the card has a sentence, a pane stands on the card's other side: name 16 bold, text 15, at most 222 wide, 72 high, three lines.
- Small monster: "Summon" (white, red pill), "Set face-down" (glass, blue pill). ONE whole ring on the place where it will stand. All free places light only while dragging; a tap on any other free place still summons there.
- Spell: "Play" (white) and its sentence.
- Trap: "Set face-down" (white) and its sentence, e.g. "When a rival attacks: destroy the attacker."

MY MONSTER. Whole ring, 3.5 px. Row centred under its number: "Attack" (white, red pill), "Defend" (glass, blue pill), "Power" as one wide pane 280x72 that holds sign, word and sentence, e.g. "Instead of attacking: destroy a monster with 2400 attack or less."

GREAT MONSTER, PRICE. As soon as the card is touched, the cheapest monsters are proposed. Under each a broken gold ring #ffd071 (2.3 px on an ink edge), its number in the same gold, and above the buttons a pane with their faces (30x30, gold edge) and "costs these 2". A tap on another monster of mine swaps it in, a tap on a chosen one takes it out. Then:
- Good trade: "Summon" is white, one tap.
- Bad trade (one of the given has at least the attack of the new one): "Summon" is glass. The first tap turns it white with "Summon?", the second does it, 3000 ms as at End turn (new, not blind tested).
- "Set face-down" costs the same; the same pane stands for both.
- The given faces glide to the graveyard, 420 ms each, 120 ms apart.

HAND AT REST. Cards I can play stand full height with a thin white edge of 1.5 px; the others sit lower and darker without an edge.

UPRIGHT: the row stands centred above the hand, the sentence above the row. LARGE SCREENS: buttons 72x88, word 17, sentence 18.

## battle
NUMBERS AT REST. 19 px bold, white, 4.5 px ink edge. The rival's stand directly over the head of their own monster, mine below mine. Raised: green #8df0b2 with a small triangle up. Lowered: light red with a triangle down. In defence: shield in front. Face-down: "?".
- Can still attack: a small white sword 15 px left of my number, only in my turn. Taken from draft M, where all three testers praised it.
- Done for this turn: no sword, 18 px, grey #a9aebd. It stays grey while the monster is tapped, and also after its power was used.

ATTACK. "Attack" removes the row. Whole white rings under every target; X stands under my monster (44x44). Nobody is chosen for the player. Above each target's number, 15 px coral, stands what would happen:
- it falls: skull, plus "−500" if he loses life
- I would lose life: "you −300"; my monster would fall: skull at my own number
- equal attack: a skull at both
- face-down: only "?"
- nothing happens: nothing is shown
One tap on the target strikes. Body, number and place all count as the target.
- While a finger, mouse or drag rests on a target, his plate shows "5200 > 4700", or mine if I would lose.
- If the blow would cost me life or my monster: the first tap opens that forecast, the second strikes (new, not blind tested).
- My own monsters standing in front of a target turn to 35 % and take no taps while I aim (new, not drawn, not tested).
- Tapping a rival's monster without choosing "Attack" first only explains it, it never strikes. Dragging works as today.

NOBODY IN THE WAY. When I touch my monster, his plate opens at once with "5200 > 2500" and gets a 2.5 px white frame round the whole plate. "Attack" or a tap on his plate strikes at once.

THE BLOW, ms from the hit
- 0-120: "−1600" appears above the blow, 38 px, #ffb3a8 with ink edge, no box
- 120-450: it stands
- 450-850: it glides to the plate and rests beside it at 24 px; the plate grows to 52 high
- 850-1550: the number counts down in hundreds
- 1550-2000: it holds
- 2000-2250: back to rest; "−1600" stays small (16 px) beside the plate until the next move
The next move may start at 850. The same on every camera, also on the Board camera, where no damage number is shown today. Crossing 2000 turns the plate red over 300 ms. No flash, no shaking.

UPRIGHT: the same; the outcome stands above the number. LARGE SCREENS: numbers 26, outcome 20, damage 52.

## cannot
A missing button is not a reason. The buttons stay where they always are, dimmed: rgb(15 20 44/.5), no rim, letters 55 % white, no value pill. After them, before the X, stands a pane 72 high and as wide as its words, with a lock 16 px and at most two lines, 14.5 px bold. For a monster with a power the reason stands inside the wide "Power" pane. Tapping a dimmed button brightens the reason for 200 ms, nothing else.

WORDS
- "One summon a turn: used"
- great monster without enough others: two empty sockets 30x30 and "costs 2 of your monsters". For a dragon, once that deck's rule lies on the table, also "or its rider" with the rider's face
- "No free place"
- "Only face-down this turn"
- "Has attacked this turn"
- "Has used its power"
- "No attack in the first turn"
- "Cannot attack this turn" (held or blocked by the rival; if a rival's monster is the cause, that monster gets a whole ring)
- "Has just arrived" (for Defend)
- "Nobody to destroy"

First turn: "Attack" is visible but dimmed with its reason; today nothing says that attacks are forbidden there.

When some moves are possible and others not, only the impossible ones are dimmed. One reason is shown at a time, the one for the most important button: Summon or Attack before Power before Defend.

UPRIGHT and LARGE SCREENS: the same, sizes as in moves.

## asked
MY TRAP CAN ANSWER. The table sinks a little (24 % darker). The set card turns its face up where it lies, 66x68, white edge 2.5 px. Above it a pane, 170 wide: name and at most four words, "Destroy the attacker." Right of the card, 6 apart: "Pass", then "Use", both 60x72 and both glass, because both have a price. White on "Use" pushed testers to waste the trap (glass on both is new, not blind tested).
- Foot of "Pass": coral heart and "−1600"; if a monster of mine would fall instead, a skull and its number.
- Foot of "Use": skull and "1600", the monster that would fall.
- Whole ring under the attacker. A white line, 3.5 px, runs from it behind the pane to its aim, with an arrowhead that stops 8 px above my plate or before my monster, never on a number.
- My plate: "6700 > 5100". The tab at the right: "Rival waits". No clock.
- Several cards could answer: all of them turn up, a tap on one moves the pane and "Use" to it.

RIVAL'S MONSTER TAPPED. Whole ring under it and a pane 240 wide with a small point towards it: name, one sentence, attack and defence as red and blue pills. No buttons, because nothing can be done. Whoever gains by its effect shows "1600 +200" instead of 1800. Any tap closes it.

UPRIGHT: pane and buttons centred above the hand. LARGE SCREENS: buttons 72x88, text 18.

## turns
Whose turn it is is said in three quiet ways, no banner:
1. A white ring, 2.5 px, round the face on the plate of whoever plays. The other face keeps its colour at 72 % brightness; grey is only for the beaten one.
2. The form of the button: free square in my turn, flat tab at the edge in his.
3. The light on the table: the half of whoever plays at today's strength, the other sunk to a third. Never brighter than today.

CHANGE, ms from the tap
- 0-150: the button is pressed
- 0-400: my half sinks, my hand sinks with it
- 250-800: his half rises
- 250-550: the square becomes the tab; the word changes at 400
- 400: the ring moves to his face
The other way round it is the same, and I can act from 550. The very first turn begins with the same light, so that everybody sees who starts. The face that sweeps in today goes away.

UPRIGHT and LARGE SCREENS: the same times.

## end
No panel. The table stays, darkening softly from the lower edge up to 46 % of the height, over 600 ms.
- "Victory" or "Defeat": Alegreya SC 800, 74 px, white, left 176, top 250.
- Below it one line, 16 px, top 330. Victory: a bar 150x8 and "1 of 23 rivals". Defeat: what ended it, e.g. "Rhincora struck for 2200." or "You had no card left to draw."
- The beaten plate is red with a broken heart and 0, its face grey; the winner keeps the white ring.
- "Next rival" after a victory, "Rematch" after a defeat: white, in the place of the turn button, live after 800 ms, so that a hurried tap on End turn does not start a new duel.
- "Change deck" and "Share": glass, 46 high, 16 px, bottom right 12.
- The menu stays top left with the way home and the log of the duel.
- Against a friend: "Rematch", waiting and new link work as today.

UPRIGHT: the word centred above the hand's place, the white button below it, the two glass ones under that. LARGE SCREENS: the word 120 px, buttons 58 high.

## order
- 1. Reasons. game/table.js: new why(card or zone) taken from what tell() writes today only into the invisible #hint; tell() keeps the dimmed buttons in the row and adds the reason pane and the X. game/quiet.css: .act.off, .word.lock. This cures the tasks failed most often today.
- 2. Taps on bodies. game/table.js: $('mat').onclick asks near(x, y) before it drops the pick, and near() is allowed outside dragging. From reading the code (not tried in the running game): the buttons cover only the floor square, so a tap on a rival's body above it cancels the attack, and most testers aimed at the body.
- 3. Turn button. game/table.js: new button_() called from draw(), still(), decide() and over(); the question in endTurn(); ready_() must pass it too; 400 ms lock. game/quiet.css: #end with its six states; remove the rules that hide #side while something is open and outside my turn.
- 4. Forecast. game/rules.js: new pure forecast(z, target) beside clash(), returning who falls and who loses how much. game/rules.test.js: compare it with clash() over many seeded duels. Decks with chance or hidden effects return 'unknown' and show nothing certain.
- 5. Aiming. game/table.js: goals(), zone(), circle(), tapRival(), call(), place(): outcomes above the numbers, no chosen target, X, second tap when the blow costs me. game/world.js: 35 % for my monsters in front.
- 6. Price of great monsters. game/table.js: handCard(), summon(), tapMine(), flames(). summon() takes the monsters at once today when exactly enough stand there; instead propose the cheapest as gifts() in game/rules.js does, let a tap swap them, ask 'Summon?' on a bad trade. game/world.js: in LOOKS, 'give' becomes #ffd071 and gets a broken ring texture.
- 7. Life plates. index.html (#top, #low), game/table.js: sign(), life(), fixed corners instead of seat_(), new state 'would happen'. game/quiet.css: plates, red state, hand backs under the plate.
- 8. Numbers. game/table.js: zone() adds 'calm' to the used states (it is missing, so a monster stays bright after its power) and draws sword, shield and grey; settle() puts the rival's numbers over his own heads with world.head(1, z). game/quiet.css: .chosen .nums must not brighten a used monster. game/table.css: .nums.
- 9. Loss of life. game/table.js: one travelling number replaces bump(), tally() and blowSign(), on every camera; plate counts down after it arrives. game/table.css: remove the jolt and the red edge flash (.struck, #ouch).
- 10. Trap question. game/table.js: decide(), tell(), backs(), place() and arrow(): card face up where it lies, Pass and Use with their feet, arrowhead 8 px before the plate.
- 11. Change of turn. game/world.js: new turn(p) that uses glow_() and leaves toll() as it is. game/table.js: call it in play() at the turn event and at the start of a duel; remove turnSign().
- 12. One ring for summoning and the end without a panel. game/table.js: landing() rings only the free place the rules would take, all places while dragging; over(). index.html: #over. game/table.css: the #over rules.
- 13. Words. game/rules.js: trap texts lose 'Set it.'; STYLES.Dragon.text names the pair instead of 'its rider stands open'. game/table.js: help tiles still speak of a 'coin'; one wording for the price everywhere, 'costs', instead of tribute, needs and give up. Then docs/STYLE.md and docs/LESSONS.md in the same commit.
- 14. Photograph all states again with build/hud/states.mjs when the machine is free and repeat the blind test: first p06, p10 and p18, then the states nobody has seen yet: 'End turn?', 'Summon?', swapping what is given up, a blow that costs me, equal attack, no attack in the first turn, a trap when a monster is attacked, a full table. Best with real people on a phone.
- Drawings to build from: `drawings/02.webp` and its neighbours (the pages behind them are not kept). Decided there: 01-07, 10, 12, 13, 16, 18, 19, 21, 22, 25 and 29 ('End turn?'). All other numbers still show draft T. The folder is ignored by git. The small sword at the number is not in these drawings; see draft M in /home/user/mythos/build/lab/build/hud/M.

## numbers
SOLVED = the finger goes where it really works AND the expectation matches the rules. An answer the tester himself called a guess does not count.

TODAY, five testers: 69 of 90. Foreign player 13, newcomer 14, pocket phone 13, older colour-blind player 14, duelist 15 of 18. The three kinds that tested again: 43 of 54.

WITH THE DRAFTS, newcomer + duelist + older player:
- M: 17 + 18 + 17 = 52 of 54
- Q: 18 + 18 + 17 = 53 of 54
- T: 17 + 18 + 18 = 53 of 54

AVERAGE CERTAINTY, 1 to 5 (same three kinds): today 3.7, M 4.5, Q 4.4, T 4.4.

HARDEST TODAY, solved by how many of five: why can this monster do nothing 0, what happened between p10 and p11 (great monster paid with two others) 0, why can I summon nothing more 1, what did the direct attack do 2, what does the great dragon need 3, attack a monster 3. With the drafts nearly all were solved. What remained: the price of the great monster (M newcomer and older, Q older) and T's "needs 2 of yours", which did not tell the newcomer that the two are lost. That last one is my strict reading; a mild one would give T 54.

WHAT THIS SHOWS AND WHAT NOT
- All drafts are clearly better than today. One task apart does not separate them, so I decided by the stumbles, the certainty, the two judges and the pictures.
- The testers are AI agents playing people, one per kind and draft, on still pictures. No real person, no phone, no movement.
- The same three kinds also tested today's version, but the drafts were judged against the same 18 questions, so part of the gain may come from the test itself.
- The joined design has not been blind tested. New in it: "End turn?", "Summon?", the second tap on a costly blow, glass on both trap buttons, swapping what is given up, my monsters at 35 % while aiming.
- How much of the picture it covers was not measured.

SOURCE: the test answers handed to me were cut off in the middle of draft Q. I read the missing ones, read-only, from this workflow's own journal (journal.jsonl of run wf_54fbc839-fee).

## lessons
- A missing button is not a reason. Keep the button, dim it and say why beside it.
- White is advice. Players press the white button in a hurry, so it must never stand on a bad trade: all nine repeat testers disliked the summon that the white button had invited.
- What would happen and what has happened must look different. An arrow is a forecast, a single number is the truth.
- One sign, one meaning. A ring that meant both 'his turn' and 'target' confused, and a tick was read as 'allowed'.
- Do not choose a target for the player. He then does not know whether one tap or two are needed, or who chose.
- A way out must be visible. 'Tap the empty table' was guessed by some and trusted by none; a small X needs no guess.
- Dark glass without a bright rim looks switched off.
- To change the turn, change the form of the button, not only its colour. The deck's colour or blue is read as 'me' by some.
- Words from the old card game help only those who know it. 'Set' said nothing to newcomers, 'Set face-down' did. Use one word for one thing: costs.
- People aim at the body, not at the floor under it. The area that can be touched must include the body.
- Two drafts with the same count can fail differently. Read the certainty and the stumbles, not only the sum.
- When results are handed to someone who decides, pass a file path. The text I was given was cut off in the middle.