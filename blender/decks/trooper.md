# Trooper: the sheet of the deck

Armoured infantry of a far future. They come through the dust, they do not hurry, and they do not go back. Grim, heroic, wholly our own.

- **Boast.** Every figure has one thing that is far too big: skirrow the rifle, pavisard the wall, salvard the two arms, ordnar the cannon, arcwright the horned pylons, vexillor the banner and cape, meteorn the hammer, bastigon the keep.
- **Line.** Shoulders at least 3.5 heads wide, the head small and low behind a collar, points at shoulder, helmet and elbow that all sweep back and up. One trim line on every plate edge: bone on olive, yellow on bone.
- **Building rule.** Real adults (`human.py`) in few, large, round shells: helmet, breast, belt, two shoulders, forearms, thighs, shins, boots, one pack, one tool. Every shell is one `pod()`: rounded rings along
  an axis with rolled ends. Everything else is paint (`trooper.py`): panel cuts, rivets in pairs, numbers, stencils, hazard bars, vents, worn rims, dust. Marks gather at head, breast, shoulders, back and tool; thighs, upper arms and shins rest.
- **Three materials.** `stone` (written `bone` in the scripts) = matt field paint, `cloth` = undersuit, straps, capes (padded rings, woven, stitched hems), `metal` = weapons.
- **Three colours.** Olive `#686a40` (the `#5d6b3f` of the brief, warmed because the game's light turns it green), bone white `#dcd3b8`, signal yellow `#f2b81f`. Undersuit dark and matt `#5f5949`: it shows at neck, inner arms, waist, back of the legs. Every plate has a raised bead at its open ends and a dark hollow behind it.
  Worn rims in two clean tones: light olive `#adae77`, then bare metal `#cfc4a0`. Dust `#b0966a` climbs to the shins; brightness rises from the feet to the breast.
- **Sign of the family.** The Low Star: a disc over an open chevron. On every breast the star is a lit amber glass (the only gem) over a bone chevron; painted on the left shoulder, hip plate and buckle. The right shoulder is bone white and carries the number. The helmet is bone white with a broad olive stripe: head and number are what the player sees from above.
- **Eyes.** One visor: a single low chevron, lit amber. No other shape is ever lit as an eye. Shield, window and cockpit repeat it.
- **Writing.** Numbers are stencilled (own figures, cut through the middle); letters are six signs of nobody's alphabet.
- **Rank.** Small: 1.8 to 2 m, one tool. Medium: 2.2 to 2.4 m, one big burden that makes the outline. Boss: 3 m and more, two burdens; the champion has both shoulders white, a tall comb, a broad cloth with the sign, and an outline like a T, the fortress is a house with the visor for a window and once more as a skylight.
- **Light.** Muzzle light in three soft amber buds for six frames, one ring on the ground, dust that rolls out. No white, no flicker.

| Slug | No. | Level | Job in play | Outline | Replaces |
| --- | --- | --- | --- | --- | --- |
| skirrow | 03 | 3, small, ranged | scout | low on one knee, wide cape, long rifle, mast bent back | new |
| pavisard | 27 | 4, small, melee | shield bearer | a wall as tall as a door | new |
| salvard | 11 | 4, small, ranged | field engineer and medic | broad and stooped, two mender's arms spread like a crab's, case in the hand | new |
| ordnar | 40 | 5, medium, ranged | heavy gunner | drum across the back, cannon at the hip | new |
| arcwright | 47 | 5, medium, ranged | arc trooper | legs apart, two tanks, forked lance across him with an arc between the prongs | new |
| vexillor | 09 | 6, medium, melee | officer | cape, sabre held wide, comb, amber banner on his back | new |
| meteorn | 01 | 7, boss, melee | champion, falls in a capsule | giant shoulders, hammer, two drop engines | new |
| bastigon | 70 | 8, boss, ranged | walking fortress | a round keep on two legs, one long gun | new |

**Size of the work.** 33,000 to 43,000 triangles, champion 55,000, 21 to 48 loose pieces, one pixel 3 to 5 mm (bosses 6 to 7 mm). `FINE` in `trooper.py` sets the corners of all shells at once.
**Coat.** `tails()` hangs long flaps from the belt; they give way to the legs and lift before they reach the floor.
**Shared moves.** `wield()` puts a tool into the right hand, `clasp()` and `grip2()` keep the left hand on it in every frame, `kneel()` brings a knee to the ground, `puff()`, `shockring()`, `muzzle()`, `round_()` are all the light and dust there is.
**The capsule** of the champion rests small and far away (so it does not eat his texture) and is brought to size by the keys of `summon`; its walls can serve as a model for the landing zone and the graveyard.

Small lettering on tools carries no numbers (a small 58 can be misread). Numbers never used in this deck: 14, 18, 88 and other codes of hate.
