# Monster forge

Each monster is one Python script that Blender runs. The script models, rigs, animates and exports it.

```
/opt/blender-venv/bin/python blender/monsters/<slug>.py --draft                  # shape and animation only, about 5 s
/opt/blender-venv/bin/python blender/monsters/<slug>.py --nocard --texture=1024  # with textures, to check them, about 12 s
/opt/blender-venv/bin/python blender/monsters/<slug>.py                          # final: 2048 px textures and card art
node tools/sheet.mjs <slug> turn                                   # four sides, as the game shows it
node tools/sheet.mjs <slug> attack                                 # a clip as eight frames
node tools/sheet.mjs <slug> turn yaws=0,30 zoom=3 at=0,-.3,1.7 cols=2 cell=800   # close-up (at = Blender x,y,z)
node tools/sheet.mjs <slug> attack frames=14,16,18,20 yaw=20 out=build/sheets/x.png
```

Only a new attack (or another clip), the monster itself stays as it is: `--draft --out=build/new`, then `node tools/graft.mjs <slug>`, `node tools/slim.mjs <slug>`, `node tools/measure.mjs <slug>`, `tools/pack.py <slug>`.

Machines are stiff: only a real joint turns, on its hinge and without bending; the whole moves instead (roll, pitch, thrust, a tremble). `node tools/stiff.mjs <slug,...|deck:Starship>` lists what turns, grows or bends, clip by clip.
A new stance for the same body: `node tools/stance.mjs <slug>` takes over from the draft how the bones rest, then `graft.mjs` with all clips. The clips `walk` (light ones go home) and `back` (heavy ones give ground backwards) carry their stride in metres; the game runs them as fast as the body moves.
How a body goes along the floor: `node tools/gait.mjs <slug> clips=walk,idle`, from the side and from above on squares; `node tools/fights.mjs <slug> cases=arrive since=3` shows how it rests.

To set up a machine: `python3.13 -m venv /opt/blender-venv && /opt/blender-venv/bin/pip install bpy==5.3.1 numpy pillow`
and `npm install`. `blender/monsters/_example.py` is a whole small monster; read it and `forge.py` first.

## Output, in assets/monsters/<slug>/

For a change to an existing pose, build the draft in a scratch directory and use `poses=1`. This mode keeps the existing meshes, paint, rig and other clips. It requires the same joints and clip duration. Check the landing, both seats and the first visible frame in Unity before exporting the game.

```sh
blender -b --factory-startup -t 1 --python-exit-code 1 -P blender/monsters/regnath.py -- --draft --out=build/new
node tools/graft.mjs regnath from=build/new clips=summon poses=1
node tools/unity.mjs only=regnath out=build/one
node tools/unity.mjs check out=build/one
node unity/tools/pack.mjs build/one regnath
```

The cutouts, hand paintings and 3D surfaces have separate exports. For a surface change, use `--nocard --texture=2048` in a scratch folder and verify the rig, vertex attributes, bind matrices and all takes before replacing the packed model. The seared rind belongs only to Aged Cheddar. Keep the ordinary slice on the burgers.

| File | What it is |
| --- | --- |
| `<slug>.glb` | Skinned mesh, skeleton and the clips `idle`, `attack`, `defend`. Loads in Unity, Godot, Unreal, three.js |
| `<slug>.blend` | The same, to open and edit in Blender. Not in git: the script makes it in a minute |
| `<slug>.json` | Card stats, size, and clip times in seconds: `attack.hit` is the impact, `defend.guard` the time it is safe |
| `<slug>_art.png` | Card art, transparent background: soft studio light, one clean line around the figure |

**New: paint, do not pile up.** `part.brush(fn)` paints patterns, seams, glaze, scales, signs and relief into the texture without a single triangle:
`brush.py`, `examples/brush_demo.py`, `examples/brush.webp`. What each deck is about, and the rules of its look, stand in **`DECKS.md`**, which wins over this file and BRIEFS.md.

## Conventions

- Z up, metres, the monster **faces -Y**, and its own left is **+X** (`.L` bones). Feet on z = 0, centred on the origin.
- Model limbs in an easy pose (arms out to the side, legs straight down), then bend them with `m.stance`.
- Rotations are degrees about the monster's own axes, whatever the bone's direction, as if its parent were at rest.
  X is applied first, then Y, then Z. `both()` mirrors a left-side pose onto the right.

| Rotation | Spine, neck, head | Left arm held out sideways | Left arm or leg hanging down |
| --- | --- | --- | --- |
| **+X** | leans forward | twists | swings back |
| **-X** | leans back | twists | swings forward |
| **+Y** | tilts to its left | lowers | swings in, towards its right |
| **+Z** | turns to its left | swings back | twists |
| **-Z** | turns to its right | swings forward | twists |

