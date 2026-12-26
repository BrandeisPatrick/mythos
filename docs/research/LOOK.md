# How to make our monsters look like good anime: research

Marks: **[S]** = said by the makers themselves (talk, slides, interview; often through a press report of the talk). **[M]** = measured or computed here. **[J]** = my judgement, no source.
px below are CSS pixels on 844x390; at 2x one CSS px = 2 dots.

## The short answer
What makes a 3D monster read as anime is, in this order (the order is mine, the parts are the makers'): (1) **few, clear zones** of light and shade with a hard edge whose shape is clean, (2) **a shade colour of its own per material** (richer, shifted hue, never grey or black), (3) **highlights as drawn shapes**, from one light only, (4) **a line** round the form, (5) **less small texture inside each zone**, (6) **a tone curve that leaves the painted colours alone** and a background that is softer and quieter than the monster. We have today a soft step, a lot of grain, no line, and ACES. That is the look of a painted film figure, not of anime.

## The best single model for us: Monster Hunter Stories 3 (Capcom, 2026)
Same task: many monsters with scales, horns, shell, fur, seen near and far, must be made in bulk. Report of the CEDEC 2026 talk: [CGWORLD](https://cgworld.jp/article/202609-cedec-mhs3.html), [Famitsu](https://www.famitsu.com/article/202608/83946). [S]
- Shading: plain **N·L cut into two tones with a clear edge**, not a gradient. Five parts only: base colour, shade colour, second shade colour, fill light, rim light.
- Principle: "complexity inside symbolic information": keep the zones simple, put the richness **inside** the highlight (Rathalos' horn has blotchy colour only in its highlight, so it looks like ore).
- Softness of the edge and of the highlight are **fixed values per material** (shell is always shell). That gives unity and makes bulk work possible. Fur gets a blurred shade edge, everything else a sharp one.
- **Normal maps of monsters are cut back**: fewer places, less strength, so the shade does not break into crumbs but is not blank either.
- Highlight: Phong, **from the main light only** (all other lights give none, "too much information"). Where no highlight falls, an **edge highlight** (view·normal through a mask) fills the gap.
- Light from the surroundings goes **only into the shade colour**; the lit colour stays the painted one.
- Cast shadows on characters: blur first, **then cut with a step**: smooth outline, sharp edge.
- Lines: inverted hull on faces, plus lines from depth/normal over the picture; **for monsters the detection is turned down**, otherwise there are far too many lines.
- Background stays physically based with textures cleared of detail; characters are cel. A soft glow for characters only, which keeps saturation because only the brightest value is let through.
- Effects like water drip or pulsing light reuse the shade/highlight steps, no extra refraction.

## Techniques (what it does / how / cost on a phone / work for 138 monsters / source)

**1. Two tones + a narrow second shade, hard edge.** Eye: reads as drawn; form is clear at 80 px. How: cut N·L at a threshold instead of today's 0…0.24 ramp. Xrd: two tones at half ([4Gamer 1](https://www.4gamer.net/games/216/G021678/20140703095/)); MHS3: base, shade, second shade; the TV series Zoids Wild: **four colours: normal, shadow, second shadow, highlight** ([SIGGRAPH Asia 2021 course, OLM Digital](https://history.siggraph.org/wp-content/uploads/2025/09/2021-SA_Courses_Japanese-Animation-in-2021-To-CG-or-not-CG.pdf)). Blue Protocol: edge without gradient, and **light to shade 7:3, because 5:5 went flat against the light** ([Famitsu, CEDEC 2020](https://www.famitsu.com/news/202009/08205405.html)). [S] Cost: none (cheaper than now). Work: none, shader only.

**2. Shade colour per material, never multiplied grey.** Xrd found single-colour multiplied shade "monotonous" and gave every texture a second "shade tint" texture, times the ambient colour: skin goes reddish, cloth keeps the saturation of its dye ([4Gamer 1, page 2](https://www.4gamer.net/games/216/G021678/20140703095/index_2.html)). Blue Protocol makes it **automatically**, for the same reason as we must: lowering only brightness looks muddy, so **hue is shifted, brightness goes down, saturation hardly** ([Famitsu](https://www.famitsu.com/news/202009/08205405.html)). Healthy skin → red shade, blue sky → blue, both together violet is often best ([Unite 2018 round table](https://cgworld.jp/feature/201806-unite-04toonshader01-2.html)). [S] Cost: none (or baked into a small table). Work: none.

**3. Big smooth normals for the shade, detailed normals only inside highlights.** Anime shade is a few big shapes. A detailed mesh gives detailed shade; Xrd therefore kept the shape and made only the normals coarse: hand work on faces, for cloth and hair the normals copied from a simple cylinder-like body; its article also names the automatic way of Howl's Moving Castle: **average each normal with its neighbours again and again** ([4Gamer 1](https://www.4gamer.net/games/216/G021678/20140703095/)). MHS3 thins the normal maps of monsters; Blue Protocol uses none, because **compression blocks in the normal map spoil the hard edge** ([Famitsu](https://www.famitsu.com/news/202009/08205405.html)). Zoids "locks normals to avoid flickering". [S] Cost: 4 bytes per point. Work: a script over all files (10-30 rounds of averaging, across part borders not).

**4. Hollows move the threshold instead of darkening the colour.** Xrd: vertex colour R = how easily a point falls into shade, 0 = always; that also cures speckled shade near the threshold [S, same article]. Zoids does it with an offset texture. We have hollows in the vertex colours already (`vWorn`). Cost: none. Work: none.

**5. Highlights as drawn shapes.** Phong, main light only, cut hard, own softness per material, complexity only inside (MHS3) [S]. Xrd: highlights must not touch across two materials, and may sit along creases [S]. Structural colours (beetle, bubbles): three colours over view·normal, simulation was tried and dropped (Pokemon Scarlet/Violet, [Game Watch](https://game.watch.impress.co.jp/docs/news/1525779.html)) [S]; MHS3: only inside the highlight, on the base colour it looked wrong [S]. Cost: none. Work: none.

**6. Inverted hull line.** Eye: strongest single "this is drawn" signal, and it lifts the monster off the table. How: the mesh again, back faces only, pushed out along smooth normals. Arc: width in vertex colour, **corrected for distance so that it gets neither too thin nor too thick**, and a push backwards in depth that hides unwanted wrinkles ([4Gamer](https://www.4gamer.net/games/216/G021678/20140703095/index_2.html)); one smooth normal per point is needed, or it splits at hard edges ([Motomura](https://cgworld.jp/feature/201806-unite-04toonshader01-3.html)); miHoYo the same: continuous normals, width in vertex colour, corrected for perspective ([Honkai 3rd slides](https://www.docswell.com/s/UnityJapan/KWLQP5-unite-tokyo-20183rd)). [S] Cost: vertices twice ([Epic Japan](https://docswell.com/s/EpicGamesJapan/5DEVPV-2023-12-01-082936)), hardly any pixels, one more drawing per monster and no extra pass: so draw the hull from the **far body**. Work: the same script as 3. Code: [OutlineEffect.js](https://github.com/mrdoob/three.js/blob/dev/examples/jsm/effects/OutlineEffect.js) (its default is at most 0.6 px here [M], too thin), [MToon vertex shader](https://github.com/pixiv/three-vrm/blob/dev/packages/three-vrm-materials-mtoon/src/shaders/mtoon.vert) (constant width on screen).

**7. Lines from depth/normal/id over the whole picture.** Eye: inner creases too. Cost: extra buffers and many reads per dot: "tends to be heavy" ([Epic Japan](https://docswell.com/s/EpicGamesJapan/5DEVPV-2023-12-01-082936)); a manga game in VR had a 3 ms full-screen pass, mostly for this, on a PC card before tuning ([SIGGRAPH Asia 2018](https://history.siggraph.org/wp-content/uploads/2025/09/2018-SA_Courses_Guertault_Manga-Stylized-Rendering-in-VR.pdf)). On creatures and robots it draws **too many lines**: MHS3 turned it down for monsters, Zoids gave up normal/id lines for hand-set ones. [S] **Not for us.**

**8. Dark seam at grazing angles** (view·normal small → shade colour). Eye: soft drawn inner contour where the hull gives none (muzzle before neck, wing before body). Shin Megami Tensei V does this with its demons: plain PBR "would result in a doll-like look", so a view·normal mask adds shade and rim ([CGWORLD, English](https://cgworld.jp/article/unique-characters-and-demons-aimed-at-reproducing-the-original-illustrations-shin-megami-tensei-v.html)) [S]. Exactly the owner's "plastic". Cost: none. Work: none. Off on small round parts.

**9. Tone curve.** Genshin, about its HDR output on PS4: "**ACES pipeline was not used as it does not fit our game's style**" ([slide 77](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)). A Japanese anime film in HDR rejected ACES because midtones of characters and skin moved; they left the painted range almost untouched and compressed only added light ([Imagica, 2026](https://hosted-files.sched.co/osd2026/a9/OpenColorIO%20Configs%2C%20HDRSDR%20Views%2C%20and%20ACES-Aligned%20Look%20Design%20for%20Japanese%202D%20Animation%20-%20Tomohiro_Hasegawa.pdf)). [S] Computed with three.js' own code [M]:

| painted | ACES, light 0.84 | ACES, light 1.6 | three.js Neutral, light 1.0 |
|---|---|---|---|
| gold #e6b83c S .74 | #d6b94b S .65 | #edda7d **S .47** | #e2b21e S .87 |
| orange #e8862e H 28 | #db8d30 H 33 | #f4bb59 **H 38**, S .64 | #e5800f H 32, S .93 |
| teal #2fa7a0 S .72 | same | #77d0ca **S .43** | #10a29b S .90 |
| cream #f0e6d2 V .94 | #d7d3cb **grey**, V .84 | #ebe9e4 grey | #e9dfca |

Today bright colours go pale and yellowish and white goes grey. Neutral oversaturates. Best: 1:1 up to 0.8, only above that compress. Cost: none. Work: none, but the arenas were tuned with ACES (see recipe).

**10. Less in the background.** Shadowverse Worlds Beyond (a card game on phones): "the card is the most visible thing"; **saturation, brightness and contrast of the arena are controlled by rule** ([CGWORLD, CEDEC 2026](https://cgworld.jp/article/202610-cedec-svwb.html)). Blue Protocol arena textures: lower contrast, no sharpening, a blur and a mosaic filter → hand-painted ([Famitsu](https://www.famitsu.com/news/202009/08205405.html)). Team Fortress 2: important things saturated in a desaturated world ([Valve](https://www.valvearchive.com/archive/Other%20Files/Publications/Mitchell-IllustrativeRenderingInTF2%28Siggraph07%29.pdf)). [S] Cost: none or less. Work: 1 script over the arenas.

**11. Own light per monster.** Xrd: each figure carries its own invisible light, the stage light would sometimes flatten or blacken it; the sun only makes the shadow on the floor [S, 4Gamer 1]. Blue Protocol halves the height angle of the light on skin [S]. We already do this (light fixed to the eye); keep it.

**12. Rim light.** TF2: `(1-n·v)^4`, more from above [S]. Blue Protocol: by normals the width is uneven and it swells the form, so theirs is an even line made afterwards [S]. For us: thin, cut hard, only near, only from above/behind. Cost: none.

**13. Red edge of the shade.** TF2 after the illustrator Leyendecker: saturation rises at the edge of light, often reddened [S]. We have it (`film += … step1*(1-step1)`); with a hard edge it becomes a 2-3 dot warm line: keep for skin and food, off elsewhere. Cost: none.

**14. Metal as stepped bands / matcap.** A picture of a ball looked up by the normal in view space, 3-4 hard bands. Honkai 3rd used multi-row ramps for light *and* highlight [S]; that Genshin/Star Rail metal is a matcap is **only** known from people who took the games apart. Our sky function in `FILM` is a procedural matcap already: harden its steps. Cost: none.

**15. Cast shadow: blur, then cut.** MHS3 [S]. Cost: a `smoothstep(.45,.55,shadow)` on the value we read; needs the soft filter we have.

**16. Kuwahara / oil filter over the picture.** Eye: oil painting, not cel. Cost: 100+ reads per dot ([Heckel, three.js code](https://blog.maximeheckel.com/posts/on-crafting-painterly-shaders)), the same whatever is on screen. Epic Japan: most studios **tried such filters and dropped them**: no setting fits all, less readable, touches icons and text ([slides](https://docswell.com/s/EpicGamesJapan/5DEVPV-2023-12-01-082936)) [S]. **Not at run time**; as a bake over the 138 colour textures it is a real option (free at run time) [J].

**17. Diffusion glow on the monster only.** MHS3, Xrd (mostly in cut-scenes, in a fight it is blurry and hard to play) [S]. Ours: weak, only at summons.

**18. Impact frame.** Shadowverse Worlds Beyond: for its strongest cards a few frames with only outlines, black/red and red/white [S]. For us **one** still frame of 80 ms, monster in two flat colours (a uniform, no extra pass); never alternating (no headache) [J].

**19. Held poses.** Xrd: 15 poses a second in cut-scenes, hand-made; **leaving out frames of a smooth motion only looked like stutter** ([4Gamer 2](https://www.4gamer.net/games/216/G021678/20140714079/)) [S]. So do not just drop frames of our clips.

**20. WebGPU/TSL.** Android from Chrome 121 with Android 12 and Qualcomm/Arm chips, iPhone from iOS 26 ([web.dev](https://web.dev/blog/webgpu-supported-major-browsers)). Nothing in this list needs it. No measured phone source for "faster". Do not move.

**Phones, tile chips.** Work inside the main pass (toon steps, hull) stays in tile memory; every full-screen pass writes the picture out and reads it back. Arm: **10-20 fragments per triangle**, no micro triangles; 4x MSAA "not expensive" if resolved in the tile, but 3.9 GB/s against 0.5 GB/s at 1080p60 when resolved by a blit ([Arm GPU Best Practices](https://documentation-service.arm.com/static/67a62b17091bfc3e0a947695)) [S]; three.js uses the cheap way only where the browser offers `WEBGL_multisampled_render_to_texture`, which phones do was not checked. For us [M]: a monster 120 px tall covers roughly 20-30 thousand dots; the near body of 50-120k triangles is then **less than one dot per triangle**: on the table always the far body, for the hull too.

## Ranking for us (gain for the eye against cost)
| | technique | table 60-120 px | full screen | phone cost | work |
|---|---|---|---|---|---|
| 1 | Two tones + second shade, hard edge, 7:3 (1, 4) | very high | very high | 0 or less | shader |
| 2 | Shade colour with shifted hue (2) + tone curve 1:1 (9) | very high | very high | 0 | shader + arena check |
| 3 | Hull line, tinted (6) | very high | high | +1 far body per monster | script |
| 4 | Smoothed shade normals, grain out of the shade (3) | high | very high | 0, fewer reads | script |
| 5 | Quieter arena (10) | high | high | 0 | script |
| 6 | Cut highlights, one light, bands on metal (5, 14) | medium | very high | 0 | shader |
| 7 | Dark seam at grazing angles (8) | low | high | 0 | shader |
| 8 | Cut cast shadow (15), thin rim (12), warm edge (13) | low | medium | 0 | shader |
| 9 | Colour textures simplified in a bake (16) | medium | high | 0 | script, check all by eye |
| 10 | Diffusion, one impact frame (17, 18) | - | medium | small, 1 s | small |
| no | Lines or oil filter over the whole picture (7, 16), WebGPU (20) | | | | |

1 to 5 belong together: hard tones on noisy normals look like a cheap filter, a line without flat tones looks like a sticker [J].

## The recipe
Numbers are mine [J] unless marked; directions are from the sources above. HSV on the painted sRGB colour. 1 px = 2 dots.

1. **Zones.** `d = dot(nSmooth, L) + 0.35*(open-1)`; threshold **t = 0.20**: with our light that leaves 69 % of a ball lit [M], the 7:3 of Blue Protocol [S]. Second shade: where `d < -0.25` **and** hollow or in cast shadow, at most ~10 % of the body.
2. **Edge softness**, width of the whole step in N·L: metal, shell, lacquer, gem **0.015**; skin, scales, bone, stone **0.03**; cloth, leather **0.04**; fur, hair, feather **0.12**. Never under 3 dots: `w = max(w, 3*fwidth(dot(nSmooth,L)))` (MSAA does not smooth a step inside the shader, so this is what stops the crawling; idea: [Rideout](https://prideout.net/blog/old/blog/index.html@p=22.html)). Today's 0.24 is 14-29 dots wide on the table [M], hence the soft look.
3. **Normals for the shade.** Smoothed vertex normal + at most **15 %** of the normal map; `uDetail` slope 0 %. Highlights: 60 % of the normal map.
4. **Shade colour.** V × **0.70**, S × **1.08**, hue **10°** along the shorter way towards 260° (yellow → orange → red, green → teal, red → crimson), limit 15°. Second shade: V × **0.72** again, 5° more. White/cream (S < 0.18): hue 245°, S 0.16, V × 0.76. Black (V < 0.2): lift lit to V 0.20, shade 0.10. Tint of the arena **25 %, only into the shade** (MHS3 [S]). Examples: 

   | painted | shade | second shade | line |
   |---|---|---|---|
   | red #d2322d | #931223 | #6a071d | #33010c |
   | orange #e8862e | #a23d11 | #751e06 | #330b00 |
   | gold #e6b83c | #a1671c | #743f0e | #331a03 |
   | green #509646 | #29692c | #1a4c20 | #0c2a10 |
   | teal #2fa7a0 | #176b75 | #0c4654 | #04262e |
   | blue #2f5fd0 | #142492 | #080d69 | #010433 |
   | cream #f0e6d2 | #9c99b6 | #76748b | #292833 |
   | brown #78523a | #542d23 | #3c1b16 | #210e0a |
5. **Tone curve.** Per picture: colour unchanged up to **0.80**, above that `m = max(r,g,b)`, new m = 0.8 + 0.2·(1-exp(-(m-0.8)/0.2)), all channels scaled alike, then 20 % towards white only for m > 1.5. three.js: `CustomToneMapping` chunk + `THREE.CustomToneMapping`. The arenas were tuned with ACES: apply ACES at the end of the *arena* materials, or compare them once by script. Lit monster = painted colour × 1.0, never above 1, so bodies do not bloom (threshold 1 stays).
6. **Texture in the zones.** Tone of `uDetail` × **0.25** near, **0** on the table; brush strokes `broad` stay (large, low contrast ±6 %): few variations, not noise. Edge wear × 0.5. Colour textures on the table one mip level softer (bias +0.5).
7. **Highlight.** `n·h` cut at **0.97** for skin/scales (about 5 % of a ball [M]), **0.90** for metal/gem (17 % [M]), none for cloth/fur; 3 dots soft; colour V × 1.25 (max 0.98), S × 0.55; inside it the texture may show. One light.
8. **Metal.** 4 hard bands: dark floor V × 0.35, base, bright V × 1.3, thin horizon near white, 3 dots soft.
9. **Line.** Hull width **1.0 px (2 dots) on the table, never under 0.75 px**, growing to **1.5 px near, at most 1.75 px** at full screen; × 0.5 in hollows, and at most 1/8 of the thickness of the part (claws, feathers, tentacles), both in one byte per point from the script; pushed back in depth by about 2 × its width. Colour: **second shade with V × 0.55, V at most 0.20**, not black. In dark arenas on dark monsters the line vanishes: there a 1 px rim from above in the key colour does its job. Skinned with the same bones, follows `uFade`, `uFell`, `uWrap`; hidden with the body.
10. **Seam.** `1 - n·v > 0.80` → shade colour at 60 %, near only (about 4 % of a ball [M]). Rim: same place, but where `n.y > 0.3`: lit colour V × 1.2, 1-1.5 px, 50 %.
11. **Arena.** Saturation × **0.75**, contrast × **0.85**, textures one mip softer (+0.7), no ink line. Aim: mean saturation of the monster at least 0.15 above and mean brightness at least 0.15 away from what is behind it. In `now.jpg` the brown dinosaur on beige sand fails this. During summons and blows: arena brightness × 0.6, saturation × 0.7 for the second.
12. **Not:** no post lines, no Kuwahara, no more lights, no added noise.

Cost, reckoned not measured: the shader gets shorter (no triplanar slope, no soft second lobe); + one far body per monster for vertices; passes and download the same (4-8 bytes per point). Should stay under 1.3×; `ms` on the machine without a graphics card over-counts dots and cannot confirm phone cost.

Order to try: 1+2+3+4 with vertex normals as they are (shader only; shows whether the direction is right) → 5, 6 → 9 → normals script → 7, 8, 10 → 11.

## Believed by many, not supported by what I found
- **"Anime needs a black line."** Lines, yes; black, no source. The makers control width and colour; TF2 replaces the line by a rim light.
- **"Genshin (or Star Rail, Zenless) leaves characters out of the tone curve", "ramp row n = metal", "metal is a matcap".** Only from fans who took the games apart. Official is: no ACES in the HDR path, and many textures rely on the hue shift of their own curve ([slides 77-80](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)).
- **"Hull lines are cheaper than post lines on phones."** Very plausible from how tile chips work, but I found no measurement; miHoYo even praises the *constant* cost of picture-space lines (for scenes).
- **Exact numbers** for line width in dots, hue shift or saturation of shade: no maker publishes them. Hard numbers found: 7:3, light height halved on skin, four colours, 15 poses a second.
- **"Oil filter = anime."** Makers mostly dropped it.
- **"Drop to 12 frames a second and it is anime."** Arc: only stutter, if the poses are not made for it.
- **"WebGPU makes it faster on phones."** No measurement found.
- **How the CG monsters of Zexal/Arc-V were made: no first-hand source found** (only the names of the CG directors). Nearest documented relative: Zoids Wild (above). Same for **Master Duel, Duel Links, Cross Duel** (only: Unity's mobile pipeline, designers tuned the light by hand, [Unity](https://unity3d.jp/game/konami-yugioh-masterduel/)), Digimon, Honor of Kings, TCG Pocket, Star Rail, Zenless Zone Zero, Wuthering Waves, Ni no Kuni, Breath of the Wild: nothing first-hand *about shading creatures* turned up in this time. Of the Hi-Fi Rush talk ([GDC Vault](https://gdcvault.com/play/1034330/3D-Toon-Rendering-in-Hi)) only the summary is open: everything toon, characters and world, in UE4 at 60. Pokemon Scarlet/Violet, notably, is **not** cel: physically based with light bleeding into the shade.

Japanese talks were read as press reports, not as slides, except Genshin, Honkai 3rd, Epic Japan, the SIGGRAPH Asia courses, TF2 and Arm (originals).
