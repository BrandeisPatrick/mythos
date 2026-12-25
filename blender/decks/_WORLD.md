# The world of the new decks

One line of thought for each deck, from its monsters to its place, its graveyard, its cards and the way it plays. The names below are final (our own, used by the game's texts and by the pictures). `key` is the name of the deck in every file (lower case in file names).

| key | Main colour, text on it | Place | Graveyard | Power (`way`) | Signature card (`sign`) |
| --- | --- | --- | --- | --- | --- |
| Pixel | `#35d0f2`, dark | Last Level (is there: `arcade`) | is there: `arcade` | Twice Risen (as Arcade) | One More Life (as Arcade) |
| Topology | `#b7a4f7`, dark | **The Endless Loop**: a white hall without a corner; a giant ribbon with one side runs round the table and through itself, pale violet sky | a trefoil knot whose middle is the mouth | **Unbroken Line**: monsters standing right beside each other make each other stronger | **Inside Out**: the rival's monsters swap ATK and DEF this turn, as if turned inside out |
| Trooper | `#6b7230`, white | **Landing Zone Nine**: scorched plain, opened drop capsules, banners, walkers far away in amber dust | a sunk drop capsule, its hatch is the mouth | **Never Alone**: one falls, the next drops in from the sky | **Fire from Orbit**: one of your own marks the target and is lost, the two strongest rivals go with it |
| Bird | `#a9dcf7`, dark | **The Cloud Eyrie**: a nest as wide as an arena on a needle of rock above the clouds, other needles around | a nest of twigs, the mouth between three speckled eggs | **Above the Storm**: small birds may fly past every monster and strike for half | **Feather Storm**: wingbeats throw all rival monsters into defence |
| Starship | `#dfe6ee`, dark | **Nebula Roads**: the flight deck of a carrier with runway lights, in the middle of an orange and blue nebula | an engine ring lying flat, its blue fire is the mouth | **Full Broadside**: who does not attack fires at the rival when the turn ends | **Shields Up**: until your next turn none of your monsters can be destroyed |
| Racer | `#c6e61e`, dark | **Midnight Circuit**: a street circuit at night, kerbs, stands, tyre walls, a big start light | a tyre lying in a pit box, the mouth is its middle | First Blood (is there) | Overtake (is there) |
| Puppy | `#f3d3a0`, dark | **Backyard Kingdom**: a sunny garden, a dog house as big as a castle, picket fence, a tree with a swing, balls | a dug hole beside a bone and a small shovel | **Come Along**: call one small dog, and a friend runs along from the deck | **Fetch!**: they run and bring cards back, more the more of them you have |
| Egypt | `#2a3cae`, white | **House of Two Suns**: a hall of painted columns, roof open to the sun, sand drifting in, a sun boat | a shaft with a golden mask on its rim | **Sleeper's Curse**: who beats one of them pays with life | **The Weighing**: a scale; the strongest monster of each side falls |
| Norse | `#6f8798`, white | **The Last Hall**: a frozen fjord, a long hall of ships' keels, roots of a world tree, northern lights | a ship frozen in, the mouth is a round shield hole in the ice | **Blood of Winter**: the more life you have lost, the stronger they hit | **The Long Winter**: a wave of frost; every monster on the table falls |

## How the pieces are made

- **Place:** `blender/ground.py` (read its head) with `build(G)` in `blender/grounds/<key>.py`; result `assets/grounds/<key>/`. Best examples: `candy.py`, `clockwork.py`. Few big forms, painted detail, calm floor (the monsters and cards must stay the brightest and sharpest things on it), nothing that blinks. Keep `ground.glb` under 1.4 MB.
- **Graveyard:** `blender/grave.py` (read its head), `blender/graves/<key>.py`, result `assets/graves/<key>.glb`. Its glow gets its line in `game/graves.js` by the coordinating session: write a proposal (four colours, one sentence) into your report.
- **Emblem:** one more crest in the family of `blender/ui.py` (`emblems()`), result `assets/ui/emblem_<key>.webp`; render only the new ones and leave the old files alone.
- **Card pictures:** `blender/ART.md`, `art.py`: `field_<key>`, `way_<key>`, `sign_<key>` in `assets/spells/`. Heroes are the monsters of the deck as soon as their files are there (`assets/monsters/<slug>/`, sheet `blender/decks/<key>.md`); until then paint the place and the deed without them, or with a simple stand-in, and swap it at the end.