- `m.ik` plants feet and keeps the second hand on a two-handed weapon. Move the body with `hips` loc and rot, and the legs
  follow. Use the clip's `ik=` to step, or to let go in a leap.
- Keep under 150 degrees between two keys of a bone; add a key in between for a spin.
- Effects (`mat='fx'`, vertex alpha for fades) go on bones named `fx_*`. Those are hidden unless the clip's `fx=` shows them.
  They scale from the bone's head, so put the head where the effect should grow from.
- Materials: `skin cloth stone bone metal gem`, `glow:#hex` for lit parts, `fx`. Colour comes from vertex colours, so give a
  large part enough vertices (`subdiv`, `res`, `sides`) before `grad`, `tint` or `mottle`.
- **Surfaces are smooth.** The person who ordered these asked for smoother surfaces, and that decides every doubt. Colour comes from
  your vertex colours and from what you paint with `part.brush(fn)`: no grime in creases, no worn edges, no bumps. Only `scales`, `engraved`, `feather`, `membrane`, `growth` and
  `cracked` still leave a soft trace of their pattern; use them where the pattern is the design, and `smooth` everywhere else.
  Set them with `geo.surface(name, size=1, depth=1)`; patterns follow the part's own shape (along a horn, across a feather).
- **Pictures are rounder than the model.** For the card and the battle frames every surface is subdivided once and hard edges turn into
  narrow soft ones (`soften` in battle.py). So look at the card art and a trial strip, not only at the viewer. A clean mesh gives a clean
  result: even quads, no needle-thin triangles, no two sheets closer than 4 mm, no part that only just touches another.

| Surface | Looks like | Default for |
| --- | --- | --- |
| `hide` | smooth skin with soft creases | skin |
| `scales` | rows of small domed scales | |
| `feather` | shaft and barbs, on a `leaf` | |
| `membrane` | branching veins | |
| `growth` | even rings, on a `tube` | bone |
| `rock`, `cracked` | smooth stone with a few clean joints; plates split by lines | stone, - |
| `metal`, `engraved` | polished; carved scrollwork | metal, - |
| `weave`, `leather` | soft cloth folds; smooth leather | cloth, - |
| `gem`, `smooth` | facets; nearly plain | gem, - |

- **Range.** Pass `range='melee'` or `range='ranged'` to `Monster`. In a duel the rival stands 7.4 m in front. The game carries
  a melee monster forward, so its blow should land 2.5 to 4 m in front of its own origin at the `hit` frame. A ranged effect
  should reach 5.5 to 7 m in front (-Y), at about 1.5 m height, at the `hit` frame.
- Budget: 120,000 triangles (170,000 for humans made with `human.py`), 140 bones. Spend it on smooth curves first, then on designed detail.

## Look

Duel monsters in the spirit of turn-of-the-century trading card art, finished like polished collector's figures. Every design is original: no copies of
existing cards or characters. The deck is varied on purpose: a monster may be heroic, cute, mechanical or grim, and its brief
sets that style. What they share is the smooth finish, the soft light, the line around the figure and the level of detail.

- **Silhouette first.** Recognisable as a black shape at 100 px. Big shapes, sharp ends, clear gaps. Exaggerate: small
  head, heavy shoulders, huge weapon or wings.
- **Few forms.** At most 80 loose pieces (a boss 120): long curved shells, not plates upon plates. Trim, scales, rivets and seams are painted (`DECKS.md`, `brush.py`).
- **Colour.** One dominant colour, one support, one glowing accent, each with a dark-to-light gradient. Nothing plain grey.
- **Face.** Fierce and readable from 6 m: brow ridge, glowing eyes, defined muzzle, helmet or mask. Eyes sit in sockets.
- **Animation.** Anticipation, a fast strike (3 to 5 frames), a held impact pose, overlap, settle. The whole body moves, from
  the hips out. Tails, capes, wings and hair drag behind (`wave`). Attack 50 to 75 frames, defend 50 to 65, idle 60 to 90.

## Clean but detailed

The person who ordered these wants monsters that are **smooth and clean, and still richly detailed**. Think of a polished
collector's figure: large flowing surfaces, crisp edges, and detail that is designed, placed and finished.

- **Smooth forms.** Round, tapering volumes with flowing curves: raise `sides`, `res`, `seg` and `subdiv` until no facet shows
  on the outline. Soft joins: `fuse` limbs into the body. No `displace` on living parts, no random jitter of position, size or tilt.
