# Directing the next Mythos covers

The ivory lobby uses the current 23 illustrations. These are separate painting studies. They do not change a deck, replace an approved card or alter a combat model.

## What the reviewers saw

A sheet of all 23 covers made the repetition easier to spot. The burger, clock, athlete and engine each have a bright trail circling the subject. On the fox, the brightest tail tips compete with the eyes. The strongest contrast in an illustration should help a player notice the action. A sharp highlight on every surface gives a silver bell, fur and cloth the same finish.

Three independent AI reviewers compared the existing art, the modeling scripts and published artist workflows. These are design judgments. Player preference still needs a blind comparison.

## Three shots to make first

| Subject | Story beat | Where the detail belongs | Keep quiet |
| --- | --- | --- | --- |
| Yokai · Kohakura | The last lantern of the parade goes out as the fox dislodges a roof tile. | Catch the lantern in a wet tile, silhouette the leading paw and separate the nine pale tips from the roof. Keep one sharp glint on the bell. | Paint fur as groups. Leave a dark gap between the face and the tails. |
| Dragon · Ashkarion | The rider catches the weight of the blade at ground contact. | Check the fingers and hilt as a single gesture. Taper the contour through the wrist and reserve the darkest edge for the grip. | Group distant paving and wing detail. Keep the chosen airborne lobby silhouette as the control. |
| Sports · Overtime | A tight grip holds the cup steady as the cape snaps forward. | Keep the cup reflective, shade fabric in broad folds and check the angle of the wrist before painting stitches. | Keep the stadium soft. Remove any pattern that makes skin or bone look woven. |

## How to test the result

1. Build the scene from the [original rigs](../../blender/monsters) and [shot scripts](../../blender/illustrations). Make the location, action and point of contact legible before painting. [A Magic illustrator’s Blender breakdown](https://theonidas.artstation.com/projects/zPvm3m) shows how a lit, rigged scene supports several thumbnail compositions. [A second illustrator’s pose revision](https://www.howardlyon.com/blog/2014/9/23/behind-the-cards-warden-of-the-eye) shows how a new stance can convey more effort.
2. Test the camera separately from the finish. Place the subject inside its actual frame at the sketch stage. [A Marvel Snap variant process](https://www.penny-arcade.com/news/post/2024/06/19/my-latest-marvel-snap-variant-just-dropped) and [an inking demonstration](https://www.creativebloq.com/art/digital-art/how-to-draw-marvel-superheroes-with-attitude-using-a-hybrid-art-approach) both start with small compositions. Work out the shadow masses and which shapes clear the frame before committing to line work.
3. Hold framing and pose constant for the ink experiment. Set separate [Freestyle line weights](https://docs.blender.org/manual/en/latest/render/freestyle/view_layer/line_style/thickness.html) on the silhouette and the focal joints. For the cloth pass, blend [diffuse toon shading](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/toon.html) into the existing colour, leaving metal and visor reflections intact. Compare the light on each surface with this [materials painting guide](https://www.henningludvigsen.com/index.php/2020/01/02/tutorial-materials/).
4. Inspect the result at a 52-pixel hand width, a 110-pixel preview and a 300-pixel inspection. Hide names and alternate the order. Ask the viewer what happened, what they saw first and which parts look physically impossible. Count the anatomical landmarks on both sides of the paint pass. Reject a missing paw, a disconnected weapon, eight tails on Kohakura or fewer than sixteen wing blades on Axivorn.
5. Keep the face, scenery and overhang registered to a single camera. Preserve the approved crisp ink and slate scenery on cards. Export transparent figures for the ivory lobby. Check the actual 480 and 1160 pixel cover assets in the player and the 25 pixel crest separately. Compare the whole lineup again, as in [the set-wide review for Ravnica](https://magic.wizards.com/en/news/feature/look-2012-09-25). Repeating poses and lighting are easier to see together.

## First Blender pass

At 380 pixels, the tapered line pass on Ashkarion made little difference in a 52-pixel hand. The large wing still dominated the grip. The sharper contrast on Overtime’s fabric was easier to see near the shoulder at inspection size. The first raw crop ended inside the frame, so both Overtime studies now use the same 10% tighter lens. The trophy and cape reach 4.5% beyond the card. Both Dragon studies reach 6.2%.

The low Yokai view made the bell and the last lantern easier to read, but the snout sat near the edge and several tails overlapped. The diagonal roof view separated more tail tips and reduced the impact of the lantern. The three framed trials measured 3.8%, 6.7% and 8.3% over the rim. These are study measurements, separate from the approved prints. Move the camera first, then paint the landing and the material contrast on the strongest composition.

## Reproduce the comparison

Use Blender 5.3 with the game’s Node dependencies installed. [The study script](../../blender/cover_study.py) makes paired renders under `build/approved/studies/` without touching the approved plates or the game. Set `MYTHOS_GATE` to a local load check if running alongside other work. Run one render at a time.

```sh
blender -b --factory-startup --threads 2 --python-exit-code 1 -P blender/cover_study.py -- --width 380 --subject both --mode pair
```

The [Yokai camera study](../../blender/fox_study.py) uses the same summoning frame for all three views. The first uses the approved staging. The other two vary the camera, tile contact and light. Compare the nine pale tips, eyes, bell and nearest paw at actual size.

```sh
blender -b --factory-startup --threads 2 --python-exit-code 1 -P blender/fox_study.py -- --width 380 --pose all
```

Use width 610 for a larger proof after reviewing the small one. Assess the action in the staged plate separately from the final painted cover. Rendering detail into a flat texture keeps the runtime geometry unchanged. Recheck file size, decode time and the first deck change before promoting a new set.
