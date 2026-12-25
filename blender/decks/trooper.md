# Trooper: the sheet of the deck

A war machine park of a far future around one old champion. It comes through the dust, it does not hurry, and it does not go back. Grim, heroic, wholly our own.

The next points describe the soldiers' look, which only meteorn still wears; the machines follow further down.

- **Building rule.** Real adults (`human.py`) in few, large, round shells: helmet, breast, belt, two shoulders, forearms, thighs, shins, boots, one pack, one tool. Every shell is one `pod()`: rounded rings along
  an axis with rolled ends. Everything else is paint (`trooper.py`): panel cuts, rivets in pairs, numbers, stencils, hazard bars, vents, worn rims, dust. Marks gather at head, breast, shoulders, back and tool; thighs, upper arms and shins rest.
- **Three materials.** `stone` (written `bone` in the scripts) = matt field paint, `cloth` = undersuit, straps, capes (padded rings, woven, stitched hems), `metal` = weapons.
- **Three colours.** Olive `#686a40` (the `#5d6b3f` of the brief, warmed because the game's light turns it green), bone white `#dcd3b8`, signal yellow `#f2b81f`. Undersuit dark and matt `#5f5949`: it shows at neck, inner arms, waist, back of the legs. Every plate has a raised bead at its open ends and a dark hollow behind it.
  Worn rims in two clean tones: light olive `#adae77`, then bare metal `#cfc4a0`. Dust `#b0966a` climbs to the shins; brightness rises from the feet to the breast.
- **Sign of the family.** The Low Star: a disc over an open chevron. Dark on the left breast and the belt buckle, bone white on the left shoulder of every member. The right shoulder is bone white and carries the number. The helmet is bone white with a broad olive stripe: head and number are what the player sees from above.
- **Eyes.** One visor: a single low chevron, lit amber. No other shape is ever lit as an eye. Shield, window and cockpit repeat it.
- **Writing.** Numbers are stencilled (own figures, cut through the middle); letters are six signs of nobody's alphabet.
- **Rank.** Small: 1.8 to 2 m, one tool. Medium: 2.2 to 2.4 m, one big burden that makes the outline. Boss: 3 m and more, two burdens; the champion has both shoulders white, a tall comb, a broad cloth with the sign, and an outline like a T, the fortress is a house with the visor for a window and once more as a skylight.
- **Light.** Muzzle light in three soft amber buds for six frames, one ring on the ground, dust that rolls out. No white, no flicker.

| Slug | No. | Level | Job in play | The one boast | Replaces |
| --- | --- | --- | --- | --- | --- |
| skirrow | 03 | 3, small, ranged | scout skimmer | a needle: gun longer than the craft, one engine as big as the hull | the kneeling scout |
| pavisard | 27 | 4, small, melee | floating shield | three wide open shields that circle one upright burning spike | the shield wall on tracks |
| salvard | 11 | 4, small, ranged | dropship | two fans as wide as a room, one box between them | the medic |
| ordnar | 40 | 5, medium, ranged | siege gun | one barrel twice as long as everything under it, between two steel sickles that turn into its shield | the rocket battery |
| arcwright | 47 | 5, medium, ranged | coil tower on tracks | a copper coil under a great ring | the arc trooper |
| vexillor | 09 | 6, medium, ranged | drop pod, planted in a crater | a beam into the sky out of four narrow claws; in attack it comes down on the enemy | the command crawler |
| meteorn | 01 | 7, boss, melee | champion, falls in a capsule | giant shoulders, hammer, two drop engines | stays, the only soldier |
| bastigon | 70 | 8, boss, ranged | siege tank on tracks | rail gun as long as the hull, light between its rails | the walking keep |

## The machine park

- **Rule** (`_JUDGE.md`): one thing completely. No face, no eyes, no windows in pairs, no legs, no arms. It threatens with its own parts, and one amber light is its heart.
- **Colours.** Green near black, gunmetal, ivory, a little signal yellow. Every machine has one ivory field with its number, the Low Star, and dust below.
- **Workshop.** `trooper_machines.py`: `slab()` bodies, `panel()` flat plates, `hoop()` open rings, `tracks()`, `wheel_()`, `armour()` for the paint, and `move(way={frame: metres})`, which drives the machine and turns its wheels.
- **For the card picture**: it rounds every mesh once more. Large flat sides need `slab(fine=1 or 2)` and plates need `panel()`, never `extrude()`, or numbers bend and corners tear.
- **Moves.** Attack: it fires or rams. Defend: it closes, sinks, or turns its shield side. Summon: it drives in, or comes down.
- **Pavisard and Vexillor must not be mistaken for each other**: he floats, is wide open and circles; the pod stands in the earth, is narrow, and its beam is the main thing.
- **Bent plates.** `sheet()` makes shields and claws from one formula, `lies()` lays a turned part forward, `dense()` adds rings so that the card picture does not tear the paint, `cv()` is a curve through keys. The losing drafts stand in `trooper_draft3.py`.
- **Size of the work.** 13,000 to 35,000 triangles, 24 to 73 loose pieces, web files 0.25 to 0.6 MB.

## The old soldiers' workshop (`trooper.py`, now only for meteorn)

**Size of the work.** 30,000 to 42,000 triangles, champion 50,000, 21 to 33 loose pieces, one pixel 3 to 5 mm (bosses 6 to 7 mm). `FINE` in `trooper.py` sets the corners of all shells at once.
**Shared moves.** `wield()` puts a tool into the right hand, `clasp()` and `grip2()` keep the left hand on it in every frame, `kneel()` brings a knee to the ground, `puff()`, `shockring()`, `muzzle()`, `round_()` are all the light and dust there is.
**The capsule** of the champion rests small and far away (so it does not eat his texture) and is brought to size by the keys of `summon`; its walls can serve as a model for the landing zone and the graveyard.

Small lettering on tools carries no numbers (a small 58 can be misread). Numbers never used in this deck: 14, 18, 88 and other codes of hate.
