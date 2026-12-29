# The first lesson: plan

The tutorial is planned and tried out by a script, but not built yet. It is one short real duel: your Kitchen against dinosaurs that eat your cheese. In three turns you summon, strike, get hit, set a hidden card and cook the Cheeseburger, which wins with its last blow. The light shows the next step; there is only one sentence: "At 0 you win." Nobody can lose, and you can leave at any time. Each of the 23 decks also gets a small "win this turn" on its deck page. No person has tried it yet; the times are estimates.

Sketches: `sketches.jpg`. `game_lesson.js` becomes `game/lesson.js`; `lesson.mjs` and `standin.mjs` are the proof as it ran before anything was built (paths inside point to the draft folder `build/lesson/final/`, which is this folder now; they ran against the rules of 26 December before the fusion card and are to be read as a pattern). Delete this folder when it is built.

## Idea

One short real duel on the real table: my Kitchen against dinosaurs that eat my cheese. Three own turns, one new thing in each: strike, hide a card, cook. A light shows the next step, the numbers explain the fight, and one sentence names the goal. The Cheeseburger's blow takes exactly his last life. Afterwards every deck shows its own great monster in one turn.

## The nine steps

1. **See:** Picture 1 and 2. Both tables are empty, both lives are 2800. My hand: Aged Cheddar (1600), Aged Cheddar, Golden Bun (800), and Cook, which is dark because the patty is missing. The Cheeseburger lies open beside my deck. The rival has two card backs under his life.  
   **Words:** none  
   **Do:** Touch the raised cheddar (it has the light after 0.6 s), then the white button Summon.  
   **Then:** The cheddar stands on the table. The other monster cards sink and go dark.  
   **Teaches:** A card becomes a monster; one summon a turn (shown by the cards going dark).  
   **Other ways:** Bun first: he eats the bun, I still win in turn 3. Cheddar face-down: won in turn 4. End turn at once: he strikes my life directly, I stay above 500 and win in turn 3. Doing nothing: the light stays, nothing hurries.
2. **See:** Picture 3. The cheddar stands alone, nobody is in front of the rival's life. When I touch the cheddar, his plate shows 2800 > 1200.  
   **Words:** none  
   **Do:** Touch the cheddar, then Attack (or his life plate).  
   **Then:** The blow goes straight to his life: -1600 rises, glides to his heart, 2800 becomes 1200. First blow after about 13 s, about 20 s for somebody who waits for every light (reckoned, not measured).  
   **Teaches:** The direct hit; what an attack does to life.  
   **Other ways:** End turn without striking: the button asks 'End turn?' once, as in every duel. Then he plays on; won in turn 4.
3. **See:** Picture 4. His life is 1200. Nothing is left to do, so End turn turns white by itself.  
   **Words:** At 0 you win.  
   **Do:** Touch End turn.  
   **Then:** The tile becomes 'Rival's turn'. He summons Pipraptor (1900) and attacks the cheddar (1600): it shatters. The number first reads 1900 - 1600, closes to -300 and flies to my heart: 2800 becomes 2500. He ends his turn; I draw Vengeful Mirror.  
   **Teaches:** The goal; ending the turn; attack against attack: the stronger one wins, the difference costs life.  
   **Other ways:** Nothing happens until End turn is touched. The sentence goes when the turn ends and never comes back.
4. **See:** Picture 6. Pipraptor 1900 stands over there. My hand: Vengeful Mirror (just drawn), cheddar, bun, Cook (dark). Touched, the Mirror shows its own text 'When a rival attacks: destroy the attacker.' and one button.  
   **Words:** none  
   **Do:** Touch the Mirror, then Set face-down (light after 6 s).  
   **Then:** It lies face-down behind my monsters.  
   **Teaches:** A hidden card that answers in the rival's turn.  
   **Other ways:** Keeps it in the hand: the next cheddar is eaten too (2500 becomes 2200), won in turn 3 all the same. Attacks Pipraptor with a new cheddar: the forecast shows the loss and asks for a second touch; it costs 300; won in turn 3.
