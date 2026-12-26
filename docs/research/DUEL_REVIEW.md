# Our duel against Master Duel, moment by moment

Looked at on 25 Dec 2026, code state of `build/lab` 03:30 to 04:15 (others were working in it; line numbers drift, names hold).
Labels: **SAW** = a still I looked at, **READ** = a source, **KNOW** = from memory, not checked. I could not watch moving pictures of Master Duel,
so every time in seconds given for Master Duel is KNOW and rough. Times for our game are measured on a hand-moved clock at speed 1x (frame step 0.25 to 0.6 s).
Stills of Master Duel were used for looking only and are not kept, nor are ours in `shots/`. Nothing of theirs is proposed here.

## 1. The verdict in five sentences

1. Our single moments are better than theirs: real bodies, real fights, a ground that changes whole.
2. Theirs hangs together better: **every card is one thing that travels**. Hand, zone, air, graveyard: the eye never loses it. Ours vanishes in one place and pops up in another.
3. **Their table keeps score.** Wells light up when cards fall in, the loser's stones crack, the figure beside the field reacts. Ours looks the same at 8000 and at 300 life.
4. Their graveyard is a place. Ours was a white rectangle with an icon, drawn over a 3D table: the one part that looks like a web page.
5. What they do badly (waiting, text, repeated films) we already do well. Do not trade that away.

## 2. Marks out of 10

| Area | Master Duel | Ours today | Why |
|---|---|---|---|
| Graveyard | 8 | 2 | theirs sculpted, lit, reacts; ours an outline or a flat pile (new one in the making, see 4.1) |
| How cards travel | 9 | 4 | throw onto the zone and set are good; everything into or out of the graveyard jumps |
| Table that reacts to the score | 9 | 3 | ours only excites the crowd (`cheer`) |
| Answer on answer (chain) | 9 | 4 | theirs stacks the cards in the air; ours shows one flat card after another |
| Damage told | 9 | 6 | theirs at the place of the blow; ours in the corner |
| Companion beside the field | 7 | 0 | none |
| What can be chosen | 8 | 7 | our white circles are now right and calmer; set cards still get a rectangle |
| Deck, extra deck as objects | 7 | 7 | our stacks are thick and good; rival has no hand on the table |
| Arrival of a boss | 8 | 8 | theirs a flat film, but everything else goes dark for it; ours a true body, but the table does not notice |
| Fights | 6 | 9 | |
| Start of the duel | 7 | 6 | our face-off is strong, then five cards are simply there |
| Victory | 7 | 8 | ours has the winner; the blow before it is weak |
| Pace and speed | 5 | 8 | 1x, 1.5x, 2x, camera choice, skip |
| Little text, reads by itself | 4 | 8 | |

## 3. Moment by moment

"Bad" = how much it hurts, 1 to 5.

### Start and first hand (bad 2)
- **Master Duel**: coin toss, field is unveiled, hands are dealt card by card, about 6 to 8 s (KNOW). Rival's hand lies as backs along the top edge (SAW `ref/steam1.jpg`).
- **Ours** (`shots/S_start.jpg`): beautiful face-off of the two bosses, Start, and 0.6 s later the table with five cards already in the hand. No dealing. The rival's hand is a "5" in a pill.
- **Missing**: the first touch of cards. **Build**: 4.6.

### Draw (bad 2)
- **Master Duel**: card slides off the deck, turns over on its way into the hand, about 0.7 s (KNOW); players find even that too slow when repeated (READ, Steam thread 2).
- **Ours**: `dealt()` 0.55 s, good. Fault: a card drawn **by an effect** leaves the deck about 1.3 s before the effect is announced (`shots/S_summon.jpg`): `seenSide` holds back graveyard and field but not the deck.

### Normal summon (bad 2)
- **Master Duel**: card is slapped on the zone, dust, the others jump a little: "Cards will recoil as larger monsters hit the board" (READ, CogConnected). The small monster gets no film. About 1 s (KNOW).
- **Ours** (`shots/S_summon.jpg`): throw 0.5 s, element, monster rises, 1.3 s. Better. Fault: the plate "1600 1400" stands on the empty place before the card lands.

