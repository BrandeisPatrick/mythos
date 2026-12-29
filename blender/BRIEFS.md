# Direction from the project owner (wins over everything below)

**`DECKS.md` is newer and wins over this whole file**: one idea for each deck, few shapes, detail painted into the texture. Where a text below asks for layers of plates, trims and gems, paint them.

1. **Cool, like the monsters on classic Yu-Gi-Oh cards.** The feeling of those cards: menace and pride, a dramatic pose seen a little from below,
   layered armour with contrasting trim, big shoulders, long coats and capes in motion, ornate weapons, narrow serious eyes, a strong light and
   an aura. Never cute, never a toy, never a doll. Small monsters are cool too: a sly, wild or dangerous look, no giant baby eyes, no plush.
   Study the feeling only. Every design, name and sign stays our own: copy no card, no character.
2. **Humans are real humans, and their faces are covered.** Adult proportions of 7 to 8 heads, real joints, real posture: the weight on one leg, the
   hips and shoulders tilted against each other, relaxed elbows, feet that carry the body. The face is never open: a closed helmet, a deep hood with
   darkness inside, or a full mask, always with glowing eyes. No bare skin: a dark undersuit from neck to soles, over it layered plates, coats and robes.
   This holds for **every** human in this file, also where a design below speaks of a face, a smile, painted cheeks, a beard or loose hair: turn it into
   a helmet, mask or hood with the same character (a beard becomes a braided plume or a bearded face mask of metal; hair becomes a long tail or crest
   from the helmet). Use `blender/human.py`; `blender/monsters/rosabriar.py` is the example and the level of detail to reach: three to five layers of
   armour, rolled gold edges, scrollwork, gems in settings, an ornate weapon, a coat or cape that moves, one strong idea nobody else has.
3. **Round rather than sharp.** Full, smooth volumes. Horns, spikes, crests, blades and tips end in a small radius; edges are rolled.
   Danger comes from pose, eyes, size and shape, not from needles.
4. **Hair and fur are detailed.** Layers of locks, every lock with visible strands, a band of light, tips that split, loose single strands. Use
   `hair()`, `lock()`, `bundle()`, `braid()`, `beard()` from `blender/human.py`; the same functions make manes, tails and fur collars.

## Newest word (24 December): fewer edges, rounder, and good up close

The owner looked at the Tech and Magician decks in the live game: "too many edges ... less edges or less sharp, because the modelling
of the edge is not really detailed", and "our model can't be looked in close detail". The Dragon deck is fine. So:

1. **Few big forms.** Merge neighbouring small plates into one long, curved shell (about 12 to 18 main forms on a whole monster: a chest is
   one or two shells, a thigh one, a tail a smooth tapering row). If a line does not explain how the body moves, it goes.
2. **No black gaps.** What lies under the plates takes a middle tone near the shell's own (for example '#7d8490' under white), not
   near-black. Dark parts are allowed as a few large quiet areas, never as lines between plates.
3. **Rounded edges.** Call `m.finish(..., soft=1)`: new in forge.py, it bevels and melts every hard edge of metal, bone, skin, stone and
   glow parts. Try `--soft=1` on the command line first. Widen your own bevels too, round the corners of outlines (`res=4` or more),
   use more sides on tubes and rings (24+), and let plates bulge. No flat facets: paper, crystal and glass also get curved faces.
4. **Detail that holds up close, without new edges:** shallow engraved lines and soft insets (few, following the form), a second tone that
   flows over a shell, fine trim along ONE border, small round bolts in pairs, lenses with depth, cables, stitched cloth, a clear
   material change (gloss shell, matt rubber joint, brushed metal). Look at the head, chest and hands from 1.5 m away: that is the test.
5. Same silhouette idea, colours, values, clips and timing. At most 120,000 triangles.

`blender/examples/rounder.webp`: above the old Tyrannode, below only points 2 and 3 done by machine. Points 1 and 4 need your hand.

# The main colour of every archetype

The project owner's rule: **each archetype has one distinct main colour, and all its monsters share it.** A player must know the deck
from across the room. The main colour, from its light to its dark shades, covers about two thirds of the monster: body, armour or
dress. Accents, glow and effects are free and show the element. **This rule wins over the colours in the single designs below**: where
a design names another colour for the large areas, use a shade of the main colour there and keep the named colour as the accent. Inside
a deck, tell monsters apart by silhouette, by light and dark, and by their accent.

| Archetype | Main colour | Around | Notes |
| --- | --- | --- | --- |
| Dragon | crimson red | `#c8302c` | cindermaw dark red, shenlao red and gold, prismyr pale rose crystal (rainbow wings stay), quarrix wine-red slate with the violet geode, frostvane ruby ice in silver spars, tricoryx deep red with yellow throats |
| Magician | violet | `#7a45c8` | vesper as she is, pyrelle in a violet witch's dress with orange fire, ozymar violet enamel and gold, morelin violet cap, kaleida violet and white diamonds, bibliarch violet bindings and robe with ivory pages |
| Fish | ocean blue | `#1f63c4` | razorfin and maelstra close already, lanternmaw deep blue with the warm mouth, corallance blue shell with coral accents, harborclaw blue with a blue-and-white tower, thalgrim midnight to ocean blue |
| Tech | black or white, no hue | `#15171c` / `#f2f4f7` | the only colourless deck: each machine is either mostly black or mostly white, colour lives only in the light lines. White: ignis07, voltlynx, tyrannode. Black: nullblade, apix, arachnode |
| Sports | orange | `#f47b20` | the team kit is orange with white and one dark trim; fur and skin may stay natural but the kit and gear dominate |
| Myth | gold | `#e0a92e` | gold, honey marble, bronze. zephrax golden plumage with turquoise tips, gargolet golden stone, vipera golden scales, anubrax gold armour over the dark body |
| Undead | jade grey-green | `#5fae98` | bone stays bone; cloth, armour, fire and trim are jade |
| Garden | leaf green | `#4fa83d` | flowers are the accents; mantissa and pollenna wear green leaves with their petals |
| Dino | chestnut brown | `#8d4f2a` | brown to sand hide; painted patterns are the accents |
| Shadow | midnight indigo | `#2f2d66` | keep a pale trim so that shapes read; onibara indigo lacquer with vermilion mask and cords |
| Candy | pastel pink | `#ff9fc8` | |
| Clockwork | polished copper | `#c8744e` | |
| Arcade | bright cyan | `#35d0f2` | |
| Racer | acid lime | `#c6e61e` | |
| Band | hot magenta | `#e6207e` | |
| Western | pale sand | `#e6cfa0` | |

# Second wave: 18 new monsters

Each deck gets a second small, medium and ace monster. Read `blender/README.md` first; it holds the style and the rules.
Every design is our own: copy no existing card, character, mascot, team or brand. The names of moves and teams are invented.
The silhouette must differ strongly from every monster already in `assets/monsters/` (open the `_art.png` files of the deck).

ATK / DEF are the card values. Heights are what the design should measure in Blender.

## Change of plan (newest word from the project owner, stands above everything below)
The game is now **live 3D**: monsters stand on a battleground and fight there. So:
1. **No more battle strips.** Stop strips that are rendering, do not commit any. Needed per monster: script, `<slug>.glb`, `<slug>.json`, `<slug>_art.png` and `<slug>_web.glb` (`node tools/web.mjs <slug>`, pull first: it makes a lighter model now).
2. **Every monster gets a fourth clip, `summon`**: its own entrance, 1.3 to 2.2 s, on its card, ending exactly in the first pose of `idle`. It shows who the monster is (a dragon unfolds its wings and roars, a knight rises from one knee and draws the blade, a machine unfolds and powers up). The game adds the light column and lets the body appear from the ground up during the first second, so do not scale it from nothing. Same `play(...)`/clip call as the others, name `summon`, no loop; it must end up in the GLB and in the JSON `clips`.
3. `defend` now plays on **every** attack on the monster, whatever its position.
4. More serious: noble, dangerous, mythic. No cute faces, no jokes.
Work in this order: first add `summon` to the monsters you have already finished (rebuild, web model, one commit each, push at once), then finish the one you are on.

## Dragon

- **quarrix** "Quarrix, Geode Hatchling". EARTH, level 3, 1400 / 1900, melee, small, 1.4 m. A squat wingless baby drake inside a round
  shell of smooth slate plates, like an armadillo; the plates part along the back and show a glowing amethyst geode with even crystal
  rows. Big head, stubby legs, tail with a crystal club, sleepy proud eyes. Slate blue, violet, warm cream belly. Attack: curls into a
  ball, spins on the spot with sparks and slams forward like a wheel. Defend: snaps shut into a perfect geode ball with a crystal ring.
- **frostvane** "Frostvane, Glacier Wyvern". WATER, level 6, 2300 / 1900, ranged, medium, 2.6 m. A slender wyvern: two legs, two huge
  wings that work as front limbs, long swan neck, a fan-shaped crest and tail like a weather vane, all of clear ice panes set in silver
  spars. Pale aqua and white with deep navy underside, pink-gold eyes. Attack: rears, the crest opens, a cone of frost with large
  snow-star shapes freezes a line to the target and ends in an ice bloom. Defend: folds both wings into a stained-glass ice dome.
- **tricoryx** "Tricoryx, Mire Hydra". DARK, level 8, 3000 / 2500, ranged, ace, 3.6 m. A massive low-slung swamp hydra with three long
  necks and three different heads: horned bull-like centre, hooded cobra-like left, beaked right. Smooth plates like water-lily leaves
  along the back, one lotus gem on the chest, heavy paddle tail. Deep green and plum with acid-yellow eyes and throats. Attack: heads
  rear one after the other and three venom streams braid into one. Defend: necks weave a wall behind a rising lotus shield.

## Magician

- **morelin** "Morelin, Spore Conjurer". EARTH, level 3, 1400 / 1900, ranged, small, 1.4 m. A tiny stout hedge mage whose wide hat is a
  smooth spotted mushroom cap; long moustache, layered leaf-cut robe, a gnarled but clean staff with a glowing puffball, and a snail
  familiar with a lantern shell beside him. Teal cap with cream spots, moss green, glowing coral orange. Attack: stamps the staff, a
  fairy ring lights up, three spores drift, then burst on the target in soft rings. Defend: a giant cap grows up and shelters him.
- **kaleida** "Kaleida, Mirror Harlequin". LIGHT, level 6, 2300 / 2000, ranged, medium, 2.5 m. A tall graceful trickster in a diamond-
  pattern coat with a high fan collar, a half-black half-white smiling mask, and six floating mirror shards with gilded frames that hang
  behind like a peacock fan. Black, white, magenta and gold; mirrors show a clean rainbow gradient. Attack: bows, the mirrors swing
  forward into a tube, a light ray bounces between them in a zigzag and leaves as a kaleidoscope star. Defend: mirrors close into a cut-
  gem prism and a second image steps out for a moment.