5. **See:** The Mirror lies there. Cheddar and bun are bright, Cook is dark.  
   **Words:** none  
   **Do:** Summon the second cheddar (known by now, so the light would only come after 12 s) and End turn, which is white.  
   **Then:** He summons Domelet (1900). Pipraptor, the one who ate the cheese, attacks the cheddar. The game waits.  
   **Teaches:** Nothing new: the first two things once more, without help.  
   **Other ways:** Leaves the table empty: the attack goes at my life and the Mirror asks just the same. Bun open or face-down instead: works as well. All won in turn 3.
6. **See:** Picture 7. The Mirror turns face-up. A white line runs from Pipraptor to the cheddar. Two glass buttons: Pass (heart -300) and Use (skull 1900). The tile says 'Rival waits'.  
   **Words:** none  
   **Do:** Touch Use.  
   **Then:** Pipraptor shatters, nothing is lost. He ends his turn. I draw Flame Patty.  
   **Teaches:** The hidden card answers; it is my choice in his turn.  
   **Other ways:** Pass: the cheddar falls, 2500 becomes 2200, I still draw what the burger lacks and win in turn 3. Waiting has no clock.
7. **See:** Picture 8. Domelet 1900 is alone. My cheddar stands on the table, bun and patty are in my hand. Because nothing is missing any more, Cook, bun, patty, cheddar and the Cheeseburger all glow violet. Touching Cook shows the Cheeseburger (3100) with the three small faces, at the left, not over the rival.  
   **Words:** none  
   **Do:** Touch Cook, then the white button Cook.  
   **Then:** The three fly together and fall into layers; the Cheeseburger stands there and may strike at once.  
   **Teaches:** The ace by its idea: a card turns named ones, from table and hand, into one great one. Also: playing a spell.  
   **Other ways:** Patty summoned first, then Cook: also won in turn 3. Patty sent into Domelet, or a blow before Cook: won in turn 4. Does not cook: it still glows next turn, won in turn 4.
8. **See:** Picture 9. The Cheeseburger is touched, a white ring lies under Domelet, over it a skull and -1200, on his plate 1200 > 0.  
   **Words:** none  
   **Do:** Attack, then Domelet.  
   **Then:** 3100 against 1900: Domelet falls, 1200 becomes 0.  
   **Teaches:** The great one beats what was too strong before; the goal is reached with exactly the last life.  
   **Other ways:** Ends the turn without striking: one more dinosaur comes, won in turn 4.
9. **See:** Picture 10. The burger stands large on the table, his life is 0, mine 2500. The way on lies where End turn was.  
   **Words:** Victory  
   **Do:** Choose a deck (white) or Next rival (glass).  
   **Then:** The next duel is a normal one: 8000 life each, nothing laid beforehand.  
   **Teaches:** -  
   **Other ways:** Leaving is the normal way home, at every moment, without a question; the lesson waits there as it was left.

## Try-out for every deck

One function (stage) makes a 'win this turn' for each deck from what the rules say its great one is made of. On my side lie the parts, in his way stands a calm monster that is stronger than every part and weaker than the great one, and his life is exactly what the great one's first blow takes. So the picture itself asks for the call: nothing else wins. No sentence is written: the parts and the great one glow in the colour of the idea, the button carries the deck's own word (Cook, Swallow, Slipstream, Bloom). Fusion: some parts on the table, the rest and the card in the hand. Ritual: the offering lies there (Egypt: in my graveyard; Dino: also one in his), the card is in the hand. Stack: all but one lie there, the last one is in the hand. Sum: the leader stands, the rest that makes the exact number is in the hand; for Clockwork the clock already stands at seven and the gear in the hand has a five. Bird takes two turns, because the call itself does. If the turn ends without a win, the stage lies there again: 'Once more from here.' Proven for all 23 decks by trying every way to play the turn: always possible in 2 to 4 moves, never without the great one, never lost. Four decks (Kitchen, Topology, Dragon, Hero) ran on the real rules; the other 19 on a stand-in for the decided but unbuilt rules, without the great ones' own powers. Both kinds use the numbers decided for later, not today's.

