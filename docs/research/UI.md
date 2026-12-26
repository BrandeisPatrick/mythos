# Which arrangement distracts least and plays best on a phone held sideways

Covered share = boxes read by hand off store and review pictures, about ±2 points; today's screen was measured the same way so it can be compared. What is my own reckoning and not from a source is marked (own).

## In one paragraph
The clean ones do not have prettier panels, they have **fewer pieces at rest**. The best model for us is Master Duel's own phone version: the same scene as on the computer, but the text panel is gone, the name plates are gone, the hand cards are small (about 43 px wide on our scale, ours are 72) and cut by the lower edge, and log and info became small buttons at the thumb edge. Flat interface at rest: about **7 %** of the screen with three cards in hand, about **9 %** with six, against about **20 %** on ours today. Our 20 % is mostly the hand (12 points). The moment a card is picked ours jumps to about **37 %**, and 15 % of the middle, where the monsters stand, is covered by the big card and its text box, although the same card is already lifted in the hand: it is shown twice. **These two are the places to win: the resting hand and the picked state.** The four corners themselves are fine.

**Seen in today's running game (844x390, six cards):** while a card is dragged it is on the screen **three times**: big at the left, under the finger, and as an empty shape in the hand; the one under the finger hides two monsters whole. The rival's turn covers exactly as much as one's own (the hand stays at full height although it cannot be used); only the end button changes to an hourglass, which is good. So: the dragged card should shrink to about the size of a table card and sit above the finger, the reading copy should go once the drag starts, and the hand should sink in the rival's turn.

## Measured
| Screen (cards in hand on the picture) | flat interface | without the hand | of the middle* | pieces |
|---|---|---|---|---|
| **Ours today, at rest (5 cards)** | 20 % | 8 % | 0 % | 5 |
| **Ours today, card picked** | **37 %** | 25 % | **15 %** | 8 |
| Magic Arena, phone, hand lowered | 5 % | 4.5 % | 4 % | 4 |
| Master Duel, phone (3; with six about 9 %) | 7 % | 4.5 % | 0 % | 6 |
| Master Duel, computer (3; text panel open) | 21 % | 18 % | 8 % | 6 |
| Marvel Snap, sideways (2; with six about 16 %) | 11 % | 8 % | 2 % | 6 |
| Pokemon TCG Pocket (upright, visible part) | 4 % | 3 % | 2 % | 4 |
| Pokemon TCG Live (upright) | 17 % | 0 % | 0 % | 1 |
| Honkai Star Rail (3D, pad hints included) | 16 % | – | 0 % | 6 |
| Hearthstone, phone (8, tucked in the corner) | 18 % | 13 % | 13 % | 8 |
| Gwent, phone | 20 % | 17 % | 0 % | 6 |
| Slay the Spire (4) | 21 % | 10 % | 0 % | 7 |
| Shadowverse Worlds Beyond, phone (3) | 25 % | 23 % | 7 % | 9 |
| Duel Links (upright) | 25 % | 20 % | 6 % | 8 |

**Today exactly, from the running page, six cards** (agrees with the reading by hand):

| moment | covered | of the middle | words |
|---|---|---|---|
| 1 rest | 19.6 % | 0.3 % | 2 |
| 2 card picked | 36.6 % | 15.0 % | 16 |
| 2 card dragged | **38.0 %** | **21.5 %** | 12 |
| 3 own monster tapped | 36.8 % | 14.4 % | 14 |
| 5 rival's turn | 19.6 % | 0.3 % | 0 |

Same measure for your copy (writes nothing into it, pictures and numbers go to the second folder; five moments, about 40 s): `bash ../run.sh timeout 100 node /tmp/claude-0/s/464533832120/scratchpad/uijudge/judge.mjs /home/user/mythos/build/lab/build/render/<name> <out folder>`. It needs `#hand [data-id]` and `#f0 [data-z]` as they are today. `pieces` there counts every card that does not touch its neighbour; count the hand as one.

*middle = 15–85 % across, 10–72 % down. Pictures: `refs_ui/`, only for looking at.

