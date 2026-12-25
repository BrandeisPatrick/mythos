# Racer: the team NOXARO, flying race cars of the future, every one alive

**State on 25 December:** the **flying** fleet of the future is in the game (`racer.webp`). The steampunk sisters coppermane and brassara wait for the owner's choice (`racer_choice.webp`); the older wheeled cars are only in the history (460e3ed).
below is kept in commit `101303e6` (`racer_flying.webp`); this puts it in place:
`git checkout 101303e6 -- $(for s in kartouche gravelope monopard driftara quartermane endurion behemotor torquebull; do echo blender/monsters/$s.py assets/monsters/$s/$s.json assets/monsters/$s/${s}_art.png assets/monsters/$s/${s}_web.glb; done)`.
`racer_choice.webp` compares two flying pilots of the same car: driftara of the future and brassara, steampunk. The wheeled cars still say REDLINE, a real product name: if they win, set the word to `TEAM` and rebuild.

**Building rule.** A car is an animal that flies low: lamps are eyes under a heavy lid, the radiator is a throat with embers, the bumper is a jaw. No wheels: lift
rings with a turbine of light carry it. It crouches near the ground, nose up, jets behind. Bodies are one to three poured shells; stripes, gaps, vents, glass, weave
and signs are painted. Shared parts are in `racer.py`: `Car(..., fly=True)`, `rings()`, `plasma()`, `flame()`, `eye()`, `teeth()`, `drive()` (which also keeps flyers above the ground).

**Not the Starship deck:** those are white, clean and far away; these are lime, wide and low, with faces, teeth and temper.

**Materials.** Satin lacquer, dark metal, glass. Lit: eyes and embers warm, rings and jets cyan-white.

**Colours.** Acid lime `#c6e61e` 60 %, black `#15161a` 25 %, white `#f3f5ec` 15 %; light `#a8f6ff`. Red `#d8231f` only small: springs, lamps at the back.
White never stands on lime without black beside it: the two are equally light.

**Sign of the family.** A white roundel with a dark rim and the start number in our own numerals, a few chequers under it. On roof or bonnet it reads from
behind, because that is where the own player stands. A chequered band across the back. Invented names: NOXARO (the team), GUMMOR, BRAKKO, TORVANE, ZUNDRA.

**Eyes.** Amber lens, dark pupil, lid sloping inwards and standing over the bonnet line. They blink, narrow before a blow, open for the roar. The tail lamps are a second pair, red with a slit.

**Small, medium, boss.** Small ones have one weapon you see at once, medium ones a big flying form, bosses horns of chrome and one great light of their own.

| No. | Slug | Class | Level | ATK / DEF | Read from above | Its job |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | kartouche | hover kart | 3 | 1400 / 1500 | two turbines held up as fists | boxes |
| 14 | gravelope | rally leaper | 4 | 1700 / 1400 | ringed horns, four legs with hooves of light | leaps |
| 7 | monopard | formula glider | 4 | 1900 / 800 | needle, two paws with claws of light, rosettes | slashes |
| 5 | driftara | drift glider | 5 | 2200 / 1800 | two great rings that lean into the bend | whips with the tail |
| 68 | quartermane | muscle flyer | 5 | 2300 / 1500 | mane of seven flame fins, one jet | bites |
| 24 | endurion | endurance manta | 6 | 2300 / 2100 | broad beating wings, long tail | ranged: beams of light |
| 90 | behemotor | flying fortress | 7 | 2600 / 2900 | four ring engines round a bare reactor, stacks as horns | wall and hammer |
| 8 | torquebull | hot rod | 8 | 3100 / 1900 | horns, V8 hump, turbine haunches, wings of light | charges |

**Beside the fleet:** coppermane (68, level 5), a steampunk sister of quartermane, made so that the owner can compare the two directions (`racer_compare.webp`).

driftara and torquebull keep slug, name and card and replace the old human figures.