## Later

The same list of things to know goes on in the first three real duels against the computer. It lights only what I have never done and could do now, after 10 seconds without a touch, one thing at a time, never a blow that costs me life, never against people. What waits there: a great one with its price (the interface already shows the gold broken rings and faces), an attack on a shield (the sign of a shield and a 0 where the number would have been), field and draw spells. After three duels it is silent; only the way of a deck I have never played gets its light once. No sentence comes on top. How to play becomes three buttons and no page of text: play the lesson again, try your deck's great one, and a few pictures of the table with the four signs of the ideas. The old tiles go in the same commit. Suggestion, not part of the lesson: the ladder of rivals begins softer and says so openly on the rival's page. In an earlier simulation a newcomer won 27 % against today's computer and 68 % against one that knows 3 tricks and starts with 3 cards.

## The light

One light at a time, and it is the light the game already has: a card stands higher with a white edge, a monster has a whole white ring, the right button is white. The glow of a complete great one is violet and belongs to the rules, not to the lesson. When: 600 ms for the very first step; 6000 ms without a touch for something new; 12000 ms for something known, in the lesson only; 10000 ms in the first real duels. The clock starts anew with every touch and stops while a card or text is open, during movement and in the rival's turn. If nothing is left, there is no light: End turn turns white by itself. The first fight's number shows what it is made of (1900 - 1600, then -300) and flies to the life. Sentences: 'At 0 you win.' once, small, at his heart; 'Once more from here.' only if a blow of my own would lose the duel. Never: a pointing finger, an arrow, pulsing, a dark screen with a hole, a mascot, praise, a step counter, a locked button, a sentence in the rival's turn, a light on a blow that costs life. Taken out in the last pass: 'The difference costs life', 'One summon a turn', 'End your turn', 'A shield protects your life', 'Now cook', 'Well done'. A number, a dark card, a white button, a sign and the violet glow say them.

## Places

First visit: home opens with Kitchen, and the first press on Duel is the lesson; no question before it. Whoever changes the deck first gets the real duel they asked for, and a small glass button 'Lesson' stays beside the settings on home until the lesson is won once. Leaving: the same way home as in every duel, no question. The lesson has its own save place, so it never overwrites a running duel; Duel offers to continue it, and How to play always has it. Deck page: beside Duel a glass button with the sign and the word of the deck opens its try-out; after the win the way leads back there with 'Duel'. After a defeat: one glass button and only if it helps: the lesson if it was never played, otherwise the try-out if the great one never came in that duel. Links from friends go straight to the friend's duel; the lesson waits on home. The lesson counts for nothing on the ladder.

## Proof

/home/user/mythos/build/lab/build/lesson/final/lesson.mjs (run: node build/lesson/final/lesson.mjs, output saved in lesson.txt beside it, about 10 s). It plays the draft game_lesson.js with the real Duel class of the newest rules (worktree count). Result: 230 checks right, 0 wrong. A) The straight way: 9 moves, 16 touches; his life 2800 > 1200 > 0, mine 2800 > 2500; at every step the light shows that very move and the move is allowed. B) 18 wrong turns (nothing summoned, no blow, no mirror, Pass, no Cook, only End turn ...): all won, in turn 3 or 4; whoever only presses End turn wins in turn 7 because his cards run out. C) Every way through three own turns: 5705 positions, no win before turn 3 or without the burger, the light never costs life; every unfinished position is won by turn 5 if one follows the light. D) 5000 players who press at random: 0 lost, 94 % saw the burger, most of them finished only in turn 7. E) Loaded again before every move, also in the open question: same result. F) With today's numbers both begin with 2400, with the decided ones 3000, same lesson; there 2 endings out of 9078 positions win without the burger. If every number moves at random by up to 200, the straight way breaks in 2 % of cases and the test says so. G) Longest sentence 5 words; about 67 s in all, 116 s if one waits for every light (reckoned from the length of the clips and 2 s a touch). H) The same list asked in 120 real duels: 1869 lights, none forbidden, none that costs life. I) 23 of 23 try-outs, 4 on real rules, 19 on the stand-in standin.mjs.

