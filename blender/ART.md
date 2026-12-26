# Pictures for spells, traps and deck powers

`blender/art.py` is the kit: our own monsters, posed from their own animations, on their own battlegrounds, lit like a film, developed with a soft lens glow.
Its three first pictures (`smite`, `equip`, `sign_undead`) show the finish of surfaces and light to reach; as pictures they are to be beaten (see below).

```
/opt/blender-venv/bin/python blender/art.py <name> draft=1 out=build/art     # 350 x 400, under a minute: judge the composition
/opt/blender-venv/bin/python blender/art.py <name>                           # 700 x 800 -> assets/spells/<name>.webp
```

Blender as a module: `python3.13 -m venv /opt/blender-venv && /opt/blender-venv/bin/pip install bpy==5.3.1 numpy pillow` (take the newest `bpy` that installs if that one does not).
Own pictures go into a file of their own, `blender/art_<group>.py`, which starts with `from art import *` (and `import math`); every picture is one function with `@art`, named like its file.
Improve `art.py` only by adding helpers at the end of a section; other people are using it at the same time.

## What the best spell pictures of other games have in common

One gesture, one victim, one light. Almost none shows a figure simply standing there. The viewpoint is part of the idea. The effect itself is ONE big shape (a blade, a star, a mouth, a ring) that is still understood at the size of a stamp.

The three first pictures in `art.py` look expensive but fail there: the star hides behind the body, the shield outshines the sword, two equal ghosts instead of one that rises, everything one flat colour. The rows below correct that.

## Rules

0. **Before anything else the hand-size test: at 58 x 66 px a stranger names the effect in one second.** If the old picture in `assets/spells/` does that better, the new one is not finished.

