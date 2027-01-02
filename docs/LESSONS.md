# What we have learned

How to make this game well. Add what you learn in the same commit and replace what is no longer true. Taste is not here: `docs/STYLE.md` wins over everything. Where older files in `blender/` differ: `_JUDGE.md` before `_COOL.md` and `_DUEL.md`, these before `DECKS.md`, that before `README.md` and `BRIEFS.md`.

Each line: what goes wrong → what to do.

## Reviewing like a player

- Menu and Log can stay available during the rival’s turn. Wait for the player’s End turn button and a settled hand before testing a play. For an animated spell, track the object’s distinctive material and the slots around it across cancellation and removal.
- An exact sum can still need an open zone. Use the legal payment before promising a summon. Show the count and proposed result together. Record both reaching 12 and resetting to 0 in the log. Once the boss has landed, explain the one-boss limit in place of the summon instructions.
- A canvas can consume Enter and Space before the browser acts on a focused button. Check Tab, both activation keys, Escape and focus restoration with the Web player running.

- During recovery, lifting a card before its actions are ready makes the next tap ambiguous. Show its details immediately and lift only when actions appear. Check a repeat tap during the entrance and one after it.
- An old Set record can contain an ignored destination. Keep that interpretation and store new back-row choices in a separate field. Test the historical Clockwork and Dragon save as well as a new save.
- In Clockwork, selecting an attacker used to appear to spend it. Keep hour previews for gears in hand and Wind confirmations. Show exactly what a Level 5 does at 10. Mark a move to 11 as a poor setup even though no wrap occurs yet.
- A field ingredient can take a tap on the top of a raised hand label. Stop the field’s tap area above the label. Change the suggested ingredients as soon as one choice rules out a prepared dish.
- Four cards plus a field spell and five cards plus a field spell have different outcomes. Test both, then check the entire effect sentence in the smallest result tile.
- The first six frames of a rival summon can cross the title. Bring the title in after the cards leave the top hand and keep the payment line clear of the largest ring. Locate a face-down material before replacing it with its back.
- Watch the same split without the log. A bonus from the previous spell can make a deliberate split look like destruction. Name the split when it starts. Follow the first ingredient from the opening dish through landing, with the next model held back.
- A visible strip between two tilted cards can miss a press if each hit area is cut to the horizontal spacing before rotation. Check both edges at single-pixel intervals. Include a slight upward wobble on a sideways sweep.
- A control can be large enough to tap and still steal a neighbouring fighter’s taps. Switch monsters in both directions at button height, then tap the stat plates. Read any skill cost at the smallest playing size.

- A diagonal stroke can cross a tile margin even if all its endpoints are inside. Check the rasterized icon sheet before starting a player build. The lower tip of the Abandon mark crossed the ten-pixel margin by one pixel.
- Menu can open on a quiet frame between two rival moves. Pause the board for the whole time the menu is open. Compare the entire image twice, during a move and between moves. Include the background ship, torches and idle poses.
- A camera rotation can feel like a shake. Removing the orbit alone leaves zoom changes when a tall monster arrives or falls. Frame the biggest stance before play. Compare the camera, projection, surface and projected corners during each move and again after a reload.
- A long jaw can cover its target from a fixed view. Check the defenders in the same lane from both seats. Keep the bite in place and give the attacker room to face the contact point.
- A card name that fits the inspector can still clip in an editor tile. Measure the actual grid cells with the loaded fonts, including the extra line and the copy count.
- An LP warning can be accurate but incomplete. If the attacker and its life cost will both be lost, name both. If a choice spends a trap for the same result, make that cost explicit.
- Tapping a hand card during a long rival turn should let the player read it. A finger may still be on the card when a response appears. Keep that release from choosing Pass or Use.

- A browser can report touch support for a desktop mouse. Use the last real press to decide whether to show a guide. A hidden joystick still occupies part of the landscape. Measure a drag from where the thumb lands. A tap in the same place must leave the traveler and any current route alone. Check the first frame after switching to a keyboard.
- Check the bottom edge of the map in a nearly square landscape window. Allow for the padding around the destination when placing Cancel. While the prompt is open, only its choices and the rescue control should take input.
- Dismissing a risk warning in the input handler can still leave a button underneath it listening for the same release. Check by tapping Save & exit through an open warning. The map should stay open. Reopen the warning with the very next tap. Register the same map buttons on every input event and suppress the action during dismissal.
- A passing rival can change the meaning of a touch between press and release. Keep the local visit and the duel in separate places. Test with both actions available.
- A changing summon overlay can steal a menu tap. Check opening the menu twice during the same opponent turn and restarting from the second pause.

- A locked card can sit in the inspector while the player starts an attack from the table. Try the drag before closing the panel. Check that the preview appears and the hit still needs confirmation.
- Test the actual width of a corner message, including who countered which spell. An inspector that fits the same words says little about a narrow caption.
- A set-only trap is playable. Consult the same options that open the card actions. Dim a card only if the list is empty. Composite the face and its projecting art before applying opacity so their overlap stays even.
- Check the very first frame after confirming a lane. A destination in the move can come from a tap or a drag. Only an actual drag begins over that lane.
- Name the protected figure on a shield response. Mirror can consume a card while the attack goes through. Compare the Use and Pass outcomes before committing, then check the defender and the actual life loss.
- A saved duel can agree with the rules while the displayed counter is still moving. Check both. Follow one number all the way to the life plate and watch for a duplicate at the handoff.
- A Blender shot can be correct in isolation and face away from its victim in play. Check Mirror through the duel camera from both seats. During a shield or counter, follow the effect through the next attack. Pause on the first clear frame after the prop goes away to catch a fallen unit popping back.
- A spell or trap that waits for a response can outlive its hand slot. Keep the public origin through the decision and a reload. Match the physical copy, especially if two cards have the same name.
- A test that only confirms that a player moved will still pass if scenery taps accidentally steer them. Measure a stationary scene after a tap, a deliberate drag, then a release and a canceled touch. Resume a separate quick duel after clearing Story.


- A player won a long duel and still missed Attack. After an ally arrived, the action moved nearly a button and a half away. Repeat the same tap as slots fill, in both corners and the middle. Keep a clear gap between four-digit ATK and DEF values.

- Four concealed defenders in a row felt slow even at a steady 60 frames per second. Time the wait for contact separately from frame pacing. Let the player shorten their attacks while keeping the rise from the card at its original speed.

- A safe route on day one can cost the run on day three. Check the destination against the tide at arrival, tell the player before they start and leave a way back while time remains.

- The first spell of a pair showed its numbers only half a second before the next one covered them. Time a caption from the change it explains. Count the second draw and the restored life total through the next turn.

- A card can already be gone from the rules when its strength changes on screen. Read an equipped defender at contact. Test the same exchange after a reload and keep the target private through the flip.

- A clear route for a character's feet still left a striped piece of coat behind a roof. Sample the shoulders too. At the Fairground the closest spot in a straight line took a long walk around the player. Count walkable steps, inspect both zoom levels and repeat in a crowd.

- A pause on the first visit disappeared when the browser cached its shaders. Compare a deliberately cold program with a normal run and time the splash separately from the first trip to each scene.

- Tapping Regnath's head opened Attack and then the inspector, yet a whole-screen comparison failed because the panel lets the arena show through. Check the button, panel and dismissal in their own parts of the screen. Keep all three pictures when a tap fails.

- Topology's practice hand starts with Catenyx in the same lane where Trefyrn will land. The two silhouettes and the quiet board make a whole-screen comparison unreliable. Require the menu to return and check the upper-left inspector and centre of the field separately.

- During an attack, the camera moved the arena behind the translucent LP plate. A test that averaged all the pixels reported damage at 385 ms even though the digits still read 8000. Compare the pale strokes inside the number area. Check the first changed frame against the film and check the final total separately.

- Watch the recovery number and read the line above the board at the same time. In the Dragon and Dino recording, a guard fell without dealing battle damage and then restored 500 life. Each event was correct. The line from the first event stayed up long enough to confuse the second.

- Read a spell from both seats. “Your monsters” on a card refers to its owner. In a live caption a new player read it as an instruction for their own side during a rival turn. Name the side and the visible target.

- Two independent players read their own face-up back-row paintings as active spells. Preserve the same card backs for both players until activation. Let the owner inspect the private artwork without changing the table.

- A player saw Frostvane come from the deck and expected its summon ability. A creature entering play can look identical in two rule paths. Show the difference in the spell description and the lasting log.

- A tap may work in isolation and still fail on a third deal. Test the original sequence at the same viewport as well as presses at different phases of an idle animation. Use the pointer-down pose when testing the space just above a short unit.

- Leave a clear gap between the response icon and the second line of the action. A font measurement can miss a collision between two separately placed elements.

- Test the same choice with a full hand, a set monster and an empty lane. Paying a set ingredient for a fusion and tributing a set monster follow different paths. The former travels to the seal. The latter needs a card back all the way to the graveyard.

- A late download turns a three-dimensional duel into a fight between prints. Hold a response until the end of combat. Look for a missing body, a second arrival after defeat and an empty lane in the middle of a split.

- A checked spell target can still have unreadable stats. Inspect the full target row on either side of the details panel and under quick actions. Check the old and new numbers against the duel log.

- A slow first visit to a selector disappears in a warm profile. Delay both the old cover and its print, swipe, then release both requests. Confirm that the selected box and artwork still agree.

- A print entering from the far hand can trigger the same border warning as a clipped wing. Check the landing and the following five views separately. Keep all flagged images available to the reviewer. A moving camera can bring a lamp or railing across the edge.
- Sample the card from pickup through impact. At a perspective camera, smooth travel in world coordinates can still look like constant sliding or a jump at the near end. Measure the projected path and look at the transfer from print to model.

- Judge the world and traveler as a single scene, in natural light and at dusk. Use several visual references to find common principles for the original work.

- Look at how a character stands out against architecture before adding accessories. Check the pose and colour shapes at playing size.

- Walk the route in Unity after the Blender export. Buildings that look correct from above may obscure the character from street level. Judge body detail while walking as well as at rest.

- Compare one pose at two scales. In the eight-way review, E kept the details of the shark and clock readable up close. A stronger outer contour helped the jets against the runway.

- When testing a street duel, follow a route on foot, start play, reload and return. Judge building scale against doorways and people from both camera positions.

- A light intensity change cannot test how a character might look with a different style of contour, painted halftone, cel shadows or reflective material. Choose the visual variable before comparing.

- Use identical poses and lighting conditions for changes to how a model is shaded. Include metal, creatures, faces and food on contrasting battlegrounds. A striking solo image can hide a lost silhouette on the far side.

- Judge extra detail in a normal landscape viewport. Check motion and sustained rendering cost as well as a still close-up before raising the quality ceiling.

- A skyline can look convincing from the map and still have tiny doors beside a person. Compare the actual standing figure with the entrance opening, storey and roof in the walking camera.

- A smooth browser on a desktop machine with a phone viewport measures layout and browser rendering on that machine. Check actual phones separately for heat, GPU load and sustained frame rate.

- Use the saved encounter position for both a new and a resumed fight. Check a cliff, water crossing, settlement, forest and the storm edge for obstructions.

- Check the platform edges, both duelists and silhouettes of landmarks on a narrow phone and a wide screen. Test every row for scenery crossing the cards.

- Switching to an unrelated table at the start of a Story duel breaks the connection with the place the player just explored. Check a live encounter from exploration to combat, then back after the result and after reloading.

- Two translucent surfaces can stack into an opaque one. Check the final image over different tables. Test the edge and centre of every printed deck box when the row overlaps.

- A frame with a distinctive bottom edge loses that cue as soon as the hand is tucked. Compare each type using only its upper half and include overlapping cards.

- An independent first look mistook a recipe for an already paid cost and saw End turn as the only next move after summoning. Make the action and the source of each material clear. Verify the exact decision with a real tap.

