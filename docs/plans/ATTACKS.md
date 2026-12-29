# Five attacks to revisit

**Start with Heliantheon.** On the current table, can a player see the wheel roll, meet the target and come to rest? Fix one attack end to end before adapting the process to the next four.

Branch `bp/confident-ride-y6ram9` at `56faf8b046de75238973c65363395824de8a8a2a`. [The handover](../../HANDOFF.md) puts fights after the screens and before the [tutorial](TUTORIAL.md). Island is deferred. Keep the [live duel controls](../history/CONTROLS.md). Read [Style](../STYLE.md), [Lessons](../LESSONS.md), [attack notes](../ATTACKS.md) and [the remaining reports](../OPEN.md#attacks).

## Evidence and proposed work

The December review filmed 138 attacks against a small monster, a huge monster and an empty field. The first repairs are already in the game. All five below received 7/10 after that round. These are the reviewers’ findings. For this handoff the Python sources and the shipped monster index were checked. No new attack was built, filmed or scored.

H is the contact frame at 30 frames per second. The second number is the length in frames. `look.tip` is measured in model metres. These times are inside the clip. The game retimes the approach and recovery.

| Order and source | Current clip and reported concern | First experiment on the existing body |
|---|---|---|
| 1. Greek · [Heliantheon](../../blender/monsters/heliantheon.py) | Melee H31/82, tip 3.54. It goes through a falling opponent but its wheel does not read as rolling on the ground. | Inspect `gallop` and `m.move('attack', …)`. Rotation already exists. Plot axle height, rim contact and distance travelled on the actual approach. Match the turn angle to distance divided by wheel radius on grounded frames. Check the sign and axis. Keep the horses and sun readable. Show the difference between driving through and meeting a shield. |
| 2. Dragon · [Dravenna](../../blender/monsters/dravenna.py) | Melee H30/64, tip 3.04. The lance thrust looks plain. | Try a clearer shoulder wind-up, one committed extension and a readable recoil. Check `arms`, `TH`, `PUSH` and `PULL`. Watch the point against a small enemy and keep the rider visible. |
| 3. Plant · [Sylvagrand](../../blender/monsters/sylvagrand.py) | Ranged H42/92, tip 3.79. The petals look small and dark at table distance. | Inspect `whirl`, `sweep_` and `gone(K, 92)`. Try fewer overlapping petal shapes and a clearer light edge. Check their departure from the wings and arrival against both light and dark ground, with glow off. |
| 4. Egypt · [Khepsol](../../blender/monsters/khepsol.py) | Melee H30/62, tip 3.43. The push behind the sun looks weak. | Try a deeper brace, then carry the legs and body forward with the rotating sun. Check `merged(K, fx)` and `beat`. Preserve the scarab, blades and sun. Compare the rebound when the shield holds. |
| 5. Dino · [Domelet](../../blender/monsters/domelet.py) | Melee H33/72, tip 2.92. The bump looks short. | Follow the scrape with a longer body drive into the crown, then a compact recovery. Inspect both attack clip calls and the timing of `fx_torn`. The crown must make contact before debris can hide it. |

Keep the second group in [Open](../OPEN.md#attacks) separate. Reproduce each report at its stated scale and target before scheduling repairs. A lower rating alone is not an instruction to rebuild a monster.

## Who changes what

- **Owner** chooses appearance and spending. Follow [the model review](../history/monsters/REVIEW.md). Keep Heliantheon and Dravenna intact. Khepsol awaits a size check. The owner kept the existing Sylvagrand and Domelet in the third row review. Use current bodies for motion trials. Repeat measurements after any approved body or scale change. No new final rig or card art without a pick.
- **Animators** each take a different `blender/monsters/<slug>.py` and private output folder. Record H, release frame, intended contact and anything the shared effects should suppress.
- **One integrator** owns `game/acts.js`, `game/motion.js`, `game/world.js`, `game/vfx.js`, measurement data and the packed index. Agree shared changes with the table, model and tutorial implementers first. Start with a local clip change. A change to everyone’s camera or timing requires evidence across the roster.
- **Independent reviewer** compares the full pictures without knowing which is newer, then watches repetitions at normal speed. Record the seat, target, size and frame of each failure.

## Reproduce, change, remeasure

Run from the project root in a disposable side copy of the same revision. Use [shared setup and release checks](../history/WORK_INDEX.md) and [the Blender guide](../../blender/README.md). Use Node 22 and the existing Python 3.13 environment with bpy 5.3.1, NumPy and Pillow. Set `BLENDER_PYTHON` to its interpreter. Use one heavy process at a time. No rented GPU, texture bake or mass rebuild.

1. Capture the baseline before touching the source. Preserve separate output paths for both revisions.

```sh
five=heliantheon,dravenna,sylvagrand,khepsol,domelet
node tools/fights.mjs "$five" cases=small,huge,direct from=0 mates=1 size=844x390 out=build/fights-before/near-seat
node tools/fights.mjs "$five" cases=small,huge,direct from=1 mates=3 size=844x390 out=build/fights-before/far-seat
node tools/aim.mjs sylvagrand t=-0.25,-0.12,0,0.1
node tools/cost.mjs tier=middle w=844 h=390 n=10 decks=Myth,Dragon heavy=1 fight=1
```

2. Repeat with the seats swapped, `mates=0` for an empty table and `size=390x844` for portrait. Use new folders each time. `fights.mjs` stages a Quickstep fall and a Drakhavn hold in attack stance, forces low graphics and board settings, and hides the interface. Judge framing on `<slug>.jpg`. The cropped `_near.jpg` helps find contact errors. A staged hold does not establish that a defending shield works.
3. Inspect `world.js` functions `fight` and `hurl` with `shown` in `motion.js`. Heliantheon is in `LEVEL`, `THROUGH` at 4.4 and the side force group. Sylvagrand releases at 1.0 seconds in `LEAVES` and hits at 1.4 seconds inside the clip. Recheck release and origin against `aim.mjs` if the shot changes. Do not duplicate material effects. Key fast spins every frame under 150 degrees between keys. Avoid a pose held over five frames after impact.
4. After changing one source, preview in isolation.

```sh
slug=heliantheon
"$BLENDER_PYTHON" "blender/monsters/$slug.py" --draft --out=build/new
node tools/fights.mjs "$slug" try=build/new from=0 mates=3 out=build/fights-draft
node tools/motion.mjs "$slug" clips=attack,defend,summon both=1 foe=quickstep try=build/new out=build/motion-draft
```

5. The preview substitutes clip data and geometry but can retain the old measured reach. In the side copy only, graft a compatible attack and rebuild the measurements. Stop on a body skeleton mismatch. Resolve the source or return to the owner’s shape choice before a full build.

```sh
node tools/graft.mjs "$slug" from=build/new clips=attack
node tools/slim.mjs "$slug"
node tools/measure.mjs "$slug"
"$BLENDER_PYTHON" tools/pack.py "$slug"
node tools/play.mjs every only="$slug" guard=1 w=844 h=390
```

6. These tools write finished assets and shared data. Packing can regenerate pictures. Compare the file list with the baseline and exclude incidental artwork and unrelated changes. Check the web model, clip metadata, measured tip, headroom and index agree. Verify the entrance, idle, hit, defence, fall and return still work. Repeat the baseline commands on the actual packed assets without `try=`. Use fresh paths under `build/fights-after`.
7. Run `cost.mjs` before and after for weak, middle and strong settings with the affected decks. Greek uses `Myth`, Plant uses `Garden`. Confirm the changed monster actually appears in the sample. See [phone budgets](../PERFORMANCE.md). Ten monsters already exceed the middle and strong texture limits in some lineups. Report any change in bytes, bones, draws, triangles, textures and passes. Do not add to that debt. The tool cannot measure phone frame rate.

## Check the player’s view

Serve with `python3 -m http.server 8120 --bind 127.0.0.1`. Open the root page in a fresh browser without a test query. Use **Home → Decks → Greek → Duel**. Play until Heliantheon can be called, pay through the named action, then tap the attacker and a legal target. Repeat for each affected deck. Check an actual defending monster, an exposed rival, a crowded field, a final blow and playing from the other seat. Verify the target, damage, single travelling number and end state match the duel log. Record which situations were staged and which occurred in a played duel.

Watch the first and subsequent attacks, with reduced motion too. Both fighters and the life display must remain legible. Keep one calm camera with no cut, shake, flash or target decoration. Test touch in both orientations, desktop mouse and keyboard, then an actual landscape phone. Report untested devices, heat, frame pacing and two-phone play separately.

Show one private comparison at a time to the owner, beginning with the rolling wheel. **Which attack reads better on your phone?** Offer **Current**, **Trial** and **Try again**, plus a short copyable reply such as `Heliantheon — Trial`. Keep studies private. Record accepted changes and evidence in the attack notes, Open, handover, Style and Lessons, then use [the shared checks](../history/WORK_INDEX.md) including `npm test` and `MYTHOS_JOBS=1 bash tools/chain.sh`. A green run alone cannot judge choreography.