1. The instant just before or at the hit, never the calm before.
2. Someone does it, someone suffers or receives it: what changes in the game must change in the picture.
3. The action runs from corner to corner; no symmetrical front views, except where the scene says so.
4. The deed itself is the light, everything else is darker. Clear light and dark first, colour second. Faces and hands are readable: always a cool or warm lamp from the front side.
5. Go close: the main figure fills about three quarters of the height; one part may be cut by an edge, one part comes towards us.
6. Three layers: something dark and blurred in front, the action, a pale place behind it.
7. One colour family and one accent per picture (the deck's main colour: `DECK` in `viewer/look.js`). Do not make them all orange.
8. What the card hides (measured on the real card). Everything important lies between 12 and 88 % across and 4 and 79 % down (feet at 78 %; the name lies at 81 to 87 %, the plate from 90 %); for `sign_*` and `way_*` pictures (gold frame) between 16 and 84 % across and 4 and 69 % down (name 71 to 76 %, plate from 78 %).
9. Few sparks, thin mist. At most a third of the picture is almost black (it was a half, and a dozen pictures were nothing but black at hand size): the main figure and the place behind it are always out of the dark. Fog in the deck colour over everything looks cheap.
10. Test: shrunk to 64 x 73 and in grey one must still see what happens. Next to the others of the deck it must not be mistaken for one of them.

Taste of the owner: serious, clean but detailed, smooth and round, high-end. Everything is original: no scene, symbol or figure from an existing game or card. People are clothed or armoured adults with covered faces.
A story runs through the set: Solhart swears the oath (equip), loses the crown (sign_candy) and rises as the dead king's servant (sign_undead); nobody else is the victim twice.
Look at every draft at full size, compare it with the three first pictures, and redo it until it is at least as good; three to six drafts each are normal. Check for: monsters sinking into or floating over the ground, a stiff idle pose where an attack pose would be better, limbs through bodies, the face in the dark, stray effect meshes, black surfaces.

## Eight habits (art director, after measuring us against 16 professional spell cards)

Our first drafts got 4, 3.5 and 3 out of 10: "we photograph a figure on a stand, they cut a moment out of a fight". Where these differ from the rules above, these win.

1. **Cut into the figure.** No whole figure standing on its feet. The main figure is 100 to 130 % of the picture height, cut at knee or hip, at least 60 % of the width. Visible height = distance x 36 / lens; make it .8 to .95 x the monster's height. Go near (2 to 3 units), lens 28 to 36, camera at hip height or lower, looking up. Small figures only when "tiny against huge" is the story. In `field_` pictures the shape of the boss fills the frame, in `way_` pictures the medal is the main figure.
2. **Face and weapon first.** Three-quarter front view, eyes visible, weapon away from the body so that its outline stands free. `<slug>_card.webp` is the least your pose must reach. Try several seconds of attack and summon, never idle. Filled black, can one still tell what it does?
3. **One light, and it is the deed.** The brightest spot is the spell; it touches or crosses the figure. Its lamp is 5 to 8 times stronger than the rest. The figures' own glow stays low (`hero(glow=.5)`) unless it is the deed. One weak cool or warm fill for the face.
4. **Light against dark.** Dark figure before a light place or light figure before a dark one, decided before the first lamp. About a fifth of the picture really dark, a quarter really light. Always an edge light from behind.
5. **Big shapes instead of sparkles.** Two to four broad sweeps (`sweep()`: bands of light; or a wave, smoke, cloth, flying stone) cross the whole picture, one of them in front of the figure. At most 40 sparks, all flying in the direction of the action.
6. **Colour only where the light is.** Shadows, ground, sky and mist nearly neutral (blue-black, grey-violet, brown-black); the strong colour belongs to the light, plus one small opposite accent. Never background and figure in the same colour. Mist neutral and thin.
7. **No empty background, no mush.** Behind the figure one large simple readable shape (gate, cloud, wave, claw, broken wall) in two or three tones, paler with distance; camera f about 5. In front one or two big dark blurred pieces in the lower corners. No floor discs, no stage circles.
8. **Material that has lived.** `hero(wear=1)` gives bumps, worn edges and dark hollows; no lacquer except on gems. No painter's filter (tested, looks cheap).

`smite` in `art.py` shows the habits in one picture (score of the picture itself still to be raised: a longer tail, calmer light on the body).
Reviewers accept from 7 out of 10; 5 and 6 come back with three changes, below 5 needs a new composition.

## Learned from the first finished pictures (both reviewers)

1. **The one it happens to must know it.** Never an everyday pose with an effect beside it: off balance, limbs spread, head turned to the danger, lit by the thing that hits it, and something on it breaks, bends or goes out. Serious, never a joke.
2. **Whose effect is it?** A card that helps your monster must not look like a threat to it (the giant shadow has to grow from the cat's own paws).
3. **Cut at knee or hip**, 100 % of the height and more, except where tiny against huge is the story. The reviewers found no figure large enough.
4. **The monsters' own lights compete with the spell:** turn them down to a tenth of it before the first draft. A dark gap between the spell and the body, or they melt together at hand size.
5. **Smooth equals toy.** Whatever is near us (slabs, stone, skin, plates) needs grain, chipped edges, uneven colour. Stone is dark and rough, not lilac plaster. Cracks are broad and uneven, never a net of neon wire. Feet and knees touch the ground and their shadows.
6. **Colour from the deck, not from habit.** Orange only for fire. Look at the picture beside your last three. Same development settings and the same camera f everywhere, so that all are equally sharp.
7. **Separate figure and background** (the point that lifts most pictures most). In grey the outline of head and weapon is readable all the way round, about two stops of difference to what lies behind. If not: first take the colour out of world light and mist, then darken the background, only then add lamps.
8. **Vary the layout** inside a series, and keep one recognisable piece of the place. Yardstick: `assets/spells/sign_dragon.webp`, the first accepted picture. No pixel-grid dinosaur (a web browser has one).

## Scenes

Monster files: `assets/monsters/<slug>/<slug>.glb` (clips `idle attack defend summon`; times of the hit in the `.json`). Pictures of all monsters: `<slug>_card.webp`.

### Not finished (25 December)
The scene in the source and in the rows below is newer than the picture in `assets/spells`; the picture is still the old one. Render with `art.py <name>`, look at it, then replace it.
- Tried small and good: `mend` (the head of Quarrix must show inside the heart), `burn`, `field_arcade`, `way_garden`; `sign_garden` waits for the new Mantissa.
- Changed since the last trial, so try small first: `smite`, `way_dino`, `way_fish`, `way_candy` and `sign_tech` (Ronix, Kaizuro and Tyrannode are black now, the shipped `sign_tech` shows the white ones), `way_dragon` (new Cindermaw).
- `dusk` is a trial of 350 x 400 brought to full size: render it once in full.

### Ordinary spells and traps — `art_spells.py`
| file | card and effect | scene |
|---|---|---|
| equip | Oathbound Blade: one monster +700 attack | white and gold. Solhart; the shield is out of the light or out of the frame. The sword runs corner to corner: the steel ends at its usual length and the rest of the blade is pure light, that is the +700. No wheel behind the head |
| smite | Star of Ruin: destroys the strongest rival monster | cold blue stone against one hot star. Gorrath, all stone already, turns his face away; the star strikes his shoulder, a horn breaks off, white cracks run through the whole body. Only the star is warm |
| mend | Sacred Spring: +1000 life | turquoise. Out of the spring rise two jets of clear water that meet as one great heart; small Quarrix stands in it and lifts his head. The heart is the picture, he is only the measure. Rose light goes up from him. Everything rises here, as everything falls in burn |
| burn | Rain of Cinders: rival −800 life | black and orange. WE are the target: the dark edge of our own shield in front, the first cinder has just hit it. Pyrelle a black hat silhouette high above. Round glowing coals, no teardrops |
| draw | Vault of Ages: draw two cards | gold on violet. The great vault opens only a slit; Tickit bursts out of the gold light, claws and two cards towards us (do not water this down) |
| revive | Dawn of the Fallen: strongest fallen one returns in defence | rose dawn. Heliandros kneels behind the shield, half still grey stone, half alive; the chips fly towards the sunrise |
| hush | Bell of Silence: the rival cannot attack | grey-blue. Onibara's club has stopped a hand's breadth above small Wraithel, who does not even look up. One ring of sound goes out from Wraithel's own bell; Onibara is grey and still. No second bell; in the shadow of the bell only two green lights |
| gale | Sundering Gale: destroys the rival's set cards | silver-green. Aquilorn beats his wings; from the floor we see cards torn up, one splits right before us |
| mirror | Vengeful Mirror (trap): the attacker is destroyed | magenta. Shizuren lunges at the glass; the reflection is already outside and strikes first. The real one dark, the reflection pure magenta (do not water this down) |
| pit | Maw of the Deep (trap): a summoned monster is destroyed | deep blue with one warm lamp. The summoning light is the BAIT: the glowing ring under the newcomer is the lantern on Lanternmaw's forehead, the teeth already come through the floor all round. The victim is Vectorion, proud, wings spread, not yet looking down |
| deny | Severed Word (trap): the rival's card is stopped | wine red. The word is a strip of light with signs (never letters); Kasaguro's dark blade has gone through it, the half behind the cut is ash already and crumbles |
| dusk | Curtain of Dusk: one monster turns face down | sunset behind, and a heavy evening-blue cloth with a gold hem comes down over a great king (Hollowmere); only his feet and his sword still show. The cloth is a real simulation (`drape()`): it must have fallen far enough, or it is only a scarf |
| bolt | Storm Needle: destroys one card behind the monsters | storm blue. One needle of lightning, thin and white, through one card on a stone table; the cracks run out from the hole. Nothing else happens: gale sweeps, this one stabs |

### Signature spells — `art_signs.py`
| file | card and effect | scene |
|---|---|---|
| sign_dragon | Call of the Elder Wyrm: one more summon | small Dravenna raises the lance; the mountain behind opens one eye, at least as big as she is (do not water this down) |
| sign_magician | Falling Constellation: −500 life per rune | from the side: Vesper tears the whole constellation out of the sky. The runes hang on ONE line of light that cracks like a whip from top left to bottom right; the first rune has already struck |
| sign_fish | Drowning Current: strongest rival monster back to the hand | in the throat of Maelstra's whirlpool the brass king Boilerheart spins away on his back, his furnace heart the only orange dot in all the blue |
| sign_tech | Core Salvage: a fallen machine makes another stronger | Tyrannode's huge dead head lies in front, one eye going out. Kaizuro stands on it and holds up the torn-out core; its cables still hang down, its light runs down the arm into the sword. No disc in a chest |
| sign_sports | Call the Champion: a monster changes for a bigger one | the gate of the stadium stands open, all light; Uppercroc fills it and beats his gloves together. Small Kitsune at the side points up at him. Nobody hits anybody: big one comes, small one goes |
| sign_myth | The Seals of Dawn: five lit seals win | this card wins the duel: the most precious picture of all. Anubrax fills the temple gate, wings spread as the wall, arrows shatter on them. Five seals (`assets/cards/seal.glb`) in an arc over the wings, four burning, the fifth just catching light. May be symmetrical, like an altar |
| sign_undead | Grave Dominion: the strongest fallen one of either side rises | ONE rises, and he was the enemy's: Solhart comes out of the open grave to the waist at Hollowmere's feet, the crown of rays bowed, one shoulder still white and gold, the rest green ghost fire. Hollowmere stands over him with an outstretched hand. No other ghosts; dark night, green only on the risen one |
| sign_garden | Crimson Harvest: +600 life per monster | from all four corners the petals stream to Mantissa and close to one great rose before her crossed blades. She stands still and looks at us |
| sign_dino | Primal Fury: one monster attacks twice | the claw marks are in FRONT: the first glowing slash runs through a stone slab between us and Spinarok, the second is just opening beside it. Two big parallel strokes must read at hand size |
| sign_shadow | Moonless Arrival: a small monster is set face down | Inkit slips under a face-down card in the moonlight; only the tail and one eye still show; the edge of the card glints like a blade |
| sign_candy | Melting Crown: all rivals −400 | Soufflara pours hot sugar; Solhart's crown and sword bend like wax (do not water this down) |
| sign_clockwork | The Stopped Hour: the rival cannot summon | from above: the rival's summoning circle IS a clock face in the floor. Gyrelle rams the great hand into it like a bolt. Frostvane's head and one wing are through, the rest stays unborn light |
| sign_arcade | One More Life: one more life, +300 | a cracked, dim Joystrix on her knees; a bright one steps out of her, blocks flying into place |

### Home grounds — `art_fields.py`
`field_<deck>` for all 13 decks, Hallowed Ground: all your monsters +500. The PLACE is the hero and takes two thirds of the picture; a small monster stands in it, brave, and the place itself forms the boss, every time out of something else (never simply a big shadow thirteen times). Each with its own camera, hour, light and weather.

| deck | small one | the boss is made of |
|---|---|---|
| dragon | Quarrix | crater smoke, lit from below: Tricoryx's three heads |
| magician | Morelin | stars joined by thin lines: Bibliarch's wings |
| fish | Corallance | a dark shape crossing the bright surface far above: Thalgrim, like a ship's hull |
| tech | Apix | dock lamps going on in rows: Tyrannode's outline |
| sports | Kitsune | four floodlight shadows that meet as Uppercroc |
| myth | Gargolet | a sunrise shadow on the temple front: Anubrax, wings spread |
| undead | Skullip | lantern mist: Charonyx and the boat |
| garden | Briarlop | tree crowns and two sun spots: Sylvagrand's face |
| dino | Domelet | the fossil in the canyon wall: Spinarok's sail, seeming to move in the evening light |
| shadow | Inkit | a figure behind a lit paper wall: Onibara |
| candy | Jellop | the reflection in the sugar-glazed floor: Marchipane |
| clockwork | Tickit | engine steam, a signal lamp as its heart: Boilerheart |
| arcade | Joystrix | lit windows of the skyline: Hiscorion |

### Deck powers — `art_ways.py`
`way_<deck>`. The deck's emblem is there as a heavy medal (`medal()`), and the power acts on it. The medal is always clearly seen, about a third to half of the width, but never alone in the middle of nothing.
| file | card and effect | scene |
|---|---|---|
| way_dragon | Wyrmblood: bosses cost one tribute | two flames before the medal: one burns, the other is only smoke; one tribute was enough, and Cindermaw's claw is already there |
| way_magician | Arcane Rite: +100 per spell | Ozymar's glowing tablets circle the medal, a new one just leaps out of it, each brighter than the last |
| way_fish | Endless Tide: a fallen one is replaced | a wave breaks over it; Razorfin falls back, Corallance already rides out |
| way_tech | Iron Ascent: +300 every turn | the medal is a lift platform tilted towards us; Fornax-07 rises on it, seen from far below. Three rings of light under it, dim, brighter, white; with each ring more armour snaps on. No disc in a chest |
| way_sports | Fresh Legs: attack, then change places | the medal is the relay baton: Boundra, sinking back below, has thrown it, Strikara takes it in full jump above. One diagonal: tired, medal, fresh |
| way_myth | Unbroken Wall: +1000 in defence | the inside of the wall: the medal is the boss of a great gate, Gorrath braces his back against it, heels dug in; the fire outside shines in only through the cracks round the medal |
| way_undead | Restless Dead: small ones come back | the medal is a sunken gravestone; Skullip digs himself out beneath it |
| way_garden | Blood Thorns: life from the rival | show who pays: at one end the thorns have drained a grey, empty knight's shield, at the other the flower opens blood red, a red stream runs over from one to the other; the medal in the middle. Few brambles, thick ones |
| way_dino | Crushing Advance: +200, through defenders | Tricerion comes straight at us, head down, the medal before his muzzle like a ram; the two halves of the shield that stood in the way fly past left and right |
| way_shadow | Veiled Blade: turning up destroys one | the blade has struck: Corvaine closes the fan before his face, a hair-thin cut of light runs through the medal, the upper part has slipped a finger's width |
| way_candy | Honeyed Chains: attackers −500 | honey runs over the medal and hardens into chains; Ronix hangs in them in the middle of his lunge and does not come through. He is black now: keep the place behind him pale rose, so that he reads small |
| way_clockwork | Gathering Hour: +600 for those who wait | the medal is a flywheel; Pistonne crouches behind it, spring pressed tight, the hand just before twelve |
| way_arcade | Twice Risen: two lives each | the emblem is a heart already, no other hearts: large and from the front, one half grey and falling apart, the other lit; Blockard stands behind it and presses the two together with both hands |

### Egypt and Norse — `art_egypt_norse.py`
Columns, ships and beasts come from `grounds/egypt.py` and `grounds/norse.py`, signs and knots from `frieze.py`. The battlegrounds themselves are packed for the web and cannot be read by Blender; `under(deck)` gives their sky.
| file | card and effect | scene |
|---|---|---|
| field_egypt | Hallowed Ground: +500 | the painted wall: small Khepsol rolls his ball into the beam of the first sun; behind him, as a relief before the second, the king he may become: Khepharon |
| way_egypt | Sleeper's Curse: who beats one of them pays with life | Dravenna has just cracked the seal; Mantepher's spirit rises over her, and she turns to sand from the feet up |
| sign_egypt | The Weighing: the strongest of each side falls | a great scale before the sun, Khepharon behind it; Drakhavn and Cindermaw crumble in the bowls and run out as sand |
| field_norse | Hallowed Ground: +500 | Ambolt beside the rib of an old ship; the northern lights over the fjord are Drakhavn, the longship dragon |
| way_norse | Blood of Winter: the more life lost, the stronger the blow | red winter sun; the seal is split, Drakhavn roars over it, the red light runs back to him |
| sign_norse | The Long Winter: every monster falls | the frozen wave spares neither side: Steinbjorn is ice already, Cindermaw up to the hips |

### The older decks with their new creatures — `art_decks.py`
These functions take the place of the ones of the same name in `art_fields.py`, `art_ways.py` and `art_signs.py`, whose heroes have retired (`tools/rest.txt`).
| file | card and effect | scene |
|---|---|---|
| field_garden | Hallowed Ground: +500 | sunrise in the glass house: Taraxleon shakes out his seeds, behind him Sylvagrand opens his eyes |
| way_garden | Blood Thorns: life from the rival | brambles from the seal hold Vargrim; he pales, his life runs red into Snaptrix behind the flower |
| sign_garden | Crimson Harvest: life for every monster, yours and the rival's | from Taraxleon and from Cindermaw red petals stream to Girasolde in the poppy field |
| field_candy | Hallowed Ground: +500 | Cupalier with his lance; the cloud over the sugar palace is Torteron |
| way_candy | Honeyed Chains: who fights yours loses ATK and stands still | honey from the seal holds Asterax by axe, arm and head |
| sign_candy | Melting Crown: all rivals weaker | Torteron pours glaze over Trileon, whose crown runs down |
| field_myth | Hallowed Ground: +500 | Aurippos rears on the steps; the roof of the temple on the hill is Stylodrax, wings open |
| way_myth | Unbroken Wall: more DEF in defence | fire breaks on the seal; behind it Tholodon with his temple does not move |
| sign_myth | The Seals of Dawn: five lit seals win | Stylodrax with both gables spread, four seals burn over him, the fifth not yet |
| field_pixel | Hallowed Ground: +500 | Lupixel before the last gap; behind the hills of blocks Draxelor waits before the square sun |
| way_pixel | Twice Risen: two lives | the heart put together from a dead and a living half, Cubolossus stands behind it |
| sign_pixel | One More Life | the grey Voxalier falls to blocks, the new one stands up out of him, larger |

## Renewal, December 25: the pictures show the new monsters
Most monsters have a new look (`blender/decks/_JUDGE.md`). Every deck renews its own pictures: `field_<deck>`, `sign_<deck>`, `way_<deck>` and the shared ones it was given.
- Own file `blender/art_x_<deck>.py` (it is read after the others, so a function with the same name replaces the old picture). Do not edit the other art files.
- Look first: a picture that shows only monsters which are still current, and that is good, stays. Say so in your line.
- Use the new monsters as they are in the game (`<slug>_web.glb`). Many are now THINGS without a face: a tank, a burger, a clock tower. They act by what they do (fire, fall, strike, open), not by a look; never give them a face again.
- The effect must not change its meaning: read what the card does in `game/cards.js` and `game/rules.js` before you draw it.
- The owner's taste: one clear thing, few parts, dark and calm, one light in the colour of the deck, no toy figures, no crowd.
- Judge drafts at 58 x 66 px next to the old picture. At most three drafts per picture, then the finished one at 700 x 800.

## The card and the interface

There are two kinds of card, monster and spell, and nothing on them has to be decoded. `viewer/print.js` says what stands where, `viewer/cards.css` and `game/cards.js` print it (in the hand and on the table).

- The picture fills the card: a painting by `blender/paint.py` (`<slug>_pic.webp`). The whole body is in it. What is known by its shape (a dish, a knot) stands upright, seen a little from above; corrections for single monsters stand in `blender/paint.json`.
- A flat frame, gold for a monster, green for a spell. The name, only where the card is large.
- A red label with the attack, a blue one with the defence, in full hundreds (2900). A coin with the number of monsters it costs.
- What it does stands beside the card in one plain sentence when it is touched.

The interface (`game/skin.css`) is clear glass that bends the light at its rim, with flat signs of one colour (`tools/icons.mjs` draws them into `viewer/icons.css`). On the table they are white; a sheet that is read is frosted white with dark ink. The only other colour is the deck's own, on the one thing you would do now. A weak phone gets darker glass without blur (`data-tier`).
