# Card art and scene inventory

**Private trials complete. Awaiting two separate decisions.** Branch `bp/confident-ride-y6ram9`. Browser baseline `56faf8b046de75238973c65363395824de8a8a2a`. The released assets are unchanged. The project allows a picture model to paint places. Whether it may redraw creatures remains undecided. The production set has not started.

## What to review

Send only the direct private card comparison. Show ten pictures one at a time, then ask the redraw question separately. The owner can copy one reply containing both decisions. Do not add other topics to the reply or ask for the next review until the owner answers. Keeping the 16 original 3D figures says nothing about picture preferences or permission to repaint them.

The owner's Library holds `Mythos-art.html` and `Mythos-card-studies.zip`. The first compares ten examples at full size. The archive has nine selected PNGs, the nine reference frames and `recipes.json` with the actual prompts, dimensions, step counts, seeds and pass numbers. Nine new proposals took 32 runs. The tenth comparison uses the older shark already in `docs/plans/paused/paint/shark.jpg` against `assets/monsters/megalorn/megalorn_pic.webp`.

Ask **Which do you prefer?** for each picture. Choices are Today, Painting or Neither. Separately ask **May the model redraw the monsters too?** Choices are Monsters and places, Places only or Decide later. A liked picture alone does not settle scope. A permission alone does not select a picture. A skipped question is still open. The review collects local text for the owner to paste into chat.

| Subject | Check in the picture and at thumb size |
|---|---|
| Megalorn | The wave conveys scale. Compare the lower jaw, teeth, fins and gills against the model. The new anatomy is the reason to ask about scope. |
| Cindermaw | Compare all four legs, marked shoulders and wing tips. Keep the silhouette clear of dark lava. Use the previously liked `docs/plans/art/tries/M_cindermaw.webp` as direction. |
| Dravenna | Keep the shield and lance readable against the snow. The liked world is `docs/plans/art/tries/K_dravenna.webp`. |
| Cuculore | Inspect the cuckoo, clock face and feet. The old small deck view is extremely dark. |
| Star of Ruin | The first framing needed repair. Check that the falling meteor, dinosaur and point of impact share the small frame. |
| Lancerin | Check that the covered head, lance and complete feet survive the fusion corner and stat strip. |
| Nodurath | Read the knot before the lighting. Compare the loop order and neck with the 3D silhouette. |
| Cheeseburger | Count the ingredients. Keep the current bun, cheese and patty legible as separate layers. |
| Maestrigon | Make the whole theatre, puppeteer and strings readable at 52 pixels. Inspect the dark edges. |
| Wide Shark | Check the jaw and tail with the actual landscape title in place. Keep the ship small enough to show scale. |

The previous rejected shark, clock, meteor and wide shark proposals remain rejected. Never silently promote a retry. No production artwork or mass rendering until the owner replies. Before replacing any picture, match their answer to its exact comparison and check rights, source identity and the selected scope.

## Reproduce a test without touching the game

Use Linux and a private folder outside the checkout. Copy `docs/plans/paused/paint/` into it, then change into that copied `paint/` directory. The program reads `/proc/meminfo`. Its `batch.py` resolves paths from its own location. Inspect `get_model.sh` before running. The download is about 4.4 GB. The earlier trial verified 26 model files. The process needs approximately 12 GB free RAM. Run only one image job, with browsers, Blender and other heavy tasks stopped. On a container check the real memory limit as well as the host reading. No paid hardware or rental.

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

## The 249 entries need a reconciliation pass

`docs/plans/art/scenes.json` has 249 distinct names. It starts with 138 creatures. It also contains 13 common spells, two named `make` entries, 23 each for `field`, `way`, `sign` and `wide`, and four other subjects. The two named calls cover Hero and Kitchen. Current files also include Dragon and Topology. Six ritual calls still reuse older `way` art. Treat this list as historical scene ideas. Reconcile targets with live paths before setting a production count. Never resolve a mismatch by deleting an existing asset.

| First ritual queue after approval | Expected file under `assets/spells/` | Rule the picture must communicate |
|---|---|---|
| Greek · Sunrise | `make_myth.webp` | Two statues become columns |
| Plant · Bloom | `make_garden.webp` | A plant has stood since the previous turn |
| Norse · Wake | `make_norse.webp` | Two beasts, or one at 4,000 life or less in ordinary play |
| Magician · Write | `make_magician.webp` | Two ink creatures |
| Egypt · Unseal | `make_egypt.webp` | Two fallen insects |
| Dino · Feeding Time | `make_dino.webp` | A dinosaur feeds on a rival's fallen monster |

## Work packages

1. **Inventory.** Cross-reference `assets/monsters/index.json`, `game/decks.js`, `game/rules.js`, `viewer/look.js` and `docs/STORIES.md`. Record the live path, fallback, current card, proposed scene and owner decision per entry. Flag depictions of retired subjects, crops at the hip or knee and repeated poses. Check Order Up! for removed ingredients and every place card against the renewed ground. This read-only work can run alongside the model review.
2. **Scene direction.** One art worker writes a single story moment per card. Keep the entire subject, its markings and an original setting. Vary action, camera side and background within a deck. Adult humans stay masked. Avoid a coloured disc, cut extremities or a recognisable character from another work. A favourite stays available for comparison.
3. **Scope-dependent production.** For places only, protect the full current character and silhouette. Paint the environment separately and match perspective, shadows and light. If redrawing is approved, compare the anatomy and markings against the current model at three angles. Preserve the source and render a small review batch first. Coordinate with [monster choices](MONSTERS.md) to avoid depicting an obsolete silhouette.
4. **Independent review.** Show the current and proposed versions in the same frame. Inspect at 52 and 110 CSS pixels with the real corners and stat strip, enlarged, in landscape and upright, and in the hand, deck page and choice row. For wide paintings inspect the complete title area. A subject can fit the source PNG and still be cropped in a card. Reject failures and repeat only those entries. Keep test sheets private.
5. **Integration after a pick.** A single integrator owns `viewer/look.js`, `viewer/print.js` and the output paths. For each approved ritual, confirm the correctly named WebP exists before removing its deck key from `UNPAINTED`. Verify all other fallbacks. Run `node tools/site.mjs`, inspect the staged paths, then `npm test` and both `node tools/pages.mjs` and `node tools/pages.mjs w=390 h=844`. Exercise the public-style entry from Home to deck, card, hand and call on a local server. Finish the [release checks](README.md) on a clean commit.

**Next visual review.** Start with the separate redraw question and the existing ten comparisons. Once the owner answers, show the six corrected ritual scenes together with their old cards. Carry no approval between decks, changed images or spending decisions. Real phone legibility and human taste remain unverified.
