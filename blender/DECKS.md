# The deck book: one deck, one design idea

**First read `decks/_JUDGE.md`: the owner's measured taste and the order for this round. Also newer than this file: `decks/_COOL.md` (cool, not creepy; two cover monsters for every deck) and `decks/_DUEL.md` (what makes a duel monster). They win where they differ.**

Word of the project owner (25 December). It stands above BRIEFS.md wherever the two differ.

> Each deck should focus on one genre or one common design element. We can have many more decks, but the units of a deck need to look consistent.
> I feel like our assets have too many shapes but lack texture and details.

## Few shapes, rich surface

`brush.py` paints design into the texture, pixel by pixel, with relief: `part.brush(fn)`. Read its head and `examples/brush_demo.py`; `examples/brush.webp`
shows four plain bodies of 5,600 triangles together, all the rest is painted. This is the way to detail from now on.

Measured on all 145 monsters: the typical one has 367 loose pieces, 265 of them tiny, which eat half of the triangles for a fifth of the surface, and cut its texture into thousands of snippets, so that one pixel is 9 mm wide. The best ones
(domelet, pipraptor, tricerion, spinarok) have about 70 pieces, the first two 3 mm a pixel. Every monster we have is judged in `decks/_REVIEW.md` (read the part on your deck); how to reach the look, with sources and a proposal for each deck: `decks/_LOOK.md`. So fewer pieces also means sharper paint.

1. **Shapes:** 1 to 3 big forms make the outline, 5 to 9 middle forms, at most 20 small parts. A row of teeth, the claws of a foot, a string of beads count as one: join them into one part. Hard limit: **80 loose pieces, a boss 120**. Nothing smaller than 4 percent of the
   height is its own geometry, except eyes, teeth and claws. Geometry only where it changes the outline; scales, small folds, rivets, gold trims are painted. Rounded edges, `soft=1`.
2. **Triangles:** aim at 25,000 for a small one, 35,000 medium, 50,000 boss, effects included; 45,000 and 70,000 are the ceiling.
3. **Every large surface is painted in five steps:** a gradient (brightness about 60 percent at the feet, 80 at the hips, 100 at chest and head); `t.hollow` shaded towards the neighbouring hue (warm bodies to wine red, blue ones to violet, never grey or black); the pattern that belongs to the subject,
   full above the hips and half as strong below; one clean trim or seam; a soft band of light on the shoulder of the form. Relief of 3 to 15 mm.
4. **Size of the paint:** no line thinner than 0.8 percent of the height (13 mm on a small one, 26 on a boss), no pattern that repeats finer than 3 percent (5 to 10 cm).
5. **Rest:** whole parts stay calm (thighs, upper arms, belly, back of a cape), 60 to 70 percent of the surface, not a little everywhere. The strongest colour and the strongest contrast of light and dark stand at one place, the head or the chest, on at most a tenth of the surface.
6. **Colour:** 60 percent the deck's main colour, 30 its second, 10 accent. Look at the picture in grey: head and body must differ.
7. **Materials:** three on a monster: matt things matt, metal clearly shiny, at most one glossy thing besides the eyes. The game lays fine grain over them by itself (game/surface.js), so paint no noise.
   A part with `.brush(fn)` stays plain (shine of its material, no grain). To choose: `part.tile('fur')`, `part.tile('lacquer', plain=True)` for glaze and porcelain, `part.tile('plain')`; tiles: weave brocade leather scales hide hammered brushed bone stone lacquer skin hair bark veins crystal fur.
   Files built before 06:00 of 25 December: run `node tools/paint.mjs` once (no names = all unpainted).
8. **No fields of equal dots or holes, no fine stripes of high contrast:** they flicker when small and make some players unwell. Spots and pores differ in size at least 1 to 3 and cover at most a tenth.
9. **Rank:** small = body, the family's pattern, the sign. Medium = and a second material. Boss = and one unique big form and one light. The boss obeys the deck's rule too.
10. **Real knowledge first.** Look up how the real thing is built (the species, the cake, the breed, the ship), take its three most telling features and exaggerate them.
11. **Proud, not childish.** Cakes and puppies may be charming, but they stand like fighters. People: real proportions, real posture, adult, fully clothed, faces covered (`human.py`).
12. **Calm effects.** A player got a headache: no white flashes, no strobe, no full-screen light, no streaks. Short soft arcs, rings, crumbs, water, sparks.
13. Our own designs, names and signs. Copy no card, no character, no logo of any game or brand. The spirit to reach: fresh, bright, clean; not dirty, noisy, dark.

