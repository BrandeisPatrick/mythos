# Egypt: gods with animal heads and the guardians of their tombs

**One idea:** temple statues of lapis lazuli that walk. Few smooth bodies, and all the jeweller's work is painted on them with relief: stones between thin gold ridges, feathers in rows, columns of picture signs (our own, they say nothing).

**Building rule:** one large smooth body, one piece of cloth or one pair of wings, one thing in the hand or on the head. No plate upon plate: whatever is flat on the body is painted by `egypt.py`.

| | |
| --- | --- |
| Main, 60 % | lapis blue `#24489c`, from `#0c1a4c` below to `#3d6fd0` above |
| Second, 30 % | gold `#e6a930` with sandstone `#dfb27c` and linen `#f7ecd4` |
| Accent, 10 % | turquoise `#25b5a8`, carnelian `#d24a26` |
| Materials | `bone` = polished stone and inlay, `cloth` = pleated linen and mantles, `metal` = weapons, bowls, rings |

**Sign of the family:** the broad collar (`collar`, `Guardian.collar`, `necklace`): gold cord, a band of lapis, one of turquoise, one of carnelian, then a row of drops. The same three bands, always in this order, return small on arms, tails and staffs (`bands`).
**Eyes:** an almond with a glowing gold iris and a narrow pupil, in a kohl line with a gold edge.
**Movement:** calm and upright, one clear blow, then stillness. **Effects:** low waves of sand, rising ribbons of sand, rings of soft sunlight, round grains. No flashes.
**Small, medium, boss:** animals of 1.3 to 1.7 m; people of 2.4 to 2.6 m with an animal's head and one weapon; bosses above 3 m with a second large form (scales and mantle; wings and a sun).

| Slug | Level | Who | Outline | Job |
| --- | --- | --- | --- | --- |
| khepsol | 3 | scarab that rolls the sun | low dome with a ball | wall that rolls forward |
| bastelle | 4 | spotted temple cat | question-mark tail, high ears | quick leap |
| uraethys | 4 | cobra from a king's brow | upright hood | shoots sunlight |
| ibisor | 5 | ibis, scribe of the gods | long robe, curved bill, scroll | writes signs from afar |
| heruvane | 6 | peregrine, temple guard | wings and sun disc, sickle sword | diving blow |
| sobrakar | 6 | crocodile, keeper of the sluice | broad, tail, tall shield | wall of the deck |
| anubrax | 8 | jackal, judge | tall ears, scales, mantle | weighs the rival from afar |
| sphinxara | 7 | sphinx | lion with wings and royal cloth | heavy paw |

`anubrax` is made new under his old slug, with his old name, level, ATK and DEF; he moves here from the Myth deck. His strips in `battle/` still show the old figure.
Run: `/opt/blender-venv/bin/python blender/monsters/<slug>.py`; painters and the dressed figure are in `blender/decks/egypt.py`.