### Tribute summon, arrival of a boss (bad 3)
- **Master Duel**: tributes go, the table falls to near black, a 2D figure fills the screen with name, stars, ATK (SAW `ref/steam3.jpg`, `ref/g005.jpg`), then the board shakes and the card lands (READ, GGRecon). Music swells (READ, GGRecon). 2 to 4 s (KNOW).
- **Ours** (`shots/S_tribute.jpg`): real monster close up, 3 s, very good. But: the tributes' cards are in the graveyard at 0.45 s while the bodies still burn; nothing links the two sacrifices to the one who comes; neighbours and floor take no notice; the small name sits in the corner without its ATK.

### Set, turn over (bad 1)
- **Master Duel**: card back with dark smoke around it (SAW `ref/steam1.jpg`). **Ours** (`shots/S_set.jpg`): 0.5 s, clean, crisp. Leave it.

### Spell (bad 4)
- **Master Duel**: hand, zone, the card grows and glows, works, goes to the graveyard: one object throughout (KNOW; large cards in the air SAW `ref/steam2.jpg`). Some spells have films of their own (READ, upcomer).
- **Ours** (`shots/S_spell.jpg`): the 3D card vanishes from the hand, a **flat page element** stands in the middle for 0.72 s, vanishes, a superb meteor falls, and at some point a card has popped onto the pile. Four appearances, no journey. "-1000" lies on top of the life number.

### Trap answers, chain (bad 4)
- **Master Duel**: the cards hang large in the air, newest in front, bound by chains, big numbers, small numbers on the source cards, even in the graveyard's well (SAW `ref/steam2.jpg`, `ref/g003.jpg`, `ref/w06.jpg`); then it resolves backwards, a number at a time (KNOW). "visualised on a literal chain" (READ, TheGamer).
- **Ours** (`shots/S_trap.jpg`): the question is excellent: set card glows, "Use" and "Pass", its text at the left. But an arrow is drawn from attacker to target (your wish: no arrows; the attacker could simply lean in). After "Use": flat card in the middle, 0.85 s, while **the same card still lies set on the table behind it and already lies open in the graveyard**: three copies at once (second row, first two pictures). Then a fine bolt and shards. Of two answers in a row you see one after the other, never which one stops which.

### Attack, life loss (bad 3)
- **Master Duel**: 1.5 s streak of light, card rams card, big red number **where it hits** (SAW 1200 in `ref/steam1.jpg`, 3500 in `ref/g002.jpg`), whole picture turns red when it is you (SAW `ref/w24.jpg`), last blow with its own film (SAW `ref/g004.jpg`).
- **Ours** (`shots/S_kill.jpg`, `shots/S_direct.jpg`): far better bodies and camera, blow stop by weight. But the number runs beside the name in the top corner, a screen's width from the blow. A direct attack breaks a violet pane with nobody behind it. The last blow is like any other, and between it and the winner's scene the camera goes home for half a second (`shots/S_win.jpg`).

### Destroyed, into the graveyard (bad 5)
- **Master Duel**: card bursts, a light or the card itself flies into the well, the well flares, its rune ring lights (glow and rings SAW `ref/steam1.jpg`, `ref/g003.jpg`; flight KNOW). Konami even slowed several cards at once so that each can be seen (READ, ygorganization, version 1.7.1).
- **Ours**: ash, and that is all; the number plate hovers 0.3 s over nothing; the card pops onto the pile. Nothing flies.

### Graveyard opened (bad 4)
- **Master Duel**: touch the well, list at the side (KNOW). **Ours** (`shots/S_grave.jpg`): a panel in the middle over your own monsters, cards appear without coming from anywhere. The number of the fallen stands in three places.

### Back from the graveyard (bad 4)
- **Master Duel**: glow in the well, card comes up, flies to its zone (KNOW). **Ours** (`shots/S_revive.jpg`): the card falls **from the sky above your hand**; the pile only changes its top card. The most mythical moment of the game misses its point.

### Fused monster arrives (bad 1)
- **Master Duel**: film with the two materials spiralling (KNOW), figure cut-in. **Ours** (`shots/S_fuse.jpg`): better, 6 s, and earned. Fault: after the return a flat effect card covers the monster that just came.