- A reviewer praised the flick sound and noticed repeated summon effects. The owner still saw a constant glide and wasted space in the hand. Check the distance covered between frames in screen space. Revisit the table on small screens and try reaching a second card with the drawer open.

## Hearing the duel

- The first play with audio exposed the same loud tap during every selection and the same entrance for a rider and an ace. Check the full sequence. Measure the onset of each cue against the event in the game and listen for masking, repetition and a missing release.

## Reading the models

- Check the exported mesh and available maps before adding geometry. The packer drops the distant mesh and discards occlusion and roughness. Added detail has to survive a landscape phone view and load without interrupting the turn.

## Watching a summon in play

- The fourth preview cut Tricerion’s flight from 1.08 to 0.46 seconds and put the hit 1.17 seconds into combat. The owner still found the effects cheap. Assess what throws a shadow, where the light comes from and how the body responds. Show the result in one real turn and keep technical samples separate.

- The second Dino preview kept the card visible and synchronized contact with damage, yet the owner felt the card drag and the attack lacked weight. The flight alone took 1.08 seconds. The attacker eased to a stop at contact. The earlier web game concentrated most lunges in the last 0.42 to 0.60 seconds. Time the card flight, rise, preparation, final rush and reaction separately.
- Let independent reviewers explore any part of the game, from the first screen onward, without cues. Check every remaining screen separately at phone and desktop size. Record their choices, where they hesitate and their verdict before sharing the known concerns. Only then ask which part drags, when force transfers and whether they would play another turn at this pace. A frame check can prove that the print is present and the hit synchronized. It cannot establish that either action feels right.