For single decks. Pixel: one cube of 10 cm for all, 16 cubes high for a small one, 24 medium, 32 boss, no turned cube at rest. Cake: pores, glaze rim and cut layers are painted, the top and bottom rim of a sponge is darker, cream is modelled as one swirl. Trooper, Starship, Racer: panel lines,
numbers and warning marks are painted, gathered at two or three places, never spread evenly.

## One family

Before the first model, write the deck's sheet (`blender/decks/<deck>.md`, one page): building rule, three materials, three colours with numbers, the **sign of the family** (one painted mark every member carries at the same kind of place),
how the eyes look, how small, medium and boss differ, and the list of eight: 3 small (level 3 or 4), 3 medium (5 or 6), 2 bosses (7 or 8), each a different outline and a different job in play.
Put the shared parts and painters into one file, `blender/decks/<deck>.py`, and let every monster of the deck import it: that keeps them one family. Test: eight black outlines side by side differ, eight colour patches side by side look the same.

## The decks

Place, colour, graveyard, cards and way of playing of the new ones: `decks/_WORLD.md`.

| Deck | One idea |
| --- | --- |
| Dragon | Dragons and the warriors who wear their dragon: each warrior carries the scales, horns and colours of one dragon, and the fused boss joins the pair (rider and dragon grown into one). Crimson |
| Candy, as **Cake** | Every monster is one kind of cake: Swiss roll, cupcake, cheesecake, fruit tart, doughnut, macaron, layer cake; the bosses are a croquembouche and a wedding cake. Sponge, cream, glaze, fruit. Pink |
| Arcade and Tech, as **Pixel** | Everything is built of cubes on one grid, like a picture of pixels in three dimensions; parts float a little apart and click together when they strike. Cyan on black or white |
| Dino | Real dinosaurs only, one species each, as a naturalist would paint them. No armour, no gear. Chestnut with one pattern each |
| Fish, as **Shark** | Fish, above all sharks, one species each: hammerhead, sawshark, whale shark, thresher, goblin shark, great white; the boss is a megalodon. Ocean blue, countershaded |
| **Topology** | Dragons whose body is one mathematical shape: ring, band with one side, linked rings, trefoil knot, bottle without inside, saddle, pretzel. Smooth white-violet skin with a fine painted net of lines that follows the shape |
| **Trooper** | Armoured infantry of a far future: heavy round plates, short capes, big guns, a landing capsule, a walking fortress as boss. Grim and heroic. Olive and bone with one signal yellow |
| **Bird** | One bird species each, wings that really fold: kingfisher, owl, secretary bird, shoebill, peacock, cassowary, eagle; the boss a giant condor. Feather rows painted. Sky blue and white |
| **Starship** | One fleet of living spaceships, from drone to flagship, with one hull line, one engine shape, one kind of window. Pearl white with orange |
| Racer | One racing team of flying machines of the future: every one another class, one livery, engine rings instead of wheels, a grille for a mouth. Acid lime `#c6e61e` with black and white; red only as a small accent (Dragon is the red deck) |
| **Puppy** | One dog breed each, brave little guardians and their grown leaders: corgi, shiba, dachshund, border collie, bulldog, husky, great dane; painted coats and collars. Warm cream and red collar |
| Garden, as **Plant** | One plant species each, the body grown from its own leaves and flower: sunflower, venus flytrap, cactus, lotus, mushroom, pumpkin, bamboo; the boss an old tree. Leaf green |
| Myth, as **Greek** | Beasts of living marble that carry a piece of a temple: roof, columns, vase, theatre mask, sun wheel. Marble, olive and honey gold. No wreath, no meander inside a ring |
| **Egypt** | One insect each, dressed as a tomb treasure: scarab, scorpion, mantis, moth, wasp; lapis inlay, gold bands, painted wings with our own signs |
| **Norse** | Beasts of the north with one element each: runestones, shields, a longship, the northern lights. Ice grey, iron and knotwork |
| Shadow, as **Yokai** | Night spirits of old Japan: lacquer, paper, rope, brush-painted waves and clouds. Midnight indigo and vermilion |
| Tech | Machines without joints: black and white shells held together by magnetism, glowing gaps, rings of light. Black with cyan |
| Magician | Living pop-up books: every monster unfolds out of a volume. Violet covers, cream paper, gilt edges |
| Sports | Animals made of sports gear: ball, shoe, glove, racket, stadium. Orange, white and navy; no brand, no stripes on shoes, single digits only |
| Undead | Necromancers in black lace and their small servants (tokens). Teal, black and bone |
| Clockwork | Beasts that are timepieces: tower clock, cuckoo clock, hourglass, alarm clock, sundial. Copper, enamel white and blue |
| **Puppet** | A travelling puppet stage: string, glove, box and shadow puppets, and the one who pulls. Wine red, cream and gold |
| **Hero** | One masked hero and the forms the spells give: same body, other helmet, weapon and colour. Magenta |
| **Kitchen** | Ingredients are small animals, sandwiches are big ones; recipes stack them. Tomato red, bread and salad green |