- **bibliarch** "Bibliarch, Keeper of Ten Thousand Pages". LIGHT, level 8, 2800 / 2700, ranged, ace, 3.5 m. A colossal floating
  librarian built of books and folded paper: robe of overlapping page rows, shoulders of thick bound tomes with gold corners, two great
  wings of folded paper cranes, a calm porcelain face under a tall bookmark crown, four slim hands with a quill, a seal, a scroll and an
  open book. Ivory, crimson, ink black, gold. Attack: writes one glowing sign in the air, pages stream out in a spiral river and strike
  as a flock of paper cranes. Defend: pages stack into a curved wall stamped with a crimson seal.

## Fish

- **corallance** "Corallance, Seahorse Squire". WATER, level 4, 1700 / 1500, melee, small, 1.7 m. An upright seahorse knight who stands
  on his curled tail: ringed armour plates of polished shell, a coral crest like a plume, small fins as a cape, a coral lance and a round
  scallop shield. Coral pink and cream with turquoise fins. Attack: springs off his tail and spirals forward behind the lance in a twist
  of water. Defend: plants the shield, a coral hedge grows up in one even row.
- **harborclaw** "Harbourclaw, Lighthouse Hermit". WATER, level 6, 2000 / 2800, ranged, medium, 2.8 m. A giant hermit crab that carries a
  striped lighthouse grown into a spiral shell, with a gallery rail, a tiny door, and a turning lamp. One claw is a huge smooth anvil,
  the other slim. Brick red and white tower, deep blue crab, warm yellow light. Attack: digs in, the lamp turns faster and faster, then
  one solid beam sweeps on to the target. Defend: draws into the shell, claw as a door, a ring of fog and a rotating beam.
- **thalgrim** "Thalgrim, Kraken Admiral". DARK, level 8, 2900 / 2200, ranged, ace, 3.4 m. An octopus lord in a grand admiral's coat:
  domed smooth head with a two-pointed hat, beard of short tentacles, epaulettes of pearls, and eight great arms below the coat that
  carry a sabre, a compass, an anchor and three short bronze cannons. Midnight blue, wine red lining, brass, sea-green suckers that glow.
  Attack: points the sabre, cannons rise and fire one after the other, the last shot is a whirlpool ball. Defend: arms cross before him
  with the anchor in the middle, inside a wall of ink and water.

## Tech

- **apix** "Apix, Hive Courier". WIND, level 3, 1700 / 1400, ranged, small, 1.3 m, hovers. A round-bodied robot hornet: glossy
  honey-yellow and graphite shells, one big lens eye, four blade wings as hologram fans, six neat folded legs, a stinger that is a small
  launcher. Attack: tilts, hexagons light up in a row as a sight, fires three stinger darts with light trails. Defend: twelve tiny
  drones fly out and lock into a honeycomb of light.
- **arachnode** "Arachnode, Rail Walker". EARTH, level 5, 2100 / 2300, ranged, medium, 2.3 m. A six-legged walking gun: low smooth
  turtle-shaped hull, tall arched legs with round joints, a long split rail cannon over the back, a cluster of red lens eyes and a
  folding cable spool. Desert olive and off-white, crimson light lines. Attack: legs brace wide one by one, the rails open, light runs
  up the barrel, one razor-thin shot with ring shocks and strong recoil. Defend: legs fold in as an armoured ring, with a laser web.
- **tyrannode** "Tyrannode, Rex of the Last Gate". LIGHT, level 8, 3000 / 2000, melee, ace, 3.4 m tall. A cyber tyrant dinosaur: polished
  white armour shells over a dark frame, a heavy jaw with light-blade teeth, small folded arm cannons, a row of hologram fins from head
  to tail that change from cyan to violet. Attack: roars a ring of data tiles, charges three steps, a huge hologram jaw closes round the
  target with the real one. Defend: plants the tail, hologram fins fan forward as a firewall of glowing bricks.

## Sports

- **boundra** "Boundra, Sky Dunker". WIND, level 4, 1800 / 1000, melee, small, 1.8 m. A springy kangaroo in a sleeveless kit: long
  strong feet in high boots, headband, one arm sleeve, number 04, big smile. Sky blue, white and hot orange.
  Attack: dribbles, coils, one enormous leap, and dunks a burning ball on the target with a hoop of light. Defend: jumps with both arms
  up, a backboard of light appears and swats the blow away.
- **clobberack** "Clobberack, Silverback Slugger". EARTH, level 6, 2500 / 1600, ranged, medium, 2.6 m. A huge gorilla batter: broad
  back with the name plate and 44, round helmet with one ear guard, thick smooth forearms in striped sleeves, a bat like a tree trunk
  with a wrapped grip. Forest green pinstripes on cream, gold trim. Attack: points the bat to the sky, tosses a ball, one full swing,
  the ball flies as a comet. Defend: crouches as a catcher with an enormous mitt and a diamond of light on the ground.
- **uppercroc** "Uppercroc, Undisputed Champion". WATER, level 8, 2900 / 2400, melee, ace, 3.3 m. A towering crocodile boxer: barrel
  chest, long smooth jaw with gold teeth, satin robe with a high collar worn over the shoulders like a cape, shorts with
  wide stripes, gloves as big as his head, and a gigantic gold champion's belt. Emerald, royal purple, gold. Attack: shrugs the robe
  back, two jabs, then a rising uppercut in a dragon-tail of light. Defend: high guard, ropes of light spring up round him.

## Myth

- **gargolet** "Gargolet, Cathedral Imp". EARTH, level 4, 1500 / 1900, melee, small, 1.5 m. A smooth carved stone imp with large ears
  and curled horns, crouched like a cat; its wings are stained-glass windows in lead lines, with the light falling through. Pale
  limestone, glass in ruby, cobalt and amber. Attack: leaps up, folds and drops as a stone comet with glass light around it. Defend:
  wings close in front as one rose window that shines.
- **vipera** "Vipera, Gorgon Archer". DARK, level 5, 2200 / 1700, ranged, medium, 2.5 m. A gorgon with a long coiled serpent body, a
  bronze half-mask with a visor, hair of eight smooth snakes with small gold rings, a classical chest plate with wide shoulder guards,
  and a bow shaped as two serpents. Bronze, jade green, deep purple cloth. Attack: rises on her coils, draws, the snakes all look at
  the target, one arrow splits into serpents of light and leaves a stone bloom. Defend: coils round herself, a round mirror shield shines.
- **anubrax** "Anubrax, Weigher of Hearts". DARK, level 8, 2800 / 2600, ranged, ace, 3.6 m. A giant jackal judge: sleek black body with
  long ears, broad collar in ordered rows of gold and turquoise, pleated white kilt, a tall staff that is a pair of scales with a
  glowing heart in one pan and a feather in the other, and two falcon-wing plates behind the shoulders. Attack: lifts the scales, they
  tip, a door of light opens and a column of golden sand with a jackal's head runs to the target. Defend: a pyramid of light rises.

# Third wave: four new decks, 24 monsters

The game now has ten decks, each with its own way of playing. The four new decks start with two small, two medium and two ace
monsters. The same rules hold: smooth surfaces first, every design our own, silhouettes that differ strongly inside a deck.

## Undead (plays from the graveyard: its monsters come back)

Design language: smooth polished bone, pale ghost fire in teal, tattered but clean cloth in even folds, old bronze. Eerie and charming,
never gory.

- **skullip** "Skullip, Lantern Pup". DARK, level 3, 1300 / 1100, melee, small, 1.3 m. A skeleton puppy: big round smooth skull, floppy
  bone ears, and a ribcage that is a little lantern with a teal flame inside; a collar with a key. Attack: digs into the ground, pops up in
  front of the target and bites with a ghost jaw twice his size. Defend: buries himself so that only a small round gravestone shows.
- **wraithel** "Wraithel, Bell Ghost". DARK, level 4, 1600 / 1400, ranged, small, 1.7 m. A small ghost in a flowing sheet with an even
  scalloped hem who wears a heavy bronze bell as a hat; two big calm eyes shine under the rim. Attack: swings the bell, rings of sound
  grow and strike as a chime of light. Defend: drops the bell over the whole body; it hums with a ring of runes.
- **gravemir** "Gravemir, the Last Gravedigger". EARTH, level 5, 2100 / 2300, melee, medium, 2.5 m. A broad skeleton knight in rounded moss-
  green armour whose shield is a tall arched gravestone and whose weapon is a halberd made from a spade. A raven feather plume. Attack: a
  wide scooping sweep, then the flat of the spade slams down and ghost hands of light burst from the floor. Defend: plants the stone.
- **mortiva** "Mortiva, Bone Weaver". DARK, level 6, 2300 / 1800, ranged, medium, 2.6 m. A tall lady with a half-moon mask, a wide round
  skirt like a spinning bobbin wound with shining thread, and four slim arms that hold needles of bone; a great spool floats behind her.
  Attack: throws four needles, the threads pull tight round the target like a net and flash. Defend: spins a cocoon of thread.
- **mammorth** "Mammorth, Bone Titan". WATER, level 7, 2800 / 2100, melee, ace, 3.4 m. A giant skeleton mammoth: smooth domed skull, huge
  curling tusks with gold rings, a cathedral of ribs with cold blue fire inside, a mantle of soft long hair over the shoulders. Attack:
  rears and slams both feet, tusks sweep up, a ridge of ice runs forward. Defend: lowers the skull, tusks cross, a frost wall.
- **charonyx** "Charonyx, Ferryman of the Grey River". DARK, level 8, 2700 / 2700, ranged, ace, 3.6 m. A giant hooded ferryman who stands
  in a slim boat of polished bone that floats on a pool of mist; face a smooth silver mask, a long oar with a lantern at the end, coins on
  chains. Attack: dips the oar, a river of spirits in one flowing band floods the target. Defend: the boat turns side on, a gate of mist closes.

## Garden (plays with thorns: the rival loses a little life every turn)

Design language: petals, leaves, glossy beetle shells; fresh colours, big soft shapes, dew drops, no brown clutter.

- **bramblit** "Briarlop, Bramble Scout". EARTH, level 3, 1400 / 2000, melee, small, 1.4 m. A plump hare grown from overlapping leaves with
  long leaf ears, a rosebud tail, and a coat edged with a few big smooth thorns. Leaf green, rose red, cream. Attack: three quick hops, a
  spinning kick with a whip of rose vine. Defend: curls up, and a rose closes round him.
- **pollenna** "Pollenna, Lady of the Seed Clock". WIND, level 4, 1600 / 1800, ranged, small, 1.6 m, floats. A tiny sprite in a dress of yellow
  petals who hangs from a huge dandelion clock like a parasol, with round leaf wings. Attack: blows, seeds sail out in a spiral and burst
  as small suns. Defend: the clock folds down round her as a silver globe.
- **snaptrix** "Snaptrix, Countess of the Flytraps". EARTH, level 5, 2000 / 2300, ranged, medium, 2.6 m. A grand old flytrap in a painted ceramic
  pot that walks on root legs: one big head with long lashes of soft teeth, two smaller heads as hands, a necklace of dew pearls. Lime,
  hot pink, blue-and-white pot. Attack: inhales, spits three nectar balls that burst into clinging petals. Defend: sinks into the pot, lid on.
