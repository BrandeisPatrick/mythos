# Monster shapes, sizes and final rigs

**New check on 27 December 2026, evening · goal 4.** Do the 138 monsters follow the rule? A, babies: small, simple, round. B, important monsters: still small, rich detail. C, aces: big and detailed. Each deck reads as one family. Decks like Hero may differ. Judge first with fresh eyes, deck by deck, at table size and from both seats, then compare with the [older review](../monsters/REVIEW.md). One list: follows, breaks it with the smallest fix, fair exception, with the 31 open size questions in it. **New, the same evening: size tells the truth.** Side by side, monsters and things keep the order of size they have in reality or that people expect; seen to be wrong in Bird and Yokai. The size questions are asked again with this rule. **No model, size or rig changes before the owner picks.** The owner agreed to all thirty small repairs on 28 December. The first ten are in the source: Ashkarion, Lodegar, Aurippos, Crostaceus, Nodurath, Bombarque, Alcyrix, Pavorion, Kondorath and Nepelikar; how much bigger or smaller they stand is one factor each in `game/sizes.js`. The 16 originals of row review 3 (`cf44b19bcd`) are kept. See [Fit](../monsters/FIT.md), [Style](../../STYLE.md) and `blender/decks/_JUDGE.md`.

## What exists

| Evidence | Coverage | Decision it supports |
|---|---|---|
| `Mythos-cast.html` | 23 decks, six figures each, front and both seats. 91 keep, 31 size checks, 16 shape studies | Inspect any of the 138 originals at a shared scale |
| `Mythos-models.html` | All decks and the 28 proposed reductions. 184 staged views with the current models in attack and defence at 844 × 390 and 1024 × 768 | Deferred. The short review has 14 questions. Three other figures already meet a size limit |
| `Mythos-studies-3.html` | Third review, original and two shapes for each of 16 monsters. Enlargements include the middle of two full rows | Closed at revision `cf44b19bcd`. Keep today for every entry. |
| `Mythos-3D-studies-3.zip` | 32 self-contained still GLBs, generator sources, front and seat pictures, measurements, SHA-256 list and Blender check | Reopen a real mesh and inspect its joins. These are unrigged variations of the original mesh, with no clips |
| `Mythos-fit-kit.zip` | Private GLBs, per-slot contacts and upright clipping reports. Node 22 replays by file hash | [Rehearse a gated review for Sylvagrand](SYLVAGRAND.md). Check all neighbours and both seats before rigging |
| `Mythos-3D-viewer.html` | The same 16 originals and 32 study meshes, rotatable at a common angle | Inspect the silhouette on a personal device. The viewer has no approval button |

Three independent roster reviews examined the six members of each deck together. Two further reviewers inspected 144 comparison views. Sixteen alternatives changed over two passes. Blender reopened all 32 final study files. Five of the earlier studies touched a neighbour in a particular middle-slot test. After the changes all 32 cleared those particular neighbours. Testing every adjacent slot with other deckmates found more problems. Only seven variants were free of contacts in every distinct-deckmate case. The [fit report](../monsters/FIT.md) records these results for reference.

Do not mix up earlier rounds with this one. The names `a` and `b` in the archive are Draft 1 and Draft 2 of the same review. Use `manifest.json` and `SHA256SUMS` to match a file to the picture the owner saw. A saved draft pick or an older kit cannot supersede the final decision in the roster.

## Keep these distinctions

A babies are small, simple and round. B important monsters stay small and carry detailed markings and materials. C aces are large and detailed. The review proposes 29 A, 80 B, 23 C and six Hero forms. Hero is one fighter in six forms. Dragon has two mounted aces. Some families have no baby. Preserve a deck's story when the scheme does not fit. Do not force A and B into an automatic height ladder.

Use `STYLES` and the live call rules in `game/rules.js`, including the fusion results. Forty-seven old role labels are missing and seven old ace labels no longer identify the current ace. Do not change level, role, attack, defence, summoning cost, physics or recipe to get a different visual tier. A small closed silhouette and clean texture should carry the detail. Preserve earlier favourites, including those in `blender/decks/_JUDGE.md`. Retire unused monsters without deleting their sources.

## Exact size trials on hold

These are proposed changes to **linear** table scale relative to the current figure. For example, a 20% reduction means multiplying the current scale by 0.80 once. Never multiply the area by the same factor or compound the multiplier on a second load.