## Game by game
| Game | always there | only when needed | hand | end turn | life | reading, log | said about it |
|---|---|---|---|---|---|---|---|
| Master Duel, phone | two lives with small portraits, gear, info, log | card text (behind the info button°), action buttons at the card° | bottom middle, small cards, about 85 % of each visible | phase disc **in the world**, right of the field at half height | corners: rival top right, own bottom left | info and log: two squares at the right edge | numbers "so small that they're sometimes hard to read", a card must be opened to read it [6]; the prompts for every chain need their own setting [10] |
| Duel Links | portraits, lives, turn and phase, menu, auto, camera | – | bottom, small | round, right edge at 2/3 height | portraits in corners | menu | two values and stars drawn **over the body** of each monster: hides the models |
| Pokemon Pocket | End turn, menu, (auto) | the hints on usable cards | at the bottom edge | right edge at half height, plain outline | points at the board | tap the card | "clean simplicity" [11], "minimalist … clean, simple" [12]; back button hit by accident, weakness hint only for a second [8] |
| Pokemon Live | hand | everything else | across the whole width, about 80 % of each visible | – | on the cards | menu | "cumbersome and felt dated in comparison to Pocket": there one taps, "instead of having to drag them around all the time" [13] |
| Hearthstone, phone | heroes, hand, eight history tiles, mana | the open hand, rope only at the end of the time | **lower right corner, small; one tap opens it** | in the rim of the table, right, half height | on the hero, top and bottom middle | history rail on the left | the good: readable, board free. The bad: one more tap for every card, and the open hand covers the board, weapon and hero power [14]; "would rather" see the cards along the bottom [15] |
| Shadowverse WB | leaders, lives, points, counters, slots, log, end turn | card text at the left | lower right, small, opens on tap | big round, right edge, half height, **the clock is its rim** [16] | middle top and bottom | small button, left edge | "UI is often cluttered" [9] |
| Runeterra | lives and mana at the right edge | big preview° | bottom middle, opens on touch° | round stone, right edge, half height | right edge beside the stone | – | "minimalistic and intuitive" [17]; another reviewer (unnamed in the extract): not enough room to see the hand properly on a phone |
| Magic Arena, phone | rival portrait, gear | hand | **lowered to a sliver, one tap opens or lowers it**: helps "reading cards up close as well as cutting down on on-screen clutter" [18] | right edge° | middle, top and bottom | – | buttons and cards not scaled to the phone, room left unused [7] |
| Marvel Snap | portraits, energy, cube, leave, end turn | location text | bottom middle, 2–5 cards | lower right corner, says "Playing" in the rival's time | – | tap | widescreen version moved snap, end turn and leave to the free sides [19] |
| Slay the Spire | full top bar, relics, piles, energy | intent over the enemies | fan, about 70 % of each visible | right, above the pile, becomes "Enemy turn" | under the bodies | top right | "extremely easy to accidentally play cards when trying to inspect them" [5] |
| Honkai Star Rail | order of turns (thin column top left), party (bottom left), speed and pause (top right) | action buttons bottom right (two on a phone°), target ring in the world° | – | – | thin line under the party faces | – | **the whole middle is free: nothing but the figures.** Closest to our "monsters are the stars" |
| Balatro (sideways, praised port) | – | – | bottom | – | – | – | "almost perfect": big zones to **drag cards into** replaced buttons that would be too small, light buzz on touch [20][21] |

° from memory, not on the pictures I could look at.

Not found: a good source or picture on the newest Pokemon 3D battles on phones; nothing claimed about them.

