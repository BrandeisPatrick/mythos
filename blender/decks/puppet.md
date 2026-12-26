# Puppet: the theatre that plays on at night

**Idea.** An old travelling stage whose figures go on playing without a player. Every monster is another *kind* of puppet, built the way the real kind is built. Shared stage, parts and painters: `puppet.py`. Nothing is taken from a film, a brand or another game.

**Building rule.** Carved and turned wood, ball joints, velvet, string, a control cross with a gold ring. A wooden part is rigid and turns only in its joint; only cloth bends. Nobody keys a limb: a clip moves the cross and the lengths of the strings,
and `Puppet.act` plays the figure as real rigid bodies with joints, strings and a floor. Lag, nods, dangling feet and the heap at the end come from there.

| | |
| --- | --- |
| Materials | painted wood (`bone`: ivory wood with long grain, or wine lacquer with a few large chips that show it), velvet (`cloth`), old gold (`metal`); lit strings, eyes and lamps `glow` |
| Colours | wine red `#8a1f4a` with `#5c1235` (60), ivory wood `#f4d9a8` (30), old gold `#d8a443` (10); light `#ffd787` |
| Pattern | tall harlequin lozenges, wine on dark wine, at skirts, hems and cuffs only |
| Sign of the family | the control cross with its ring and three hanging drops, in gold, on the breast and large on the back |
| Eyes and face | long slits of pale gold light in a dark painted lid, round rose cheeks, drawn brows; the jaw is a piece of its own |
| Strings | four or five thick, softly lit ones, gold beads where they are tied; they never flicker |

**Moves.** `idle` hangs and sways, a string lifts a hand; `attack` jerked up, then one great arc; `defend` two velvet curtains are drawn shut before it; `summon` lowered limp, the strings tighten, the head comes up. Two more clips that the game does not use yet:
`hit` (all joints loose for a moment) and `defeat` (the strings are cut one after the other, it falls in a heap and stays there). Effects: one soft arc, one ring, cut-out flames, the curtain. No flashes.

**Sizes.** Small: one figure, one prop. Medium: a figure that is a trick (flat and lit, one inside the other, two halves). Boss: a building or a theatre of its own, one lit stage.

| | Slug | Kind of puppet | Outline | Level, ATK / DEF | Job |
| --- | --- | --- | --- | --- | --- |
| small | `gantodile` | beast on all fours made of two mannequins, waist to waist; a steel trap for a head | four long arms, elbows higher than the back, a hand at the end of the tail | 3, 1500 / 1600 | bites and drags a monster over |
| small | `springald` | black box with a crank: a spring spine, an empty hood, one scythe arm | box, tall bent spiral, hood, great scythe | 4, 1700 / 1400 | leaps out when it is turned over |
| small | `paladrel` | a sword stand that walks: an open ribcage of broad sabres round one violet flame, four blades for legs | cage of thick ribs, one sabre raised, pale oval on top | 4, 1900 / 1300 | snaps its ribs shut on the enemy, then strikes with the one it has drawn |
| medium | `matronyx` | a coffin-shaped cabinet with a cabinet in it, and another; her own arms hold the doors | open doors with blades, light at the end, tilted head | 4, 1300 / 2000 | keeps others inside herself |
| medium | `hobbarion` | pantomime beast: two pairs of legs under one cloth | long back, four boots, horned head that claps | 5, 2200 / 1700 | the hind half pushes others aside |
| medium | `umbrelace` | shadow puppet: a dragon of flat black lace with a cold light behind it, on five rods of light | long eyeless skull, two lace wings, curled tail, no legs | 5, 2200 / 1800 | draws its shadow over a monster |
| boss | `kernelith` | an iron press on three thin legs; in it a blank head, parted into two toothed jaws | tall frame, wheel on top, one arm that turns it, pale oval | 6, 2200 / 2700 | stands in the way and cracks what comes |
| boss | `maestrigon` | kneeling giant of black lacquer with a whole theatre in its open chest | one arm pulled up high, long fingers with lines of light, lit stage | 8, 3000 / 2500 | moves the rival's monsters |

All eight are new and replace no older monster. All of them side by side: `puppet.webp`.

## The second look: creepy in a good way

Kit: `marionette.py` (it takes only the stage from `puppet.py`; `hobbarion` keeps the first look and its colours). All but `hobbarion` have it.

| | |
| --- | --- |
| Bodies | machines in human shape, adult-sized: turned limbs a little too long, great ball joints with a slot and a brass pin, long fingers of beads |
| Materials | black lacquer `#101018` with one long cold light, gunmetal `#3c414d`, bone `#c6b9a4`, wine-dark cloth `#5a1028`, a little brass `#a07a3a` |
| Light | one cold magenta-violet, `#c044ff`: strings, cracks, the stage |
| Face | none: an empty oval, a split with light behind it, or an empty hood |
| Strings | thin lines of light out of the dark above, no cross; some are cut |
| Moves | dead still, then a jerk (`jerks`); the pose is wrong on purpose |

The sections above on materials, colours, face and strings describe the first look; for the seven others this table counts.
