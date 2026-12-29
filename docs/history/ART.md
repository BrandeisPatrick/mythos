# Paint the right card

**New direction on 27 December 2026, evening · goal 3.** The main test for every new picture: at card size, beside real trading card art, does it read as a trading card? One dramatic moment, the whole monster, strong light, clear at small size, in our own style. Pictures may redraw monsters and places. The 3D models stay.

- **None of the six paintings chosen in review `fac57b9c14` is used.** The reason: "Not TCG enough". `docs/history/paused/paint/shark.jpg` shows what is not wanted.
- Three new art directions were shown on the same three cards, in the real card frame, beside today's: straight at you, called up, the blow. **The owner's word, 27 December, night: "Mix depends on spell or monster card".** Monster cards and spell cards get different kinds. **"2 and 3": monsters are called up, spells are the blow** (read in the order of the question). **"Yes, paint them all"** (28 December, night, about the first 17): the full set is painted this way, first the cards that no redesign touches. To solve for the monsters: one set, large at hand size, never cut out, not dull over 138 cards.
- The monster may go out of the frame of its card ("it goes out of frame that is cool"): keep the figure as a layer of its own, so that a wing, claw or weapon can break over the edge. Name and numbers stay uncovered.
- **28 December, morning: the owner went through 125 new cards. 68 are accepted, 57 refused** ("All different reasons proportion clarity etc"). Refused: Clepsamir, Nodurath, Dravenna, Rimelda, Frostvane, Cindermaw, Glacendra, Ashkarion, Bond, Call of the Elder Wyrm, Wyrmblood, Caldera Nest, Golden Bun, Aged Cheddar, Flame Patty, House Burger, Cheeseburger, Cook, Order Up!, The Corner Kitchen, Pentavyrn, Tetranyx, Galerin, Murarin, Lancerin, Aurorin, Selkarth, Mantepher, Papyrath, Aurippos, Trileon, Heliantheon, Sunrise, First Light, Temple Steps, Drowning Current, Cuculore, Campanorex, Quartowl, Markadder, Snaptome, Write, Raise the Yard, Solenake, Axivorn, Salvard, Meteorn, Feeding Time, Shields Up, Nebula Roads, Kondorath, Feather Storm, Sugar Palace, Midnight Circuit, Bell of Silence, Storm Needle, Maw of the Deep. Each gets one written reason, is painted again and shown beside the old one. 61 of the accepted ones are live since the same day. Accepted but waiting: Arcwright (too close to a known tank, and the likeness comes from the model itself), Torquebull, Medusync, Snaptrix, Skaldvegg and Matronyx (their models change), Khepharon (his signs were repainted after the owner had seen the card).
- After the pick: the six ritual cards with borrowed pictures, the four subjects where neither won (Cindermaw, Star of Ruin, Lancerin, the wide Shark scene) and the six dropped ones. Then one deck at a time.
- The licence of the picture model must allow a sold game.

The older review below is history. Its observations on the card frame still help.

Use `bp/confident-ride-y6ram9`. Game source `56faf8b046de75238973c65363395824de8a8a2a`. Website `b5f4d907638e1ce69ca36b61b5aaffe24182561f`. [Style](../STYLE.md) governs the direction. The [example guide](style/CARD-ART.md) distinguishes the earlier film, painting and drawing sets from this comparison. The owner kept [all 16 original figures](monsters/REVIEW.md). None of these picture decisions changes shape, rig or size.

## What the owner chose and what a reviewer found

| Subject in presentation order | Exact outcome | Production check or next concept |
|---|---|---|
| Megalorn · `megalorn` | Painting | Keep the leap. Leave air around the tail and restore the spiral of teeth, scars and blue throat whirlpool. Compare the longer, paler lower jaw to the original. |
| Cindermaw · `cindermaw` | Neither | Hold the live file. Try a different action in the volcanic world, with all four feet and the wing tips apart from the rocks. |
| Dravenna · `dravenna` | Painting | Preserve the pale lance, red shield and snow. In the small frame the stats hide the boots. Leave ground below them. |
| Cuculore · `cuculore` | Painting | The clock and cuckoo read. Keep the bird below the level dots and clear both toes from the stats. |
| Star of Ruin · `smite` | Neither | Keep `assets/spells/smite.webp` for now. Change where the viewer stands and the moment of impact. Make the threat and recipient clear together. |
| Lancerin · `lancerin` | Neither | Keep the live file. Try another action where the arm itself forms the lance. Show both feet, covered face and the full weapon. |
| Nodurath · `nodurath` | Painting | Keep the luminous centre and trace the uninterrupted seven loops and fourteen crossings against the mesh. The selected painting appears to leave free ends. |
| Cheeseburger · `cheeseburger` | Painting | Bun, patty and cheese clear the small frame. Check the actual moving card and enlarged view next. |
| Maestrigon · `maestrigon` | Painting | A high string crosses the corner symbol. Lower strings meet the stats. Verify the folded leg and the three players in the theatre. |
| Shark · `wide_fish` | Neither | Keep `assets/scenes/fish.webp`. Develop another landscape with a different point of view. Inspect the title, mirrored rival view and tile. This is separate from the Megalorn portrait. |