| Deck | Reduce by this percentage |
|---|---|
| Dragon | Frostvane 20%, Cindermaw 26% |
| Kitchen | Flame Patty 17%, House Burger 16%, Cheeseburger 20% |
| Dino | Stegorin 6%, Pipraptor 9% |
| Greek | Strixaspis 15%, Aurippos 16% |
| Undead | Taperling 9%, Hushby 11% |
| Pixel | Gelbit 16% |
| Bird | Tytonelle 15%, Balaenor 16%, Alcyrix 15%, Rondivane 13% |
| Norse | Skaldvegg 9%, Hrafnor 5% |
| Egypt | Khepsol 13% |
| Starship | Corvantis 9%. Keep Bombarque at its width limit |
| Tech | Medusync 14% |
| Yokai | Chochinra 11%. Keep Origamune and Shizuren at their height limits |
| Magician | Blottle 11%, Quartowl 10% |
| Topology | Catenyx 7%, Trefyrn 18%, Tetranyx 23%, Pentavyrn 28% |

The live scale uses `scaleOf` in `game/world.js` and measurements in `assets/monsters/index.json`. Check the measured area, tall, wide and deep limits, the extra-card multiplier and the facing in `rest`. Compare the face, back and table footprint. A wing can look fine from the front and hide the ace from the player's seat. The 28 reductions do not include the 16 shape candidates. A fitting experiment on a study is a separate proposal.

## Reference for a future request only

Stop at verification for this review. These instructions apply only if the owner explicitly requests new work.

1. **Keeper of the picks.** Keep a private record of the review revision, slug, chosen image, chosen GLB hash, size answer and any uncertainty. Update the public style rule only for a new taste decision. No identifying information in code or commits. An unanswered silhouette stays in its present form. A size pick never authorizes a replacement model.
2. **Geometry workers.** The study archive contains `models/concepts/workbench.mjs` and three independent source groups. West covers Domelet, Skyhook, Skirrow, Meteorn, Quartermane, Amanitor and Sylvagrand. East covers Gobrilith, Vigilette, Skvaldur, Hangarde and Sarakappa. South covers Torulon, Springald, Gantodile and Krullor. Use separate scratch folders. The archive retains contact examples for Quartermane, Springald, Gobrilith and Torulon. Do not hide a contact by shrinking the entire family. Re-present a change that alters a picked silhouette.
3. **Table worker.** Compare one approved size group at a time. Keep the width and height caps. In a private copy test each seat and all five slots with both neighbours facing each way. Measure projection at landscape phone and tablet sizes and clipping upright. Include opponents, duplicates where possible, defence and an adjacent new draft. Keep physical mesh intersection separate from a blocked view. Record any obscured eyes, teeth, weapons, counters or stats. Compare the same lineup and camera at each change.
4. **Builder after a shape pick.** Work in `blender/monsters/<slug>.py` and the appropriate deck kit. Rebuild the chosen shape from its reference, preserving the original authoring script in version control. Keep the pivot, smooth seams, stance, texture language, bone names and effect attachment points. A frozen GLB has no rig usable by the game. Use the local Blender instructions in `blender/README.md` and `blender/forge.py`. Keep feet or hover height stable and retain the same handedness and axes. Check idle, entrance, attack, impact, defence, fall and return. A rig change needs the [attack tests](ATTACKS.md) too.
5. **Integrator.** One person owns shared forge scripts, `game/world.js` and the final roster index. Separate generator output from approved game files. Check `tools/web.mjs`, `tools/measure.mjs` and `tools/pack.py` before packaging. They can update shared data or pictures. Compare the diff with the approved slug list and keep unapproved cards and backgrounds out. Never graft an animation onto an incompatible skeleton.

## Read-only verification of the archive

From the extracted third study archive, use a Python environment with Blender `bpy==5.3.1`. Check the provided hashes before regenerating the report.

```sh
sha256sum -c SHA256SUMS
python models/still_archive.py --check
```

### Future build example, inactive

Only after a new explicit request and replacement choice, use an isolated game checkout and substitute that slug for the example. Use a separate output folder. A reference sheet defaults to the shipped version unless you explicitly provide the matching trial build. Verify the loaded file and the result image before calling it a new test.

```sh
python blender/monsters/domelet.py --draft --out=build/shape-draft
python blender/monsters/domelet.py --nocard --texture=1024 --out=build/shape-texture
node tools/sheet.mjs domelet turn
node tools/motion.mjs domelet clips=idle,summon,attack,defend both=1
```

The first two commands build authoring tests. The last two provide the current game baseline. Do not overwrite a favourite or generate a production card while testing a rig. Keep Blender, the picture model and browser stress tests apart on a 16 GB machine. Check [phone budgets](../../PERFORMANCE.md) before accepting textures, triangles or added bones. A crowded table already exceeds the texture budget.

**Acceptance.** Require an identified owner pick, clean import, intact joints and surfaces, equivalent clips and impact timing, no new contacts or framing regressions, readable stats and visible counters, and a real landscape phone check. Play from the deck list through summon, guard, hit, return and rematch. Keep six playable monsters per deck and verify 138 in the index. Run the [full chain](README.md) before considering release. Show current and selected silhouettes at one size, then the same two moves from both seats. A still or AI review alone never certifies a rig.