- **mantissa** "Mantissa, Orchid Duellist". WIND, level 6, 2400 / 1700, melee, medium, 2.6 m. An orchid mantis as a fencer: petal-shaped
  limbs in white and pink, a skirt of orchid petals, two long curved forearm blades, slender neck and a proud triangular head. Attack: a low
  bow, then a cross cut so fast that petals hang in the air before the blow shows. Defend: blades cross, petals whirl in a ring.
- **scarabront** "Scarabront, Jewel Colossus". EARTH, level 7, 2700 / 2700, melee, ace, 3.3 m. A giant horned beetle who walks upright: a
  shell like cut emerald with gold seams, a great forked horn, thick rounded arms, small clean wings under the shell. Attack: opens the
  shell, wings blaze, he charges and tosses the target with the horn. Defend: kneels and turns his back, the shell shines like a gem.
- **sylvagrand** "Sylvagrand, Heart of the Old Forest". EARTH, level 8, 2800 / 2900, ranged, ace, 3.8 m. A walking tree giant: smooth
  silver-green bark in long flowing lines, a wide round crown of soft leaf clouds with blossoms, a beard of wisteria, one golden heart that
  glows in the open chest. Attack: plants both fists, roots of light run along the floor and rise as a blooming spear. Defend: roots braid
  into a living wall.

## Dino (plays with raw force: its attacks trample through defence)

Design language: smooth powerful bodies, bold painted patterns in two or three flat colours, polished horn, simple tribal gear. No tiny scales.

- **pipraptor** "Pipraptor, Egg Runner". WIND, level 4, 1800 / 900, melee, small, 1.5 m. A young raptor who still wears the top half of
  his spotted egg as a helmet; big eyes, long tail, one large curved claw on each foot, a few broad feathers on the arms. Coral and
  turquoise. Attack: a zigzag dash with after-images, then a flying double kick. Defend: ducks into the closed egg, which rocks.
- **domelet** "Domelet, Gate Breaker". EARTH, level 4, 1700 / 1400, melee, small, 1.6 m. A stocky dome-headed dinosaur whose skull is a
  mirror-smooth marble boulder with a painted star, on a round body with small arms and a serious face. Plum and sand. Attack: scrapes the
  ground, charges, one ringing headbutt with rings of shock. Defend: lowers the dome, blows glance off it with a flash.
- **ankylord** "Ankylord, Siege Tail". EARTH, level 5, 2000 / 2700, melee, medium, 2.2 m, long and wide. A low fortress of a dinosaur with
  rows of large rounded shell plates like a tortoise in jade and gold, and a tail that ends in a boulder mace with a gold band. Attack:
  turns, the tail winds up and comes over the top like a catapult. Defend: digs in, plates lock with lines of light.
- **pterastorm** "Pterastorm, Cliff Reaver". WIND, level 6, 2400 / 1600, ranged, medium, 2.6 m, wide wings. A pterosaur with a long sail
  crest in sunset colours, smooth broad wing skins with one bold eye pattern each, and a short fur collar. Attack: climbs, folds, one beat
  sends two crescent blades of wind that cross on the target. Defend: wraps the wings round itself inside a whirlwind.
- **tricerion** "Tricerion, Sunfrill King". FIRE, level 7, 2700 / 2500, melee, ace, 3.1 m. A massive three-horned king whose frill is a
  painted sun disc with rounded rays, gold caps on the horns, a woven saddle cloth, heavy calm eyes. Attack: the sun on the frill lights up
  ray by ray, he charges as a comet of light, horns up. Defend: plants the frill as a shield, the sun turns before it.
- **spinarok** "Spinarok, Tide Tyrant". WATER, level 8, 3100 / 1900, melee, ace, 3.7 m. A towering river tyrant with a sail as high as he
  is, striped like a storm sky in deep blue, white and orange, a long narrow jaw, thick forearms with hooked claws. Attack: the sail glows from
  front to back, he lunges and bites with two walls of water that crash together. Defend: turns the sail forward, a wave rises behind it.

## Shadow (plays from hiding: its set monsters strike from ambush)

Design language: folk tale tricksters and ninja; night indigo, paper white, vermilion; ink, smoke, paper charms, crescent moons. Clean
brush-like curves.

- **inkit** "Inkit, Paper Cat". DARK, level 3, 1400 / 1300, melee, small, 1.3 m. A sleek cat of living ink with a white paper mask, a
  vermilion cord with a bell, and a tail that is a calligraphy brush. Attack: melts into a pool, glides, leaps out and paints one great
  brush stroke through the target. Defend: folds into a paper screen with a cat painted on it.
- **tanukage** "Tanukage, Leaf Trickster". EARTH, level 4, 1600 / 1500, ranged, small, 1.5 m. A round raccoon-dog ninja with a leaf on his
  head, a striped scarf, a big belly drum and a straw hat on the back. Attack: slaps the drum, three round smoke bombs hop and burst into
  leaves. Defend: turns into a stone lantern with a tail.
- **kagerune** "Kagerune, Moon Fang". DARK, level 5, 2200 / 1600, melee, medium, 2.4 m. A lean wolf ninja in wrapped indigo cloth with
  smooth plates, twin crescent sickles joined by a silver chain and a very long scarf that flows like smoke. Attack: vanishes, appears
  beside the target, two crossing crescents of moonlight. Defend: a full moon rises behind the crossed sickles.
- **gekkora** "Yamorai, Thousand Kunai". WIND, level 6, 2300 / 1900, ranged, medium, 2.4 m. A chameleon master with big turning eyes, a
  curled tail, smooth skin whose colour bands wander, a wide sash and a giant scroll on the back. Attack: unrolls the scroll, rows of
  throwing knives rise from the painted signs and fly as a fan. Defend: turns to glass, only the outline shimmers, a log takes his place.
- **corvaine** "Corvaine, Raven Regent". DARK, level 7, 2600 / 2300, ranged, ace, 3.2 m. A raven lord in a cloak of broad glossy feathers
  with violet shine, a high collar, a gold beak mask, and a war fan as wide as he is tall. Attack: one sweep of the fan, a flock of paper
  ravens becomes a black crescent. Defend: closes the cloak, feathers stand in a round wall of eyes of light.
- **onibara** "Onibara, Masked Shogun". FIRE, level 8, 3000 / 2300, melee, ace, 3.6 m. An ogre warlord in big rounded lacquer armour, deep
  vermilion with black cords and gold, a horned full mask with a wide grin, a white mane, a studded iron club wrapped in paper charms.
  Attack: stamps like a wrestler, the charms burn off, the club falls with a pillar of red fire. Defend: a wall of folding screens snaps
  open before him, painted with a tiger.

# Fourth wave: six new genres, one signature monster each

As different from everything else as possible: every genre has its own world, its own material and its own humour. First comes **one
ace** per genre that sets the look for the rest of the deck. Surfaces stay smooth and clean; the material does the talking.

## Candy (everything is dessert)

- **torteron** "Marchipane, the Seven-Tier Castle". EARTH, level 8, 2700 / 3000, ranged, ace, 3.5 m. A giant gentle tortoise whose shell is a
  wedding-cake castle: round tiers of pink sponge and glossy frosting in even piped rows, wafer towers, sugar-glass windows with light
  inside, cherries as domes; skin like marzipan, toenails of white chocolate. Materials: frosting, gel, sugar glass. Attack: the top tier opens,
  a cannon of spun sugar fires a giant cherry that bursts in a ring of cream. Defend: frosting runs down and sets as a smooth glazed dome.

## Clockwork (steam, springs and polished copper)

- **boilerheart** "Boilerheart, the Midnight Express". FIRE, level 8, 3000 / 2400, melee, ace, 3.6 m. A steam locomotive that stands up as a
  knight: boiler chest with a round firebox door over a glowing heart, a plough as visor, a chimney crown, driving wheels as shoulders with
  coupling rods that really move with the arms, a clock face on the back, a signal lamp in one hand and a hammer made of pistons in the other.
  Copper with dark iron and cream dials. Attack: wheels spin up, a whistle of steam, the piston hammer comes down in three strokes in
  one. Defend: arms close like a tunnel gate, a great cog of light turns before him.

## Arcade (the last boss of a game that never existed)

- **hiscorion** "Hiscorion, the Final Stage". LIGHT, level 8, 2900 / 2300, ranged, ace, 3.4 m. A scorpion king built from clean cubes with
  softly rounded edges, like a sculpture of toy blocks: few, well-chosen block sizes, clear steps instead of curves, a crown of blocks, claws like
  arcade cabinets with glowing screens, a tail of floating separate cubes with a power gem at the tip. Cyan in three flat steps, with
  yellow and magenta blocks as accents. Its poses move in snappy steps. Attack: the tail loads block by block, a beam of cubes shoots and the target
  is hit by a burst of blocks and stars. Defend: blocks fall from above and stack into a wall with a perfect row.

## Racer (hot rods that grew horns)

- **torquebull** "Torquebull, Redline King". WIND, level 8, 3100 / 1900, melee, ace, 3.5 m. A mountain of a man (use `blender/human.py`) in armour of smooth lime
  muscle-car panels with two black racing stripes: a helmet with chrome bull horns and an open, grinning face, an engine with chrome intakes on the
  shoulders, exhaust pipes swept back like a mane, wheels as shoulder guards that spin up, a crankshaft as a two-handed hammer. Attack: the wheels burn
  smoke, he drops into a sprinter's crouch and shoots forward horns first in a streak of light. Defend: skids side-on, tyre smoke and a wall of speed lines.

## Band (the loudest deck in the world)

- **amplifex** "Amplifex, Lord of the Encore". DARK, level 8, 2900 / 2200, ranged, ace, 3.6 m. A giant of a rock singer (use `blender/human.py`): a wild lion's mane of
  big smooth magenta locks, sharp eye make-up, a long magenta lacquer coat with piano-key hem and high collar, round speaker cones as shoulders that pump
  with the beat, boots like flight cases, a double-necked guitar shaped like a battle axe. Attack: windmill strike on the strings, the
  speakers swell, three rings of sound in magenta light roll out and the last one breaks like a wave. Defend: speakers stack up into a wall,
  an equaliser of light rises and falls.

## Western (a frontier at the end of the world)

- **buzzardane** "Buzzardane, Marshal of the Last Mile". WIND, level 8, 2800 / 2300, ranged, ace, 3.5 m. A tall weathered marshal (use `blender/human.py`): a very wide
  hat, a grey moustache, one eye in shadow, a long pale leather coat that opens like wings, a soft round vulture-feather collar, a star badge, spurs that ring,
  a lasso of light on one hip and a long silver revolver with an engraved barrel. Sand and cream leather, turquoise and silver. Attack: a still moment while a
  tumbleweed rolls by, a draw too quick to see, one shot that becomes a sun with a trail of dust. Defend: the lasso spins round him as a ring of light, the coat closes like a wing.

# The human wave

The project owner's wish: **more human-shaped monsters, with covered faces.** Knights, dancers, captains, duellists in real
posture, sealed in helmets, hoods and masks with glowing eyes. Rules for all of them:

