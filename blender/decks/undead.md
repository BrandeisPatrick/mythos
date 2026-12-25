# Undead: the necromancers and those they call

**One idea:** a gothic academy whose staff raises the dead, politely. Eight necromancers and one duet, each with one instrument as large as themselves; four servants who climb out of a hand's breadth of ground.
Deadpan and elegant: high collars, pleats, chalk stripes, lace, iron gates, stained glass. The mood is black and white with one cold colour; every person, mark and thing is our own design.

| | |
| --- | --- |
| Building rule | A dark, calm body; a **white collar** (ruff, lace, paper) that frames the head from above; one **instrument** or one great shape that makes the outline. Everything else is painted |
| Materials | matt black **cloth**, clean ivory **bone** (also paper, wax, gravestone), and **light** (glass, flame, eyes). The boss adds iron |
| Colours | charcoal to ink blue `#1a1e2a` `#2a3245`, ivory `#ece4d1` `#fbf7ec`, all light teal `#3f9ea6` with a pale core. The table is dark, so white and teal carry the outline |
| Sign of the family | a lancet window with a flame in it (`sign`), on the back, where the player sees it |
| Eyes | half closed, a flat upper lid, never impressed. Faces are porcelain or paper masks, or lie under a veil |
| Patterns | chalk stripes, our own damask of pressed thistles (`damask`), lace with lancets (`lace`). One pattern a part, low in contrast |
| Movement | hardly a gesture, then one exact movement. Servants hop and rattle |
| Effects | a small grave opens, teal light stands in it, crumbs of earth; ribs close over the rival; `defend` is a window of light. No flash |
| Small, medium, boss | instrument and stripes; and a second large thing; a gown that is a churchyard, and a rose window that shines |

## Necromancers

| Slug | Who | Level, ATK / DEF | Instrument and outline | Calls | Replaces |
| --- | --- | --- | --- | --- | --- |
| threnold | Harpist of the Quiet Ground | 4, 1700 / 1300, ranged | a tall man in a long coat with piano keys round the hem; at his side a harp bent like a new moon | ribbin | knellis |
| umbrisse | Lady of the Long Rain | 4, 1800 / 1100, ranged | a huge umbrella with ribs of bone | hushby | wraithel |
| mothilde | Keeper of the Pale Moths | 3, 1200 / 1600, ranged | two folded moth wings for a cloak, feathered antennae, a tall net full of pale moths | hushby | ossuard |
| selvedine | Seamstress of the Last Suit | 4, 1800 / 1200, melee | a needle as long as a lance, a shroud of patches, a pincushion for a hat | taperling | cairnhound |
| catafalco | Porter of the Narrow Trunks | 4, 1300 / 2100, melee | carries a coffin on his back like a trunk, with labels | fetchet | skullip |
| foliander | Keeper of Overdue Souls | 5, 2100 / 2000, ranged | an open book as large as a door | taperling | mortiva |
| loamund | Gardener of the Last Row | 6, 2400 / 2000, melee | a coat to the ground with thistles round its hem, a straw hat, one lantern spade as tall as he is | fetchet | gravemir, hollowmere |
| obsequia | Headmistress of the Last Bell | 8, 2800 / 2500, ranged | a gown painted as a chapel, a crown like an open tower, a staff that carries a rose window | all four | charonyx, mammorth |
| threnumbra | Duet for a Coffin Organ (fusion of threnold and umbrisse) | 8, 2900 / 2300, ranged | an organ whose pipes are coffins; he plays, she stands on top and conducts with her shut umbrella | all four | necrolance |

## Servants (role `token`: summoned by effects, no cards)

| Slug | Who | Level, ATK / DEF | Outline | Replaces |
| --- | --- | --- | --- | --- |
| taperling | Night Light of the Reading Room | 1, 300 / 600 | a skull with a candle, a ruff and two small shoes | skullip |
| hushby | Ghost of the Back Row | 1, 500 / 300 | a sheet in a striped scarf | - |
| ribbin | Bird of the Empty Cage | 2, 700 / 400 | a rib cage with wings and a light in it | - |
| fetchet | Who Buries Himself | 3, 1000 / 600 | a bone pup with its own thigh bone in its jaws | ossuard |

cairnhound goes as well; fetchet takes his place. taperling was called wickle at first; the old files stay until the game's list has changed.

Shared tools: `undead.py` (`Folk` for people, `Token` for servants, painters, `gown`, `ruff`, `coif`, `skull`, effects).
