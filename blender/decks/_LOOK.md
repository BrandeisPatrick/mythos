# Look book: few shapes, painted richly

Goes with `blender/DECKS.md` and `blender/brush.py`. Every rule has a number and its ground: **[S1..]** a source below, **[M]** measured on our 145 models,
**[H]** our own number, where the source gives only the direction. Miss a number only with a reason in the deck's sheet.

## 1. Form
- **1 to 3 big** forms (over 40% of the height) make the outline, **5 to 9 middle** ones (12 to 40%), **at most 20 small** parts. A row of teeth, the claws of a foot, a string of beads count as one: join them. [S1, H]
- At most **80 loose pieces** in the file, a boss 120. Our four best have 63 to 76, the typical one 367. [M]
- **Nothing under 4% of the height as its own geometry** except eyes, teeth, claws. Geometry only where it changes the outline; scales, folds, rivets, gold trims, panel lines are painted. [S1, S2]
- Black outline test at 100 px: the six of a deck differ. Rounded edges everywhere, `soft=1`.
- Triangles, effects included: small **25,000**, medium **35,000**, boss **50,000** (ceiling 45,000 and 70,000). A comparable stylised creature has 12,000. [S1, H] They weigh more in our files than the pictures (0.6 against 0.36 MB). [M]

## 2. Rest
- **65% of the surface is quiet**: gradient only. Whole parts rest (thigh, upper arm, belly, back of the cape), not a little everywhere. [S2, S4, H]
- Detail sits in **2 places**: head, and chest or weapon. The strongest light-dark contrast and the strongest colour only at one of them, on at most 10% of the surface. [S1, S3, H]

## 3. Colour and light in the paint
- **60 / 30 / 10**: main colour of the deck, second, accent. 3 colours and one neutral. [S2, H]
- **Bottom to top:** brightness 60% at the feet, 80% at the hips, 100% at chest and head. Pattern in full contrast above the hips, half below. [direction S1, S3; numbers H]
- **Hollows** (`t.hollow`): 35 to 50% darker and richer, warm bodies towards wine red, blue ones towards violet. Never grey, never black. What lies above colours the shadow below it. [S5, H]
- **Light band** on the shoulder of each big form, 15 to 25% lighter, warm; edges of hard things 1 to 1.5% of the height wide, a third lighter. Soft, no scratches. [S5, S7, H]
- **Grey test:** picture without colour, at 64 px: head, body and weapon are still three different greys.

## 4. Material
- **3 materials**, 4 for a boss, that differ in shine: matt (skin, cloth, sponge), satin (lacquer, bone), shiny (metal, glass, glaze). Non-metals stay matt; one large shiny thing at most. [S6, H]
- Metal is painted light on dark with one clear bright band; the game's shader does it. No own highlights in the paint.
- The game lays the fine grain. **Paint no noise,** and do not paint scales where the game lays scales too.