- In the [Master Duel example](https://www.youtube.com/watch?v=Qa7vOD5g6rI&t=532s), the center card stays fixed while the local arrival cue resolves. In the [Pocket tutorial](https://www.youtube.com/watch?v=erNdwmFvsRg&t=456s), the card and chosen slot stay visible during seating. In the [attack](https://www.youtube.com/watch?v=erNdwmFvsRg&t=352s), contact, health loss and knockout read in succession. Use these distinctions to judge continuity in Mythos.
- Two independent first-round reviewers saw Attack and Cancel cover the defender. A plate moved up through the same defender and the damage number hid the hit. Keep the controls near the attacker and offset the damage. Look at the exact frames before and after contact.
- Check frame identity at the size of a real hand. Rarity colour, a bright legal-play outline and a layer of art over the frame can swallow narrow type rails.

- Test a complete move from a real opening. Record the starting seed and legal turns so the next reviewer can replay the same situation. Use a second matchup to test how the change transfers to other creatures.

- For short fight footage keep the selection and the changed life total or final board in one take. Identify practice captures as practice. Watch the loop at phone width before judging whether both fighters read.

- For the next review, start with a playable card selected, show the action it offers, and let the shot run through the creature settling and the next input. Include touch and desktop at play size. An edit that skips a selection can hide the cause of a discontinuity.

- A steady frame rate can still leave an empty zone between a card and its monster. In the Unity X Summon review the card was present at 3.19 s, the zone showed a ring at 3.54 s and the first readable shark appeared around 4.24 s. Compare the last visible material, the first recognizable pose and the appearance of the stats in the same shot.
- In the earlier renderer, the two sharks circle and dive where Megalorn comes up. Glacendra faces the player before turning towards the opponent. Use the actual table camera when reviewing the dive, rider and wings. Check the original choreography in `game/story.js` and the entrance camera in `game/world.js`.
- Keep the owner’s rule about retiring the print. Test an overlap during the arrival that leaves no printed art beneath the settled model. Preserve each rig’s first recognizable movement. Check Rimelda’s knee landing and draw, and whether Glacendra’s wing hides the rider.

## Reviewing a painted card

- Check a small proof beside the earlier art. Then inspect the actual Blender pose and full painting. Count toes, fingers, tail tips and weapon ends. Compare eye colour between cards depicting the same creature.
- A crop can remove the cause of an action. Include the hoop bracket, an anchored chain or the split through a prop. Check that the illustration still explains the effect with the card name hidden.
- The layer crossing the frame and the picture behind it must use one camera and one scale. Inspect narrow strings, frame corners and the top and bottom tips of an object. Check that only the subject covers the rim.
- Distinguish an art inventory from the starting lists. Tokens and unused field scenes can have a valid picture without appearing in the opening deck.

## Timing a duel in Unity

- A fast frame rate can still feel uneven. A 48 fps timer on a 60 Hz display alternated short and long intervals. On the web, follow the display refresh. Measure the gaps between actual draws as well as the average.
- Resolving a move mutates the whole table at once. Snapshot what the player saw before the move. Delay the result, grave count and hidden name until their own visual events. Check a defeated defender and a surviving guard.
- A separate 3D card and a painted hand make the wrong layer appear in front. Delay the closing fan while the played card clears it. Fade the labels that intersect the card’s projected corners. Remove any material counters with their host.
- Clearing a card on a timer can leave a blank space on a slow connection. Keep a temporary print until the host rig arrives. A docked part can load first. Use the host’s own load callback.
- A rounded panel drawn with an explicit tint can stay opaque as its text fades. Pass the group alpha to the panel and artwork. Keep unrelated stats present. Once a flip has revealed the defender’s numbers, keep them visible when the figure takes over.
- Read the name and method on every frame of a summon. A narrow arc that looks fine on a circle can cross the same text on the S diamond or the R shield. Dim the effect behind each line and ease the materials in as the hand fades.
- With the browser choosing refresh, the default importer budgets half a 30 Hz frame. Give the rig loader about four milliseconds to share across imports. Start preparing the chosen F monster while the player reviews materials. A concealed card must wait for its reveal.
- Dealing the entire opening hand on the first paint can stall the browser. Bring each card into the fan in turn. Check the first second on a slow connection too. Keep the deck emblem over the sky until the arena arrives, then fade it as the hand enters. Skipping the matchup must start the deal immediately once the surface is ready.
- A runner can disappear into a giant when its destination is the centre of the defender. Measure the reach, guard and relative silhouettes. Check from the far side too. The side of the camera lean changes with the attacker’s direction.
- A sheet of isolated clips misses premature updates, missing exits and motion cut off by another action. Also run both seats at the actual table, try a slow first request and watch the handoff from card to figure. Keep screenshot work out of frame-timing samples.

## Unity and web playtests

- A smooth duel can hide a slow first visit to the deck selector. Measure the transition, browsing and stable play separately. Reuse the temporary sky and stagger model inflation and scene import.
- Buffer compressed map reads and build terrain tiles across frames. Keep movement and HUD controls inactive until the terrain and all actors exist.
- Test the original play URL with the previous service worker controlling it. Keep the Unity player at its existing path, and leave other active game and review tabs alone.
- A spell title can recur across decks. Save art choices by card ID and the exact illustration take. Verify a transfer in a fresh browser profile.
- A layer can cross the rim only because of transparent padding. Measure its opaque pixels after export and inspect the entire hand at playing size.
- A cancelled spell should not animate as a success. Keep pending effects with the response chain until it resolves. Test a pass, a counter, a counter to the counter and a reload at the prompt.
- Track models by zone when adjusting idle positions. Keep the previous face-down slot for the reveal, even when the battle destroys the defender in the same step.
- A selected unit on the left opens its actions on the right, below the life plate. Check the side and vertical offset before tapping. Verify that a concealed defender actually appears during combat.
- Measure with the packaged fonts at the smallest landscape size. Group duplicate ingredients by quantity before trying to shrink a long recipe. Keep each condition with its effect.
- Compare all forms under the same camera and write down the rig reference. A trophy or a tall spell emerging from a book is a poor measure of its bearer.
- A deck-wide average hid a matchup above 70%. Report the paired table, change one family of effects at a time and count how often each condition actually resolves. A small repeated effect on a disposable companion can change the whole game.
- A move log replays all earlier decisions. Keep the old rules for the lifetime of an existing duel and include saved positions in the regression suite.
- A card name alone does not distinguish two copies on the field. Show the zone, keep the cost on a second line, and let the player see their other choices while reading.
- Use the drawing transform for input as well as the painting. Test tilted cards near their edges on touch. Check clock hands, slot labels and the buttons together at real phone widths.
- A request to respond should identify the public threat before the player spends a card. Preserve anonymity for a hidden card. Show what ended a game on its result page.
- Sample skeletal clips on separate rendered frames. Sampling a whole strip in one frame can reuse the same skinned mesh. Check edge contacts again from the playing angle.
- Add detail to a walkable map in a separate deterministic pass. Verify the old save locations and reachable routes again after baking.

## Models
- A full row with one set of neighbours missed contacts in other positions. Reproduce both seats, all adjacent slots, duplicates and both stances. The [18,432 checks](history/monsters/FIT.md) found seven of 32 drafts clear everywhere in that pose. Lower totals can conceal new contacts. Keep clipping, visibility, mesh contact and a person's choice separate.
- Five shapes looked fine alone but crossed a neighbour in a full row. Check the mesh surfaces as well as each outline from both seats. Fold the fins, petals and curls into the available space. A single pose still needs a movement check.
- An idle pose can leave unused points and effects with no surface. Four stills changed height when opened in Blender. Keep only faces with area in the private still export and measure the imported geometry again.
- A large wing can beat its rider in the rear view while the front seems right. Compare the ace against every smaller figure from both seats on one scale. Check the height, width and depth limits before proposing a bigger figure.
- The front view hid shallow gaps between the bill, eyes and crest from the table camera. Recheck both seat views before asking for a choice. Keep an updated set of drafts separate from the first answers.
- Fitting every monster to the same frame hides the difference in size. Compare a deck at one table scale, then check the details again at card size. In Hero the same fighter changes form.
- Detail built from small parts looks like plastic: our typical old monster had 367 pieces, half its triangles in crumbs → at most 80 (boss 120), paint the rest with `part.brush(fn)`.
- "The plain thing, well made" bores → one real thing plus one danger you can say in five words. More spikes and armour do not make it cool.
- Tall thin bodies and flat wings vanish on the table → judge at yaw -135 and 45, pitch 58, 200 px high. The back is what the player sees most; nothing there may read as a face.
- Doubled faces turn black, near sheets shine through → 4 mm apart, no mirrored frames.
- A shared kit changed for one monster changes its whole deck → a new look is an option, the liked one stays the default.
- Numbers, wreaths and whirls can be signs of hatred → check against "Signs" in `DECKS.md`.

## Texture and look
- A faction's colour laid over everything hides the clothes and the shapes, and the picture turns into one tone. Give the cloth and the stone a quiet colour of their own and keep the faction's for a few marks. Count its share in pixels, in the picture and on each figure alone: a grey background makes the first number look better than the figure is.
- An ace painted only in its faction's colours falls out of its deck. Split its surface by material: skin, wings and cloth keep the deck's colour, bone, metal and trim take the faction's. Measure the split by surface area, not by texture pixels.
- Colours that look right one by one can still be confused at phone size. Put all factions side by side, small, before choosing.
- A faction needs its own light as well as its own colours. Four places with four palettes under the same noon sun look like one place in four paints; evening, sunrise, moonlight and noon tell them apart at thumbnail size. Count the main colour again after changing the light: night turned a white land into a dark one.
- A hood modelled as a round shell reads as a helmet or a bald head from behind. Give it a teardrop outline, a point that leans back, slack folds in the nape and a scarf it is tucked into. Judge it from the follow camera, where the player sees it.
- Saturating a pale tone to get an accent turns it into pure red or orange somewhere on the body. Map the tone onto a ramp of the faction instead, and look for leftovers of the old colour in the finished picture.
- A hood with a black hole for a face, raised fists and belts everywhere read as a stock figure. Ask for a silhouette, a stance and a face first, and paint several different people before building one in 3D.
- Compare sizes in one row with one camera and the scale the game really applies. In separate pictures, each framed to fill its card, nobody sees that a jet is longer than the dragon.
- A summon that fills a film is only a few zones wide on the board. Check rings, numbers and small parts at that size as well.
- A sign that several sides wear means nothing. Three of four factions had masks, so none of them read as ritual. Give each sign one owner and take it off everybody else.
- A mask modelled as a human face turns into a dead head: few shapes, one size, a hard half-and-half split. Long slim feathers in three sizes, each with a thin metal edge and a quill, look precious at once. Try the mask on the smallest and the largest wearer before showing it.
- A word like strings can name a relation, not a thing. Before you draw it literally, say in one line what it shows: here, who commands whom. The first draft had every guard hanging under a cross of sticks, and that told the wrong story.
- White in a lamp grows with the thing: the white rim that is a fine line on a small ring blinds as a ring four metres wide → on great turbines and glass the brightest tone is the colour of the deck, white only as a thin streak.
- Grain over painting makes glaze leathery → brushed parts stay plain; run `tools/paint.mjs` on every web model.
- Black gaps between texture pieces make small figures dirty → `tools/fill.mjs`.
- White monsters burn out → energy mixes over the surface light, never adds to it.
- Ink lines cost a third more triangles, and merging points for them glued teeth together → a lighter body for ink, joining only points of the same bone (`broad()` in `game/surface.js`).

## Rigs and skin
- Before you take a name, search the put-away monsters too (`git grep -i <name>`): a build under an old name overwrites the old one.
- A part that spins on a wheel bone of `racer.py` turns about the hub given by `yf`, `track`, `info_h`; if the part sits elsewhere it flies in circles in the game, though a still looks right.
- A thread was skinned to five bones and stayed stiff, its needle flew on alone; every pose had been tuned on a body that did not bend → `m.add(part, 'bone')` overrides the weights a part brings along: add such a part without a bone, and look at the joint close up before you tune.
- A long body kinks when it bends → a bone every 25 degrees of turn, every point on three bones with soft weights (`soft()` in `blender/decks/line.py`).
- A closed ring tears when it opens → its ends get bones of their own, and in flight the neck sinks 0.42 m into the body.
- Thinning judged at rest breaks tentacles into shards → `tools/web.mjs` judges every pose; cloth and effects stay whole.
- Tails, ears and cloth swing only if `LOOSE` in `game/motion.js` knows the names of their bones.
- Feet slide or sink → plant them with `m.ik`; `tools/qa.mjs` reports `low`, `jump` and `out`.

## Entrances
- A body that draws itself and grows a head at the end looks conjured → one path (`trail.py`): head first, the body follows, a key on every frame.
- The card vanished while the tail was still coming → it stays until the end is out (`stays` in `game/acts.js`).
- Pillars of light and slow fades hide the best second → visible after 0.28 s, 0.6 s for those that take shape on the spot (`unveil`).
- With the shorter fade great ones hung frozen for up to a second → tune `landing` in `game/motion.js` along with it.
- Springs and feet hop between clips → an entrance ends, and every other clip but `defeat` begins and ends, exactly in the waiting pose.

## Attacks
- One move for a whole deck reads as one animation → give each monster its own verb first (roll, cuff, noose in `knots.py`), preview it as a line drawing, then build.
- A late blow feels dead, and one beat for all makes a bun as heavy as a colossus → 0.68 s after the tap for the smallest runner, 1.0 s for an ace, up to 1.25 s where the eye has to follow a line (`beat`).
- Shots painted over the clip double it → the clip brings its own, landing 6 m ahead and 1.4 m high; the world stretches it to the target. Measure with `tools/aim.mjs`, note exceptions in `acts.js`.
- **With an enemy:** blows ended behind shields → `tools/measure.mjs` measures body and guard, the runner stops with his foremost point (`tip`) on the shield, or in the body of one who falls. Run it after every change of shape, `attack` or `defend`.
- Measured in a picture, a lance is thinner than a dot, and sickles of light count as body (their parts are named `<slug>_fx`, not `fx…`) → take the tip from the points of the skin, and leave out the material `fx` and whatever hangs on bones `fx_*`.
- **Small enemy:** thrown too far, it left the picture → 0.9 to 1.7 m by the strength of the blow (`hurl`), and on the floor before it turns to ash; whoever is held in a ring is squeezed, not thrown.
- **Huge enemy:** a ring of fixed size cuts through him → whoever winds round fits his girth and ignores the shield (`grabs`, `m.hug`).
- **Without an enemy:** a blow into air has no weight → the rival's crest rises where it lands, half turned to the eye, and breaks into pieces that carry its picture; when his row is empty it stands in front, not at the far edge. One wave runs on to him. Grabs must look right closing on nothing.
- From behind and above nobody sees into a mouth or the teeth → rear up, so that it looks at the sky, or open both jaws wide enough to show from the side, and shut them one or two frames after the blow.
- The game nearly stops the clip just before the strike or the shot (`shown`), and whoever is in the air then hangs there → gather on the ground, leap late.
- Eight tips joined by straight edges are a cube, not a star → draw it in between two tips.
- A draft without pictures looks white in the films → graft it into the finished model first and film that.
- `tools/graft.mjs` does not carry over `range` and `reach` → a shooter that becomes a runner needs them in its `.json` by hand too, and its rows in `LATE`, `LEAVES` and `wave` go.



- Whoever strikes and then stands in front of the beaten one for three quarters of a second makes every deck look alike → `stay_` in `fight()` is short, and only a blow with a second half stays longer (`DWELLS` in `game/acts.js`); who throws the other high looks on until he lands.
## Attacks: what the big review found
All 138 filmed against a small enemy, a huge one and nobody; 13 were right, 85 needed a change, 40 a new clip. The work list is `docs/ATTACKS.md`.
- Everybody froze after the hit → the time curve runs on fastest right after the blow (`shown` in `game/motion.js`); hold no pose longer than 5 frames.
- A shot that nobody sees makes a hit without a cause → 0.24 s in the air (`LEAVES` in `game/acts.js` stretches the flight and takes the time from the wind-up), half a metre large, lighter or darker than the table, from the body to the target.
- The effect does the work while the body stands → cover the effects: the body alone must tell the attack.
- Twins hide in a deck → lay all six strips side by side in one colour; if two show the same poses, one of them gets another verb.
- The same sparks, rings and lightning on every blow make all alike → only the monster's own material, as much as its strength (`might`), flying in the direction of the blow; the kits' own hit effects follow the same rule, what doubles is muted in `acts.js`.
- The beaten one always fell the same and never landed → from above he goes down, from below up, from the side sideways (`FORCE` in `acts.js`), and he touches the ground before he goes.
- A clip of falling that begins in the waiting pose makes the beaten one stand up first → start it past its first seventh and bring it to the floor when he lands. A long body tipped backwards stands on its tail → it rolls on its side.
- A shield that holds looked dead → it swells and rings, its owner gives way by the strength of the blow, the attacker rebounds. A flash does not help: a thin rim in the attacker's colour does.
- The one who holds gave way in the same moment as he was touched, so every blow at a shield seemed to miss → he gives way 0.06 s later, the attacker rebounds after 0.12 s.
- Who stops at his foremost point only pokes: arms never close, a chariot stands on its victim and hides him → `INTO` and `THROUGH` in `acts.js`; the victim of one who drives through is flung to the side of the eye.
- Flames, mist and gusts that the game adds stayed behind in the air as drops, balls and hoops → small, on hands, weapon and tail, gone in 0.3 s, and none of it while the clip has a wind of its own.
- The short stop came before the touch → 0.05 s after it, and only the bodies: what flies flies on.
- What the clip carries leaves its shadow, its stone or its light behind → everything follows the body. The place of a bone is only known after `updateWorldMatrix`: read too early, it put the shadow metres away.
- Rings and lights are torn when the way to the target is stretched → stretch only long thin rays, move everything else.
- What flies as a flat sheet vanishes seen from its edge → balls, stars with six points, a wave with a back; the tail lies along the way it flies.
- What a monster throws of itself (nib, moon, ink) is hidden on the body in the same frame as its copy leaves, and it comes home: never two, never none.
- `move()` keys every second frame, and an odd frame of the blow falls between → `step=1` for attacks.
- Whether only the attack changed is checked, not believed: compare meshes, pictures and the other clips of the light model with the last commit.
- A flat disc that is spun about the wrong axis flips like a coin → look at the part from all sides first, then choose the axis; to roll, it has to stand on its edge.
- What hangs at a moving mouth or claw drifts off it when it has keys of its own → place it frame by frame from the body (`more=` with `a.at()`).
- A small flyer that climbs two metres leaves the picture → lift it by half its own height at most.
- What stands on the floor at the enemy is lifted by the game if the middle of its box is higher than 0.3 m: one sees its cut foot → bury the foot, and let one unseen point far below the floor pull the middle down (`torteron.py`).
- Two beams wider than a third of their length count as a thing and not as a ray: they hang between ship and enemy → keep them thin, let the width grow with the length, and write in `FROM` where they begin (`endurion.py`).
- Ribbons that spread upwards from one point look like a carrot, not like fire → a closed skirt, widest just above the ground, its upper edge torn (`blaze()` in `bombarque.py`).
- Pale pink on a pink table is no danger → dark at the foot, bright at the point, one side in shade.
- The strongest card strikes like the weakest → rank decides time, size and weight, and the ace never copies a small one.
- What flies away is missing on the body, and what is missing comes back → hide the part, send its copy on an `fx_*` bone, let the copy sail home and drop on again (macarons, tiles).
- Quaternions know no full turns: a spin of 720 degrees between two keys stands still → a key on every frame, less than 150 degrees apart.
- Keys on an `fx_*` bone without a size hide it on that frame → always write `scale` along with them.
- A stream made of four pieces falls apart when the way is stretched → one long bone that grows out of the mouth, lumps running along it on bones of their own.
- A sickle of light drawn at a fixed place stands behind the fist → hang it on the hand (`swoosh`, `swings` in `blender/decks/team.py`), larger than the glove, and with two faces: light shows from its front only.
- A man who turns has his feet, arms and cape worked out without the turn → turn the hips last, about their own axis (`hammer` in `blender/monsters/overtime.py`), all else follows, the cape too.
- Dark effects show nothing: light does not paint dark → the copy of a dark part is painted two steps lighter.
- What runs over the floor to the enemy breaks up or is squeezed, because every way has another length → a chain of pieces, each half as long again as its share; written words may have gaps, a crack may not (`crack()` in `blender/decks/undead.py`).
- Fast long parts (tails, sleeves) arrive after the blow, because springs hold them back → start them six frames before the body; judge the tips, not the roots.
- A flame that flies with its tip in front goes backwards → the round hot end leads.
- `tools/graft.mjs` does not see effects that glow or are made of bone: their mesh is then left as it was, and a removed effect stays in the picture → a full build for those.
- Whoever swallows, bites or closes round somebody touches him with open doors at H and closes in the three frames after it: the runner stops with his foremost point at the enemy, so what is already shut at H closes in front of him (iron maiden). Its row in `FORCE` is then `hold`.
- Strings and rays that hang on the body end short of the enemy, only bones `fx_*` are drawn out to him → wind the body's own strings up and send copies on `fx_*`, held to the finger tips frame by frame (`cast()` in `blender/monsters/maestrigon.py`).
- What hangs on strings swings like a pendulum: drawn back its head leans forward, swung out its head stays behind.
- An effect that grows out of a point looks conjured → let it stand ready under the floor and rise (`cage()`), or lie flat and fold up.
- Whoever holds something long can only slam it if his hands slide to its end → place the thing by the hands, never by its foot (`heave()` in `blender/monsters/catafalco.py`).
- The enemy's place and the monster do the same thing in the same picture (book and pages clap shut, umbrella and rain fly up) → cause and blow are one, even six metres apart.
- Effects hang on the root and ride along with the body, so a burst meant for the enemy lands beside him → place them on the ground, frame by frame, or on the bone they leave (`free=`, `on=` in `drive`, `blender/decks/racer.py`).
- Six cars that all arrive nose first are one attack → each hits with another part of itself: flank, rim, bonnet, needle, ring, light.
- A second frame of stillness after the blow is the hardest to forgive → what struck goes on: the weight swings through, the spring snatches the bird home, the beak pecks twice.
- One sees nothing of the part that does the work → open the body for it: the tower lifts its roof, and the bell is seen ringing.
- An arc of light painted over a cut runs beside the blade → turn it with the blade, its lower end on the edge, and take it away when the blade has landed.
- A thrust at the height of one's own hip goes over the head of a small enemy, as great ones are drawn larger → aim the point down to 1 m.
- When some figures become much smaller, look at the others too: those who strike high now hit the air above them. The game lowers the front of the body for the blow (`stoop` in `game/acts.js`), the feet stay. Making the small one a little bigger again cured only a fifth of it.
- A robot that measures a hit must use the bones as the game bends them (`boneMatrices`), and the whole body: from the clip alone every stretched shot seems to fall short, and from the foremost tip alone everybody who strikes with the middle of the blade seems to miss.
- Most blows sweep to the left across the body, so they pass beside a thin small enemy although the distance is right. Measure the gap ahead, sideways and up, each on its own: a step to the side (`SLIM` in `game/acts.js`) cured nineteen attackers at once, coming nearer alone did not.
- A changed shape changes its own size: `scaleOf` counts from the measured body, so wider wings made Ashkarion a quarter smaller. After `tools/measure.mjs` set the factor in `game/sizes.js` anew: old scale times the wanted size, divided by the new scale without a factor.
- The measured width also decides how far a figure turns on its place. Test wide wings in a full row only after measuring. Wings that go up and back fit where wide ones cut into the neighbour at every size.
- `tools/pack.py` stops when `tools/numbers.py` hides Python's own module of that name → `python -P tools/pack.py <slug>`. It also writes `assets/ui`: in a copy made of links it reaches the original.
> - Most blows sweep to the left across the body, so they pass beside a thin small enemy although the distance is right. Measure the gap ahead, sideways and up, each on its own: a step to the side (`SLIM` in `game/acts.js`) cured nineteen attackers at once, coming nearer alone did not.

- An effect that ends squashed or at a small size creeps home to its bone, seen, until the clip ends → a key with scale 0 on the frame after its last one (`gone()` in `blender/decks/garden.py`).
- The way to the enemy differs with every fight, and the game only moves wide effects apart, it stretches none but thin rays → build a stream, a jet or a crack from pieces that lie half over one another, and let `FROM` in `game/acts.js` begin in the middle of the first.
- A tail or neck curled in the waiting pose stays curled in the blow and looks stuck → take the curl of the stance out in the attack.
- The attacker rolls, slams or pulls, and the beaten one falls as always → he must share the movement: a way to fall of his own in `FORCE` (`roll`, `pull`, `game/acts.js`), made in `hurl()`; check it with a giant as prey too.
- Snapshots cut out round the fighters clip what stands high → judge what leaves the picture only on the whole one, not on `_near`.

- Who strikes close stays at the enemy for about 0.75 s, and in that time the game shows roughly 27 frames after the hit (`shown` in `game/motion.js`). A follow-through that is over after ten hangs there like a picture → spread it over H to H + 27, the greatest swing at H + 9 to H + 15.
- A long body without a fall of its own is rolled about the line of the floor, and wings and rings go through it → a clip `defeat` that begins near the pose of the guard on frame 7 and lies on the floor on frame 29 (`crash()` in `blender/decks/racer.py`); `tools/graft.mjs` can add a clip that is new.
- A guard that holds one pose does not seem to be struck → the blow falls in the middle of the guard time: give way there, swing back in six frames.

- A plain spare part does not live, however well it moves → one thing on it that opens, shuts or looks at you (gills, a lid, a visor), on a bone of its own; it carries the rest, the blow and the fall, and the outline stays one simple form.
- A ring that stands up on its edge shows its underside to the camera → lean it so that the side with the face looks at the player, in the entrance and in the blow.


## Fusion
- The zone stood empty for a moment → the old figures dissolve 0.14 s later than the new one appears (`fades` in `game/story.js`).
- Many monsters arrive only by fusion → joining and parting need the same care as entrances. Film them with `tools/story.mjs`.
- What could be done stood ready by itself (glowing pairs, a golden card) → players did not see why it was there. A card they hold and play is understood at once; what is missing is shown dark, not told.
- A show that knew only figures on the table had nothing to show for cards from the hand → the parts are a list of zones and cards; the cards fly to where they are needed. Film both: `node tools/story.mjs join:bun+patty*:burger:1`.
- A change of form froze the game in one camera setting, the test used another → test scenes in every camera setting.

## Aces
- An ace that is called without a card can be paid by mistake → the first tap shows it large with those who pay, the second calls it.
- The computer threw its small ones away one by one → pieces that have come together count for more than each alone (`nears`), and the ace is called before or after the attacks, whichever leaves it better off (`hail`): the ace in 86 % of its duels.
- What hangs on a monster was measured from its heart in the middle of its entrance and then hung metres away → measured only while it stands at rest (`carry` in `game/world.js`).
- Rings of light added on a grey floor turn white → a deep colour, two at most.

- What a player gives is best shown where it lies: who pays out of a graveyard makes that graveyard glow, and inside it the card has the edge of the idea. `OFFER` tells it, nothing in the interface does.
- Lines from one monster to another cut through whoever stands between them at the height of the body → along the ground, before their feet (`game/rites.js`).
- Whatever uses chance in a move (shuffling cards back) goes on differently after a reload → put them under the deck instead.
- An ink creature had lost its mark as a servant with a new build, lay in the deck as a card, and those that were spilled rose at half their strength; nobody saw it, the deck was only weaker → `role=` in the build script, and a test that asks for it.
- Two sessions that change the same very long lines collide on every push → merge inside the lines, word by word; what both only added at the same place, keep both.
- A tool that waits for the table must also answer the duel: a draft or a choice of who comes (`#pile.elect`) stops everything, and it looks like a fault of the scene.
- A deck whose price is saved over turns needs its own measure of how near it is (`hours()`): counting only pieces, the computer never pays in.
- A computer that calls whatever it can calls the small ones too early. One line, wait while a single piece is missing for the greatest, brought Nodurath from 4 to 69 % of the duels, together with more cards to draw.
- A pairing of 92 : 8 looked like a rule that is too strong (the sun that cannot fall); two changes of that rule moved it by two points. How the duels ended told the cause: the rival had no cards left. Count the ends before you change a rule.

## Camera and fights
- Cuts, streaks, tilts and flashes taken from anime scenes gave a headache → one camera that leans in from the player's seat and does not shake.
- What is splendid once annoys the tenth time → full show once a duel, then short.
- A close camera lost the runner, and one that leaned twice arrived after the blow → one lean that takes in his way from its first fifth on (from half way on he was cut off at the lower edge), at rest when the blow falls, then home together with him.
- Flyers and cars slid home backwards → they turn their nose home and swing round on their place.
- Running straight away from us hides both → he still runs straight, that is the rule; the eye leans further to the side instead, until both are seen (`fight()` in `game/world.js` tries the leans).
- Neighbours cover the fight → whoever stands before the two, before the place where they meet or before the way of the shot fades, also he who melts together with one from behind; hiding everybody was rejected.
- Monsters set freely looked untidy → they stay on the grid.

## Effects
- Effects chosen by the card's attribute set a bell on fire → choose by what the body is made of (`game/vfx.js`).
- Flames in front or always on hide the monster → beside or behind it, nearly nothing at rest.
- Round puffs look like cotton → thin torn ribbons (`torn()` in `blender/forge.py`) and rings on the ground.
- A new shape for an effect needs no new monster → draft, `tools/graft.mjs <slug> clips=none`, `tools/slim.mjs <slug>`, measure. Read the line `effects a -> b triangles`: 0 means nothing was swapped.
- Effects of the material `glow` take their colour from the picture of the body and turn out white (the sparks of the racers) → material `fx` with its own colours (`glints` in `blender/decks/racer_parts.py`).
- Glowing parts on `fx_*` bones got ink dots and swelled the measured size → use the material `fx`.
- One overbright point at a thin triangle tinted the whole screen → colours are clamped (`TAME` in `game/world.js`).

## Cards and pictures
- A spell picture 576 pixels wide by 656 high lost 67 pixels on either side in the actual card window. Check the small card and its corner marks first. Pose the subject and the meteor together in the right frame before painting.
- The first paintings kept a cut wing and a cut shark fin from the reference. Use a complete pose of the playable figure. Check what makes it recognisable, such as the shield on Dravenna and the lance that is Lancerin's arm.
- A figure on a stand with an effect beside it says nothing → one gesture, one victim, one light, named in a second at 58 x 66 px (`blender/ART.md`).
- Figure and background melt together → in grey, two stops of difference round head and weapon.
- Spell pictures cut into the figure; monster cards show it whole.
- Glossy gold, medals and cut-outs looked like a phone game → a printed card, mostly picture.
- Old large models misled painters → `tools/stale.py`, or read `<slug>_web.glb`.

- **A picture model leans towards figures that already exist.** Of nine new card pictures five reminded a fresh eye of a figure from somebody else's game, film or series, though nobody had asked for one. Causes: one curved horn on a helmet, glowing lines on a dark suit, mask with a red scarf, a horned king with a mane. → Compare every painted figure with our own model part by part (horn, shoulder, weapon, eyes, shoes), then ask somebody who has never seen the game what it reminds them of, before the owner sees it.
- **A pale pointed mask above a long robe reads as something terrible at phone size.** The painter meant a whalebone helmet. → Look at every person at 60 points wide too. The same goes for signs on sails and shields: a knot became a star that means something.
- **Spell pictures say one thing, or they say nothing.** The refused ones held two small figures or a whole scene. Painted from words alone, with one object or one event filling the card (a drop of blood in a claw, one bell, one hand out of the whirl), 13 of 13 won against the old picture with viewers who did not know which was new.
- **A monster card fails on proportion before it fails on beauty.** Most refused ones showed a head as large as the body or a creature that is not the one on the table. → Lay the painting beside the released model first: head to body, the part that makes it recognisable, its colour. Then ask how it looks.
- **Dark on dark sinks at hand size.** Large, the picture was the best of all, at 66 points it was a brown mass. → Judge at 66 points first, then large.

- **The picture on a card can go bad without anybody touching it.** It is taken at a set moment of a clip; when the clip is built anew the monster may already have leapt out of the picture (Cuculore, and Coilopter and Fluxara seen from the wrong side). → After every new clip render the card picture again and look at it (`blender/paint.json` holds clip, moment and angle). The same after every change of a body: Stegorin and Corvantis came with new models and still wore their old bodies on the card.
- Brief a riding or fighting pose joint by joint: hips, knees, feet, back, elbows, head. "Lies forward along the bike" gave a stiff plank.

## Interface
- Every size a robot looks at was tall enough, and on the owner's flat screen the life panel lay over the extra deck → `tools/piles.mjs` measures the player's three piles at fifteen sizes with and without a notch; the table gives way by what would be covered (`clear_` in `game/table.js`).
- A deck got two helpers beside its six cards: the page of the deck pushed its two great ones off the screen, and three tests left the deck out without a word (`length === 6`) → look at the deck page after every new card (`size()` in `game/lobby.js`), and let a test count what is drawn.
- The small number at the foot of a move was styled by one bare word, `.foot`, and caught the last row of the settings as well: its two buttons stuck out and a white square lay beside them. Name the parent in every rule. The page robot now checks that the buttons stand inside the sheet.
- An empty deck had an invisible warning with full opacity. When its count changed to twelve the number appeared before the fade. Warn only for one to four remaining cards. Check a tap on the digits and on their surrounding plate.
- On touch screens the hand must finish closing before its cards take a second tap. A moving fan let a different card slide under a finger even when the tester aimed at a real card. Fade the cards while their positions stay fixed.
- Four first-time AI reviewers tried Dragon and Kitchen. Name the missing pieces and show where to get them. Count repeated ingredients on the pictures. When every choice spends a face-down card, light it before the first press. A dimmed defence move says when it is available, even when attacking is legal.
- A second reviewer missed Set because its centre moved 36 pixels as the hand opened. Place the buttons from the card’s final layout. Check the first frame against the following half second, including on an upright phone.
- The card viewer looked right until a button outside the frame received focus. The browser scrolled the whole page, moving Back out of reach. Check focus as well as taps.
- In a packed row, a second stat could hide the next card’s numbers. Check both stances from both seats. Count all eight visible values in every deck.
- A card that opens the list and a button that opens the same list ask twice. Show the result and exact price from the first touch. Let a separate named move pay. Reading, closing and changing an offering must spend nothing.
- Badges, target arrows and pulsing buttons were "too much guidance" → a thin still outline, a white circle, only when needed. Measure what is covered: now 7 % at rest.
- While the fan of cards moved, up to half of the touches got the wrong card → the card is fixed when the finger comes down; `tools/hand.mjs`.
- Players did not know why they lost → every loss names its card; a special way to win lies visibly on the table.
- Numbers ran ahead of the show → draw only what has been shown.
- Players asked why a button was missing → it stays, dim, and says why beside it (`game/why.js`: a reason for every move the rules refuse, tested over whole duels).
- White is advice, pressed in a hurry → never on a bad trade: `Duel.forecast` tells what a blow would bring.
- Words of the old card game help only those who know it: "Set" said nothing, "Set face-down" did; tribute, needs, give up → *costs*. A way out must be visible: a small cross, not "tap the empty table".
- The colour of a button does not say whose turn it is, blue even read as "mine" → its form changes. Whatever changes under a finger takes no tap for 400 ms.
- People aim at the body, not at the floor under it → `bodyAt` in `game/table.js`.
- A row that fits sideways broke into two lines upright and lay over the life and the button → look at every state in both ways of holding the phone.
- The reason beside a dimmed button lay over End turn only with the deck that has five cards in its fan → look at a state with the longest words and the most cards, not with one deck.
- The fan of the knots did not open when one loop was missing: the rules named a dragon who is no longer in the list → a rule that names cards is tested on the list the game loads.
- Life lost was shown in three places at once, differently on every camera, and the plate itself was hidden in the fight → one number that travels (`sum_` in `game/table.js`), and the plate of whoever loses stays in the picture.
- A row of moves lay over the life just when it said what would be left, and half a number peeped out from under a pane ("500" instead of 1500) → rows keep clear of the plate, and a number that is partly covered is not drawn (`put_`, `shy`).
- Upright the price pane lay over the very monsters that pay, and a pane squeezed into a narrow row broke its sentence into single words → price and reason stand in the line of the buttons, the sentence above the monsters or below your life, never between a thumb and what it chooses.
- A button with a fixed width cut its longest word ("Slipstream") → buttons have a smallest width and grow with the word.
- Upright a tap on a dragon's head opened the pile behind it, because piles are buttons and bodies are only pictures → whatever covers a button is asked first (`$('mat')`, `bodyAt`). Try taps on bodies in both ways of holding the phone.
- Joining two versions kept an old line of a test (the rematch had moved to `#again`), and only the match of two pages noticed → after a merge run every test of tools/chain.sh, not only the ones of your own part.
- Each of the four ways to the ace could have grown its own look → one place for the reason (beside the dim button), one ring for whoever pays; only its colour says which way it is.
- The button said "Rival's turn" as soon as the rules were done, seconds before the table showed it → whose turn it is changes with the event that is shown (`turn_` in `game/table.js`), and light, ring and button change together. That was enough: the face that flew in could go.
- Wherever the question of a trap stood, on some table it lay over the trap, the life or a number → no fixed place: every place is weighed by what it would hide, the best one is taken once and kept (`answer_`). Try the outer zones, several cards that could answer, and a full table.
- A card shown a second time beside itself was one picture too many → the card on the table turns up, and lies down again if it is not used.
- What a move would bring, told in words, was not read → the same small signs everywhere: skull and number of whoever falls, heart and minus for life.
- The last blow is mostly harder than the life that is left, and the plate jumped from 1200 up to 2800 before it counted to 0 → count from what stands there. No single picture showed it, a film of the end did: `slow` in the photographing script stops the whole game between two pictures.
- A duel begun anew in the middle of a blow showed the life of the old one, because its number still counted → whoever leaves or begins a duel stops what counts (`uncount`), and a blow of the old one no longer lands (`g !== game`).
- After the question before a bad trade the words lay across the buttons for a few pictures, because at rest the row is placed only every fourth picture → whoever builds the row again outside of `draw` places it at once (`tell(); place();`).
- The line of a blow found no way between two cards, because the boxes round slanted cards overlap although the cards do not → reckon with the slant (`course`), and keep a result only as long as every place it was reckoned from is the same.
- A robot took a flying card for a resting one: on a busy machine 80 ms can pass without a single new picture → wait for drawn pictures, not for time alone.
- `opacity` below 1 on a parent kills blurred glass; percent corners make panes round (`game/lens.js` reads pixels); short names clash, classes (`.step`, `.pick`, `.sg`) as well as variables (`--k`).
- Tiles, forms and lines of text looked like a website → on every page outside the duel one sharp painting from edge to edge, one column of words at the same place, one coloured key; going on moves the painting (`game/stage.js`), nothing fades through black.
- A picture with a blurred copy behind it looks pasted on → let its own edge run on (`#hero_ .far`), so that sky stays sky and floor stays floor.
- Who becomes whom, typed by hand, was wrong for five decks → `game/decks.js` reads it from the rules, `game/decks.test.js` compares it with the stories.
- New rules left eleven short sentences on the pages untrue (`SAY` in `game/decks.js`, the stories in `docs/STORIES.md` and `assets/scenes/index.json`) → whoever changes how an ace comes reads that deck's two sentences beside `STYLES[deck].text`.
- On a line that is cut the browser hands out the cached beginning of a file at every new try, the loader took it for progress, and "Waiting for the connection" never came → only what goes beyond the best so far counts (`stock` in `game/read.js`).
- A fourth card in a row pushed the name under the Back key, but only on the fullest deck and only upright → `tools/pages.mjs` measures the pages of all decks, not of one.
- A sheet opened at home had no step of its own in the history, and the phone's Back left the game → whatever opens there calls `guard()`; `tools/pages.mjs` walks every way back and measures every letter and key.
- A loading line that runs ahead or jumps back is not believed → it shows what has really come, only grows, and the key opens at the very place where it lay.
- The painting of the opening came after a duel had begun and lay over the table → whatever is shown after a wait asks first whether it is still wanted (`table()` in `game/opening.js`).
- A name that went with the old page was still used in the rival's turn, and the rival stood still → after taking something out, let `tools/play.mjs` play a whole duel, upright and wide.
- A style for the new sheets made the closing keys of the old pale ones white on white → a new page styles only what lies inside itself; `tools/pages.mjs` compares the key with its sheet.
- A drag that began on the body of a monster, above its button, did nothing: the browser took it for scrolling and cancelled it → the whole table has `touch-action:none`, and a robot drags from beside the body. A refusal that only shakes for half a second is not seen → it opens the buttons, which say why.
- Something that lies flat in a back slot disappears behind the hand once the camera leans in. Only the outermost slots stay free.

## Rules and balance
- The tank was blamed for taking down a cake with every tier. In the 140 historical deals the tank shot Marchipane in nine, Fire from Orbit took it in 86 and Star of Ruin in 41. Count named events and repeated calls before changing a card. Replay the same deals and a fresh seed.
- Compare starting life alone before blaming a land. The 4,000-life ordinary control missed the target for eleven decks. A private 7,000-life trial cleared the overall range twice but still had a pairing over 70% in each run. A good average cannot clear stakes. Mirror the table’s deck order and instance IDs, including the extra deck. See [the experiment](plans/ISLAND.md).
- On a full Clockwork table the cheapest gear may be in hand. When another legal gear would free a place for the ace, propose the gear on the table. Check both seats, a tomb, a spent gear and the case where no place can be made.
- On a full table, the cheapest recipe in hand may leave nowhere for the result. Keep the cheapest option that frees a space, including when adding loops. Reject payments with absent or repeated cards. Test both seats from a real deal and replay every move.
- A friend on an older page cannot replay the new full-table moves. Use the same online version on both sides. Finish a duel before updating both pages.
- An island and a land are different units of play. Group the seven lands across three islands without giving a deck the same bonus twice. Keep the neighbouring lands in order across the water and test all seven matchups for each pair.
- Effects seen in one duel of a hundred are dead text → count with `tools/idea.mjs`, remove them or tie them to something that lasts: an aim kept on the target instead of the ship rose from 36 of 196 shots to 97 of 203.
- Small samples lie → `tools/balance.mjs` with some 30,000 duels: every deck 45 to 55 %, no pairing beyond 70 : 30.
- The computer does not understand a new move by itself → give each its own line of value.
- An event can remove a monster in the middle of a move → check that it still stands; test saved and online duels too.

## Speed on phones
- Monsters are almost 90 % of the triangles → save on everything around them first; budgets in `docs/PERFORMANCE.md`, counted by `tools/cost.mjs`.
- Shaders and pictures made during a duel stutter → prepare the monster before its card lands.
- Counted at rest a table kept its limits, in a fight it did not: 562k triangles where 500k are allowed → `tools/cost.mjs heavy=1 fight=1` counts the dearest moment of every attack; count that one.
- A swapped clip lost the light list of its effects, and weak phones drew all of them → `tools/slim.mjs` after every new clip.
- A capped time step shows slow motion on slow devices → drop pictures, keep the pace.
- Speed alone hides heat, because the pilot lowers the picture to hold it → measure the same full table at the start and at the end, and write down the step beside the speed (`?phonetest`).
- The most common time of a picture says 60 on a phone that jumps between 60 and 30 → count whole seconds, and the slowest twentieth.
- Broken lines leave monsters missing → a duel starts only when every file is there; `tools/slow.mjs`.

## Tools and tests
- A site commit has its own history. Save the exact game and published revisions, compare the staged files and then enter from the actual public link. A passing local table does not prove Home, the loaded cache or a finished save works there.
- A desktop shell running on Linux and a verified Mac bundle answer different questions. Test quit and restart inside the executable, interrupt the mobile WebView and try a real installation before promising a native result. Check that offline solo works with the server stopped.
- A trial inside the real game would write over the saved duel and the tier → put another shelf in the place of `localStorage` before the first script of the game runs, check that it is really there, and refuse to run without it. Tried in Chromium and WebKit.
- `visibilitychange` to hidden also comes with every reload: count a visit elsewhere only when somebody returns.
- A field added by hand to a monster's `.json` is gone after the next build: two knots lost their mark "only by fusion" and lay six times in the deck → such facts belong into the build script (`role=`, `needs=`); after every build `npm test`, and read its line `# fail`.
- A new effect makes Blender lay out the texture anew: the file differs, the look does not → compare triangles, the other clips and two pictures, not bytes. If only the move changes, the body stays the same to the last byte.
- A picture of the page takes longer than a blow → `build/hud/states.mjs` holds back every timer and every drawn frame in the moment the number appears; a waiting tool that uses the page's own timers then waits for ever, so ask from outside.
- A test that counts how often something is seen in random duels breaks with every change of the rules, not only with a fault → count over many duels and set the limit well below.
- A line that was joined to the one above it became part of a comment: the cards of the hand lost their mark, and no test saw it → no code behind a comment on the same line, and `eslint` for names that are unused.
- Side films hid faults → `tools/fights.mjs` films every attack through the real camera: small enemy, huge one, nobody; `from=1` from the other seat, `mates=3` on a crowded table. `tools/motion.mjs` shows the move itself; `rev=` gives the picture before.
- Whoever flies past his enemy came back sliding → `course()` in `blender/decks/warship.py`: a closed loop with a key on every frame, the nose follows the way; the walk home may cut in at any moment and still looks right.
- What stands on the body and leaves it in the attack (a fighter, a bomb) stayed behind when the way was stretched → hang it on a bone `fx_*` with scale 1 at both ends of every clip, or let the real thing sink away and a light of the kit (`bolt`, `send`) fly on.
- A ray that comes down steeply (a tower, a tall muzzle) counts as high as it is long and is not stretched → lay it level in the clip, call its bone `fx_b…` and give its height in `HIGH` (`game/acts.js`); the world tilts it down to the enemy.
- A pillar from the sky hung over the floor, because the world lifts what lands to the height of the enemy → it reaches four metres of the model through the floor and out of the picture above.
- Thin flat rings cannot be seen from the player's seat → rings that load a gun or a coil are thick bands (`fx_coil`, `fx_climb`), and they light one after another towards the muzzle.
- A thick ray is moved instead of stretched and hangs free before the ship → at most a fifth as thick as long; on a pale floor deep blue outside, white only in the core; whoever is as long as the gap backs away before he fires.
- Swords that hang on a wing cannot be carried to the enemy, and on `fx_*` they would vanish with a broken shield → the real ones leave the wing for a blink and sleep, simple twins on bones `fx_*` fly in their place and hand over again at the wing.
- Whoever passes the enemy at a distance is a shooter, not a runner: the game sets the foremost point of a runner on the enemy, and his guns would touch him → `range='ranged'`, the way forward in the clip, `FROM` beyond the muzzle.
- A bite that a collar or a body hides cannot be animated clearer → strike with what the player does see (the candle, not the jaw). Look from the seat first, then choose the move.
- A straight line of light behind a wing looks like a plank → no line; let the body itself turn through the enemy.
- Shots sized for the monster vanish on the board → film them at real size; often twice the size, set in the keys, is right.
- A star of light at a muzzle floats off it when the way is stretched → none; the ray begins a little inside the muzzle.
- After a new clip the effects of the old one stay in the file, unseen but counted: up to 2,400 triangles → `tools/slim.mjs <slug>` takes out what no clip shows; the look stays the same.
- Round effects eat triangles through caps and extra rings → whatever flies past or is small gets 5 to 8 sides and only the rings that carry its shape (`spindle()` in `blender/decks/garden.py`): a third of the triangles, no difference in the films.
- A full build for a new attack risks changing body, pictures and paint → `tools/graft.mjs` puts the clip and its effects from a draft (5 to 20 s) into the finished model; everything else stays byte for byte.
- Never film or test a folder that is being edited → use a separate worktree.
- Snapshots miss a 1.3 s clip → `world.stop()`, then `go()` and `draw()`.
- "Browser has been closed" is mostly your own time limit → long tests in the background, low graphics, at most two heavy jobs.
- A new button that a robot does not know lets it turn in circles ("side null won") → `grep "hand.at(-1)" tools/*.mjs` finds the robots: play, pair, trial, live.
- Waiting only until something was possible made the computer call at once and small → it compares with what one more card would bring, and calls early only when it wins something now.
- An empty or old log read as green → release only after `tools/chain.sh` says GREEN, then compare the live files with the tested commit.
- A robot that fails after a rule change gets a new expectation, as strict as before; never loosen the gate.
- A script in tools/ must not carry the name of one of Python's own modules: `numbers.py` stopped `pack.py` on Python 3.13, because the folder of a script is searched first. It is `new_numbers.py` now.

## Reviews
- A model kept in one row or an image chosen for one card establishes a decision about that version. Separate it from enduring taste, permission, conceptual references, proposals and measurements. Only an owner statement can extend its scope.
- Record the baseline matches and the approved corrections under their own revision IDs. Close the correction prompts once answered. Even when those records cover every topic, full sign-off remains a separate decision. Approval of wording alone cannot authorize a transfer, redesign or release.
- The existing ace controls are useful regression examples. Keep the concepts separate from future names, art and wording. Require an original design and explicit approval before replacing working mechanics.
- A choice of none ends the vote on those designs. Keep the underlying job open when the owner asks for it. Record both facts, keep the current screens and avoid assuming a favourite part or a reason for rejection. An adviser’s recommendation has no authority to select a look.
- A handoff index cannot substitute for a visual question. Link directly to one comparison, keep other tasks off the page and include a one-line reply. A deferred project keeps its evidence with the voting controls removed.
- Inspect what a screenshot actually shows. One saved match image already showed the table. Capture the two decks before the doors open, check both names and the starter, and verify all pictures decoded in that frame.
- The ritual spell also appears in the payment row. Check its actual image element. A successful preview leaves the duel unchanged. Cancel before repeating the call. Verify payment once and compare the saved field with the visible result.
- A full source picture can lose boots, toes and strings under the stats. Compare the real frame at 52 and 110 CSS pixels before accepting the result. Preserve the selected file when trying a correction. A framing fault leaves that selection intact.
- One shark was a monster and another was a deck background. Pin every vote to its revision, subject and path. A newer painting can win after an older one lost. A decision on a picture cannot replace a rig or approve its publication.
- The old 249 scene ideas include inactive effects and omit eight current calls. Build the work list from playable deck copies, current calls and the actual art lookup. Verify which six spells share fallback art before replacing anything.
- Keep the authoritative style page short. Put image provenance, test steps and outstanding decisions in the [style folder](history/style/README.md). Show the private summary to the owner for corrections before a new team uses it.
- A saved tap or an earlier reply can disagree with a later correction. Record the final decision against the exact review revision and close the superseded tasks. Keep the originals and private evidence. Give the next topic its own link and copyable reply. Never carry unrelated picks into it.
- Blind judges are not the owner: they gave our mixed way of painting 6 of 10, the owner picked it 0 times of 6 → show the owner two or three drafts before a tool, a page or 249 pictures are built on them.
- Trained judges find weak decks, but between two drafts they only guess → show two with different outlines, the owner decides.
- Reviewers miss what they are not shown → whole scenes, real size, real camera, before and after, blind.
- Pictures do not tell how it plays → let somebody play. Newcomers found a freeze that every test had passed.
- Rejected again and again: faces on things, dolls, toys, a person holding a weapon, parts that look stuck on.
- Decoration makes signs nobody meant: a round window with a crossbar becomes a cross in a circle, three rivets in a row a car maker's rings, a pointed hat over a dark face a caricature. Nobody saw them for months, because everybody looked at shapes and light. One fresh reader now asks five questions of every new model and picture before it is shown: signs of hatred or religion, people, brands, figures of other games, writing. Small textures inside the models count too.
- A page called a body "today's" and showed a draft; the owner answered on it twice before anybody saw it → render whatever is called today's from the released commit itself, never from the folder somebody is working in.
- A cleanly painted figure before a nearly empty ground reads as a picture of a product, not as a card → the same figure in one real place with one hard light won five of five blind comparisons, with nothing on the figure itself changed in three of them.

## Working with several helpers
- Give a new worker just the [index](history/WORK_INDEX.md). One test should run from a shallow checkout and one should make the worker stop at a design decision. In the rehearsal the worker matched both Sylvagrand hashes, both seats and the Clockwork payment. A busy run read ten lights after cancel although the count stayed seven. Keep that evidence, repeat unchanged with the renderer free and check on a phone.
- A mistake in a brief multiplies: 23 of 34 redesigns were "both meh" → calibrate, three pilots, then scale.
- Helpers read messages late and follow the old order → send the whole newest order; note the commit of every liked version.
- One owner per file. Commit only finished files, never `git add -A` or a big `.glb`.

## Open questions
- Everything known to be open stands in `docs/OPEN.md`.
- Speed, heat and glass on real phones: only counted, never measured.
- Check sound on physical phone speakers. Two reviewers heard the same long shatter in a ship's shot and a rider's blow. Both picked a shorter crack for the shot in a blind comparison. Line up release and impact with the visible attack and listen again in a duel.

## Contact between the pieces

- Eight selected poses missed a single bad frame in nine entrances. An outline calculated its width at each vertex, then hid thin vertices individually. The triangles connecting them stretched to the edge of the screen. Switch the stroke on for the whole rig together. Check the neighbouring frames in both directions at 60 Hz.
- A burst on a defender can disguise a miss. Look at the teeth, petals and splinters as well as the light. Some rigs share a joint between the solid object and its trail. Moving that joint and correcting the trail in a shader would aim it twice. Give the solid piece its own child transform and keep the shared joint in place.
- The end of a blade should touch a shield. A loop has to go further. Move the centre of the loop to the defender, using the reach from the Blender clip. Check both a small target and a wide one.
- The kingfisher dove through its own print a second time after emerging. Join the authored clip underwater and follow the upward stroke. For descending cases, keep the latch and opening action, then look for a gap above the print.
- The attack and the breakup have different clocks. A fixed delay played the last crackle before the cheese split apart. Fire the second sound with the first fragments from the defeat clip. Two creatures falling together share one cue.

## A first lesson
- A lesson that is a real duel with laid cards needs no second set of rules: only the order of the cards, a simple rival and a kept beginning of the turn.
- Work out its life points and its rivals from the cards. The balance changed while the lesson was being planned, and it only had to be played again.
- Try every way through a small duel instead of thinking of wrong turns: it found a deck that runs empty and an ingredient that already lay in the graveyard. Somebody who presses anything is a test too: 1120 of 5000 lost in the first version.
- Before writing a sentence, look whether a number, a dark card, a white button or a sign can say it. Of about eight sentences two were left.
- Say of every proof what it ran on: four decks on the real rules, nineteen on a stand-in, and no person yet.

## Saved duels
- A rule that repairs old saved duels must leave a duel of today as it is. Test it for every deck: when stacks came without a card of their own, a reload gave them one that does not exist.

## The version on the Home Screen
- A page that looks for a new version is answered by its own service worker with the old one → it asks with a mark in the address (`?kept`) that the worker lets through.
- A version is a list of contents, not a date: a page gets every file from one list, and a file that does not fit its number is refused. A website is changed file by file, so for some minutes it is a mixture.
- "Offline" in the test tools still let the public address of three.js through → shut the servers, and lead every other address to a door that is shut as well.
- Right in Chromium, wrong in Safari's engine: after `location.reload()` it runs scripts from its own memory and asks no service worker, whatever `cache-control` said. Only another address helps.
- A browser looks for a new service worker only now and then, in Chromium not once in a minute after a start → the worker asks for its successor itself, with the first file of every page (any earlier, Chromium holds the question back, and the test passed by luck: run such a test several times). Without that a way back exists on paper only.
- A message that comes while a round is running belongs to the next one: "this version is old" was used up by a check that still held the old list, and the game stayed there.
- Without a network the settings said "Offline 0 %" although all was there: the share was counted only after the website had answered. The robot looked at the files, not at the line the player reads.
- A new service worker takes over only when the old one has no work left. A timer of five seconds in the old one held it back, and one file asked for in the wrong moment made Chromium forget the change: it now insists every second. A test that passes in 23 of 40 seconds is not green, it is slow: look where the seconds go.
- Do not wait with an async function in `waitForFunction`: the promise itself counts as yes.
## Safari's engine
- Every test ran in Chromium only. `tools/webkit/` runs the game in WebKit on Linux, and the first hour found two faults that nobody had seen.
- `perspective()` in the transform of a parent with `transform-style: preserve-3d`: WebKit loses the place of its children, the tile of the match-up lay in the corner of the page → turn either side by itself, each with its own `perspective()`, like the cards.
- A canvas has no `filter` in Safari: the soft shadow under a card was a hard block → draw the shape outside the picture and let only its `shadowBlur` fall in. The result is the same to the last number in Chromium.
- Compare at the same tier (`?tier=middle`). The robot in Chromium always gets a good one, another engine without a graphics card is measured as weak and looks different for that reason alone.

## Cards whose monster leaves the frame
- The layer is cut to what is there and carries its own small shadow, clipped to the card: one file does for the page and for the table, and no filter has to run (`tools/over.py`, `viewer/over.js`).
- It is a background inside a container query: the browser asks for the file only where the card is wide enough to show it. An `img` that is hidden would be loaded all the same.
- A yes belongs to the picture on the page, not to the file of the same name: every card was laid over the owner's page before it went in, and four of 62 were another file (three only cut differently, one repainted).
- It must turn and grow with the picture under the finger, about the middle of the card, or a line opens at the frame.

## Robots that hang
- A new robot ran in the chain and nobody asked for its result: the chain would have been GREEN with a fault in it. → Every robot stands twice in `tools/chain.sh`, where it runs and in the list that judges, with the number of ok lines it must have.
- On a shared software renderer two scenes sometimes reached the 25 second limit before the first row appeared. Run them one at a time on that host. Keep the same limit, check every model against its card and include model and context errors in the report.
- The finger robot failed one time in three on a tall screen: it waited for the card to rest, not for the zone, and the camera was still gliding in, so the zone lay beside the screen. Wait until both ends of a drag stand still, with drawn pictures in between.
- The full test stood still for an hour: a monster's pictures wait for the next frame, the robot stopped the loop just then, and no frame came → whoever stops the loop does first what still waits for it (`stop()` in `game/world.js`).
- A robot without a time limit hides its fault → every robot in `tools/chain.sh` has fifteen minutes, then it counts as failed. A limit belongs inside the lock of the work slot, or waiting counts as hanging.
- After its blow a capsule turned head over heels, and two judges saw debris, not a pilot; a jet went on into him and both became one heap → hold the contact for a moment, then one controlled way out (a roll, a pull-up); the way in may be wild, the way out may not.
- Whoever strikes with his back shows the seat behind him his belly: a white belly is a pale smear at the blow, and a roll at rest is a white flash → colour the belly, or do not turn it up.
- The game shows only the last three quarters of a second before the hit: a wind-up that lies earlier in the clip is never seen.
- A circle at rest turns a flat body edge-on twice, and it vanishes → up and down, always the side.
- Effects of the idle clip also run on guard, where the body does not follow them → a clip of its own called `stance` (finnarel).

## Short upright phones
- At 382x580 your own life lay over the numbers of two monsters and the button over a third, although the upper third of the picture was empty → the table moves up until they stand clear (`sit()` in `game/world.js`). The first cure pushed the set cards under the same two; look at the next row as well when a row moves.

## New pictures
- A monster was accepted in the morning and its eye refused at midday, while the test for the release was running → a newer word stops a running release; what belongs together (three small ones, one deck) goes out of it again, the rest goes on.
- An ace got his painted card, and on home only a sliver of him stood in the air: that page took the piece that goes over the frame for the whole figure → after new pictures walk through all 23 home pages, a few match-ups and the small round crops, not only the cards.

## Choosing a price
- Asked what could pay, the first search listed every pair of equal cards twice and the hand flickered between them → equal cards of the hand are one choice, and the copy that was touched goes first.
- Where nobody else could pay, nothing is asked: he is marked by himself. Asking anyway made two touches into five.
- A ring under everybody who could take part in some price led the finger in circles: the third runner threw out the first → a ring only under whoever fits to those who already pay. The others can still be touched, then they change places.
- A see-through body looks like a net, not like "not you" → whoever cannot pay stays as he is and simply has no ring, his number steps back.
- The camera that shows the whole table showed the payers small and half under the hand → while a price is chosen it frames your own row, by how tall those are who stand there.
- Recipes ignored which cards were chosen; two pages of different age would have paid differently → a page with the drawer only meets pages with the drawer.
- A robot that waits for the camera needs a quarter of a minute for each call. With the picture standing still and the camera set at once it needs three seconds, and 400 calls fit into a coffee break.
- Two people who had never seen the game paid for a Cook in four touches, none wrong. Both missed one thing: the card that calls was spent as well, and nothing said so → it is the first square of the price.

## Moves that make sense for a body
- A built thing whose clip turns its wings like limbs looks like rubber or a bird, even when every part is stiff in itself → measure the joints of every machine; only a rotor, a wheel, a flap or a barrel may turn against the hull.
- Asked to make six neighbours different, the maker invented stunts: a dinosaur rolled up into a ball, a shark on its side. The owner: "does not make sense" → first how this body really moves, seen from the side and from above on a squared floor, then the difference in weight, pace and direction.
- All six sharks hung bent in the air and twitched, all six dinosaurs wagged the tail on a stiff body: it came from one shared function for the whole deck, and every review had looked at entrances and attacks only → look at rest and the way home too, they fill most of the time.
- A jet flapped its sickles by two degrees at rest and by 38 in the blow; every review had called it lively, the owner: "it suppose to be rigid" → a machine has no muscles: move the whole of it, and check with `tools/stiff.mjs`.
- The way home of a heavy animal: every turn on the spot looked like "a toy on a turntable", however slow → it backs off with its head to the enemy, step by step, and turns only by what is left.
- An entrance in two parts (a round, a dive, then the leap) read as "arriving twice" → one movement out of the card, the whole body in view.

## The look of the game (one sign, one colour)
- An ace of your own looks at the rival, so the camera flew over his head to see his face and back again: two of two viewers got the headache there → he looks at you first and turns to the enemy while the camera draws back. It only leans in from the seat (`hails`, `turns` in `game/world.js`).
- A camera that sets off when the ace appears cuts off his head on the way → it leaves halfway through the scene of those who pay, and is there when he comes.
- Framing by the height of the standing body loses whoever swims or flies → from the card up to `look.high`, as wide as his longer side; and whoever else has a long nose is put out of the picture by the same measure.
- A painting that ends in the middle of a wing or a tail: a soft fade is still seen as a cut → give it the end it would have, the hollow line between two fingers or a point (`EDGE`, `TIP` in `tools/painted.py`). A wheel or anything that sinks into the ground may fade.
- Twelve homes, painted against 3D, shown blind to two fresh viewers: eleven won with 65 to 95 of 100. The one draw had his sword cut off by the top of the screen → the whole weapon in the picture comes before size.
- The drawer on a low screen (844x320) pushed the camera so far back that a pillar of the place hid those who pay → smaller cards in drawer and hand first; the robot now walks that size too.
- One bright place in 23 is enough to make a line of text unreadable (Tech on the page of the rivals) → look at every page with every deck, not with the one it was drawn for.
- A key that waits for a touch (Begin on the match-up) also stops whatever plays by itself, the long phone test for one → when a page begins to wait, look for every script that walks through it.
- A switch that is to become the default: turn it round on a branch of its own and let the whole chain run there; behind the switch two faults had stayed unseen.
- A card home with three cards read as crowded even with the neighbours dimmed → take away, do not dim: one card, one name, one key.
- A cut-out figure whose feet end behind the name bar looks like a sticker → he stands on the upper edge of the bar, with a shadow under the feet only and a second one of his whole outline on the frame.
- One wing over the frame and the other cut off by it looks like a mistake → both go over, or he is turned so that only one reaches the edge.
- The end showed the same pose as home and felt recycled → another moment of the same monster, seen from the front.
- An ace who appears on the table is small and lost there → he climbs out of his own card with the camera already near, then takes his size.
- A pose from the calling or the attack has life, the resting one looks like a doll: `tools/aces.json` holds clip, second and camera of each.
- A robot that runs while its files are being edited can fail for no reason of the game → leave the files alone or run it again.
- A figure parallel to the card stays a sticker even when his wing crosses the edge → a wide lens from near (60 degrees), so that what comes out of the card grows; the picture in the card lighter than the page round it; his shadow falls on the frame and beyond it.
- A red ace in a red frame before a red place merges into one lump → golden light behind him in the card, the place round the card with less colour; at the end more light.
- Controls in three corners read as a website, however quiet each of them is → name, next step and the small keys stand in one block, the picture has the other half.
- Eight viewers in four rounds: a whole small figure in the card loses against one huge creature, whatever light it stands in → only head, chest and weapon, from very near, cut at the thighs behind the name; hardly any outline. The shark, all head, was the one everybody believed.
- Even a splendid painting before a dead brown place loses against one plain creature in one lit scene → the colours of the painting fall into the place behind the card (`tools/glow.py`), darker only where the words stand.
- The end built like the match-up, the winner alone in the middle over a dark band, was read as a card viewer and lost clearly → word, road and next step at the left, the winner as large as the screen allows.
- A red card before a red place sinks into it → cool dark stone, and the light of the painting burns only behind the card (`tools/glow.py`): the share against today rose by five to seven points on every page.
- Somebody who was told nothing took the big name on the page of the rivals for his own deck, because home shows his own in the same place → the small word Rival above it. Let one person who knows nothing walk the whole path and note where they hesitate; it finds more than comparing two pictures.
- The rival on the key: a small picture beside the word leaves the other half of the key empty; a wide strip round his eyes that fades into the key cannot be recognised by anybody (two of two viewers) → one square picture with his whole head, flush at the right end.
- The first seconds showed an empty place: home had been painted before the loading page and took its card away → film the opening from the very first moment, not only the finished page; the card stands from the start where home will show it.

## Signs that mean something else
- A cross in a ring, three linked rings, a crescent with a star, six wedges in a circle, an upright with two bars: drawn as windows, holes, moons and runes, read as signs of hate, faith, brands or danger → plain stones, two holes, a lantern, eight wedges, eight points of one length. Letters that belong to nobody are read as somebody's writing (`script()` of the Magicians): waves, dots and stars instead. Look at every small repeated shape once without its story, also in the pictures painted from the model.
- Painted pictures and rendered plates grow marks that look like letters, a maker's sign or a mirrored number, at a size nobody sees on a phone → search every picture at full size before it goes in; a stencil that goes through both faces of a plate is mirrored on the inner one, so each face gets its own.
- A sign was whole on the model and torn into two hooks in its picture → `battle.soften` rounds every body for the picture; for flat armour switch it off before `finish()`.
- A page made for six cards took eight, and in one window size all was well; on a low upright window the third row lay under the keys → after a change in number look at the page in five sizes, the low upright one (382x580) among them.

## The match of eight
- After the first duel the realm was white: a canvas whose world was thrown away (`forceContextLoss`) never draws again → a new canvas for every world. The robot had only looked at the buttons; it now asks the canvas too, and a flat stand-in cannot show such a fault.
- What a duel changes is kept with the deciding move, not with the last picture → a reload in between neither loses nor doubles the sparks.
- A new page with short class names took on the looks of old ones (`key`, `col`, `news`) → own names, and look at the picture.
- In the viewer of the private page the top 72 pixels of the realm were missing on the page of the result, although every measure was right: the browser left out the part of the canvas under the opaque bar at the foot and cut it off at the wrong end → the bar is a hair less than opaque (`#1a1c27fd`). Look at a private page in the viewer itself, a local server does not show this.
- With friends: what a person does gets a number and is sent until it has been counted; how things stand is told whole after every new line. Nothing else has to survive a reload, and it did survive hundreds of cut lines.
- A duel is its moves. Whoever keeps the order plays every duel along from them, so nobody has to be believed who won, and the computer can finish for whoever left.
- The book knows the end of a duel before the picture has shown it → a table is only taken away for the clock or for somebody who left, never because the duel is decided; otherwise nobody sees the last blow.
- A page kept its room under the version of the net, and that version was only complete a moment after loading → count the cards in first, then look for the kept room.
- A test that switches the pictures off in the middle of an entrance waits for ever for a picture that no longer comes → only while nothing is being shown.
- Two players who knew nothing: nobody guessed that a spark is also life in the duel, that the loser is out from the third day, or that a tap shortens the night → whatever decides stands on the page as a number or a short line, the first time it counts.
- With friends a duel can end from outside, by the clock or because somebody left, at any moment: also while its entrance stands there → whoever stops a table closes everything that lies over it (`tools/room.mjs heavy=40 clock=5`).
- Ten matches by robots were green, and one match played by hand on three phones showed ten faults: the score of the others stood still, a question vanished without a word, a last message pulled somebody back who had left. A robot does not read → before friends play, somebody plays one whole match and reads every line.
- The end of a match needs a hand of its own: played by hand from the last day on, it showed three faults no robot had met. "Your duel goes on" stood before the last duel had begun, "Again" knocked at the closed old room because the invitation was still in the address, and a reload at the door gave a match alone. Whoever closes something also drops its mark in the address and its "has begun". And a line that broke just before a friend's last blow left the other table waiting for ever, because the moves were gone with the duel → the result carries the last moves along, and whoever asks "is there more to come?" plays them through instead of guessing.
- A robot that switches the pictures off while a move is being shown waits for ever for its end, and it looks like a fault of the game → only when nothing is going on.

## A yes that looks green
- The website is packed by a list of folders; two new ones were missing in it, and every test was green while the play link would have shown empty pages → a test compares the folders the game names with the list (`game/files.test.js`).
- **Look at a flat thing from the seat of its player, not only from the front.** A cog, a sun wheel and a magnet were thin lines in their own row, because everybody there turns 50 degrees aside. `SHOWN` in `game/world.js` says how far one turns.
- In the drawer the key Set was grey like a dead one although it worked, wherever a power forbids open summoning: the new look had one colour for every key that is not the filled one → three states, three looks (cannot, can, invites). The robot that plays every deck against three others found it because it got stuck there.
- A card the owner had picked lay in the right folder, and the game went on showing the old one: a short list in the code still said this deck had no picture of its own. Every test was green, because the old picture exists too → after every round of picks compare what the game **draws** with what the owner **saw**, card by card, as pictures. Of 214 cards two were wrong.
- On a page for the owner one picture was called "Today" that was not in the game: it had been accepted and then held back by us. The owner chose "today" and got a third picture nobody had shown → "today" on a page is always taken from the running game, and whatever is held back is said to the owner at once.

- **Light that becomes a body needs the body's outline.** A cloud of sparks alone reads as a cloud. Spread the sparks evenly over the skin, not over the corners of the mesh, let them hang in the air for a moment, and put a faint flat shape of light under them. Then let the details flow in from the feet.
- **A mechanism looks smooth when everything shares one curve.** Plates that arrive one by one with a bounce look like a machine gun. Let all of them turn out of one point with the same slow start and slow end, half a frame apart.

- **A place needs paint, lamps and people before it needs more shapes.** The same station looked empty as grey boxes with outlines, and alive once its walls had tiles, its windows had somebody behind them and its floor mirrored the signs. Textures laid on from three sides need no unwrapping.
- **Take the outline off the surroundings.** Ink on every crate makes a place restless. Ink on the figures alone makes them easy to find.
- **Never tint the blacks.** A little blue in the darkest tones turned the whole Resistance ultramarine. Colour the lamps and leave the blacks neutral, then count the purple again.
- **Warm lamps on brown wood read as orange.** Keep the wood grey and the lamps pale, and the warmth stays without the colour.
- **Keep people out of the run.** Place them from the path outwards and look at a picture every second. One bystander near the camera covers half the screen. A light beam is worse: when it crosses the camera the whole picture turns to milk.
- **Small lamps need no shadow.** Too many lamps with shadows overflow the shadow memory, and other shadows then vanish at random.
- **One shot can hold a whole summon.** The first film of the X had five camera places and felt restless, although each of them was good. The same action in front of one standing camera was easier to read. Choose the one place that sees the start, the middle and the end, and test that before drawing anything else.
- **From a dot to a giant: divide the distance by the same factor in every frame.** Equal steps in metres keep it a dot and then it jumps at the camera; equal factors let it grow evenly. Behind a near backdrop like the moon, fake the far part with the size. Keep its way clear of whatever hangs in front.
- **Measure the lowest point of a standing figure.** From above the ace seemed to stand; from a low camera it floated half a metre over the ground.
- **Go through a gate without a cut.** Show the first frames of the next shot inside the gate, fixed to the screen and not to the gate. When the gate is wider than the picture, the next shot is already there.
- **Two lands look alike when they share material and parts, not only colour.** Dominance and Sacred had different colours and still felt the same: both were white marble with columns, domes and railings. Give each land its own outline, its own material and its own way to stand on the ground, then compare them filled with black.
- **A monster seen from behind needs light from behind the camera.** With the sun above, the back of a white ship was grey. One lamp beside the camera made it white again.
- **Flames right in front of the camera hide the monster.** Keep them small while it is near, and let them grow with the distance.
- **A camera that follows a fast thing should be left behind at the end.** Let it slow down before the last gate. The monster flies on alone, and that is what feels fast.
- **Nothing may shrink away inside one blurred frame.** With motion blur a ring that is scaled to zero smears over the whole picture. Switch it off for the next frame instead.
- **Height needs a low eye and a narrow gap.** Blocks of 60 metres looked like any town. Towers of 120 to 420 metres beside the road, a wide lens near the ground and a strip of sky between them made the city. Let such towers throw no shadow, or the road lies in the dark.
- **Detail is things, not texture.** A street looked empty with the finest walls and full with plain ones, once every house had a shop with goods, a floor above it, a sign, a wire and somebody at the counter. Build a kit of about forty parts for a land, each with real size and free places for signs, and lay the street from it.
- **Clean lands need clean surfaces.** Every painted wall had cracks and stains. In Resistance that is right; in Freedom it made white houses look like ruins, whatever the light did.
- **Cut a hero out of the land.** The same figure looked weak inside its land and strong in front of it: close, low camera, a thick edge in the faction's colour, the land behind in two colours with print dots.
- **Cover a face instead of half-modelling it.** A simple face next to a detailed costume pulls every look to the weakest part. Visor, mask, goggles or shadow read at once and tell the land as well.
- **One heavy job on the graphics card at a time.** Two bakes side by side came out black, and a bake beside two renders filled the memory. Queue them.
- **Fill light follows the sky.** A mint sky over white houses makes every shadow green. Tint the light of the sky against its own colour and keep the picture of the sky as it is.

## Unity player checks

- A skinned mesh can be reused for multiple renders in one player frame. Let a frame pass between sampled poses or a moving clip may appear still.
- The Pixel deck uses Arcade internally for some rules and terrain. Use Pixel for its active art, title and emblem.
- Confirm animations in the built player. Use a wider view for entrances, which may start outside the board. Keep transparent effects separate from opaque paint.
- An unchanged deck name does not guarantee unchanged rules. Regenerate and replay seeded duels after changes to the roster, costs or choices.
- Test an actual touch event in the WebAssembly player. A mouse can miss errors in the mobile input path.
- Advance the live island across midnight and resume it from a browser reload. Both the list of rivals and the characters on screen must change together.
- Keep tap destinations on reachable land. Test the spawn positions at every radius and exclude pockets cut off by terrain.
- Compare captures before contact, during damage and after the animation. The game rules know the result immediately. Only show the new life value after the hit reaches the opponent.
- A browser can keep refreshing even when Unity misses a frame. Count frames with WebGL draw calls and distinguish a touch viewport from a physical phone.

## The game inside a land

- Before building any part of a new world, look whether the game already has it. A small duel written beside the real one cost a day and was thrown away.
- Leave the table in its own numbers. Draw the land with a second camera that stands where the table's camera would stand if one table unit were 55 centimetres; the table draws on top without clearing the picture. Nothing in the rules, movements or touch has to change.
- Two projects that share code share its colour mode too. The game works in gamma; shaders that reckon in linear light have to turn every picture when they read it and turn the result back at the end.
- A rematch sets the board up again in the same place. Clear what the last duel laid on the ground first, or it stays behind in the street.
- Thin marks on a floor can be cut out of a finished land file. The baked light of everything else stays, and no new bake is needed.
- A cape wants a light cloth with real weight: too much air and it floats, too stiff and it hangs like a board. Judge it in a run, a stop and a turn.
- A browser slows a page that is covered by another window. Drive the frames by messages when testing there, or every timing is wrong.
- Some hosts refuse files over 32 MB or packs that begin like a picture. Cut large files and give every pack a plain header.
- The small host also stops at 256 MB for a whole page. Store shapes as columns of small steps before zipping them: lands shrink to a third or less without losing a bit, and they open faster. Painted prints can be saved at quality 84; nobody sees it.
- Never hard-link files of one project into another: a picture saved here was saved there as well, and 98 prints of the game had to be brought back. Link for reading, copy for writing, and lay changed files over the others in a folder of their own.
- The web setting "WebAssembly 2023" makes the first touch on a phone fail with an error window; a mouse never shows it. Leave it off, and always try a real touch before a page goes out.
- Files without a version in their address come from the browser's store after an update, and a new page reads an old pack at the wrong places. Ask the server each time, and compare the size.
- Cards drawn from the game's own 3D match the board by themselves: low camera, strong perspective, a light edge, the place out of focus, a wing or a blade over the frame. A flat vehicle needs a tilt of 20 degrees or more, or it is a line.

## One open world

- Play the built app from the first button to the last before handing it over, in every land. Pictures of single places looked right while the hero of one land stood in a pocket he could not leave.
- Set nobody down on trust. Count the ground one can reach from there and look further if it is a small circle. A map of floors made from seeds also keeps the pockets the seeds fell into.
- A page that works can still miss its ground. Read the log for files that could not be loaded, also when the picture at first glance seems fine.
- Join small pieces by arrays, not one object after the other: twelve minutes became half a minute.
- One memory-hungry job at a time. The walk map crawled for a quarter of an hour beside three others and took ninety seconds alone.
- Store a repeated piece once. A scene glued together for a quick render gave a city of 82 MB; the same scene with its pieces apart is 13 MB and looks the same.
- A ride with a fixed length is either too long or too short. Lay its way from changing pieces and let the loading decide when the exit comes.
- A test of speed needs several runs and its surroundings written down. One slow minute looked like a fault of the newest file and was none.
- Fill the land between the cities with a few places that say who lives there: a village with a well and a mill, a harbour, a lighthouse. Level the ground under them before trees and rocks are set, and give each square a floor and paths to the doors.
- The colour of a faction belongs to its own land. The same stall with purple cloth in front of the white city looked like a mistake.
- A browser is a machine of its own. The Mac app that plays the part of a browser passed every test, and the real one stood still: it has no second thread, it cannot copy packed pictures into a stack, and its depth is coarse from high up. Run `unity/Prototype/tools/web-check.mjs` after every web build.
- `Assets/Plugins` of the prototype is a link into the live game. Files only the prototype needs go to `Assets/Web`.
- White walls in full sun burn out. Bend the bright end of the curve in the shader of the world instead of darkening every land.
- People need a loop each of walking, standing and one thing they do. Fifteen of them that move say more than sixty that stand.
- A reviewed film is not a feature. The four summons were approved as films while the duel kept the old ones, and the difference was written in a small note instead of said aloud. Before a build is handed over, put the list of what was approved beside the list of what can be seen in it.
- Count the turn of a figure in degrees and look at it from the player's seat. Most monsters stand 52 degrees off the line to the opponent, a good angle for a portrait and a wrong one for a duel.
- Look whether a tool of that name exists before writing a new one. `tight.py` was almost lost that way.
- Size on the web is a matter of packing first. Bytes that change slowly are stored as differences and then packed; the same city went from 13 to 3.3 MB without losing a point.
