# Card illustration

Every card needs a moment a player can recognize in a hand. Begin with [the deck story](STORIES.md) and the playable figure. Put the figure, its surroundings and the light together in Blender. The editable scene and the game share a model. Direct the rig for the camera without changing the combat model.

## What to study

- [Pokémon card illustrators on telling a story](https://www.pokemon-card.com/info/003695.html) describe quiet incidents, reactions and settings that explain scale. Check where the eye goes first. Let a detail reward a closer look.
- [Magic art briefs](https://magic.wizards.com/en/news/making-magic/you-make-card-4-art-descriptions-2013-06-17) establish the location, action, focal point and mood. The [compositions for a single brief](https://magic.wizards.com/en/news/making-magic/you-make-card-4-sketches-2013-07-15) show how much changes with the camera. Try several small studies before detailing the set.
- [Hearthstone’s interview on staging](https://hearthstone.blizzard.com/en-gb/news/23591148) treats a character as an actor. Direct the eyes, shoulders, hands and center of gravity. Choose a reaction that implies what happened a second earlier.

- A [Marvel Snap artist’s process](https://www.creativebloq.com/art/digital-art/how-to-draw-marvel-superheroes-with-attitude-using-a-hybrid-art-approach) and [variant sketches](https://www.penny-arcade.com/news/post/2024/06/19/my-latest-marvel-snap-variant-just-dropped) offer two useful tests. Read the thrust of an action from the black shape alone. Save most of the ink detail for the point of contact. Compare the read at the size of a real card with the [Origins card gallery](https://www.origins-tcg.com/). The reference called “origin TCG” was interpreted as Origins here.

These are study references. All the characters and sets used to make the game are Mythos assets.

## The first comparison

Three independent AI reviewers saw twelve shuffled pairs and eight spells at a width of 60 pixels, followed by the larger versions. They compared them with published illustrations. Each reviewer worked separately. This is qualitative criticism, not a vote by human players.

All three wanted both versions of Glacendra and Cuculore redone. Glacendra had lost her four-legged body and glaive in one proposal. Cuculore’s head came too close to the edge to see the action. The earlier Kindrake was preferred by all three because the first flame lights the cave and startles the hatchling. The repeated basalt arches and the same lighting on every surface weakened the new set. For spells, look again at the trophy pose, the separated coils of Unbroken Line and the returning horse. The effect must be recognizable.

## The scene test

| Card | What just happened | How the set responds |
| --- | --- | --- |
| Glacendra | The rider drives the glaive down to stop on the frozen pass. | A fault branches from the point of contact. Snow trails the planted feet. |
| Cuculore | The clock has run down the platform to ring the bell. | The bell swings as the last lit coach leaves and tickets lift in its wake. |
| Kindrake | A stray ember reaches the nest for the second time. | The shell slips, the paw rises and a twig catches fire. |

A second group of three independent AI reviewers saw the original, the first proposal and three Blender studies in a different order for each subject. At 60 pixels, all three preferred the slate station and the slate nest. The rider divided them. A dramatic pose with the wrong anatomy failed the identity check. All three found more work to do. They asked for a stronger thrust and fracture, a visible train, contact with the platform, sharper facial detail and a connection between the snout and burning twig. The next revision addressed those details.

## From the pose to the painting

The owner chose slate scenery. Keep the coloured subject, cool grey stage, prop placements, light direction, cast shadows and camera fixed as a guide for the repaint. Use the actual rendered scene as the underdrawing. Paint the materials, weight and expression. Check for missing joints, discontinuous handles, limbs hidden by the rim and lighting that contradicts the action. The slate treatment applies to the card pictures. The lobby stays ivory.

A separate group of three AI reviewers saw randomized rows at hand size first, then full proofs. Each row mixed the earlier card, the Blender shot and paintings in ink and gouache. All three chose ink for both the spear strike and the bell. All three chose ink for the nest story. One found the original fire breath quicker to read. The train and reflected light mattered more than extra decoration. A clipped toe, a small grip and a hidden hind foot led to changes in the crop and rig. The owner chose crisp ink for the collection.

Two reviewers compared three spell repaints with the earlier cards. Both preferred the changeover, the two unwinding coils and the horse coming out of stone. One reader mistook Quickstep’s carbon running blade for a stretched boot and another for a ski. Check the curve in profile. Preserve the blade. In a later comparison the earlier pose of the horse read more clearly than the new paired wings. A separate review of the revised horse favoured the spread wings above the breaking stone.

## Reviewing the whole set

The owner approved the entire [227-illustration set](qa/illustrations.tsv), including Dino, with crisp ink on slate scenery. Each letter identifies a take of one picture. The inventory records the chosen pose, take, rarity and rim reach.

The 23 starting lists use 223 distinct faces. They include 151 monsters and 72 spell illustrations. The review also covers three summoned companions (Ovember, Kindrake and Blottle) and the Topology field picture. This brings the total to 227. Each has an earlier picture, its own posed Blender scene, an ink painting and a framed proof. Keep the older pictures available for comparison.

Two rounds of independent AI review covered every deck and the shared spells. Reviewers looked at the cards in the hand and in a larger print. They compared a creature’s limbs, equipment and markings with its Blender model, and checked whether the result of a spell could be inferred from the action. The owner decides what to keep.

| What a reviewer saw | Change in the proof |
| --- | --- |
| Maestrigon appeared to have only one complete leg. | Light the folded shin where it runs back under the drape. Keep the miniature theatre visible. |
| Skyhook seemed to be playing on a floating hoop. | Move the crop to include the mount and part of the backboard. |
| Cindermaw had an extra claw. Frostvane changed eye colour. | Match the three talons of each front foot and the blue eye of the ice wyvern. |
| A clipped bowstring, tail, abdomen or speck of scenery broke the silhouette. | Trace the contact with the rim on Cinderin, Rimelda, Gobrilith, Mantepher and The Stopped Hour. |
| The Long Winter resembled another portrait of Verdorm. | Break an opponent’s shield in the ice closing around the serpent. |
| Melting Crown read as a dessert. | Keep three jewelled points intact beside the molten gold. |
| Shizuren’s blade disappeared into the doorway. | Send the cut through the red lantern and show both halves. |
| The lance in Bell of Silence appeared to hit the target. | Put the impact on the ring of sound with a visible gap before the target. |
| The trap in Maw of the Deep was hard to read. | Light the falling figure inside two closing arcs of teeth. |
| The first wing study for Dawn of the Fallen obscured the action. | Spread the wings on different axes and let the marble break up towards the chest. |

On a 524-pixel-wide proof the frame fills 100 of 130 horizontal units. Measure how far the silhouette extends past the most distant edge of that frame, using pixels with alpha of at least 175 out of 255. The 227 approved pictures measure 1.60% to 14.01% of a card width. The target is 1% to 15%. Check the mask by eye as well. A tiny sliver of background can pass a numerical test. These measurements concern the proof images. Test the exported browser and Unity pictures again in a real hand, against neighbouring cards and text.

The [next cover studies](research/COVER-ART.md) compare camera, brushwork and material changes separately from these approved paintings.

## Personal review

Open [Gallery](https://brandeispatrick.github.io/mythos/art/) from the lobby or by link. Tap a painting or choose **Redraw**. Use the magnifiers to inspect details, record a note, then choose **Next unreviewed**. Browse by deck, name or choice. Identically named spells in different decks keep separate decisions.

Choices and notes stay in the current browser. **My choices** exports a JSON backup for another device or a CSV for review. Importing JSON previews how many existing entries would change and requires confirmation. A personal review never changes the artwork in the game. Clearing browser data removes a local review.

```sh
node tools/art-review.mjs build/review
node tools/test-art-review.mjs build/review build/review-verification
```

## Check coverage

The review list uses internal deck keys as well as the names printed in the selector. For example, the Shark deck uses the Fish key. Check the review rows against the game before sharing them.

```sh
node tools/check-illustrations.mjs
blender -b --factory-startup --threads 2 --python-exit-code 1 -P blender/storycard.py -- --list
```

The first command checks the roster, spelling, card type, rarity and permitted frame reach. The Blender command lists the 227 staged subjects without rendering. With local proofs present, `node tools/check-illustrations.mjs --proofs` also checks the recorded edge against each rendered PNG.

## Build a study

Use Blender 5.3 and the Node dependencies from the project root. The full-body camera includes clearance outside the card. Save that framing for both passes. Each scene can be opened again to inspect the posed armature, lighting and background geometry.

```sh
blender -b --factory-startup --threads 2 --python-exit-code 1 -P blender/storycard.py -- glacendra 6 610 17 slate ink sun edge save
blender -b --factory-startup --threads 2 --python-exit-code 1 -P blender/storycard.py -- cuculore 4 610 17 slate ink sun edge save
blender -b --factory-startup --threads 2 --python-exit-code 1 -P blender/storycard.py -- kindrake 7 610 17 slate ink sun edge save
node tools/print-scene.mjs glacendra-6-slate cuculore-4-slate kindrake-7-slate
```

The arguments after the separator select the subject, pose, width inside the margin, samples, setting and optional passes. Use `mist` for a light grey setting or `studio` for a grey cyclorama. `edge` renders the parts that cross the rim with the same camera. `save` writes an editable scene. All study outputs stay under `build/Atelier/`. The print tool makes framed previews in `prints/` and measures opaque pixels beyond the frame.

Review the artwork without labels first. Show the candidate and the earlier picture at real hand size and in the collection. Recheck the model silhouette, weapon, number of limbs, contact points and the angle of the shadow. Do not cover stats, effect text or nearby buttons. Record a choice only when the owner makes it.
