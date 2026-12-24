# Pictures for spells, traps and deck powers

`blender/art.py` is the kit: our own monsters, posed from their own animations, on their own battlegrounds, lit like a film, developed with a soft lens glow.
Its three first pictures (`smite`, `equip`, `sign_undead`) show the level to reach or beat.

```
/opt/blender-venv/bin/python blender/art.py <name> draft=1 out=build/art     # 350 x 400, under a minute: judge the composition
/opt/blender-venv/bin/python blender/art.py <name>                           # 700 x 800 -> assets/spells/<name>.webp
```

Blender as a module: `python3.13 -m venv /opt/blender-venv && /opt/blender-venv/bin/pip install bpy==5.3.1 numpy pillow` (take the newest `bpy` that installs if that one does not).
Own pictures go into a file of their own, `blender/art_<group>.py`, which starts with `from art import *` (and `import math`); every picture is one function with `@art`, named like its file.
Improve `art.py` only by adding helpers at the end of a section; other people are using it at the same time.

## Rules

1. The instant just before or at the hit, never the calm before.
2. Someone does it, someone suffers or receives it: what changes in the game must change in the picture.
3. The action runs from corner to corner; no symmetrical front views, except where the scene says so.
4. The deed itself is the light, everything else is darker. Clear light and dark first, colour second. Faces and hands are readable: always a cool or warm lamp from the front side.
5. Go close: the main figure fills about three quarters of the height; one part may be cut by an edge, one part comes towards us.
6. Three layers: something dark and blurred in front, the action, a pale place behind it.
7. One colour family and one accent per picture (the deck's main colour: `DECK` in `viewer/look.js`). Do not make them all orange.
8. The lowest quarter stays quiet: name and effect lie over it. Nothing important in the outer 6 %.
9. Few sparks, thin mist. If the fog makes the picture one flat colour, take half.
10. Test: shrunk to 64 x 73 and in grey one must still see what happens. Next to the others of the deck it must not be mistaken for one of them.

Taste of the owner: serious, clean but detailed, smooth and round, high-end. Everything is original: no scene, symbol or figure from an existing game or card. People are clothed or armoured adults with covered faces.
Look at every draft at full size, compare it with the three first pictures, and redo it until it is at least as good; three to six drafts each are normal. Check for: monsters sinking into or floating over the ground, a stiff idle pose where an attack pose would be better, limbs through bodies, the face in the dark, stray effect meshes, black surfaces.

## Scenes

Monster files: `assets/monsters/<slug>/<slug>.glb` (clips `idle attack defend summon`; times of the hit in the `.json`). Pictures of all monsters: `<slug>_card.webp`.

### Ordinary spells and traps — `art_spells.py`
| file | card and effect | scene |
|---|---|---|
| equip | Oathbound Blade: one monster +700 attack | improve the first version: the raised sword is the light, the oath runs along the blade |
| smite | Star of Ruin: destroys the strongest rival monster | improve the first version: the star an arm's length away, Gorrath's hammer raised in vain, the ground cracking |
| mend | Sacred Spring: +1000 life | cracked Quarrix breaks through the water surface; the cracks close in rose light |
| burn | Rain of Cinders: rival −800 life | Pyrelle conducts from above; burning drops fall towards us, huge in front, tiny behind |
| draw | Vault of Ages: draw two cards | the great vault opens only a slit; Tickit shoots out of the gold light with two cards in his claws |
| revive | Dawn of the Fallen: strongest fallen one returns in defence | Heliandros kneels behind the shield, half still grey stone, half alive; the chips fly towards the sunrise |
| hush | Bell of Silence: the rival cannot attack | Wraithel strikes the great bell; the ring of sound reaches Onibara's club; behind the ring all is grey and still |
| gale | Sundering Gale: destroys the rival's set cards | Zephrax beats his wings; from the floor we see cards torn up, one splits right before us |
| mirror | Vengeful Mirror (trap): the attacker is destroyed | Shizuren lunges at the glass; the magenta reflection is already outside and strikes first |
| pit | Maw of the Deep (trap): a summoned monster is destroyed | a cut through the floor: above, tiny Boundra in the summoning light; below, the enormous mouth |

### Signature spells — `art_signs.py`
| file | card and effect | scene |
|---|---|---|
| sign_dragon | Call of the Elder Wyrm: one more summon | small Dravenna raises the lance; the mountain behind opens one eye |
| sign_magician | Falling Constellation: −500 life per rune | Vesper pulls the staff down; the runes fall like beads from a torn string, the biggest at us |
| sign_fish | Drowning Current: strongest rival monster back to the hand | Maelstra's body is the whirlpool; only Gorrath's horns and hammer still show |
| sign_tech | Core Salvage: a fallen machine makes another stronger | Kaizuro presses the glowing core into the chest; behind, Tyrannode goes dark |
| sign_sports | Call the Champion: a monster changes for a bigger one | Kitsune leaves in shadow and slaps the glove of Uppercroc, who steps into the light, seen from the floor |
| sign_myth | The Seals of Dawn: five lit seals win | Heliandros braced under a hail of arrows; above, five seals in an arc (`assets/cards/seal.glb`), the fifth just catching light |
| sign_undead | Grave Dominion: the strongest fallen one of either side rises | improve the first version: ghosts clearer, faces readable |
| sign_garden | Crimson Harvest: +500 life per monster | Mantissa in mid-turn; the cut petals form a red ring round her |
| sign_dino | Primal Fury: one monster attacks twice | Spinarok's jaws towards us; the first claw mark glows in the rock, the second is under way |
| sign_shadow | Unseen Blade: a small monster is set face down | Inkit slips under a face-down card in the moonlight; only the tail and one eye still show |
| sign_candy | Melting Crown: all rivals −400 | Soufflara pours hot sugar; Solhart's crown and sword bend like wax |
| sign_clockwork | The Stopped Hour: the rival cannot summon | Gyrelle holds the clock hand with both arms; Frostvane stuck halfway out of a summoning circle, sparks hanging in the air |
| sign_arcade | One More Life: one more life, +300 | a cracked, dim Joystrix on her knees; a bright one steps out of her, blocks flying into place |

### Home grounds — `art_fields.py`
`field_<deck>` for all 13 decks, Hallowed Ground: all your monsters +500. One function with a table of thirteen entries: the deck's smallest monster on its home ground, brave; the shadow it throws (or the shape in the light behind it) is that of the boss. Each with its own camera, light and weather, so that the places are told apart at once.

### Deck powers — `art_ways.py`
`way_<deck>`. The deck's emblem is there as a heavy medal (`medal()`), and the power acts on it. The medal is always clearly seen, about a third to half of the width, but never alone in the middle of nothing.
| file | card and effect | scene |
|---|---|---|
| way_dragon | Wyrmblood: bosses cost one tribute | Cindermaw's claw closes round the medal, one single flame before it |
| way_magician | Arcane Rite: +100 per spell | Pyrelle writes in the air; more and more runes circle the medal |
| way_fish | Endless Tide: a fallen one is replaced | a wave breaks over it; Razorfin falls back, Corallance already rides out |
| way_tech | Iron Ascent: +300 every turn | the medal is the reactor in Ignis-07's chest, armour growing outwards in three steps |
| way_sports | Fresh Legs: attack, then change places | Boundra jumps out on the left in shadow, Strikara in on the right in light |
| way_myth | Unbroken Wall: +1000 in defence | the medal sits on Gorrath's shield; fire splits to both sides of it |
| way_undead | Restless Dead: small ones come back | the medal is a sunken gravestone; Skullip digs himself out beneath it |
| way_garden | Blood Thorns: life from the rival | thorns grip the medal; red light runs along them into one opening flower |
| way_dino | Trample: +200, through defenders | Tricerion's foot stamps the medal into the ground, splinters of a shield flying at us |
| way_shadow | Veiled Blade: turning up destroys one | Corvaine's fan covers half the medal; behind it one glint and two eyes |
| way_candy | Honeyed Chains: attackers −400 | Clobberack's bat sticks to the medal, long golden threads as he pulls |
| way_clockwork | Gathering Hour: +600 for those who wait | the medal is a flywheel; Pistonne crouches behind it, spring pressed tight, the hand just before twelve |
| way_arcade | Defy Death: two lives each | the medal has burst into blocks; Blockard sets the last one back, one heart dark, one bright |
