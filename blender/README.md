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

To set up a machine: `python3.13 -m venv /opt/blender-venv && /opt/blender-venv/bin/pip install bpy==5.3.1 numpy pillow`
and `npm install`. `blender/monsters/_example.py` is a whole small monster; read it and `forge.py` first.

## Output, in assets/monsters/<slug>/

| File | What it is |
| --- | --- |
| `<slug>.glb` | Skinned mesh, skeleton and the clips `idle`, `attack`, `defend`. Loads in Unity, Godot, Unreal, three.js |
| `<slug>.blend` | The same, to open and edit in Blender. Clips are NLA tracks |
| `<slug>.json` | Card stats, size, and clip times in seconds: `attack.hit` is the impact, `defend.guard` the time it is safe |
| `<slug>_art.png` | Card art, 1024 px, transparent background |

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
- **Surfaces.** The build bakes fine relief into a colour and a normal map: a pattern for each part, worn bright edges and
  dark creases. Each material has a default; choose a better one with `geo.surface(name, size=1, depth=1)`. Patterns follow
  the part's own shape (along a horn, across a feather), so set `surface` on parts made with `tube`, `leaf`, `plate`.

| Surface | Looks like | Default for |
| --- | --- | --- |
| `hide` | pores and creases | skin |
| `scales` | rows of small domed scales | |
| `feather` | shaft and barbs, on a `leaf` | |
| `membrane` | branching veins | |
| `growth` | rings and grain, on a `tube` | bone |
| `rock`, `cracked` | strata and pits; plates split by cracks | stone, - |
| `metal`, `engraved` | scratches and dents; carved scrollwork | metal, - |
| `weave`, `leather` | cloth folds; pebbled creases | cloth, - |
| `gem`, `smooth` | facets; nearly plain | gem, - |

- **Range.** Pass `range='melee'` or `range='ranged'` to `Monster`. In a duel the rival stands 7.4 m in front. The game carries
  a melee monster forward, so its blow should land 2.5 to 4 m in front of its own origin at the `hit` frame. A ranged effect
  should reach 5.5 to 7 m in front (-Y), at about 1.5 m height, at the `hit` frame.
- Budget: 120,000 triangles, 140 bones. Spend it: detail is the point.

## Look

Cel-shaded duel monsters in the spirit of turn-of-the-century trading card art. Every design is original: no copies of
existing cards or characters. The deck is varied on purpose: a monster may be heroic, cute, mechanical or grim, and its brief
sets that style. What they share is the ink line, the cel light and the level of detail.

- **Silhouette first.** Recognisable as a black shape at 100 px. Big shapes, sharp ends, clear gaps. Exaggerate: small
  head, heavy shoulders, huge weapon or wings.
- **Layers.** Body, then armour or plates over it, then trim, gems and straps over that. Overlapping plates, not one shell.
- **Colour.** One dominant colour, one support, one glowing accent, each with a dark-to-light gradient. Nothing plain grey.
- **Face.** Fierce and readable from 6 m: brow ridge, glowing eyes, defined muzzle, helmet or mask. Eyes sit in sockets.
- **Animation.** Anticipation, a fast strike (3 to 5 frames), a held impact pose, overlap, settle. The whole body moves, from
  the hips out. Tails, capes, wings and hair drag behind (`wave`). Attack 50 to 75 frames, defend 50 to 65, idle 60 to 90.

## Detail bar

The person who ordered these asked for *much, much more detail*. Work at three sizes, and finish all three:

1. **Large**: silhouette and body masses (6 m away).
2. **Medium**: every large surface is broken up. Overlapping plates, muscle groups, trim, straps, buckles, segmented
   fingers, folds. No bare smooth area bigger than the monster's own hand.
3. **Small**: things found only up close. Rivets, engraved lines, rune marks, chipped edges, chain links, stitches, scars,
   wrinkles round the eyes and mouth, gums, tongue, nostrils, claws with cuticles, growth rings on horns, gem settings.

The head gets the most: about a fifth of all triangles. Check it at `zoom=4 cell=900` from the front, three-quarters and side.
