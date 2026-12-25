# Egypt: the insects of the tomb

**New direction (`_JUDGE.md`):** be one thing, completely. `khepsol` (a whole, believable scarab) and `khepharon` (a pyramid that is only a pyramid) are the two covers of it, `vespharia` (an obelisk) and `libelunet` (a sun barge) follow them; none of the four uses the helms, slit eyes or plates described below. The other four (`selkarth`, `akridos`, `mantepher`, `papyrath`; sketches in `egypt_ideas.webp`) still show the look before and wait for the owner's word. Black stone, box and step: `obsidian`, `box`, `side` in `egypt.py`. No eye among the picture signs. Colours: shell of ink, sea blue and a breath of violet; black stone with gold; amber light only in the sun.

**One idea:** insects that grew up among the grave goods and wear them: wing cases of inlaid lapis, joints of gold, linen wound round the breast, wings of papyrus or glass, a golden war helm for a face, blades of gold where nature gave them claws, the sun in their keeping. Noble, sharp, clean: no hair, no slime, nothing human.

**Building rule:** one smooth body, one pair of large forms (cases, wings, claws, crooks), slim banded legs. Whatever is flat is painted by `egypt.py`: stones between thin gold ridges, broad feathers, picture signs of our own that say nothing.

| | |
| --- | --- |
| Main, 60 % | lapis blue `#24489c`, from `#0c1a4c` below to `#3d6fd0` above |
| Second, 30 % | gold `#e6a930` with sandstone `#dfb27c`, linen and papyrus `#f7ecd4` |
| Accent, 10 % | turquoise `#25b5a8`, carnelian `#d24a26` |
| Materials | `bone` = polished stone and inlay, linen and papyrus painted matt, `gem` and light only in eyes and sun |

**Sign of the family:** the broad collar behind the head: gold cord, a band of lapis, one of turquoise, one of carnelian, then drops. The same three bands, always in this order, return small where a body has room for them; legs stay plain lapis with one broad gold cuff and a gold claw, stripes are kept for one place on each insect.
**Head:** a small golden helm (`Insect.helm`), low between the shoulders: a hard brow ending in swept horns, a ridge down the snout, a sun on the brow. Eyes are narrow lit slits in a dark socket, under the brow; dragonfly and locust have faceted almond gems laid back under the brow instead. No iris, no white, no lips. The king wears a war mask with a dark visor slot.
Each species carries its horns its own way (`tips`): the mantis upright, the locust curled forward like a ram, the scorpion wide like a bull, the wasp and moth swept back; the scarab has one great forked horn.
**Second layer:** two or three pairs of leaf-shaped shells (`plate_`) over shoulders and back, lapis in a gold rim with one carnelian stone; a golden thorn on every knee (`spur`).
**One boast each:** forked horn over the sun, claws and sting, leaping legs with spurs, sickles, scissor tail, lance, open book, horns with the sun. It stays the largest form; everything else points back.
**Stance:** nobody just stands: one side forward, head turned to the rival, weapon already raised.
**Movement:** calm, one clear blow, then stillness. **Effects:** low waves and ribbons of sand, rings of soft sunlight, round grains. No flashes.
**Rank:** small = body and collar; medium = and wings or a weapon grown from the body; boss = and one unique big form (a book of four wings; horns with the sun, mask and mantle).

| Slug | Level | Who | Outline | Job |
| --- | --- | --- | --- | --- |
| khepsol | 3 | a real scarab in flight, dark enamel shell, honey-brown wings | open wing cases, spread wings, disc of the sun held high | rams with the sun; shuts its shell behind it |
| selkarth | 4 | scorpion, seal of the tomb | wide, one claw raised, high arched tail | stab from above |
| akridos | 4 | locust, herald | long, high knees with spurs | leaping kick |
| mantepher | 5 | mantis priest, fore-arms are golden sickles | upright, two sickles and robe | sends the sun from afar |
| libelunet | 5 | the barge of the sun: one black crescent hull, the sun its cargo | wide crescent, ball of light | throws the sun from afar; turns its hull to the blow |
| vespharia | 6 | an obelisk that is a lance, cut slantwise, light in the cuts | tall leaning needle, golden point | levels itself and drives home, turning like a drill |
| papyrath | 7 | moth, a book of papyrus | wide open wings | writes three signs, a storm of sand |
| khepharon | 8 | a floating pyramid of black stone and gold, no face, no limbs | pyramid with floating capstone, hanging steps below | closes, tips over like a gun, opens and fires the captive sun |

**Not in the deck any more**, files kept: bastelle, uraethys, ibisor, heruvane, sobrakar and sphinxara (first draft of the deck: gods with animal heads). `anubrax` is again the old figure of the Myth deck. Their scripts still carry `deck='Egypt'`; the index decides.
Run: `/opt/blender-venv/bin/python blender/monsters/<slug>.py`. Painters, and the class `Insect` with legs, wings and helm: `blender/decks/egypt.py`.