### Turn change (bad 2)
- **Master Duel**: band across the picture, coin at the right turns, edge line blue or red (coin and line SAW; band KNOW), about 1 s. **Ours** (`shots/S_turn.jpg`): face in the middle 0.8 s, fine, but the table does not care whose turn it is.

### Victory (bad 2)
- **Master Duel**: "a fiery explosion celebrates your victory" (READ, CogConnected), figure and big word. **Ours**: winning monster close, 4.5 s after the blow. Good; fix the way there.

### What stands on the field all the time
- **Zones**: theirs carved stones, always there (SAW). Ours: the soft circles while placing are done and good (`shots/pick_02.png`, `shots/aim_02.png`); the gold frames baked into the floors still show the grid at all times (bad 2).
- **Field that changes**: "Your opponent's field will splinter and crack as you deal damage" (READ, CogConnected), "battlefields that get damaged as you slowly pummel your opponent" (READ, TheSixthAxis). Cracks at LP 3133, 2600 and 2000, none at 8000 (SAW `ref/g004.jpg`, `ref/w26.jpg`, `ref/w05.jpg`, `ref/w24.jpg`). Ours: nothing (bad 4).
- **Companion**: stands left and right of the field (SAW), reacts to the duel (READ, upcomer), to a touch too since a May update (READ, ygorganization). Ours: none (bad 2).
- **Speed**: Master Duel offers skipping, special-summon films on or off or only the first time (READ, search extracts), no general speed. "that damn animation speed ... drawing and placing cards is too slow" (READ, Steam thread 2). We are ahead.

## 4. What to build, in order of effect per effort

### TONIGHT 1. The graveyard as a place, and every journey to it and from it (bad 5; the object is under way)
Another worktree, `build/gravelab`, is already making a sculpture per deck with a glowing mouth (`blender/graves/dragon.py`, `game/graves.js`). I looked at its first picture: lava bowl gripped by three claws. Right idea, own character, nothing like Master Duel's paired rune wells. What it must get right:
- **Place and size**: at `home0(p,'grave')` (9 m to the side, 3.1 m from the middle), at most 2.5 x 2.9 m, up to 1.5 m high. From our 50 degree camera the mouth is what you see: keep it at least 1.1 m wide and keep the claw nearest the owner low, or it hides the light.
- **Empty = dark.** No glow, no icon, no outline. First card: the light wakes, 0.6 s. Then brighter in steps you can tell apart (1 to 3, 4 to 9, 10 and more). Remove the pill, the `.yard` rectangle with its icon and the number under the life; the count belongs only in the opened list.
- **In**: 0.3 s after the ash begins, the light draws together into the monster's own card above the spot (0.25 s), rises to 1.8 m, flies its arc (0.55 s), tips over the rim face up and sinks. Mouth answers 0.35 s, one low soft sound. Several: 0.12 s apart at 1x. The next move does not wait for it. In a close fight it starts when the camera sets off for home, so it fills a gap we have anyway and costs nothing.
- **Same path** for played spells and opened traps, tributes, discards (from the hand), destroyed set cards, fusion materials. A card taken from the rival flies to **its owner's** side: `destroy` gives `to`.
- **Out** (`from: 'grave'`): light swells 0.25 s, card rises out of the mouth standing 0.35 s, one beat, flies to its zone 0.5 s, monster rises. Replace `sky(p)` as starting point in `lay()`. Some effects raise from the **rival's** graveyard: then the way starts on his side (the monster's `of` tells).
- **Truth**: brightness and list change when the card arrives, not before.
- Where: `pile`, `lay`, `leave`, `burn`, `sync`, `rect` in `world.js`; `fallen`, `seenSide`, `.yard` in `table.js` and `table.css`.

### TONIGHT 2. Small untruths in the order of things (bad 3, about an hour, no new pictures)
- Deck count waits for the `draw` event (`seenSide`: hand it a held-back `deck`, like `fallen()` does).
- Number plate appears when the monster stands, and goes in the frame it dies.
- An opened trap leaves its zone **before** it shows itself, and is not in the graveyard until it is done.
- A tribute's card is not in the graveyard before its body is gone.
- "-1000" beside the life number, not on it.
- After a fusion or a big arrival the effect card stands at the side, never over the newcomer.