- Start from the shared figure: `from human import *` (`blender/human.py`: body, helmets, hoods, masks, clothes, skeleton, postures, moves). Read its
  first lines, then all of `blender/monsters/rosabriar.py`, and work the same way. Do not invent a new body and do not change `human.py`: many
  sessions use it at once. Write what is missing in your own monster file.
- Proportions: 7.2 to 8 heads for everyone; small monsters are simply shorter and lighter, aces taller and broader. All are grown-ups.
- Posture: begin with `m.stand()` or `m.fight()`, then `m.hold()` a weapon and `m.place()` hands and feet; `m.play()` runs through such poses. Hips lead every blow, shoulders follow, then the arm; the
  back foot turns with the hips; the head keeps looking at the rival. Before a strike the body coils, after it the weight lands on the front foot.
- The face is always covered: `m.helm()`, `m.hood()` or `m.mask()`, eyes glowing, the head cover shaped by the idea of the monster (leaves, fins,
  horns, a beak, gears). It must be the most beautiful part: it fills the card. Build your own shapes on top of the kit's helmet, never leave it plain.
- Fully dressed in rich costumes: three layers (suit, armour or coat, cape or sash), trim on every edge, one emblem of our own.
  Armour that would protect. Strength and elegance, nothing revealing.
- One big idea per silhouette (a hat, a weapon, a cape), then three or four clean details. Main colour of the deck as always.

## Heroes of the first ten decks (one more monster for each)

### Dragon
- **dravenna** "Dravenna, Dragonscale Lancer". FIRE, level 6, 2400 / 1700, melee, medium, 2.5 m. A proud woman in crimson scale armour, short horns on
  her circlet, a long black braid, a cape cut like a dragon's wing, a great lance whose guard is an open dragon jaw. Attack: leaps high, comes down
  lance first in a spiral of fire. Defend: kneels and folds the wing cape around herself.

### Magician
- **arcandre** "Arcandre, Apprentice of Twelve Stars". LIGHT, level 4, 1700 / 1400, ranged, small, 1.8 m. A sharp young duellist in a long violet coat with silver trim
  and a high collar, tousled silver hair, a scarf with star ends, twelve little star lights circling him, a wand as long as an arm. Attack: draws a star in the
  air with the wand, all twelve lights shoot through it. Defend: the lights link up to a constellation shield.

### Fish
- **maridelle** "Maridelle, Tidecaller Captain". WATER, level 6, 2300 / 2000, melee, medium, 2.5 m. A sea captain with wavy white hair, a wide blue hat with
  a manta-shaped brim, a long ocean-blue coat, boots, a sabre of clear water in a coral guard. Attack: three steps on a wave, one wide cut that
  breaks as surf. Defend: a wall of water rises, her hand flat against it.

### Tech
- **kaizuro** "Kaizuro, White Circuit Samurai". LIGHT, level 6, 2500 / 1600, melee, medium, 2.6 m. A calm swordsman in smooth white plates over
  a black suit, topknot, visor pushed up, one mechanical arm, a sheath as long as he is; thin cyan light lines. Attack: hand on the hilt, stillness, one
  cut of light, the sword clicks back. Defend: the blade upright, a white hexagon screen.

### Sports
- **strikara** "Strikara, Ace of the Court". WIND, level 4, 1800 / 1200, ranged, small, 1.9 m. A volleyball captain in an orange kit with white
  trim and a dark band, high ponytail, knee pads, taped fingers, a hunter's stare. Attack: toss, run-up, jump, a smash that turns the ball into a comet.
  Defend: a low dig on both forearms, a ring of air.

### Myth
- **heliandros** "Heliandros, Bearer of the Dawn Spear". LIGHT, level 5, 2100 / 2200, melee, medium, 2.6 m. A bronze-skinned hero with curly dark hair and a
  laurel of gold leaves, a golden breastplate over a white tunic with honey-gold cloak, a round shield like the sun, a long spear. Attack: shield up, a
  running thrust with a ray of light. Defend: the shield grows to a sun disc.

### Undead
- **hollowmere** "Hollowmere, Knight Without a Grave". DARK, level 6, 2400 / 1800, melee, medium, 2.6 m. A pale noble knight with long white hair and calm
  glowing jade eyes, old jade-green plate with a torn cloak that ends in mist, a broken greatsword whose missing half is jade fire. Attack: drags the
  sword, one rising cut of cold fire. Defend: turns half to mist behind the planted sword.

### Garden
- **rosabriar** "Rosabriar, Knight of Thorns". EARTH, level 4, 1900 / 1600, melee, medium, 2.5 m. A woman in leaf-green armour of overlapping smooth leaves,
  auburn hair in a crown braid with one red rose, a rapier grown from a thorn, a shield that is a closed bud. Attack: a dance step, the rapier
  draws a whip of briars. Defend: the bud shield opens to a huge rose.

### Dino
- **tarrok** "Tarrok, Fossil Hunter". EARTH, level 5, 2200 / 1700, melee, medium, 2.6 m. A broad tracker with a red-brown beard and painted cheeks, a dinosaur
  skull worn as a hood above his face, chestnut leather, a bone axe on a long shaft, a necklace of smooth teeth. Attack: throws the axe in a curve and
  catches it. Defend: plants the axe, a rib cage of light closes round him.

### Shadow
- **shizuren** "Shizuren, Blade of the New Moon". DARK, level 5, 2200 / 1500, melee, medium, 2.4 m. A swift shadow warrior in midnight indigo wraps, a pale half-mask pushed to
  the side of the head, black bob hair, a very long scarf, a pair of crescent blades. Attack: vanishes into the scarf, crosses the target twice, two crescents
  hang in the air. Defend: the scarf circles, four faint copies.

## Candy (everything is dessert)

- **jellop** "Jellop, Syrup Stalker". WATER, level 3, 1400 / 1700, melee, small, 1.3 m at the shoulder. The creature of the deck. A lean panther of
  clear dark-pink jelly: a cherry-red core burns inside like a coal, drops run off its shoulders, two narrow white eyes, caramel claws, a collar of
  sugar crystal. Attack: pours itself flat, races as a wave, rises under the target with open jaws. Defend: sets into a hard candy dome, the core
  glares through.
- **pretzelot** "Pretzelot, Knight of the Salted Knot". EARTH, level 4, 1700 / 1300, melee, small, 1.8 m. A thin, very proud young knight with a cream-swirl
  quiff, pink sugar-glaze armour with pretzel knots as shoulders, a wafer shield, a striped candy-cane lance. Attack: three quick lunges, sugar
  crystals spark. Defend: plants the wafer shield, a pretzel of light ties round him.
- **macarella** "Macarella, Duchess of Layers". LIGHT, level 5, 2000 / 2200, ranged, medium, 2.4 m. An elegant lady in a wide dress of stacked pink
  macarons with cream between, a tall whipped-cream hairdo with a sugar-pearl crown, long gloves, a fan of wafer leaves. Attack: a pirouette sends macarons
  out as spinning discs. Defend: the layers of the dress close over her like a shell.
- **gumbolt** "Gumbolt, Bubblegum Brawler". THUNDER, level 6, 2400 / 1800, melee, medium, 2.7 m. A huge prize-fighter with a curled moustache and scarred brow, a dark-pink
  leather apron over a striped shirt, a glass gumball machine strapped to his back that feeds two giant chewing-gum gloves. Attack: turns the crank, one fist swells to the size
  of a cart and lands. Defend: blows a huge pink bubble round himself.
- **soufflara** "Soufflara, the Flame Pâtissière". FIRE, level 7, 2800 / 2300, ranged, ace, 3.3 m. The grand master of the kitchen: a tall woman in a
  long pink chef's coat with gold buttons, a hat that rises like a souffle, a whisk as tall as a staff with caramel fire in it, sugar-glass ribbons behind
  her. Attack: whisks a storm of hot caramel and throws it. Defend: a silver dome closes over her.

## Clockwork (steam, springs and polished copper)

- **tickit** "Tickit, Pocket-Watch Raven". LIGHT, level 3, 1300 / 1700, melee, small, 1.2 m. The creature of the deck. A copper raven with layered
  rounded feather plates, an open dial in the chest whose hands show the turn, one lens eye, a chain as tail with the winding key. Attack: the hands jump to
  twelve, it dives in a whirl of clock hands. Defend: closes its wings like the engraved lid of a watch.
- **sprocket** "Saltarelle, Spring-Heeled Courier". WIND, level 4, 1800 / 1200, melee, small, 1.8 m. A daring messenger woman with copper-red curls, goggles, a leather
  waistcoat, a satchel of brass tubes, and boots on two great coil springs. Attack: coils down, leaps out of the picture, lands with both feet,
  springs ringing. Defend: springs lock, the satchel unfolds to a shield.
- **gyrelle** "Gyrelle, Orrery Dancer". DARK, level 5, 2100 / 2100, ranged, medium, 2.4 m. A porcelain-faced automaton dancer inside three
  turning copper rings with planets; a skirt of overlapping gear teeth, a glass music box in the chest. Attack: the rings spin up and throw
  their planets in curves. Defend: the rings turn round her as a sphere.
- **pistonne** "Pistonne, Boilerplate Boxer". EARTH, level 6, 2500 / 1700, melee, medium, 2.5 m. A strong engineer with cropped hair and soot on one cheek, copper
  breastplate with a pressure gauge whose needle climbs, rolled sleeves, two huge piston gauntlets with little chimneys. Attack: the needle goes to red, a
  double punch, steam rings. Defend: crosses the gauntlets, a round hatch closes before her.
- **zeppelord** "Zeppelord, Admiral of the Copper Sky". WIND, level 7, 2700 / 2500, ranged, ace, 3.4 m. A tall admiral with white side-whiskers and a monocle, a
  long copper-braided coat, a harness that carries a small rigid airship above his shoulders like wings, a brass telescope that is a cannon. He hovers a hand's width.
  Attack: extends the telescope, copper stars fire. Defend: the airship swings in front, a bank of steam.

## Arcade (the last boss of a game that never existed)

- **pixipup** "Pixipup, Voxel Wolf". LIGHT, level 3, 1500 / 1500, melee, small, 1.4 m. The creature of the deck. A lean young wolf built from cyan
  cubes with rounded edges, some of them floating loose around his mane like sparks, a slit of yellow light as eyes, a coin on a chain. Attack: breaks up into cubes,
  streaks over and assembles in mid-bite. Defend: the cubes stack to a wall, only the eyes glow in it.
- **joystrix** "Joystrix, Combo Queen". WIND, level 4, 1700 / 1400, ranged, small, 1.8 m. A cocky fighter with a cyan side-cut, big headphones, a short jacket over a
  jumpsuit, gauntlets that are arcade control panels with a joystick and round lit buttons. Attack: hammers a combo on her own gauntlet, three rounds of
  light shoot out. Defend: crosses the gauntlets, a "ready" bar of light fills.
