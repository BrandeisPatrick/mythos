# Spells with a body: models on the field

The owner: **"Some spells can have models on the field too."** A card that stays on the table gets a small monument that stands on it. A spell that strikes gets one big object that appears, does its work and is gone.

## Two kinds
**1. Relics** (`assets/props/relic_<deck>.glb`): the deck's own power card ("way") lies in the back row as long as its rule works. Its relic stands on it.
- Room: at most 1.7 wide, 1.5 deep, **1.25 tall**; stands on y = 0, centre at 0/0/0; the card (1.9 x 2.7) stays visible around the foot. Front is +z (towards its owner). It is seen from about 45 degrees above, from the front AND from behind.
- One thing you recognise in half a second at 90 pixels. It says what the deck does (docs/PLAY.md), in the deck's colour, with ONE place that glows. No pedestal, no coin, no emblem on a stick, no letters.
- Budget: 6,000 triangles, one texture 512 x 512 plus glow, file at most 220 KB.
- Clips: `rise` 0.6 s (how it comes out of the card: unfolds, grows, lands), `idle` a calm loop of 4 s (one slow movement, no flicker), `work` 0.8 s (plays when the rule does something: one clear gesture).

**2. Deeds** (`assets/props/deed_<spell>.glb`): seen in every duel, all decks use them, so they are neutral and noble: dark metal, ivory, gold, and the light of the spell.
- Budget: 9,000 triangles, one texture 1024 x 1024 plus glow, file at most 400 KB.
- One clip `work`: comes in, strikes, leaves. The strike lies at **0.55 s**, the end at 1.3 s at the latest. Starts and ends out of sight (below the floor, or scaled to nothing).
- The show belongs to the object, not to the camera: no shaking parts, no strobe.

## How to build
- Script `blender/props/<name>.py`, everything our own, texture painted (see `_LOOK.md`), few big smooth forms, soft edges, no crumbs. What won in the owner's taste rounds: a shell that opens round a light; one bold outline; weapons and objects with a will of their own.
- Pack: write `build/props/<name>.glb`, then `node tools/props.mjs <name>` makes the small file in `assets/props/` and prints size, triangles and clip lengths.
- Export: glTF binary with node animation or a small rig (at most 12 bones); clips named exactly as above; the glow as emissive texture. Look at how `blender/grave.py` writes its files and materials.
- Show it: one sheet `blender/props/<name>_sheet.webp` with four steps of the clip(s), seen from the board camera (45 degrees above) in front and from behind, plus once at real size (90 pixels for a relic, 260 for a deed).

## What the first six taught us (they are all on the board and look great)
- The card dissolves under its relic, as under a summoned monster. The relic stands alone on its dark zone and is shown **1.4 times** as large as it is built (build it to the sizes above).
- Best of all are relics that ARE something: a ghost pupil climbing out of its grave, a shark leaping out of its wave. A small scene in one outline, no tool lying about.
- From the steep camera a flat thing vanishes. Give it height and one clear light against a dark floor.
- Parts below y = 0 are hidden by the floor, use that: rising and sinking look wonderful.
- **A relic that counts carries the count itself** (`relic_trooper`, `relic_clockwork`), nothing in the interface does: one light for each step on a bone of its own, `tick1` to `tickN` (`blender/props/ticks.py`; `tick1b` for a second piece that goes with the first), dark sockets under them, so that one sees how many are missing. The game lights the first n and turns a bone called `hand` (`game/props.js`, `count`); no clip may move them. These two relics have more than 12 bones for it.
- A deed may be big and brave: the ring of fangs 5.5 wide, the bell with its rings of tone, the mirror that opens like wings.

## Round two
Every deck builds its own relic (`relic_<deck>`, file name as in `assets/graves/`), from what docs/PLAY.md says its power will be. Four more deeds:
| Session | Deed |
|---|---|
| Norse | `deed_equip`, Oathbound Blade: a great rune sword falls beside the monster (place 0/0/0 is the monster, the sword lands 1.6 in front of it), bites into the floor, its light runs to the monster, it melts into light |
| Greek | `deed_revive`, Dawn of the Fallen: a round gate of stone rises, its two leaves open, morning light falls out, it closes and sinks; the monster appears in the doorway at 0.55 s (opening 3 wide, 3.4 high) |
| Puppet | `deed_dusk`, Curtain of Dusk: a heavy night-blue curtain with a golden hem drops from above round the monster (inner width 3.2), closes, whirls once, is gone; behind it the monster is a card |
| Tech | `deed_draw`, Vault of Ages: a round vault door in the floor turns, springs open, two blank glowing cards shoot up out of the light, it shuts |