### TONIGHT 3. One card, one thing: no more flat banner (bad 4)
- Spell: the slab leaves its place in the hand (0.35 s), stands 3.2 m above the middle, faces the camera, about a third of the picture high; holds 0.55 s for a card already seen in this duel, 0.8 s the first time; its edge lights; the spell works; the slab flies into the graveyard (0.45 s). A continuous one or a ground spell flies to its zone instead.
- Trap: turns over in its zone (0.2 s), rises from there to the same height (0.35 s).
- **Answer on answer, our own picture**: the first card steps back 1.2 m and 2.2 m aside and tilts 12 degrees; the answer comes to stand before it, and its light falls on it. A third does the same with the second. Then from front to back: the front one works; a stopped card loses its colour, cracks like glass in 0.4 s and falls into the graveyard. No numbers, no links of metal, no word.
- Drop the arrow when attacked: the attacker leans 0.4 m towards its target and the target gets the white circle.
- Where: `banner(spellFace)` in `play()` (events `spell`, `snare`, `stopped`) becomes `await world.show(face, from)`; `cards.make(face)` exists at 437 x 636, enough for that size; `cast()` stays.

### TONIGHT 4. The blow is told where it lands, and the last blow is the last (bad 3)
- Number stands at the point of impact (`goal` in `fight()`, through `project`): 96 px below 1000, 128 px to 2000, 160 px above (of 720 high), white with an edge in the attacker's colour, there in 0.08 s, rises 40 px, gone after 0.9 s. The small count beside the name stays. No red picture; for you: the edge of the picture darkens for 0.25 s.
- Last blow (`harm >= life`, known before the fight): from 0.35 s before the hit the music drops away, lights go to 35 %, attack at 0.4 speed; on the hit 0.25 s stillness instead of 0.15; then **straight** to `triumph()` without the way home. The gap closes from about 1 s to 0.
- Where: `slow` and `onHit` in `fight()`, `tally`, `bump`, `battle` in `table.js`, step back of the music in `sound.js`.

### TONIGHT 5. The table takes sides (bad 4)
Ours, not broken stones: **light that leaves the loser**.
- The colour of the loser's half (`sides[p]`, now 0.34 strong) sinks with his life to 0.12, the other's climbs to 0.5.
- Hairline cracks like in glaze, 1 to 3 cm wide, light in the attacker's colour in them: they start at the zone where the blow landed, run 2 to 4 m in 0.35 s, glow 0.6 s, then remain as a quiet dull line. One star of cracks per 1000 lost, at most seven a side. A quad 25 x 11 m at y = 0.008, one shader, places as uniforms: no new models.
- Healing: the youngest crack closes, its light running backwards.
- Cost: one draw call a side. Where: next to `sides` and `stain` in `world.js`, fed by the life of each side.
- **Later, not tonight: lamps.** The lamps round the ground belong half to each side; at 6000, 4000 and 2000 one of that half goes out (0.5 s, thread of smoke 1 s), below 1000 the last one flickers. Their light is baked into the floors (`lamp()` in `blender/ground.py`) and the flames are one mesh, so this needs a dark soft disc over each pool of light and a switch per flame in `life.js`.

### 6. Cards of both players, from the first second (bad 2 to 3)
- Dealing: after Start 5 + 5 cards, alternating, 0.09 s apart, 0.4 s each: 1.3 s in all, tap skips it. `dealt()` does the flight already.
- Rival's hand as a flat fan of backs at the far edge (z = -9.2, 0.62 size, tilted 35 degrees), half in the picture. His cards come from there, one fewer each time, instead of falling from the sky; discards leave from it. The "5" can go.

### 7. The table notices a boss (bad 3)
- From two tributes or 2500 ATK: world to 45 % in 0.25 s, only the place stays lit. Ash of the tributes streams **into** the card (0.6 s) before the monster rises out of it. On landing: neighbours up to 6 m hop 0.12 m, smaller ones duck, a ring of dust.
- Name twice as large, below it the ATK counting up in 0.4 s. Only the first time per duel and monster in full, later 1.2 s: that is Master Duel's best setting, made automatic.
- Where: `present()`, `enter()`, `leave()`, `enters()`.