The right column contains observations and proposals. It records no additional owner requests. Of the six selected pictures, one cleared the initial small-frame and identity inspection. Five need follow-up. All four “neither” cases need genuinely different choices. In particular the liked older `M_cindermaw` sets a mood, while neither Cindermaw in the new comparison was selected. The owner selected the new Megalorn and Cuculore. Earlier rejections still apply to the different pictures from that round.

**Provenance.** Concatenating the ten proposal files in table order gives SHA-256 `fac57b9c147ccffcd0dcd2c4eb7d16d49b4524ff562ce887125f13beabff9788`. The private `Mythos-art.html` and the served comparison contained the same twenty image payloads. All ten current images matched the game and website trees and the live URLs. Keep `docs/history/paused/paint/shark.jpg` for the first proposal and the nine PNGs in `Mythos-card-studies.zip` in the owner's Library. Nine proposals took 32 attempts. The archive includes nine references and the exact selected entries in `recipes.json`. Treat earlier review forms as archives.

**Limits.** The private proof compared the actual card components at 52 and 110 CSS pixels, outside a duel. The full source can show feet that the stats hide. In those frames the outline begins near row 657 of 768. At widths above 112, check the title again. Inspect the actual wide layout as well. A device, a complete game path and consent to a changed picture are separate checks.

## Reproduce a test without touching the game

Use Linux and a private folder outside the checkout. Copy `docs/history/paused/paint/` into it, then change into that copied `paint/` directory. The program reads `/proc/meminfo`. Its `batch.py` resolves paths from its own location. Inspect `get_model.sh` before running. The download is about 4.4 GB. The earlier trial verified 26 model files. The process needs approximately 12 GB free RAM. Run only one image job, with browsers, Blender and other heavy tasks stopped. On a container check the real memory limit as well as the host reading. No paid hardware or rental.

```sh
bash get_model.sh
venv/bin/python batch.py jobs1.json out
```

Those commands reproduce the first nine attempts only. Existing outputs are skipped. For a selected retry, place the extracted study archive under `study` in that private folder, choose one key from `recipes.json` and use the exact stored parameters.

```sh
venv/bin/python - <<'PY'
import json, subprocess, pathlib
study = pathlib.Path("study")
row = json.loads((study / "recipes.json").read_text())["smite"]
args = [row["width"], row["height"], row["seed"], row["steps"]]
subprocess.run(["venv/bin/python", "paint.py", "meteor-recheck.png",
                row["prompt"], *map(str, args), str(study / row["reference"])], check=True)
PY
```

Keep a fresh output name, the source image and a hash of each retry. Verify the runtime and weights if an older trial changes. Do not commit the environment, weights, generated review images, owner answers or model names.

## What is actually in play

`docs/history/art/scenes.json` is a historical idea list. Of 249 entries, 225 match current subjects. Twenty spell keys have no standard copies and four records describe groups of other assets. Eight current calls lack a scene key. Bond and Tie already have pictures. The other six borrow a `way_` image. Keep the borrowed files.

Current subjects total **233**. They include 138 monsters with the generated Blottle token, 72 spell pictures and 23 wide scenes. The 72 are 13 shared spells, 22 fields, 23 signatures, four powers and ten calls. The 23 derived tiles bring the image file count to 256. This inventory describes usage. It does not prescribe a production batch.

The private inventory reconciles `pack()`, `artOf()`, the live index and the published tree. The 257 recorded keys retain historical rows. Twenty ritual rule examples passed, including Wake at 4,000 and 4,001, the two Write tokens, both graves, the immediate bloom exception and the columns. Seven old descriptions explicitly demand a crop. Sixteen need priority reframing. Reports of retired characters affect 26 active paths. Inspect the actual pixels before declaring any of those resolved.

## Rituals first, one deck at a time

