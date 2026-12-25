# Undead: the necromancers and those they call

**One idea:** a gothic academy whose staff raises the dead, politely. Five necromancers, each with one instrument as large as themselves; four servants who climb out of a hand's breadth of ground.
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
| threnold | Cellist of the Quiet Ground | 4, 1700 / 1300, ranged | sits on a gravestone; the cello is a rib cage, the bow a long bone | ribbin | knellis |
| umbrisse | Lady of the Long Rain | 4, 1800 / 1100, ranged | a huge umbrella with ribs of bone | hushby | wraithel |
| foliander | Keeper of Overdue Souls | 5, 2100 / 2000, ranged | an open book as large as a door | wickle | mortiva |
| loamund | Gardener of the Last Row | 6, 2400 / 2000, melee | a lantern spade, a hat like a cart wheel | fetchet | gravemir, hollowmere |
| obsequia | Headmistress of the Last Bell | 8, 2800 / 2500, ranged | gown with a fence and graves on its hem, rose window, a key as tall as a door | all four | charonyx, mammorth, necrolance |

## Servants (role `token`: summoned by effects, no cards)

| Slug | Who | Level, ATK / DEF | Outline | Replaces |
| --- | --- | --- | --- | --- |
| wickle | Night Light of the Reading Room | 1, 300 / 600 | a skull with a candle, a ruff and two small shoes | skullip |
| hushby | Ghost of the Back Row | 1, 500 / 300 | a sheet in a striped scarf | - |
| ribbin | Bird of the Empty Cage | 2, 700 / 400 | a rib cage with wings and a light in it | - |
| fetchet | Who Buries Himself | 3, 1000 / 600 | a bone pup with its own thigh bone in its jaws | ossuard |

cairnhound was not named in the order and can go with them; fetchet takes his place on the bench.

Shared tools: `undead.py` (`Folk` for people, `Token` for servants, painters, `gown`, `ruff`, `coif`, `skull`, effects).