- **glitchara** "Glitchara, Corrupted Heroine". DARK, level 5, 2200 / 1900, melee, medium, 2.4 m. A swordswoman in cyan armour whose left side has
  slipped: slices of her are shifted sideways, with magenta and yellow edges; a scarf that ends in falling cubes, a sword made of a loading bar. She
  jumps between poses. Attack: vanishes in slices, appears behind the target, one wide cut. Defend: three flickering copies.
- **blockard** "Blockard, Stack Builder". EARTH, level 6, 2400 / 2000, melee, medium, 2.7 m. A grim giant of a builder with a square beard, cyan armour made of large bevelled
  blocks, a hard hat, a hammer whose head is a single huge cube. Attack: hammers the ground, a block tower shoots up under the target. Defend: blocks fall and
  stack to a wall before him.
- **vectorion** "Vectorion, Pilot of the Light Grid". THUNDER, level 7, 2800 / 2200, ranged, ace, 3.3 m. A pilot in a sleek cyan suit with glowing seams, a clear visor
  with a sharp face behind it, two flat triangular wings of light, a disc in each hand. Attack: draws a grid on the floor and sends both discs along its
  lines. Defend: the wings fold to a closed crystal.

## Racer (chrome, lacquer and speed)

- **dragstrike** "Dragstrike, Quarter-Mile Lizard". FIRE, level 4, 1800 / 1200, melee, small, 1.1 m tall and long. The creature of the deck. A low, needle-long lizard
  built like a dragster: tiny front wheels, two fat rear wheels, an open engine with eight chrome pipes along the spine, a parachute pack at the
  tail. Attack: flames from all pipes, one straight shot. Defend: the parachute opens as a round shield.
- **zipperine** "Zipperine, Midnight Courier". WIND, level 3, 1500 / 1400, melee, small, 1.8 m. A nimble rider in a lime jacket with black stripes, open-face helmet with
  cat-eye goggles, a chequered scarf, roller boots with one lit wheel each. Attack: a run-up, a sliding spin kick with a ring of tyre smoke. Defend: crouches behind
  her turned-up number plate shield.
- **driftara** "Driftara, Queen of the Hairpin". DARK, level 5, 2200 / 1800, melee, medium, 2.4 m. A cool driver in a lime-and-black racing suit, long dark hair in the
  wind, shoulder pieces like car wings, a steering wheel that is a bladed ring. Attack: drifts in a half circle round the target, the tyre marks light up, throws the ring.
  Defend: spins on the spot behind a wall of smoke.
- **axelle** "Axelle, Pit-Crew Chief". WATER, level 6, 2300 / 2100, melee, medium, 2.5 m. A strong mechanic in lime overalls, cap turned back, freckles, a tyre over one
  shoulder, a wrench as long as herself. Attack: rolls the tyre, swings the wrench after it. Defend: a jack lifts a car bonnet up as a shield.
- **aerofalk** "Aerofalk, Slipstream Baron". WIND, level 7, 2900 / 2000, ranged, ace, 3.2 m. A lean aristocrat of speed: swept-back silver hair, a lime flight suit with
  body-panel armour, wings made of polished front and rear spoilers, turbine shoulders, a falcon crest. Attack: climbs, folds his wings, dives with a cone of air. Defend:
  spreads all flaps, the air bends round him.

## Band (the loudest deck in the world)

- **maracub** "Maracub, Rattle Hyena". EARTH, level 3, 1300 / 1700, melee, small, 1.3 m. The creature of the deck. A grinning hyena with a magenta mohawk
  mane in detailed locks, maracas grown into the shoulders and the end of the tail, painted zigzag bands, a torn band jacket. Attack: a rattling sprint, spins, the
  tail cracks like a drum fill. Defend: stamps, a ring of beads and sound stands up.
- **tamborine** "Tamborine, Jingle Dancer". WIND, level 4, 1700 / 1300, melee, small, 1.8 m. A light-footed dancer with a tambourine as big as her arm span, brass
  discs along sleeves and boots, a magenta ruffled skirt over leggings, dark curls, ribbons. Attack: throws the tambourine, it rings, comes
  back. Defend: spins it until it looks like a disc of light.
- **violynx** "Violynx, String Duellist". LIGHT, level 5, 2100 / 2100, melee, medium, 2.4 m. An elegant violinist in a magenta tailcoat, slicked blond hair, a narrow mask with
  lynx ears, a violin on the arm like a buckler, the bow carried as a rapier. Attack: one long note, then a lunge with a ribbon of music lines. Defend: draws
  the bow, a circle of staves.
- **bassimund** "Bassimund, Low-End Bruiser". DARK, level 6, 2500 / 1700, melee, medium, 2.7 m. A massive calm man with a long beard in three braids, a sleeveless magenta coat, a
  double bass that he swings like a hammer. Attack: plucks one string, lifts the bass, brings it down, the floor waves. Defend: kneels behind the bass, deep rings of sound.
- **organthem** "Organthem, Phantom of the Pipes". THUNDER, level 7, 2700 / 2600, ranged, ace, 3.5 m. A tall phantom organist with a white half-mask, a magenta velvet cloak like a stage
  curtain, chrome organ pipes in two swept fans behind the shoulders, keys floating before white-gloved hands. Attack: both hands strike, the pipes flash in a run,
  thunder comes down. Defend: the curtain falls and closes.

## Western (a frontier at the end of the world)

- **tumbleo** "Tumbleo, Dust Coyote". WIND, level 3, 1500 / 1500, melee, small, 1.3 m. The creature of the deck. A thin coyote whose ruff and tail are woven
  tumbleweed loops, a turquoise neckerchief over the muzzle like a bandit, a notch in one ear, narrow amber eyes. Attack: rolls up into a burning-dust wheel and
  bursts out biting. Defend: sinks into the sand up to the eyes, the ruff spins above him.
- **cactolt** "Cactolt, Quickdraw of Dry Creek". EARTH, level 4, 1700 / 1400, ranged, small, 1.8 m. A lanky gunslinger with a toothpick grin, a sand-coloured hat, a poncho with
  smooth cactus ribs and thorn fringe, a pink flower in the hat band, two thorn-shooters. Attack: twirls both and shoots two rows of
  thorns. Defend: poncho over the shoulder, thorns out.
- **rattlejack** "Rattlejack, Card-Sharp". DARK, level 5, 2200 / 1900, ranged, medium, 2.4 m. A slim gambler in a cream waistcoat with snakeskin trim, a low flat hat, a thin moustache,
  sleeve garters, a tame rattlesnake round the shoulders, a fan of cards with our own signs. Attack: cuts the pack, throws five cards in a fan. Defend: the cards stand up as a round wall.
- **bisonna** "Bisonna, Stampede Rancher". EARTH, level 6, 2500 / 1800, melee, medium, 2.6 m. A broad-shouldered rancher with a long grey-blond plait, a coat with a great bison-fur
  collar, silver-capped horns on her hat, a fence post on the shoulder. Attack: whistles, a dust herd runs with her as she charges. Defend: drives the
  post in, fence rails spring up at both sides.
- **dustalker** "Dustalker, the Pale Rider". DARK, level 7, 2900 / 2100, melee, ace, 3.4 m. A rider on a horse of blowing sand: the horse
  flows from smooth sand waves, the rider is a gaunt pale man in a long duster, light in his eyes, a branding iron with a plain ring as a lance.
  Attack: becomes a sandstorm, rides through the target, takes shape again behind it. Defend: the horse rears, a wall of sand stands up.

# Fifth wave: small monsters, so that no deck repeats itself

Testers held seven copies of the same card. Every deck gets new small monsters (level 3 and 4), until each has four different ones.
Small means low level, not small in presence: these are the cards a player sees most often, so they must be as good as the aces.
The bar to reach: `rosabriar`, `shizuren`, `hollowmere`, `heliandros`, `kaizuro` for humans, `voltlynx`, `skullip`, `pipraptor` for beasts.
Look at the `_art.png` of the whole deck first: the new silhouette must differ from every monster in it. Every human is an adult of 7 to 8 heads
in full armour or coat with a covered face and glowing eyes, standing like a real person. All designs, names and texts stay our own.

What the monster does in the game (last words of each line) is already decided; let it show in the picture and in the attack.

## Dragon, crimson red
- **embrath** "Embrath, Ash-Wing Squire". FIRE, level 4, 1800 / 1200, melee, small, 1.9 m. A dragon knight's squire in a long coat of overlapping red scales, a closed helmet shaped
  like a young dragon's head, embers behind the visor; the blade of the glaive is a folded dragon wing that opens when it strikes. Defend: the wing blade unfolds as a shield. (burns the rival when it wins a battle)
- **scorvane** "Scorvane, Cliff Drake". EARTH, level 3, 1200 / 1900, melee, small, 1.3 m at the shoulder. A low, broad, wingless drake with one huge crest over head and neck like a tower shield of
  layered red horn, amber cracks in it, a heavy tail. Attack: charges and rams with the crest. Defend: drops behind the crest, only the eyes glow. (when turned over: burns the rival)

## Magician, violet
- **sigrune** "Sigrune, Rune Fencer". LIGHT, level 4, 1900 / 1000, melee, small, 1.85 m. A duellist mage: long split coat in violet, short cape on one shoulder, a smooth mask with one drawn eye, hood;
  the rapier's blade is a line of light with runes running along it. Attack: three thrusts write a rune in the air, it bursts. Defend: draws a circle with the point. (draws a card when it hurts the rival)