## 5. Pattern and maps
- One **family pattern** per deck, one **sign** at the same place on every member. Line at least **0.8%** of the height (13, 19, 26 mm for 1.6, 2.4, 3.2 m), repeat at least **3%** (5, 7, 10 cm). Relief 3 to 15 mm. [M, H]
- Bands and embroidery only at hem, cuff, collar: 3 to 6% of the height wide. The main pattern runs along the form and fades out before the quiet part.
- **No fields of equal round holes or dots, no fine hard stripes.** Spots and pores vary 1:3 in size and cover at most 10%. They make some people unwell, and flicker when small. [S8, H]
- **One colour map** with everything in it: bake 2048, ship 1024 (level 7 and 8: 1536), WebP. Relief map 1024. No other pictures.
- **Over 50% of the picture used, one pixel at most 5 mm** on small and medium, 7 mm on a boss (today 26% and 9 mm; only domelet and pipraptor reach 3 mm). In a fight a figure fills up to three quarters of the screen: 300 to 900 real pixels. [M; the last from the camera's numbers, not from a phone]
- File: 1.0 MB, boss 1.8. Rough split: picture 400 KB, body 350, effects 80, motion and skeleton 200.

## 6. Family and rank
- Same building rule, same three materials, same three colours, same eyes, same sign. A boss obeys the rule as well. [S9]
- Use the three visual tiers in `docs/STYLE.md` for most decks. **A** babies are small, with a few round shapes. **B** important monsters stay small and carry rich painted detail. **C** aces are large and richly detailed. Give the ace a distinctive big shape. Keep a deck's own idea when the tiers do not fit, as in Hero.
- Compare the six together at the same camera scale. Check the outline on the table and the detail on a small card. A close crop can make a small monster look huge.

## 7. Forbidden
Plates on plates. Rows of loose spikes, feathers or scales. Gold wire as geometry. Halos and rings behind the head, unless the deck's rule. Hovering bits at rest. Clothes on a creature whose subject is a species. A second pattern on the same part.
Grain or dirt in the paint. Grey shade. White flashes. Any sign, name or outline of an existing game.

# The decks (rule / materials / colours / sign / small, medium, boss)

**Dragon.** One spine line from brow to tail; horns, chest, wing. / scaled hide, horn, wing skin (warriors: lacquered plate, horn, cloak like a wing). / crimson 60, dark wine 30, ember gold 10. / ember crack in the shape of a claw on the breast. / no wings or small ones; wings or a warrior; rider and dragon in one.
**Cake.** Body = a cut of cake, layers visible; limbs of the same dough. / sponge matt, cream satin, glaze shiny. / strawberry pink 60, cream 30, berry red 10. / slice cut out at the same angle, showing three layers. / one piece (roll, cupcake, doughnut); two storeys with fruit; tower. Sponge edge darker, as baked. [S11]
**Pixel.** 10 cm cubes on one grid, no other size, nothing turned at rest. / flat lacquer, black glass, glow. / cyan 60, black or white 30, yellow 10. / face as a picture of 8 x 8 squares. / 16, 24, 32 cubes high; the boss floats apart in three blocks. Neighbouring cubes merged, inner faces removed. [S12]
**Dino.** Skeleton and stance of the real species. / hide, horn or beak, eye. / chestnut 60, cream belly 30, one pattern colour 10. / dark band through the eye. / height by species; medium one weapon of nature; boss a giant with sail or jaws. No cuffs, blankets, beads.
**Shark.** One spindle, no neck; it swims, tail as the drive. / wet skin, white belly, teeth. / ocean blue 60, white 30, coral 10. / five gill slits with a coral rim. / slim; one exaggerated organ (hammer, saw, tail); megalodon with scars painted. Hard line between back and belly. No arms, no weapons.
**Topology.** Body = one closed curve or surface, head and tail grow out of it. / pearl skin, line net, eye. / white 60, violet 30, light blue 10. / net of lines that follows the surface, 7 to 10 cm meshes. / ring; band or two rings; knot or bottle. No plates, no horns but two.
**Trooper.** Round heavy plates on a dark suit, small head, shoulders 1.3 times normal width. / painted armour, rubbery suit, metal. / olive 60, bone 30, signal yellow 10. / yellow band across the left shoulder with a number. / light and running; heavy gun or shield; walking fortress. Panel lines and marks at 3 places only. [S13, S14] bulwarq and ignis07 can be the start.
**Bird.** Head and bill of the species twice as telling, wing in three painted rows. / feather, bill, leg. / sky blue 60, white 30, bill colour 10. / dark mask at the eye. / perching; walking or swooping; condor with half its height as a ruff. Loose feathers only at the wing tip, at most 7.
**Starship.** One spindle hull, one round engine, one row of windows. / hull lacquer, black glass, engine metal. / pearl 60, dark blue grey 30, orange 10. / orange ring around the bow. / one engine; two and a wing; three and a bridge. Panel lines wide apart, thick at two places. [S13]
**Racer.** Car first: wheels are limbs, windscreen the eyes. / lacquer, rubber, glass. / racing red 60, white 30, black 10. / the same start number field and stripe over the bonnet. / kart; rally, formula, muscle; truck or dragster. Tyre tread and grille painted.
**Puppy.** Skull, ears and tail of the breed; stands like a guard. / coat, leather collar, brass. / cream 60, breed colour 30, red 10. / red collar with one round tag. / chest height; armoured by coat alone; great dane. Coat = painted tufts along the form, real tufts at most 9.
**Plant.** Body grown from stem, leaf, flower; no person dressed in leaves. / leaf, petal, wood. / leaf green 60, one flower colour 30, pollen yellow 10. / flower opens as the face. / pot size; strong stem; old tree. Leaf veins painted, crown at most 7 leaf clouds.
**Greek.** Statue: marble body, gold in the breaks. / marble, gold, cloth. / marble 60, honey gold 30, olive green 10. / meander band at the hem. / relief, hero, god. **Egypt.** Animal head, straight shoulders, kilt. / sandstone, lapis, gold. / sand 60, lapis 30, gold 10. / painted eye of our own drawing on the collar.
**Norse.** Heavy, low, fur at the shoulders. / iron, fur, wood. / ice grey 60, iron 30, rune blue 10. / one knot band on the breast. **Yokai.** One thing of everyday that lives (lantern, umbrella, mask). / lacquer, paper, rope. / indigo 60, white paper 30, vermilion 10. / brushed wave at the hem. / thing; animal; demon.

# What the tools still lack (best first)

1. **Quiet grain for brushed parts.** The tiles of game/surface.js lie over the painting: chips on the glaze, cracks on painted belly plates. A layer `plain` (relief 0, tone .15), chosen for every part with `.brush()`.
2. **Thinner ink.** In viewer/toon.js `softNormals()`: pieces under 4% of the height get `soft` of length 0 (no line), under 12% length .0125 (half); the shader already scales with it. miHoYo steers the width of the line by vertex as well. [S15]
3. **Count at the build:** loose pieces, share of picture used, mm per pixel; warn above the limits. A working draft: `build/decks/count.py <file.glb>`.
4. **Better packing** in the final build: `uv.pack_islands(shape_method='CONCAVE')` after `smart_project`: domelet 46% to 60% used, but 47 seconds.
5. **Real occlusion per pixel.** `t.hollow` comes from points of the mesh; with big clean forms there are few. Cycles' Ambient Occlusion and Bevel nodes in the bake of the brush's inputs give fine shade under a brim and a light edge: tried on a ball and a cube, 1024 px, 6 seconds.
6. **One step for all:** `brush.body(t, main, second)` with gradient, hollows, light band as in section 3, so that every deck starts from the same light.
7. **Old orders to strike:** README.md "Layers: body, then armour, then trim, gems and straps" and "Colour comes from your vertex colours alone"; BRIEFS.md "three to five layers of".

# Sources (read, unless marked)

S1 80.lv/articles/designing-a-stylized-creature-in-zbrush-blender-marmoset-toolbag · S2 80.lv/articles/004adk-talking-about-stylized-character-art · S3 Valve, Dota 2 character art guide, help.steampowered.com/faqs/view/0688-7692-4D5A-1935 (only excerpts from the search; the page would not load)
S4 80.lv/articles/character-design-shape-language-and-readability · S5 80.lv/articles/the-craft-of-hand-painted-food-for-games · S6 80.lv/articles/stylized-character-production-tips-and-tricks · S7 80.lv/articles/how-to-enhance-hand-painting-with-blender-shaders-for-stylized-character-art
S8 unity.com/blog/half-past-yellow-creating-enemy-visuals-tempest-tower · S9 platinumgames.com/official-blog/article/13925 · S10 warhammer-community.com/en-gb/articles/P2ebrYxE (design team interview) · S11 80.lv/articles/how-to-texture-mouth-watering-black-forest-cake
S12 gamedeveloper.com/art/voxelart-styles-in-video-games (cubes stay on the grid; the 10 cm are ours) · S13 80.lv/articles/001agt-tips-for-mech-design-in-blender · S14 bricknerd.com, From Noise to Narrative, and warframe.com/en/steamworkshop/content-creator-art-style-guide
S15 miHoYo: docswell.com/s/UnityJapan/KWLQP5-unite-tokyo-20183rd (ramps in 1 to 3 steps, line width by vertex colour, crease lines) and slideshare.net/UnityTechnologiesJapan/210617-unity-dojo20211mihoyozhenzhongyi ("fresh, bright, clean" against "dirty, noisy, dark"; leave out what does not fit the style)

Not found: numbers for the triangles, picture sizes or light maps of Genshin's figures from miHoYo or anybody reliable. Figures that go round (about 23,500 polygons for one character) come from a seller's page.