| Deck and spell | Borrowed file → proposed file under `assets/spells/` | Story the painting should communicate |
|---|---|---|
| Greek · Sunrise | `way_myth.webp` → `make_myth.webp` | Two statues stay as columns as Heliantheon rises. Keep all four horses and the wheel. |
| Plant · Bloom | `way_garden.webp` → `make_garden.webp` | An established plant becomes Sylvagrand. Crimson Harvest can bring it into bloom immediately. |
| Norse · Wake | `way_norse.webp` → `make_norse.webp` | Two beasts wake Drakhavn. One suffices at 4,000 life or less in ordinary play. |
| Magician · Write | `way_magician.webp` → `make_magician.webp` | Two Blottle ink creatures become Folianix above an atlas. |
| Egypt · Unseal | `way_egypt.webp` → `make_egypt.webp` | Two fallen insects return under their owner's deck and the sealed sun opens. |
| Dino · Feeding Time | `way_dino.webp` → `make_dino.webp` | One dinosaur eats an eligible fallen rival to become Regnath. |

The playable game still lists all six decks in `UNPAINTED` in `viewer/look.js`. Each normal ritual deck has three copies. A trial in a private folder has no effect on these paths.

### Private production checks

The six first ritual drafts are private trials. At actual card size, the first Sunrise introduces faces on the pillars, Bloom loses a clear leg, Wake loses a sail and adds a mast, Write invents extra figures, Unseal hides the insects behind the title and Feeding Time substitutes a skull for the fallen creature. Preserve the original candidates and selected paintings. Retry each fault separately using the game models as references. A worker's best example can still fail the identity test.

Use the private `Mythos-art-production-1.zip` for the first production round when available. Extract outside the checkout. Start with `python3 verify.py` in that folder. Check its report for the precise passes, remaining faults and commands. The private browser check substitutes a single picture in one browser context. Open Home, Decks, the deck and the specific card, then return and enter a duel. For a ritual only, prepare a legal turn in the test session. Preview the named call, check the small spell in the payment row, cancel and compare state before calling. Count the spent card once. Check the ace in play and in the save. These are visual and controller checks in simulated viewports. They give no evidence of an unstaged opening hand, physical phone, owner preference or public change.

## Assign one pass

1. **Inventory reviewer.** Compare `assets/monsters/index.json`, `game/decks.js`, `game/rules.js`, `viewer/look.js`, [the stories](../STORIES.md) and [the roster](MONSTERS.md). Group six monsters, their deck spells and one landscape. One person owns the 13 shared spells. Check Order Up! for retired ingredients and the places against the renewed grounds. Pixel has `pixel` spell and scene names, but uses `arcade` for the ground and emblem.
2. **Artist.** Use the playable model in three views. Keep the body, markings, silhouettes, covered faces and story. Render a clearly different moment for each card. Compare with other cameras in that deck. Use one free job at a time, away from other heavy work. Keep prompt, seed, pass, annotated reference, dimensions, output and hash. Preserve the last selected file.
3. **Independent reviewer.** Compare source and candidate in the real 52, 110 and enlarged frames. A 700 × 800 spell loses roughly 11.5% on each side before the corner marks. Aim near 2:3 and check the top left and name band. Inspect the small frame first, then identity against the three views. Retry failures individually. Distinguish missing story cues from a genuine change to the creature.
4. **Game tester.** In an isolated local copy enter through Home and use the actual deck, card, hand, choice row, action and table. Confirm cancel spends nothing and the named call spends the right objects once. Repeat upright and sideways. Check calls in the log, interrupted saves and large views. Inspect wide scenes as the title, mirrored rival and tile. Preserve the resulting proof privately. Keep real-device gaps visible.
5. **Integrator after an exact pick.** Check rights and the selected version. Write only the approved WebP. Verify it exists before removing that one deck from `UNPAINTED`. Leave every other fallback in place. Inspect `viewer/print.js`, `game/cards.js` and `tools/site.mjs`. Run `npm test`, `node tools/pages.mjs` and `node tools/pages.mjs w=390 h=844`. Repeat the normal path. Commit the approved file, routing change, tests and notes together. Then run `node tools/site.mjs` and inspect `build/site`. That script reads `HEAD` and replaces its output directory. Use the [full release checks](WORK_INDEX.md) at the clean commit.

**Next artwork review.** After the style check, show only eligible ritual candidates against their current spells. Label each revision and leave “neither” available. Keep corrections to selected files and new directions for the other four comparisons separate. Wait for the relevant answer before integration. No fees, bulk replacement or publication of private work.