- **astrowl** "Astrowl, Orrery Familiar". WIND, level 3, 1000 / 2000, ranged, small, 1.2 m. A large owl of violet enamel and brass, wings of curved shells with star maps engraved, rings with
  small planets turning round its head, one eye a lens. Attack: the planets shoot out along their rings. Defend: the rings close into a sphere. (when turned over: the rival's strongest cannot attack)

## Fish, ocean blue
- **nerivane** "Nerivane, Lancer of the Deep Court". WATER, level 4, 1900 / 900, melee, small, 1.95 m. A slim knight in blue plate that flows like a ray: the helmet a closed manta with a glowing slit, the
  cape a pair of manta wings, a long lance twisted like a narwhal's horn. Attack: glides forward on a wave and pierces. Defend: the cape sweeps round. (draws a card when it wins)
- **abyssel** "Abyssel, Coil of the Trench". WATER, level 3, 1200 / 1900, ranged, small, 1.6 m coiled. A deep-sea eel in thick, calm coils, rows of lights along the flank, a small crown of soft fins, a
  long narrow jaw; not a dragon, no legs. Attack: the lights run to the head and leave it as a pulse. Defend: coils close, the lights go out. (when turned over: returns the rival's strongest to the hand)

## Tech, black or white with light lines
- **ronix** "Ronix, Blade Courier". WIND, level 4, 1900 / 800, melee, small, 1.8 m. A white android runner on curved blade feet, long smooth shells on the limbs, a closed visor, a short jacket-like
  collar, two fold-out arm blades, lines of ice blue. Attack: skates in an arc, two cuts. Defend: crossed blades, a hexagon of light. (the rival's strongest cannot attack next turn)
- **bulwarq** "Bulwarq, Gate Sentry". EARTH, level 3, 900 / 2100, ranged, small, 1.5 m. A black four-legged guard machine, low and wide, two big curved shield shells that hinge like a beetle's, one
  large round amber eye between them. Attack: opens, the eye fires. Defend: closes to a smooth dome. (when turned over: burns the rival)

## Sports, orange
- **volleira** "Volleira, Queen of the Long Rally". WIND, level 4, 1800 / 1200, ranged, small, 2.0 m. A tall volleyball captain in an orange and white full-body kit with knee guards, long sleeves, a crane-shaped mask
  with a crest of layered feathers, number 1. Not strikara: slim, airborne, light. Attack: run-up, high jump, the smash comes down like a comet. Defend: a two-armed dig on one knee. (burns the rival when it wins a battle)

## Myth, gold
- **hoplyon** "Hoplyon, Shield of the Temple". LIGHT, level 4, 1700 / 1700, melee, small, 1.9 m. A hoplite of the temple guard: lion-faced helmet with a mane of gold locks, round shield with a sun, short spear, white and
  gold cloak over one shoulder. Not heliandros: heavier, calmer, the lion everywhere. Attack: shield strike, then the spear. Defend: kneels behind the shield, a lion of light roars. (your others get stronger)
- **sphyrra** "Sphyrra, Keeper of the Riddle". EARTH, level 3, 1000 / 2000, ranged, small, 1.4 m. A lying sphinx of honey marble and gold with a smooth mask, folded wings, a striped head cloth, a floating
  tablet of three signs. Attack: the signs burn and fly. Defend: folds the wings over herself, becomes a statue. (when turned over: draws a card)

## Undead, jade
- **knellis** "Knellis, Bell Mourner". DARK, level 4, 1800 / 1100, melee, small, 1.9 m. A tall veiled mourner in layered jade cloth, only two lights behind the veil, a bronze grave bell on a long chain swung
  like a flail. Attack: the bell circles, strikes, rings a wave. Defend: holds the bell in front, a ring of sound. (when it falls: all rival monsters get weaker)
- **ossuard** "Ossuard, Wall of the Fallen". EARTH, level 3, 800 / 2100, melee, small, 1.7 m. A kneeling knight of bone and corroded jade plate behind a tower shield made of a tomb door with reliefs, a broken
  sword, a tattered banner on the back. Attack: thrusts the door forward. Defend: the door grows a second one of light. (when it falls: a small fallen monster comes back)

## Garden, leaf green
- **thornwick** "Thornwick, Fencer of the Hedgerow". EARTH, level 4, 1800 / 1300, melee, small, 1.85 m. A slender man in a coat of overlapping green leaves, the head a closed flower bud with a slit of light, a round
  collar of petals, a long thorn as a rapier, a buckler of woven branches. Not rosabriar: no rose, no cape, lighter, bowing. Attack: a bow, then a long lunge; blossoms fly. Defend: a hedge grows. (you gain life when it wins)

## Dino, chestnut brown
- **karnoth** "Karnoth, Bone-Mask Hunter". EARTH, level 4, 1900 / 1000, melee, small, 1.95 m. A human hunter of the red hills: layered brown leather and hide armour from neck to feet, a raptor skull as a closed mask
  with light in it, feather collar, a curved claw as long as an arm on a spear. Not tarrok: lean, crouching, fast. Attack: runs low, leaps, strikes down. Defend: crossed spear and forearm shell. (burns the rival when it hurts)
- **stegorin** "Stegorin, Ridge Warden". EARTH, level 3, 1200 / 2000, melee, small, 1.5 m. A young stegosaur with two rows of tall round plates, painted with turquoise and cream signs, spiked tail with rounded ends,
  woven saddle cloth. Attack: turns, the tail sweeps. Defend: lowers itself, the plates light up in a row. (when turned over: all rival monsters get weaker)

## Shadow, midnight indigo
- **hayabane** "Hayabane, Falcon Courier". WIND, level 4, 1900 / 900, melee, small, 1.8 m. A ninja in smooth indigo armour cloth, a falcon mask, a very long scarf that splits into two feather-shaped wings, two short
  curved blades, vermilion cords. Attack: vanishes, dives from above, both blades. Defend: the scarf wraps round, feathers scatter. (its attack goes through defenders)
- **chochinra** "Chochinra, Lantern Wraith". FIRE, level 3, 1100 / 1900, ranged, small, 1.5 m. An old paper lantern that woke: tall ribbed indigo paper body with a torn mouth of warm light, one narrow painted eye, long
  smoke-like cloth below, small lanterns circling. Serious and uncanny, not funny. Attack: opens the mouth, a tongue of fire. Defend: folds flat, the light goes out. (when turned over: the rival loses a card)

## Candy, pastel pink
- **sorbelle** "Sorbelle, Frost Duellist". WATER, level 4, 1800 / 1100, melee, small, 1.8 m. A fencer in a pink coat that falls in swirls like soft ice, a closed visor of clear frozen sugar, two long waffle-cone daggers
  with cream-white blades, a cold mist at her feet. Attack: spins, both blades, snow. Defend: a shell of ice sugar. (the rival's strongest cannot attack next turn)
- **nougarde** "Nougarde, Vault Sentinel". EARTH, level 3, 1000 / 2000, melee, small, 1.7 m. A broad guard in smooth plates of pink-glazed chocolate with white nougat between, a full helmet, a tower shield like a wrapped caramel in
  gold foil, a mace of sugar crystal. Attack: shield bash, mace. Defend: the gold foil unfolds round him. (survives one lost battle each turn)

## Clockwork, polished copper
- **fusilex** "Fusilex, Tin Musketeer". FIRE, level 4, 1800 / 1200, ranged, small, 1.85 m. A wind-up soldier in a long copper coat of few big plates, a tall shako with a plume of wire, a smooth face mask with a moustache engraved, a long
  rifle with a coiled spring, a key slowly turning in the back. Attack: winds, aims, fires a glowing cog. Defend: the coat plates close. (burns the rival when summoned)
- **pendulux** "Pendulux, Keeper of the Hour". LIGHT, level 3, 900 / 2100, melee, small, 1.7 m. A guardian shaped like a grandfather clock that stands up: a tall narrow helmet, a pendulum swinging behind glass in the chest, a round clock face as
  shield, the hands are its short swords. Attack: both hands strike twelve. Defend: the clock face grows, the hands stop. (when turned over: the rival's strongest cannot attack)

## Arcade, bright cyan
- **parryx** "Parryx, Versus Champion". LIGHT, level 4, 1900 / 900, melee, small, 1.85 m. A hero of a fighting game made real: open long jacket over armour, wrapped forearms, a headband with long tails, a closed visor with a bar of light,
  soft block edges only at hem and hands. Attack: a three-hit combo, the last one flashes. Defend: a parry, a ring of blue squares. (draws a card when it wins)
- **galaxira** "Galaxira, Scroll-Shooter Pilot". WIND, level 4, 1700 / 1300, ranged, small, 1.8 m. A pilot in a cyan and white flight suit, a full helmet with a gold visor, a pack with two short wings and round engines, two arm cannons.
  Hovers a little above the card. Attack: a volley of bright shots in a pattern. Defend: a ring of four small satellites. (clears a card behind the rival's monsters)
- **cabinox** "Cabinox, Coin-Op Guardian". THUNDER, level 3, 1000 / 2000, melee, small, 1.7 m. An arcade cabinet that became a knight: the cabinet's curve is its chest and shoulders, the screen its face with two eyes of light, joystick mace, a coin as
  large as a shield. Few big rounded forms. Attack: coin throw, then the mace. Defend: rolls down a shutter with lights. (when turned over: burns the rival)

# Sixth wave: the fused ones, one for each deck

Two monsters of the player go up in light, the lights meet and fall together, and out of them steps ONE new monster (the rule: their levels add up to its own).
These thirteen are the highlight of every duel, so they are the best models of the game: the largest silhouettes, the calmest big forms, the finest detail.
Each joins two of its own deck in one body, so that a player sees at once "those two became this": the brief names both. Not a pile of parts: a new, proud, single
idea. Level 7 or 8, role='fusion' (it then waits beside the deck, never in it). Heights 3.2 to 4 m; still at most 120,000 triangles and about 2 MB for the web.
Every one carries a **ring or halo of gold light broken into two halves** somewhere in its design (behind the head, round a weapon, on the chest): the sign of the fused.
Clips as always; `summon` (1.8 to 2.2 s) begins curled round that ring of light and opens into the full pose.

- **ashkarion** "Ashkarion, Dragon Knight Ascendant". Dragon, FIRE, level 8, 3100 / 2400, melee, 3.8 m. Dravenna's knight and Cindermaw's fire: a winged knight in crimson scale plate riding nobody, for the dragon is his
  own armour: its closed jaws are the helmet, its wings his cape, its tail his balance, a greatsword of cooled lava with a glowing core. Attack: wings beat once, dives, one cut. (destroys the rival's strongest with 2400 ATK or less when it comes)
- **arcanthe** "Arcanthe, Mistress of Both Moons". Magician, DARK, level 8, 2700 / 2700, ranged, 3.6 m. Kaleida and Vesper: a tall mage in a wide violet robe that is night on one side and day on the other, a mask split in black and white, two crescents
  orbiting as blades, long sleeves like wings. Attack: the crescents close to a full moon that strikes. (draws two cards when it comes)
- **tidewrath** "Tidewrath, Admiral of the Drowned Fleet". Fish, WATER, level 8, 3000 / 2300, melee, 3.8 m. Maridelle and Maelstra: the captain risen out of the sea-serpent, whose coiled body carries the coat like a ship's hull, a sail of fins behind,
  anchor and sabre. Attack: the serpent throws forward, the anchor falls. (returns the rival's strongest to the hand when it comes)
- **omnistar** "Monadron, the Unnumbered". Tech, LIGHT, level 7, 3000 / 2500, ranged, 3.9 m. Kaizuro and Fornax-07: a tall white guardian machine with a samurai's silhouette, few long shells, black joints, two shoulder shields, a lance that opens to a cannon, ice-blue lines.
  Attack: the lance unfolds, one straight beam. (clears a card behind the rival's monsters when it comes)
- **grandslam** "Grandslam, Captain of Champions". Sports, THUNDER, level 8, 3100 / 2000, melee, 3.6 m. Strikara and Gridrhino: a giant captain in orange and white full armour like a tournament knight of all games, horned helmet, one huge gauntlet, a cape like a pennant, a ball of
  lightning. Attack: throws the ball up and strikes it with the gauntlet. (its attacks go through defenders)
- **heliantheon** "Heliantheon, Gate of the Sun". Myth, LIGHT, level 8, 2600 / 3200, melee, 4 m. Heliandros and Gorrath: a temple guardian of gold and honey marble, broad bull shoulders, a sun gate as a shield as tall as itself, calm mask with a crown of rays. Attack: opens the gate,
  the sun comes through. (your other monsters are stronger)
- **necrolance** "Necrolance, King of the Pale Riders". Undead, DARK, level 8, 2700 / 2300, melee, 3.7 m. Hollowmere and Mammorth: the king on a mammoth of bone and jade armour, the two grown together below the cloak; a long lance of green fire. Attack: a charge, the lance lowers.
  (a small fallen monster comes back at the beginning of every turn)
- **verdantis** "Verdantis, Verdict of the Old Forest". Garden, EARTH, level 7, 2900 / 2800, ranged, 3.9 m. Rosabriar and Sylvagrand: a queen in armour of leaves and polished bark, antlers in blossom, a train of living roots, a bow grown from one branch, closed mask of a bud.
  Attack: draws the bow, an arrow of light blossoms where it hits. (you gain 1000 life when she comes)
- **karnarok** "Karnarok, Wrath of the First Age". Dino, EARTH, level 7, 3200 / 1800, melee, 3.6 m. Tarrok and Spinarok: a huge upright saurian warlord, chestnut hide with turquoise paint, sail on the back, bone armour, a stone axe of two halves
  bound in gold. Attack: roars, the axe comes down with the whole body. (gains ATK when it wins)
- **shikigon** "Shikigon, Night of a Hundred Faces". Shadow, DARK, level 8, 2900 / 2200, melee, 3.5 m. Shizuren and Onibara: a tall lord in smooth indigo lacquer, two arms holding blades, two arms of smoke behind him, a hall of masks circling, only one of them awake.
  Attack: vanishes, all masks laugh, both blades cross. (your rival loses a card when it comes)
- **confectra** "Confectra, Empress of the Last Course". Candy, WATER, level 7, 2900 / 2500, ranged, 3.7 m. Macarella and Marchipane: an empress whose gown is a palace of pink glaze and sugar glass with lit windows, a tall crown of spun sugar over a smooth mask, a sceptre like a
  frozen fountain. Attack: raises the sceptre, a wave of sugar glass. (all rival monsters lose 500 ATK when she comes)
- **chronomarch** "Chronomarch, the Engine That Thinks". Clockwork, LIGHT, level 7, 3000 / 2600, melee, 3.9 m. Gyrelle and Boilerheart: a marshal of bright copper with a great open clockwork as a halo behind him, a furnace heart behind glass, one hammer arm, one arm with a
  baton that is a clock hand. Attack: the halo turns once, the hammer falls on the stroke. (the rival's strongest cannot attack next turn, when it comes)
- **ultimax** "Duarchon, the Last Throne". Arcade, THUNDER, level 8, 3000 / 2300, ranged, 3.7 m. Glitchara and Hiscorion: the last boss as a hero: long coat of cyan light panels over dark armour, a visor with two eyes of pixels, six floating cubes that form wings, then a cannon, then a blade.
  Attack: the cubes form a cannon, one wide beam. (burns the rival when it comes)

# Seventh wave: one more for every deck, so that no card is held more than three times

As in 2009 a deck may hold three copies of a card. With one more monster (Fish, Sports and Candy: two) every deck keeps to that. Everything said for the fifth wave holds
here too: these are the cards a player sees most often, they must be as good as the aces. Look at the `_art.png` of the whole deck and at the fused ones first: the bar
has risen. The new silhouette must differ from every monster of the deck. Adults of 7 to 8 heads, faces closed by mask or helmet, a real person's posture; smooth, calm, round big
forms, fine detail on them; no large plain area, nothing raw. All designs, names and texts stay our own. The effect (last words) should show in the picture and in the attack.

## Dragon, crimson red
- **oriflam** "Oriflam, Banner Wyvern". FIRE, level 4, 1600 / 1400, melee, small, 1.8 m. A slender young wyvern standing upright on two legs, proud like a herald; its wing skins are red and gold banners with long
  swallow tails that stream even without wind, a crest like a plume, a gold collar with a seal. Attack: one beat unrolls the banners, it dives in a red spiral. Defend: wraps itself in the banners. (draws a card when summoned)

## Magician, violet
- **candelorn** "Candelorn, Keeper of the Last Candle". FIRE, level 4, 1700 / 1500, ranged, small, 1.95 m. A tall mage in a heavy violet coat with a cape of poured wax that runs over the shoulders in smooth drops and folds; in the high
  collar no face, only a calm candle flame; a staff that is a candelabrum of five arms. Attack: the five flames leave the staff one after the other. Defend: the wax rises and closes like a bell. (draws a card when it falls)

## Fish, ocean blue
- **pagurix** "Pagurix, Wreck Hermit". WATER, level 3, 900 / 2100, melee, small, 1.5 m. A hermit crab whose house is the carved stern of an old ship: lit windows, a lantern, a little balcony, shells and rope; one great smooth
  claw as a door, one small one. Attack: runs sideways, the great claw comes down like a hammer. Defend: draws back, the claw shuts, the windows go dark one by one. (when turned over: draws a card)
- **cyanelle** "Cyanelle, Veil of the Current". WATER, level 4, 1600 / 1500, ranged, small, 1.9 m. A dancer of the deep: a glassy bell of a jellyfish as hat and mask in one, with lights inside, blue plate on the body, a coat of long
  veils and tentacles in layers that float as if under water. Attack: turns, the veils whip and leave a ring of light. Defend: the bell widens to a dome. (you gain life when summoned)

## Tech, black or white with light lines
- **falkrin** "Falkrin, Drone Falconer". WIND, level 4, 1700 / 1300, ranged, small, 1.9 m. A black android in a long smooth split coat, white collar shell, a closed helmet with one line of light; on the raised forearm sits a white falcon
  machine of few curved shells. Attack: throws the arm, the falcon goes out, strikes and returns. Defend: the falcon spreads its wings into a wall of light. (burns the rival when it hurts)

## Sports, orange
- **halcyra** "Halcyra, Rink Duellist". WATER, level 4, 1700 / 1300, melee, small, 1.85 m. A figure skater in orange and white full-body armour cloth with crystals along the seams, a half skirt of layered blades like ice, a kingfisher mask with
  a long smooth crest, skates of clear ice. Attack: glides in a curve, a triple turn, the blade draws a line of ice. Defend: a spin, ice rises round her. (draws a card when it wins)
- **grappolin** "Grappolin, Masked Baron of the Ring". EARTH, level 3, 1200 / 2000, melee, small, 1.9 m. A mighty wrestler, all covered: laced full mask with a badger's stripes, padded armour in orange, white and black, a short heavy cape with fur collar, a
  champion's belt as large as a shield, taped forearms. Attack: charge, both arms, throws himself. Defend: arms crossed behind the belt, ropes of light spring up. (when turned over: the rival's strongest cannot attack)

## Myth, gold
- **petasyr** "Petasyr, Runner of the Four Winds". WIND, level 4, 1700 / 1200, melee, small, 1.85 m. A messenger of the temples: broad round traveller's helmet with two small wings, smooth closed mask, short cloak that lifts in the wind, white and gold armour
  light enough to run in, winged greaves, a staff with a ribbon that never touches the ground. Attack: runs on the air, three steps, strikes in passing. Defend: whirls the staff to a disc of wind. (draws a card when summoned)

## Undead, jade
- **cairnhound** "Cairnhound, Warden of the Barrow". DARK, level 4, 1800 / 1000, melee, small, 1.5 m at the shoulder. A great lean hound under old jade armour plates grown over with moss, a helmet with a closed snout, a jade fire behind the ribs, a chain with a
  grave lamp at the neck, a mane like smoke cloth. Not skullip: tall, noble, armoured. Attack: a long leap, the fire pours out of the helmet. Defend: digs in, standing stones rise. (when it falls: the rival loses a card)

## Garden, leaf green
- **nymphaedra** "Nymphaedra, Lotus Warden". WATER, level 3, 1000 / 2100, melee, small, 1.9 m. A guard of the ponds in smooth green plate like leaves, a helmet of a closed lotus bud with a gold slit, a skirt of white-green petals, a lily pad as large as herself as
  shield, a spear with a bud of light; stands on a floating pad. Attack: the bud opens, the spear thrusts. Defend: the pad turns up, drops of water run off. (when turned over: you gain 1000 life)

## Dino, chestnut brown
- **cornuphon** "Cornuphon, Horn of the Herd". WIND, level 4, 1700 / 1400, ranged, small, 2.0 m. An upright crested dinosaur whose long hollow crest is a war horn bound with turquoise and gold, a woven mantle, painted signs on a smooth hide, big calm
  body, small clever hands with a drum. Attack: breathes in, the horn sounds, rings of dust and sound roll out. Defend: the sound stands round it like a wall. (your others get stronger)

## Shadow, midnight indigo
- **kasaguro** "Kasaguro, Blade in the Rain". WATER, level 4, 1800 / 1000, melee, small, 1.9 m. A wandering swordsman under a wide lacquered straw hat that hides everything but two eyes of light, a cape of indigo reeds in layers, an oiled-paper umbrella in one hand, a
  long blade hidden in its handle, vermilion cord. Rain falls only around him. Attack: closes the umbrella, one draw, one cut, the rain stops for a moment. Defend: opens the umbrella. (when turned over: burns the rival)

## Candy, pastel pink
- **licorath** "Licorath, Ribbon Rake". DARK, level 4, 1700 / 1300, melee, small, 1.85 m. A lean duellist wound in smooth black and pink liquorice ribbons that form coat, sash and high boots, a wide hat of a coiled ribbon, closed mask, a whip-blade of
  twisted liquorice. Attack: the ribbon lashes in a figure of eight. Defend: the ribbons wind to a cocoon. (gains ATK when it wins)
- **bonbaron** "Bonbaron, Lord of the Gilded Box". EARTH, level 6, 2300 / 1900, melee, medium, 2.8 m. A stately baron in armour of dark glazed chocolate with pink icing ornaments, a cape of pleated gold foil and pink paper, a crown-like hat shaped as a praline, a
  closed mask with a curled moustache, a cane with a ruby drop. Attack: the cane draws a box of light round the enemy, he snaps his fingers, it bursts. Defend: the foil folds round him. (destroys a rival monster with 1600 ATK or less when summoned)

## Clockwork, polished copper
- **carillette** "Carillette, Music-Box Dancer". LIGHT, level 4, 1700 / 1300, melee, small, 1.85 m. A clockwork dancer on a round music-box plate: a skirt of overlapping copper leaves cut like cogs, slim jointed limbs in polished copper and ivory enamel, a smooth porcelain
  mask, a comb of steel tongues as a fan in each hand, a key turning in the back. Attack: a pirouette, the fans cut, notes of light fly. Defend: the lid of the box closes round her. (your others get stronger)

## Arcade, bright cyan
- **tiltaron** "Tiltaron, Silver-Ball Knight". THUNDER, level 4, 1800 / 1100, melee, small, 1.9 m. A knight from a pinball table: cyan and white armour with round bumpers that light up as shoulders and knees, a helmet with a score window as visor, two flippers as short blades, a
  great chrome ball that rolls round him. Attack: flips the ball up and strikes it with both blades, it bounces twice. Defend: bumpers light up in a ring. (burns the rival when it wins a battle)

## Delivery

1. Work on one monster at a time, start to finish, in rounds: silhouette, head, layers, colour, animation, effects, card art.
2. Push the script `blender/monsters/<slug>.py` early and often. It is small.
3. Commit `assets/monsters/<slug>/` **once**, when the monster is finished with its six battle strips: run the full build without
   flags, `node tools/web.mjs <slug>`, then the strips, then look at all of it, then commit. The `.blend` file is ignored on purpose; the
   script makes it again in a minute. Do not add `<slug>_card.webp`, `index.json` or any other file.
4. `git pull --rebase origin <branch>` before each push. Never force-push. Open no pull request. No model names in commits.
5. A push that fails with "fetch first", "non-fast-forward" or "cannot lock ref ... expected ..." only met another artist: pull and
   push again, never forced. If a commit or push is refused for any other reason (permission, policy, secrets, file size), stop there,
   leave the files in place and report it.

# Eighth wave: the plainest ones, made again

Beside the newest monsters (`candelorn`, `kasaguro`, `carillette`, `bonbaron`, `cornuphon`, `oriflam`, `tidewrath`) sixteen older ones look bare or like toys. Each is
**made again from nothing under its old name**: slug, name, deck, attribute, level, ATK / DEF, range and card effect stay as they are in `<slug>.json`; the figure, the four
clips, the effects and the card art are new. Write a new `blender/monsters/<slug>.py` with the newest kit, do not patch the old one.

What all sixteen need: a silhouette that can be told from far away; **three sizes of detail** (big calm forms, then trims, straps, engraved lines and layered plates, then a few
tiny things that reward a second look); hair, fur, feathers and cloth in many fine strands or layers; smooth round surfaces with clean gleams, no faceted edges; faces covered or
stern, never cute; one clever idea in the attack that nobody else has. Serious and noble, as on a boss card, even when it is small.

- **pyrelle** (Magician, violet). No longer a child: a grown fire mage, 1.8 m, in a long violet robe whose hem burns away into embers, a tall bent witch's hat with a brim of layered cloth, gold buckles and a veil of smoke before
  the face with two orange eyes, long braids of real fire, an open book of burning pages circling her on a gold chain. Attack: tears a page out, it folds itself into a bird of fire that dives. Defend: the pages close into a wall round her.
- **sigrune** (Magician, violet). The fencer: long split coat with an embroidered lining, layered half cape, a fencing mask of fine gold mesh in the form of a crescent, high collar, braided cord, tall gloves, a rapier whose guard is a ring of turning runes. Attack: writes one rune
  in the air with the point, steps through it, thrusts three times at once. Defend: a circle of runes parries by itself.
- **quarrix** (Dragon, crimson). A young stone drake, low and heavy, 1.6 m: overlapping wine-red slate plates with gold veins, the back broken open like a geode with a great crown of clear violet crystals lit from inside, a jaw like an anvil, thick claws, stern narrow eyes.
  Attack: strikes the ground, a row of crystals runs to the enemy and bursts under it. Defend: rolls in, the geode closes to a sphere.
- **frostvane** (Dragon, crimson). A noble ice wyvern, 2.8 m: ruby-glass wings with silver ribs and frost patterns, a long neck with a mane of fine icicles, silver mask and horns swept back like a comb, breast plates in many layers, tail with a fan of blades. Attack: one beat of the wings,
  a storm of ruby splinters that hangs in the air, then all fly at once. Defend: wraps itself in the wings, which freeze to a shield.
- **nerivane** (Fish, blue). A knight whose cloak is a living manta ray: the ray lies over head and shoulders as hood and cape, white below with patterns, a glowing slit for eyes, fine scale armour, belts of pearl, a long spiral lance of narwhal horn. Attack: the ray spreads, he glides on it low
  over the ground, lance first, a wave behind him. Defend: the ray folds round him like a shell.
- **abyssel** (Fish, blue). A deep-sea leviathan eel, 2.0 m coiled: translucent fins with rays along the whole back, rows of lamps under dark glassy skin, plates of old bronze with a sunken crown, a jaw of clear needles, long whiskers with lights. Attack: all lights go out, then the beam. Defend: the
  coils close, the lamps shine as eyes to frighten.
- **apix** (Tech, black with green light). A hornet machine as a royal courier, 1.5 m, hovers: body in black lacquer plates with fine light lines, wasp waist, four glass wings with circuit veins, a visor head with folded antennae, a stinger that is a rail gun, six jointed legs that carry a glowing message
  case. Attack: draws a hexagon of light, shoots through it, the shot splits into six. Defend: hexagons join to a wall.
- **bulwarq** (Tech, black with orange light). A gate that walks, 2.0 m: a crouching guardian with two huge curved door-shields on its arms that shut before it, a low head between the shoulders with one round lens, stacked armour, hydraulic legs, warning lines in light. Attack: the doors open, a round
  cannon charges in rings, one heavy shot. Defend: the doors slam, bolts turn, a lock of light appears.
- **arachnode** (Tech, black with red light). A walking siege spider, 2.6 m: eight long polished legs with several joints, a round body with a sleek hood and a cluster of red lenses, a long twin rail along the back that unfolds, cables, vents, fine panel lines. Attack: anchors all legs, the rail unfolds
  over the head, lenses gather their lines on one point, the shot. Defend: crosses the front legs, spins a net of light.
- **voltlynx** (Tech, white with yellow light). A noble machine cat, 1.5 m at the shoulder: long legs, muscles as smooth white shells over a dark frame, a mane of thin light fibres, high tufted ears, a collar of coils, a long tail that ends in three conductors. Attack: becomes a streak that runs in a zigzag, three
  claw strokes of lightning. Defend: stands proud, a cage of arcs.
- **pollenna** (Garden, green). No longer a child: the lady of the dandelion clocks, 1.8 m, floats: a tall slim fairy in a gown of many long leaves and seed silk, a hat of an open yellow bloom, a leaf mask, wings of seed parachutes in several rows, a sceptre with a whole dandelion clock. Attack: blows across the
  sceptre, a hundred seeds circle the enemy and burst in gold. Defend: the clock grows round her into a globe.
- **sylvagrand** (Garden, green, boss). The oldest tree of the forest, 4.0 m: a broad giant of twisted roots and smooth bark in layers, moss like fur, a crown of branches with hundreds of small leaves and hanging blossoms, a long beard of wisteria in strands, a stern carved face with green light in the eyes, a hollow in the chest with a
  shining heart, small lanterns and birds in the branches, one arm an oak trunk, one of woven vines. Attack: drives the arm into the ground, roots come up round the enemy, close, and bloom. Defend: roots rise as a wall with leaves.
- **hayabane** (Shadow, indigo). A falcon knight of the night, 1.9 m: layered lacquer armour, a falcon helmet with a hooked beak and gold eyes, wings of steel feathers in three rows on the arms, a long split scarf, feather skirt, claw boots. Attack: springs out of the picture, falls as a falcon shape of dark light, both wings cut
  crosswise. Defend: the wings close before him like two shields.
- **inkit** (Shadow, indigo). A great cat painted with a brush, 1.5 m at the shoulder: a body of black-blue ink that ends in brush strokes and drips, a white lacquered fox-like mask with vermilion lines, a rope collar with paper charms, two tails like wet brushes, claws of ink. Attack: runs, becomes one long brush stroke, the
  stroke cuts, the ink falls as rain. Defend: flattens itself into an ink circle standing in the air.
- **tickit** (Clockwork, copper). A raven of the clockmakers, 1.6 m: feathers of thin copper and black enamel in many layers, an open chest with a working movement behind glass, a monocle with several lenses, a crown of clock hands, a chain with a pocket watch, talons with rings. Attack: throws the wings open, clock hands
  fly out of them like darts, stand still in the air for one tick, then strike. Defend: the wings close, a clock face turns before them.
- **galaxira** (Arcade, cyan). An ace pilot in a flying armour, 2.0 m: a slim suit with layered plates, a helmet with a wide gold visor and fins, a long jacket collar and short coat tails, a back pack with four wing blades and round engines, two arm cannons, small option drones beside her. Attack: three drones join, a wall of bright round
  bullets in a pattern, then one wide beam. Defend: a round barrier of cells, one flickers out.

Height, pose and details may change when that looks better; keep the main colour of the deck. The delivery is as in the seventh wave.

# Ninth wave: what the reviewers found, deck by deck

Reviewers looked at every monster on the real table. The rules of the eighth wave hold (slug, deck, attribute, level, ATK / DEF, range and card effect stay; the shown name too, see the json). Three things are said to all:
**the rank must be seen** (a boss is the tallest and heaviest of its deck, a small one small), **no smoke, dust or foam as solid balls** (use thin layered sheets, rings or sparks with `m.fx`), **look at the web model**
(`_web.glb`), not only at the full one: hands, arms and thin cloth must survive the reduction.

## Tech becomes one family
From now on every Tech monster is **black**: smooth lacquer shells from deep graphite to black over a dark steel frame, thin clean lines of light. The colour of the light is its own (as it is now), a second small accent of polished silver is allowed, white
shells are not. On the pale grey floor of the Tech ground the white ones vanish. Forms, clips and effects of the good ones stay; only their materials change, and what is named here.
- **voltlynx**: shells black, lines and mane yellow. Nothing else.
- **ignis07**: shells black, orange light; one clear face: a single broad visor slit, everything round it calmer; a third fewer small parts on the chest; the dust at its feet no solid balls.
- **kaizuro**: shells black, blue light, cords of silver; a mask of its own (Maridelle and Monadron wear the same one now): a half mask of a grinning iron guardian with one single horizontal line of light for the eyes.
- **tyrannode**: shells black, its light stays; 20 % taller, the head carried high, so that it is the giant of the deck; `reach` in its entry so that it stops in front of a wide shield (its body is 6 m long).
- **ronix**: made again from nothing. A courier who runs along walls: a tall lean runner's figure, 2.0 m, long blade legs bent back like a cheetah's, black shells drawn like a racing suit, a helmet that runs out into a long swept fin, a short stiff cape of light strips, two long
  curved blades that fold out of the forearms, ice-blue light. Attack: runs a half circle so fast that three after-images stay behind, all four cut at once. Defend: skids to a stop, the after-images overlap to a wall.
- **omnistar** (fused, the show piece): made again from nothing. The story calls him one who was never given a number: he must resemble nothing else in the deck, no hat, no samurai. Idea: a machine angel, 4.6 m, black shells with silver edges, no face but a smooth black oval with a ring of
  light turning before it, six long wing blades that float free behind the shoulders without touching him, a slim waist, a core like a small sun under glass in the chest, long robes of light strips. Attack: the six blades leave their places, stand in a star before him, a beam runs through their
  middle. Defend: the blades close round him like a bud. His body moves with every one of these.

## Fish
- **thalgrim**: repair. In the game model the arms are torn, flat planks with slits: give skin more triangles than the effects, thicken the sleeves, look at `_web.glb` from all sides. The cannon smoke is two white balloons that hide his face: make it thin sheets that drift away. He is the biggest of his deck.