- **Detail by design.** Overlapping plates in ordered rows that grow and shrink evenly, matching trim, inlaid lines that follow
  the form, one gem where the eye should go, neat segments, clean feather and scale rows, crisp folds. Every piece has a reason.
- **Rest areas.** Next to each detailed area leave a calm, smooth one. About a third of the surface stays calm. Detail gathers
  at the head, chest, shoulders, hands and weapon.
- **Leave out** chips, cracks, scratches, dirt, pits, moss, stitches, rubble, loose straps, tiny spikes and shards, speckle, and
  anything thinner than 1.5 cm. Merge ten small bits into two good shapes.
- **Clean colour.** Even areas with a smooth gradient, clear borders between colours, bright and saturated. No `mottle`.

The head still gets about a fifth of all triangles: smooth skull, clean eyes with lids, defined mouth, sharp crest.

## Humans

`blender/human.py` is the shared kit for every human-shaped monster; `blender/monsters/rosabriar.py` is the complete example and the quality to reach.
A sculpted adult body in real posture carries an undersuit, layered plates or robes with rolled gold edges, and a covered face: `helm()`, `hood()`
or `mask()` with glowing eyes. Garments are cut from the body surface by fields (`shell`), hide what lies under them, and move with it exactly.
Skirts, panels and capes give way to the legs. Moves run through whole poses (`play`), planted feet stay planted.
The bodies in `human_base.npz` come from the Human Base Meshes 1.4.1 of Blender Studio and the Blender community (CC0, public domain).

## Seen from above