## Data

The first lesson is one object; everything else follows from the cards, so no life points and no ATK are written down.

export const LESSON = {
  names: ['Kitchen', 'Dino'], dish: 'cheeseburger',
  hand: ['cheddar', 'cheddar', 'bun', 'make'], trap: 'mirror',
  deck: ['mirror', 'patty', 'sign', 'make', 'bun', 'cheddar', 'patty', 'cheddar', 'patty'],
  wait: 6,     // cards in his deck: it runs out before mine
  floor: 500,  // he never strikes a blow that would leave me less
};

What is worked out from it:
- cast(): the two strongest small monsters of the Dino deck that need no tribute, the weaker one first. Now Pipraptor and Domelet (both 1900); with the decided numbers Pipraptor 1800 and Tricerion 1900.
- Life of both = first blow + last blow = ATK of cheddar + (ATK of the dish - ATK of his second monster) = 1600 + (3100 - 1900) = 2800.
- lay(d): what I draw next: the trap, then what the dish still lacks (Order Up! if more than one is missing), then a small one. My deck never runs out.
- rival(d): summons until two stand, one blow a turn, by the one who has stood longest, only if he wins it or cannot see through it.
- d.lesson = { he, full, kept }: plain data in the saved duel. kept is the beginning of my turn; again(d) puts it back.

Things to know, one list for the lesson and the first real duels: KNOW = [{ id, now(d) -> what to light or null, did(events) -> done, after(events) -> what is shown once }]: call (once per deck), spell, answer, summon, strike, goal, sum, shield.

A try-out is never written by hand. stage(R, EFFECTS, cards, deck) does this:
1. Take the deck's great ones, the strongest first.
2. Ask the rules on an empty table what he is made of. Named ones: d.recipe(ace).missing. Where any two will do, the way names one complete example: CALL[way].whole(d, ace) -> slugs, or { slug, at: 'hand' | 'grave' | 'prey', m: what is already true of him }, plus since for what earlier turns brought (Clockwork: count 7).
3. Lay them: named ones half on the table, half in the hand; otherwise where the rules say. If no card calls him and nobody is in the hand, the last one is still to be summoned.
4. Choose the wall: a calm small monster of another deck, stronger than every part that could strike by itself, at least 200 weaker than the great one, best about 500.
5. His life = what the great one's first blow takes.
6. Try every way to play the turn. Accept only if one wins, none wins without the great one and none loses; otherwise the next wall, then the next great one.

Example, made and not written, for Fish: table Gobrilith; hand Malleor; Megalorn waits beside the deck; his wall Catenyx 2000; his life 500. Moves: summon, Swallow, attack. For Kitchen: table bun, patty, patty; hand Cook, cheddar, cheddar; Clubossus 3500 against 2800, his life 700. For Clockwork: the clock at seven, hand Tintamar (five); the bell clears the table, his life 3100.

All 23 take about a quarter of a second, so they can be made when needed or kept in game/stages.json, which the test compares.

## Order of building