## The rules that hold across the good ones
1. **The table is the interface.** End turn, decks, graveyards and targets stand in the scene or in its rim. Apple: let players tap objects "to select them instead of adding a virtual selection button" [1].
2. **At rest only what changes a decision now:** two lives, hand, one end-turn button, one small menu. Everything else one tap away or in its moment: "When an action isn't available or relevant, you should remove it entirely" [22].
3. **The centre belongs to the figures.** Apple's own example game: "I won't place any controls in the center of the display" [22].
4. **The hand rests small or low and rises on touch.** Nobody shows a resting hand at reading size: Arena lowers it to a sliver [18], Hearthstone tucks it into a corner with the top halves showing [14], Slay the Spire cuts about 30 % off, the others show it nearly whole but small. Numbers on a resting card must then sit at the top or be left out. But **no extra tap** to get there: a finger on the hand must lift, choose and drag in one move (that tap is the complaint about Hearthstone; the one move is the praise of Balatro).
5. **Card reading is a state, not a panel:** one card, shown once, at the side away from the finger, never over the monsters, gone when the finger goes.
6. **End turn at the right edge around half height** in six of ten (Hearthstone, Shadowverse, Runeterra, Master Duel, Pocket, Gwent), lower right corner in Snap. Half height keeps it away from the hand, where a slip ends the turn, and it is where the right thumb rests (own). The same piece also says whose turn it is and carries the clock; no second sign.
7. **One accent, on one thing.** "Refrain from adding color to the background of multiple controls" [23]; "When every element is tinted, nothing stands out" [2].
8. **Glass only for the few floating controls.** "Don't use Liquid Glass in the content layer", "sparingly" [3]: cards, numbers at the monsters, table marks and card text are content, not glass. "Always avoid glass on glass" [2]: a number or icon on a pane has no pane of its own. Clear glass only over rich pictures and with bold bright signs on it; over a bright scene a dark layer of about 35 % under it [2][3]. Our sand and snow tables are bright. A pane with much text is the denser, blurred kind, and the two kinds are not mixed [2][3].
9. **Corners are concentric:** inner radius = outer radius minus the gap [4]; the same gap to both edges in every corner. Hierarchy "through layout and grouping" instead of decoration [4].
10. **Glass that moves by itself is a main complaint about Liquid Glass:** "controls insist on animating themselves", "Motion for motion's sake is not usability", and translucent controls over busy pictures get lost [24]. So: rim light standing still, movement only as answer to a finger.
11. **Less is liked more, clearness comes from habit.** A 2026 study: interfaces seen as more minimal were expected to be more immersive and were preferred; clearness depended on familiarity, not on minimalism; good games surface information by state instead of deleting it [25]. So keep things where players of the genre look for them.

## Mistakes to avoid
- A text panel that is always open or opens on every touch (Master Duel, computer: 13 % of the screen for it alone; ours when a card is picked: 16 % for big card and text box).
- The same thing twice: card in the hand and big beside it; sign "your turn" and lit button; portrait and name.
- Reading and playing on the same gesture without a way back.
- End turn, leave or menu beside the hand.
- An opened hand or pane over the board while one has to compare monsters.
- Counters, pips, slots and empty frames that wait for something to happen.
- Values over the body of a figure instead of at its feet.
- Information that shows for one second and is gone.
- Everything glowing that can be used: with six cards and three monsters that is nine lights at once.
- Interface at computer scale.

## Reach and size on 844x390 (own reckoning from [26][1])
One px is about 0.166 mm, the screen about 140 x 65 mm. The **middle of the bottom edge is 70 mm from both lower corners: the farthest point down there**; a hand set 60–100 px to the right (Hearthstone, Shadowverse) or a wide low one is nearer to a thumb. People hit within 7 mm in the middle of a screen, 9–10 mm at the edges, 12 mm at the corners [26]: **42 px is enough in the middle, 54–60 px at an edge, about 72 px of touch area in a corner** (the visible pane may be smaller). About 12 px between framed controls [27]. Never less than 44 px for the frequent, 28 px for the rare [1]; card text 17 px, never under 11 px [28].

## Checklist: ten points, each measured
Five moments at 844x390: 1 rest with six cards, 2 card picked and dragged, 3 own monster tapped, 4 card read large, 5 rival's turn. Every point 0, 1 or 2; the bold ones count double.

| # | Point | how to measure | 2 points | 1 point | 0 |
|---|---|---|---|---|---|
| 1 | **Covered share at rest** | union of the visible painted boxes in the page, without what stands in the 3D scene, moment 1 | ≤ 12 % | ≤ 16 % | more |
| 2 | **Middle free** | same, inside 15–85 % x 10–72 %: moments 1 / 2 / 3 | 0 / ≤ 4 / ≤ 4 % | ≤ 1 / ≤ 8 / ≤ 8 % | more |
| 3 | **Monsters seen while a card is held** | moment 2 while dragging: how many monsters, their numbers and legal places touch a piece of interface; total covered | none; ≤ 18 % | one; ≤ 25 % | more, or the card is shown twice |
| 4 | Pieces at rest | separate groups (hand = one); panes of glass; words | ≤ 5 / ≤ 4 / ≤ 2 | ≤ 7 / ≤ 6 / ≤ 4 | more |
| 5 | Still | endless animations and things that change between two pictures 1 s apart without a touch, outside the 3D scene | 0, and at most one lit thing | 1–2 | more |
| 6 | **Taps** | count: summon, attack, end turn, read a card, close it, graveyard, menu, log | one drag, one drag, 1, 1, 1 anywhere, 1, 1, ≤ 2; tapping also works; no question asked | one step more in one or two | more |
| 7 | Thumb | distance from the nearer lower corner (or its edge up to half height) to end turn, the action buttons and the middle of the hand cards; touch size | ≤ 300 px (50 mm) for all but the far cards; ≥ 44 px, corners ≥ 60 | one misses | more |
| 8 | Safe from slips | gap from end turn to the nearest card; can a lifted card be put back; does reading ever play a card | ≥ 40 px; yes; no | ≥ 16 px | otherwise |
| 9 | Rival's turn is calmer | moment 5: covered share against moment 1; how does one see whose turn it is | less than at rest, seen in one place | same | more, or not to be seen |
| 10 | Glass and reading | contrast of the numbers on the pane on the brightest and the darkest table (4.5:1, bold or from 18 px 3:1 [27]); glass on glass; tinted pieces; same corner gaps and one radius rule | all | one misses | more |