### 8. Graveyard list out of its mouth (bad 3)
Cards rise from the mouth as a fan towards the middle (0.03 s apart, 0.25 s), over the side of the board and not over your own monsters; closing drops them back. More than eight: swipe. `pile(p)` in `table.js`.

### 9. Someone behind the pane (bad 2, most work)
The deck's smallest monster at 45 % size on a 0.9 m stand beside the own deck, no plate, cannot be chosen. Watches the side that acts, flinches from 1000 damage, jumps at a kill, sinks below 2000, answers a tap. A direct attack finally hits **somebody**: he ducks behind the pane that breaks. Models and movements exist; one more skinned body a side, off on phones.

### 10. Turn change as light (bad 2)
A soft bar of light crosses the table towards the one whose turn it is (0.5 s), his half stays 15 % brighter. The face shrinks to its place beside the life. 0.8 s of waiting become none.

### 11. Floors without a drawn grid (bad 2)
Take the gold frames out of the baked floors or bring them down to about 15 % contrast. The circles tell you when you need it. Set cards that can be used: light from beneath instead of a white rectangle (`.can`, `.land` in `table.css`).

## 5. What we already do better
- Fights with bodies: approach, defend move, three endings, camera, blow stop by weight. Theirs is a card ramming a card.
- Bosses are there in 3D before, during and after their arrival; theirs is a 2D cut-in and then a flat card.
- A ground spell changes the whole world; theirs puts a card in a slot.
- Fusion scene.
- Pace: speed, camera choice, skip, a rival who waits while you read.
- Little text; the question "Use / Pass" is clearer than their dialogs.
- White circles while placing: calmer than their brackets and glows.

## 6. Three things NOT to take over
1. **Waiting**: the same film every time, dialogs at every chance to answer, pauses that betray what the rival holds.
2. **The wall of text** at the left edge and numbers on everything.
3. **Shouted words** ("Direct Attack", "Final Blow", "Chain") and film bands. The table should say it.

Also not: their two round rune wells side by side, the metal chains, the turn coin, green corner brackets. That is their face.

## 7. What I could not check
- No moving pictures of Master Duel: order, sound and seconds partly KNOW.
- Several wikis refused (403): Yugipedia, Game8, TV Tropes and others. I did not go round that.
- Sound of our game: read in code only, not heard. Films made on a slow software renderer, so nothing about frame rate.
- `gravelab` is unfinished; I saw one draft picture and the code, not the graveyard in the game.

## 8. Sources
- https://cogconnected.com/review/yugioh-master-duel-review/
- https://www.thesixthaxis.com/?p=392708
- https://www.ggrecon.com/reviews/yu-gi-oh-master-duel-review/
- https://www.thegamer.com/yu-gi-oh-master-duel-review/
- https://www.pcgamer.com/au/yu-gi-oh-master-duel-review
- https://nintendolife.com/reviews/switch-eshop/yu-gi-oh-master-duel
- https://ygorganization.com/master-duel-new-version-updates/ (1.7.1, several cards to the graveyard)
- https://ygorganization.com/master-duel-may-9th-update/ (companion answers a touch)
- https://ygorganization.com/master-duel-dark-vs-light-event-missions-new-accessories
- https://outof.games/news/5859-yu-gi-oh-master-duel-adds-new-accessories-to-the-shop-including-the-introduction-of-purchasable-field-cosmetics/ (graveyards as field parts)
- https://outof.games/yu-gi-oh/guides/225-activation-confirmation-toggle-function-how-to-make-the-most-of-master-duels-prompts/ (dialogs, pauses that betray)
- https://upcomer.com/complete-list-of-yu-gi-oh-master-duel-mates-and-how-to-unlock-them
- https://upcomer.com/yu-gi-oh-master-duel-update-adds-animations-for-spells-and-traps
- https://store.steampowered.com/app/1449850 (stills)
- https://game.watch.impress.co.jp/docs/kikaku/1355254.html (stills)
- https://www.4gamer.net/games/585/G058543/20220114137/ (stills, producer)
- https://steamcommunity.com/app/1449850/discussions/0/3189112650401539122 (Steam thread 1, pace)
- https://steamcommunity.com/app/1449850/discussions/0/601897212769797807 (Steam thread 2, pace)