0. Wait for or join the two works that run already: the fusion card (worktree count) and the decided interface (life plates, forecast, white End turn). The lesson uses both and draws nothing of its own. The try-outs of the 19 other decks come deck by deck with their new rules.
1. game/lesson.js: take over build/lesson/final/game_lesson.js: LESSON, cast(), table(), deal(), lay(), rival(), mark(), again(), WORDS, KNOW, WAIT, lit(), learn(), stage(), acts(), twin(), ways(). No drawing and no browser in it.
2. game/table.js, start: learn_() beside begin(): duel = deal(...), grounds and names as in begin(), open(). $('play').onclick: if no deck was ever chosen and the lesson was never won or left, start it. When it is on, table.js asks lesson.rival(d) in rival() instead of think(), and lesson.lay(d) before his finish.
3. game/table.js, saving: 'lesson' into KEEP; an own key 'mythos-lesson-1' for the lesson and the try-outs so that 'mythos-duel-7' is not touched; save(), restore() and stored() get the key as argument; score() and the ladder do nothing while duel.lesson is set.
4. game/table.js, after every own act: if winner is the rival, again(duel), draw the table anew with the summon-free way restore() uses, show the line. At the beginning of my turn mark(duel).
5. game/table.js, the light: one timer hint() that starts anew with every touch, stops while text is open, during movement, in an ask and in the rival's turn; it calls lit(duel, known, 0, WAIT.x) and gives the found card, monster or great one the look it has when touched. known is a list in localStorage 'mythos-known'; learn(events) after every act.
6. game/table.js and world.js, the number: at the first fight the number that rises is '1900 - 1600', closes to '-300' and then glides to the life as every number does; for a shield its sign and a 0. 'At 0 you win.' is a small dark label under his life until my turn ends.
7. game/table.js over(): after the lesson 'Choose a deck' (white) and 'Next rival' (glass); after a try-out 'Duel' (white) and back to the deck page. After a lost real duel one glass button at most, chosen by: lesson never won, else the great one never came.
8. index.html and table.js home: a glass button 'Lesson' beside the settings, only while it was never won; the deck page: Duel and beside it the deck's sign and word, which starts stage() for this deck.
9. How to play: the pictures and texts of tiles() go; in their place play the lesson again, try your great one, and few pictures with the four signs. Texts in docs/PLAY.md follow in the same commit.
10. When a way is built in game/rules.js, its entry in CALL gets whole(d, ace), and since or slow where needed (Clockwork, Bird). Then build/lesson/final/standin.mjs loses its use for that deck.
11. tools: the chain gets the long search (every way through three turns, 23 stages, random players); npm test gets the short one. Film the lesson once on 844x390 with tools/play.mjs or its like and look at every frame.
12. Then show it to two or three people who never saw such a game, say nothing, and note where they stop longer than 10 seconds. Change the plan by that, not by the script.

## Tests

- game/lesson.test.js in npm test: the straight way with the real cards: every step allowed, the light shows this very move, both lives begin alike, his ends at exactly 0, won in own turn 3.
18 wrong turns, each once: won, my life never at 0, and the turn in which it is won is at most 7.
- Pass, Use and an empty table at the question: the game goes on in all three.
- Saved and loaded again before every move, also in the open question and after 'Once more from here.': the same moves and the same end; a running duel under 'mythos-duel-7' stays as it was; the ladder is not touched.
- The light: only what is allowed, never a blow that costs me life, none in the rival's turn, none in an ask, the duel is the same before and after it was asked; also in 120 real duels with all decks.
- Words: every sentence has at most 8 words, exactly one appears on the straight way, none twice.
- Cards: my first monster is weaker than his first, none of my parts beats his last one, only the dish does. Whoever changes a number reads here what broke.
- Every deck has a try-out: at most 4 moves, no win without the great one, never lost.
- tools/chain.sh: every way through the first three own turns (now 5705 positions), 5000 players at random, the worst player.
- In the browser, mouse and touch, 844x390 and 390x844: first press on Duel starts the lesson; first blow within 30 s; leaving and coming back; the light comes after 0.6, 6 and 12 s and stops while a card is open; at no moment two lights.
- Times are reckoned (13 s to the first blow, 67 s in all, 116 s if one waits for every light): measure them in the real game and on real people.