Knock-out: something from the list "it has to play" does not work, or a piece lies under the notch or the home line.

Budget that would get there (own): hand six cards 74 px wide showing 52–60 px = 7 %, two lives 110x40 = 2.7 %, end turn 64x64 = 1.2 %, menu 40x40 = 0.5 %: **about 11–12 % instead of 20 %.** Picked: the other cards sink, the lifted one is the only big one, its text one strip at the side: **under 18 % instead of 37 %.** Dragged: a card of table size above the finger, nothing else new: **under 15 % instead of 38 %.**

## Sources
[1] Apple, game controls: https://developer.apple.com/design/human-interface-guidelines/game-controls · [2] Apple, Meet Liquid Glass: https://developer.apple.com/videos/play/wwdc2025/219/ · [3] Apple, materials: https://developer.apple.com/design/human-interface-guidelines/materials · [4] Apple, new design system: https://developer.apple.com/videos/play/wwdc2025/356/ · [5] https://www.148apps.com/slay-the-spire/review/ · [6] https://www.androidcentral.com/yu-gi-oh-master-duel-android-exactly-what-fans-are-looking · [7] https://gamerant.com/magic-the-gathering-arena-mobile/ (read only as search extract) · [8] https://ixd.prattsi.org/2025/09/design-critique-pokemon-tcg-pocket-android-app/ · [9] https://game8.co/articles/reviews/7671 (extract) · [10] https://outof.games/yu-gi-oh/guides/225-activation-confirmation-toggle-function-how-to-make-the-most-of-master-duels-prompts/ (extract) · [11] https://www.rpgfan.com/review/pokemon-trading-card-game-pocket/ · [12] https://game8.co/articles/reviews/5129 (extract) · [13] https://community.pokemon.com/en-us/discussion/14843/when-will-pokemon-tcg-live-get-a-major-ui-brand-overhaul-to-fit-in-with-pocket (one player) · [14] https://toucharcade.com/?p=168692 and https://www.expertreviews.co.uk/?p=1403081 (extracts) · [15] https://techaeris.com/2015/05/16/hearthstone-smartphone-review-where-has-the-day-gone/ · [16] https://shadowverse-wb.com/en/system/cardbattle/battle/ · [17] https://kakuchopurei.com/2020/04/30/legends-of-runeterra-review-kkp · [18] https://articles.starcitygames.com/news/mtg-arena-releases-key-features-guide-ahead-of-mobile-debut/ · [19] https://snap.fan/news/marvel-snap-pc-launch-coming-tues-822/ (extract) · [20] https://www.engadget.com/gaming/balatro-is-an-almost-perfect-mobile-port-163050971.html · [21] https://shacknews.com/article/141549/balatro-mobile-impressions · [22] Apple, Design advanced games: https://developer.apple.com/videos/play/wwdc2024/10085/ · [23] Apple, colour: https://developer.apple.com/design/human-interface-guidelines/color · [24] https://www.nngroup.com/articles/liquid-glass/ · [25] https://bonndoc.ulb.uni-bonn.de/xmlui/handle/20.500.11811/14207 (extract) · [26] Hoober: https://www.uxmatters.com/mt/archives/2017/07/design-for-fingers-touch-and-people-part-3.php · [27] Apple, accessibility: https://developer.apple.com/design/human-interface-guidelines/accessibility · [28] Apple, designing for games: https://developer.apple.com/design/human-interface-guidelines/designing-for-games