## Signs

No number that stands for hatred (14, 18, 28, 88 and the like, also not by two equal ones side by side), no wreath with a meander, no whirls with bent arms in a ring, no brand marks (parallel slanted stripes, double chevrons), no letters.

## Work

- Existing decks: keep what fits the idea and repaint it with the brush, rework what nearly fits (same slug, name, level, ATK, DEF), and build a new monster (new slug) where the subject is wrong. Remove nothing: note in the sheet which old monster each new one is meant to replace; the coordinating session changes the game.
- Order: sheet, shared file, then **three pilots (one small, one medium, one boss)**, push, report. Go on at once with the other five; corrections arrive while you work.
- Clips `idle`, `attack`, `defend`, `summon` as in README.md. Final build with 2048 texture, card art, `node tools/web.mjs <slug>`; the web file near 1 MB, at most 1.8 for a boss.
- Commit script, `<slug>.json`, `<slug>_art.png` and `<slug>_web.glb`. **Never commit the big `<slug>.glb`**: the repository is already huge, and the script makes it again in a minute.
- Judge from the game's camera (yaw -135 and 45, pitch 58) and from 1.5 m at the head. Put the finished deck side by side in one picture `blender/decks/<deck>.webp` (at most 300 KB).

## How a deck is made by one session

- **Read:** this file, README.md, `brush.py` with `examples/brush_demo.py` and `examples/brush.webp`, `forge.py`; for people `human.py` with `monsters/hoplyon.py`.
- **Set up:** `python3.13 -m venv /opt/blender-venv && /opt/blender-venv/bin/pip install bpy==5.3.1 numpy pillow` and `npm install`. Chromium for the sheets is there. At most two Blender jobs at a time.
- **Judge:** after every build draw sheets, open the pictures and be harsh: outline, head, painted surface from 1.5 m, game camera, does it look like its family. A repainted monster is delivered only if it is clearly better than before.
- **Names:** original, one word, in the manner of the existing ones. Card stats like monsters of the same level in assets/monsters/index.json.
- **Deliver** on the branch you were given, which many others push to, only your own files: `blender/decks/<deck>.md .py .webp`, `blender/monsters/<slug>.py`, `assets/monsters/<slug>/` with `.json _art.png _web.glb`. No index.json, no `_card.webp`, no game code, no change to
  forge.py or brush.py: what is missing there goes into your deck's file, and you say so in the report. If a push collides: `git fetch origin <branch> && git merge --no-edit --autostash FETCH_HEAD`, push again. Never force-push, open no pull request, put no person's name, address or AI model name into files or commits (the
  usual commit trailer is fine), spend no money. If something is refused for another reason, stop that step and report it.
- **Report** after the three pilots and at the end, at most 120 words: slugs, triangles, size of the web files, what is still weak, path of the picture. Nobody answers at night: decide within this book.