Battles are shown from above: the camera looks down at 58 degrees and sees the monster from behind (`yaw=-135`, your side) and
from the front (`yaw=45`, the rival's side). Check there first, and finish the top of the head, shoulders, back and weapon:
`node tools/sheet.mjs <slug> turn yaws=-135,45 pitch=58 cols=2 cell=800`

The game plays battles as image strips that Cycles renders from that camera. After the full build, make them (15 to 40
minutes on a free machine; leave `only=` out for all six), then open the WebP files in `assets/monsters/<slug>/battle/` and look:
`/opt/blender-venv/bin/python blender/battle.py strips <slug> only=foe_attack ppm=50 spp=4` is a quick trial, and
`/opt/blender-venv/bin/python blender/battle.py strips <slug>` the real thing. `battle.py look` shows two monsters on the arena.

## Decks

Monsters come in themed decks: **small** ones (level 3 or 4, about 1.6 m, quick and charming), **medium** ones
(5 or 6, about 2.4 m, strong fighters) and **aces** (7 or 8, 3 m or more, the stars of the deck). The size of the design should
tell the role at a glance: more layers, a bigger crest and grander effects as the role grows. Pass
`deck='Dragon'` and so on to `Monster`. **Each deck has one main colour** (table at the top of `BRIEFS.md`) that covers about two
thirds of every monster in it. A deck shares a design language; inside it, silhouettes must differ strongly.

| Deck | Design language | Monsters |
| --- | --- | --- |
| Dragon | Horn, scale, wing. Each dragon a different body plan and element | cindermaw, shenlao, prismyr, tricoryx, frostvane, quarrix |
| Magician | Ornate dress, floating objects, sigils and spell geometry | vesper, ozymar, pyrelle, bibliarch, kaleida, morelin |
| Fish | Fins, wet shine, bioluminescence, wreck and coral | maelstra, lanternmaw, razorfin, thalgrim, harborclaw, corallance |
| Tech | Hard surface, panel lines, neon light lines, holograms | ignis07, nullblade, voltlynx, tyrannode, arachnode, apix |
| Sports | Beast athletes in bold team kit: padding, laces, numbers, stripes, oversized gear. Heroic and funny | gridrhino, slapshot, kitsune, uppercroc, clobberack, boundra |
| Myth | Classical legend: stone, gold, feathers | solhart, gorrath, zephrax, anubrax, vipera, gargolet |
| Undead | Polished bone, teal ghost fire, bronze. Eerie and charming | mammorth, charonyx, gravemir, mortiva, skullip, wraithel |
| Garden | Petals, leaves, glossy shells, dew | sylvagrand, scarabront, mantissa, snaptrix, pollenna, bramblit |
| Dino | Smooth powerful bodies, bold painted patterns | spinarok, tricerion, pterastorm, ankylord, pipraptor, domelet |
| Shadow | Folk tale tricksters and ninja: ink, paper, moon | onibara, corvaine, gekkora, kagerune, tanukage, inkit |
| Candy | Frosting, sugar glass, gel, marzipan | torteron |
| Clockwork | Copper, steam, wheels, dials | boilerheart |
| Arcade | Clean rounded blocks, flat colours, snappy steps | hiscorion |
| Racer | Car lacquer, chrome, exhaust, stripes | torquebull |
| Band | Stage, speakers, keys, organ pipes | amplifex |
| Western | Pale leather, silver, dust, wide hats | buzzardane |

## What the first monsters taught us

- **The back is what the player sees most.** Give it a designed centre: a number, a crest, a gem, a row of plates. Put nothing that
  reads as a face on the back of a head or helmet. A wide hat or raised wings hide everything below them from above.
- **Effects in Cycles.** Cycles sorts see-through layers by real depth, the viewer by order in the mesh. Check every layered beam,
  flame and shield with a quick strip (`battle.py strips <slug> only=foe_attack ppm=50 spp=4`) before the full build. Give effects a
  crisp edge; thin soft veils turn into fog. Fade or shrink them out over three frames, never in one.
- **Size of the strips.** All six files together should stay under 14 MB. Large see-through shields and long smoke cost most. A sheet
  over 16,000 px high fails: render that clip with a lower `ppm=`. Otherwise leave `ppm` out: the script picks the density from the
  monster's size on the screen. `battle.py fit <slug>` brings strips that are too fine down without rendering again.
- **Reach.** A melee monster whose blow lands less than 4.5 m in front passes `reach=` (metres from its origin to the blow), and
  the game lets it step closer.
- **Ready solutions** to copy into your own script (read them first, they are short):
  feet and hands that stay planted (`Pose` in ignis07, `solve` in solhart and nullblade), smooth keys (`pchip`), cloth and tails that
  swing (`Cloth` in solhart, `Soft` in nullblade, `Sweep` in kitsune), plates that follow a curved body (`patch` in slapshot, `plate_`
  and `neon` in nullblade, `shell` in solhart, `pan` in ignis07), numbers and badges on cloth (`number` in gridrhino), scale rows
  (`body_scales` in shenlao), wings with skin (`Wing` in cindermaw), hidden faces removed to save triangles (`cull` in gridrhino),
  fire and beams (`jet`, `flame` in cindermaw), lightning (`zigzag` in shenlao), shaped water (razorfin), a visor or mask (solhart).
- Rendering all strips takes 15 to 40 minutes. Run two halves side by side in the background with `only=` and look at the result.

## How to work on a monster

- Own only `blender/monsters/<slug>.py`, `assets/monsters/<slug>/` and sheets named `<slug>*` in `build/sheets/`. Other artists
  use the kit, viewer and tools at the same time: do not edit those. If the kit lacks something, solve it in your own script
  and say so in your report. Do not run git commands that change anything.
- The machine is shared. Use `--draft` while shaping and animating, one build at a time; textures and card art come later.
- Look at every build: draw sheets and open the pictures. Go from silhouette and proportions, to head and layers of detail
  (close-ups), colour, surfaces, stance, then attack, defend and idle frame by frame. Expect 10 to 18 rounds.
- Judge it harshly: visible facets, clutter, noisy surfaces, balloon limbs, floating or intersecting parts, parts that tear or detach when they move,
  weak poses, an unreadable face, sliding or sinking feet, effects that show at the wrong time or point the wrong way.
- Effects need several layers and several beats. Build them from many small shaped parts on their own `fx_*` bones.
- Card art: choose a dynamic moment and camera in `finish(card=dict(...))` that fills the frame without cropping anything
  important, look at the picture, and adjust.
- Done means: the final build (no flags) has run, it prints no WARNING of its own, and all three clips look right.
- Report: one paragraph on the result, triangle and bone counts, sheet paths, and an honest list of remaining flaws.

## Battlegrounds

`blender/ground.py` builds the places where the duels happen, one for each deck and a neutral one:

    /opt/blender-venv/bin/python blender/ground.py dragon draft   # a quick look, under a minute on a free machine
    /opt/blender-venv/bin/python blender/ground.py dragon         # the real one

Both write `assets/grounds/<name>/` (`ground.glb` with the light baked into its pictures, `sky.webp`, `ground.json` with sun, mist and drifting
specks) and a picture of the board view and two battle views in `build/grounds/<name>.png`, with the same tone curve as the game.

A theme is a function `theme(G)` in that file, or `build(G)` in `blender/grounds/<name>.py`, which wins if it exists. `G.floor` lays the stones and
the twenty places, `G.edge` the side of the platform, `G.ground` the land or sea around, `G.add` any other shape. Rules that keep it playable:

- The floor is nearly colourless (`G.calm`), so that monsters of the deck's colour stand out. The colour belongs in the inlays, lamps, banners, land and sky.
- `G.tone` sets how light the floor is. The kit measures it and sets the lamps to match, so lamp strengths only matter relative to each other.
- Nothing stands inside |x| < 10.5, |y| < 8.8, and nothing tall in front (y < -9) unless it is beyond |x| = 14 or behind the player's camera (y < -29); `far()` sees to that.
- The low battle cameras look at the horizon from every side, so big, dark, hazy shapes (`G.haze`) belong all round at 25 to 40 metres.
- Fights are filmed in the middle from 1 to 3 m above the floor, 7 to 11 m away: check the horizon there from both sides, and keep props out of a circle of 12 m.
- `G.floor(places=False)` leaves out the framed places; `blender/floors.py` then paints wear, light and the deck's emblem over the slabs.
- Keep a ground under 2 MB and near 60,000 triangles. `Geo.box` with `r=0` makes a plain block of twelve triangles for lights and small cubes. `tools/ground.mjs` packs the file at the end.
- One or two things move on every ground, slowly, and stand still with reduced motion. Mark a shape with `G.add(..., move=dict(do=...))`: `turn` and `swing` (`at`, `axis`, `speed`: wheels, rings,
  pendulums), `sway` (cloth, leaves; `Geo.mark` or `grid(t=)` says how loose each point is), `bob`, `pulse` (lamps), `crowd`. `G.flame`, `falls` and `crags(flow=)` make shapes of the part `live`, which the game
  draws without a picture. `G.info['flow']` lets the land drift (`water`, `lava`, `mist`, `fog`). Every distinct move costs one draw call, so give things that belong together the same one. `game/life.js` does the rest.
- `G.lift` raises shadows that would be nearly black: `prop=(0.05, 0.6)` brightens everything darker than 0.05.
- **The calm finish**: few colours, smooth shapes, fine material, much shade. `G.floor(None, None, None, shape=..., finish=dict(tones=(dark, middle, light), stones='plates|blocks|none',
  grain='basalt|marble|sand', ...))` hands the floor to `blender/carve.py`: Blender only lights a flat sheet, and numpy carves stones, places, medallion and grain into it as one relief, without noise. All keys: `LOOK` there. After a full run,
  `blender/carve.py <name>` paints the floor again in half a minute; numbers in `build/grounds/<name>_look.json` are tried out that way before they go into the theme.
  For everything else: `soft(name, dark, middle, light, kind)` (battle.py: stone, marble, sand, metal, bone, with round edges and shade in the joints), `sheet(name, half, f)` for land drawn point by point, `crags(..., calm=True)`,
  `smooth` and `fillet` for round outlines, `G.sun(..., angle=0.09)` for soft shadows, `brazier(..., hot=(outer, inner colour of the flame))`.
  `blender/tones.py` holds the colours and floor materials of all grounds next to each other, and draws them as one sheet (`build/tones.jpg`): start there, so that no two places look alike. Themes that are not in its `BY_HAND` get the finish without
  a word: their floor call keeps its shape, every inlay (`ink=True`) becomes a carving in the same tone, `stone` and `marble` turn soft, lights at the near edge step aside, and `G.quiet` pulls what stands around towards the family (`quiet`: how much, `keep`: materials that hold their colour).
  One family of three neighbouring tones for floor, land and props, one small accent, and that one never on the table. Front braziers go to |x| > 10.2: `clearFront` in world.js flattens what stands nearer.
- `clockwork`, `candy` and `arcade` in `blender/grounds/` are examples of themes in their own file.

## Graveyards

`blender/grave.py` builds the sculpture into which the fallen cards of a deck fly, one for each deck, and `game/graves.js` brings it to life:

    /opt/blender-venv/bin/python blender/grave.py dragon draft   # shape and colours in a minute: build/graves/dragon.png
    /opt/blender-venv/bin/python blender/grave.py dragon         # baked, about three minutes: assets/graves/dragon.glb

A deck is `build()` in `blender/graves/<deck>.py`; the head of `grave.py` lists the surfaces and how parts move. `viewer/graves.html?decks=Dragon,Myth&n=6`
shows two of them on a table: click to let a card fall in, with shift to call one back, with alt for the light of one that may be opened.

- All of them share the plan (seen from above a tombstone that lies on the table), a round or square mouth in the same place, and the small sign with the star.
- The mouth is only a sheet (`G.pool`): the game paints the inside, the number of the fallen, and the picture of the last card.
- Its light on the things around it is baked into a picture of its own, so that the game can turn it up as the graveyard fills.
- What stands behind the mouth must leave it in sight from 50 degrees above; both graveyards face the camera.
