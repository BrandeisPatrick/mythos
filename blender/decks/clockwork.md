# Clockwork (deck 'Clockwork')

**One idea:** every monster *is* one timepiece. **Newest rule (`_JUDGE.md`): chronomarch, campanorex, horleon, metrantis and tintamar are clocks and only clocks, without face, legs or arms; no animal with a clock in its belly.** Clepsamir, cuculore, pendulux and tickit are liked and stay exactly as they are. At 100 pixels one sees a dial and a wheel at once.

## Building rule
1. **The case is the trunk**, one big calm form, built like the real clock (chalet, alarm drum, long case, pocket watch, hourglass, tower).
2. **The dial looks at the camera.** Tilted up, or laid on a roof or a back, so that both cameras of the table (pitch 58) read it. White enamel, minute ring, our own hour marks, engine-turned middle.
3. **Two to five wheels, big, and they mesh.** `Clock.mesh` sets the second wheel tooth into gap and lets it run the other way at the right speed.
4. **A winding key** sticks in every back (not in the two bosses). It is what wakes the monster.
5. Grain, roof tiles, engine-turning, trims, corner stones, moons are painted.

## Materials
`bone` polished walnut or midnight blue enamel, satin | `metal` brass, copper, blue steel | `bone` white enamel dials (a boss: one dial lit from inside)

## Colours
Walnut `#a35f38` and midnight blue enamel `#22397f` together 60 % (one of them leads), brass `#e0ab48` and copper `#c8744e` 30 %, white enamel `#fbf5e8` with blue steel `#2c59cf` 10 %.

## Numerals and sign
Hour marks of our own: a large lozenge for every quarter (twelve has a stroke on each side), one or two strokes for the hours since. No numerals, so nothing stands on its head. **Sign:** the anchor of an escapement over one round wheel tooth, painted on every dial below the axle, and large on the flank of the case.

## Eyes
A lamp behind amber glass in a brass ring; the pupil is a small clock hand (`Clock.eye`, the default). `Clock.slit` is the narrow one.

## The hands tell the state
Idle: they jump with a small recoil, six times in four seconds, and the wheels turn. Attack: they race. Defence: they stand still. Entrance: the key is wound three times, the wheels engage, the hands run to the hour, the hour strikes (a ring of light with twelve marks).
Defeat has no clip in the game (idle, attack, defend, summon); if it gets one, `Clock.run` with negative degrees lets them run backwards.

## Sizes
Small 1.6 to 1.9 m: one case, one job. Medium 2.2 to 2.6 m: a second big form (bells, mane, glass). Boss 3.5 m and more: one unique big form and one light.

## The nine

| | Monster | Timepiece, and how the real one is built | Outline | Job | Meant to replace |
| --- | --- | --- | --- | --- | --- |
| small 3 | **pendulux** Pendulux, Keeper of the Hour (same card) | Longcase clock: hood with the dial, trunk with a door for the pendulum, base; two weights on chains | tall narrow guardian with hanging weights for fists | wall | himself |
| small 3 | **tickit** Tickit, Pocket-Watch Raven (same card) | Hunter-case watch: round case, sprung lids, crown and bow, open works behind | round disc on bird legs, lids as wings | guard, thief | himself |
| small 4 | **cuculore** Cuculore, Herald of the Little Door | Cuckoo clock: chalet, shingle roof, little door, pine cone weights, leaf pendulum | house on two bird legs, the bird on a spring for a head | striker | sprocket (Saltarelle) |
| small 4 | **metrantis** Metrantis, the Third Beat | Metronome: scale, arm with a sliding weight, train of wheels | obelisk of dark stone, the arm a sword longer than the stone is high | duellist: two cuts, then it tips over | carillette |
| medium 5 | **horleon** Horleon, the Falling Hour | Escapement: escape wheel, anchor, gridiron rod, bob | a wheel like a saw over a crescent blade, hanging from nothing | executioner: the pendulum falls | gyrelle |
| medium 5 | **clepsamir** Clepsamir, Serpent of the Last Grain | Hourglass: two bulbs, narrow neck, turned end plates; mainspring: a blue steel spiral | coil with a glass that rears up | caster | fusilex |
| medium 6 | **tintamar** Tintamar, the First Bell | Alarm: bell, two hammers, dial | one huge dark bronze bell with one glowing crack, two war hammers drawn back | the bell bursts in seven shards and closes again | pistonne |
| boss 7 | **chronomarch** Chronomarch, the Engine That Thinks (same card) | Orrery: sun lamp in a cage, rings on one axis, planets on their arms | four rings round one light, a blade as axis; no face, no limbs | saw: the rings swing into one plane | himself |
| boss 8 | **campanorex** Campanorex, the Tower That Took Wing | Tower clock: dial on all four sides, going train, crown wheel, belfry, bell, slate spire | tower with a wheel wider than its foot, needles and blades round the spire; no face, no limbs | caster: the bell | boilerheart |

Zeppelord (an airship captain) has no successor and leaves the deck.

Chronomarch stays the fusion card. His card text speaks of a dancer and an engine (Gyrelle and Boilerheart): when those two leave, he needs two new parents, best Tickit (counts the hours) and Tintamar (charges).

## Done
All nine are built; `clockwork.webp` shows them, below as the table sees them from both sides. Triangles 23,000 to 47,000, web files 0.5 to 1.0 MB, at most 77 loose pieces (Campanorex 104).
The kit in `clockwork.py` also has things forge.py lacks and other decks may borrow: meshing wheels (`Clock.gear`, `mesh`, `train`), turning about any axis (`about`, `run`), dials with hands (`dial`, `ticks`).
