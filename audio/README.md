# Sound

## Unity effects

The nine original takes in `foley/` were made with Sound for Mythos. Run `python3 audio/foley/mix.py` with ffmpeg and libmp3lame to mix them with the existing effects. Run `npm run unity:export` after any mix or level change. The web player unlocks sound on interaction and the native player loads the clips from Resources. Both use `tableGains` in `game/sound.js` for the same effects and volume.

The four summon calls belong to the cards as they join. `DuelAudio.cs` chooses a second sound when the actual creature starts moving. For example, Megalorn’s splash peaks 0.89 seconds into the rise. Small swimmers displace a little water. Dawnkeel’s engines take over from the assembly sounds and the beam has its own release and contact.

Glacendra’s close strike leaves a long shatter. A frost projectile has a shorter crack and a wash of water. Drakhavn’s launcher clicks into place as the ship prepares to fire. A blocked hit keeps the guard sound.

Review a full turn with sound. Listen for the card landing before the body rises, the attack release 0.23 seconds before impact, and a single decisive hit. A fall leaves only a quiet trace of grit. Check the first move after unmuting and compare the same sequence on a phone and with stereo speakers.

## Original sound bank

The synthesis tools below produce the original effects, music and tension layer. The earlier browser player uses `game/sound.js`.

    python3 -m venv ~/snd && ~/snd/bin/pip install numpy scipy numba matplotlib     # once, outside the repository; ffmpeg with libmp3lame is needed too
    python audio/make.py                 # everything, about a minute and a half on four cores
    python audio/make.py hit_heavy fish  # single ones; also: fx, music
    python audio/check.py fx             # measures the finished files and draws them in build/sound; also: music [folder] [names]
    node audio/test.mjs 60               # the player in a browser, with 60 s of music

`synth.py`: oscillators, bodies, strings, the stone hall, loudness. `fx.py`: one function per effect. `music.py`: instruments and pieces. The same input gives the same file. `make.py` also writes the loop lengths into `game/sound.js`.

## The player

    import { sound } from './sound.js';
    addEventListener('pointerdown', () => sound.wake()); addEventListener('pointerup', () => sound.wake()); addEventListener('keydown', () => sound.wake());
    sound.play('lay', { gain: 1, rate: 1, pan: 0, delay: 0 });   // delay in seconds, pan -1..1
    sound.music('Dragon');  sound.music('home');  sound.music(null);
    sound.level = { fx: 0.8, music: 0.5 };                       // 0..1; 0 for the music also stops loading it
    sound.hush();                                                // stops all effects within 0.15 s: in world.skip()
    sound.load();                                                // all effects ahead of time (1.1 MB), best in begin()

- `wake()` belongs on every touch, it costs nothing when the sound runs. iOS counts the end of a touch, not its start, therefore `pointerup` as well. After a phone call or a change of app the next touch brings the sound back. The mute switch of an iPhone silences it, as in most games.
- `music()` may be called before the first touch and again and again with the same name; it is remembered. Names are those of the decks, in any case. Unknown names (Racer, Band, Western) fade to silence.
- The effects are all equally loud as files; how loud each one is in the game stands in `MIX` in `sound.js`, how far the music steps back in `DUCK`. No need to set `gain` for that.
- Silent in automated tests (`navigator.webdriver`) unless `?sound` is in the address.
- The game's own speed (1x, 1.5x, 2x) does not change the sounds. A `delay` should be divided by it: `delay: 0.4 / set.speed`.
- The [Unity web packager](../unity/tools/web.mjs) includes the sound cues. Check the built Web and desktop players before release.

## Effects

Lengths with the room's echo. Onset: where the loud moment lies, so that it can be laid on the picture.

| Sound | s | Onset | What it is | Where to call it |
|---|---|---|---|---|
| `tap` | 0.3 | 1 ms | glass on wood, tiny | table.js: every button (one listener on `document` for `click` on `button`, except hand cards and zones) |
| `pick` | 0.5 | 45 ms | air and a rising glass tone | table.js `hand()`: a card of your hand is lifted (`pick = …`) |
| `draw` | 0.5 | 81 ms | paper slides, snaps | table.js `show`: `e.e === 'draw'` (not when `e.buried`; two in a row: `delay` 0.18). The loop does nothing with this event yet |
| `lay` | 0.7 | 50 ms | card on stone | world.js `lay()` when the tile lands (`tile.landed`): an open monster or spell; also `position` |
| `turn` | 0.7 | 36 ms | flips over, lands | world.js `turnCard()`: a hidden card or monster turns; table.js `reveal()` |
| `set` | 0.8 | 70 ms | muffled, darker | table.js `show`: `e.e === 'set'`, and `summon` with `e.hidden` |
| `summon_small` | 1.1 | 142 ms | short rush, a light blow | world.js `summon(s)`: `role(card)` is `small` (level 1 to 4) |
| `summon_medium` | 1.6 | 201 ms | heavier, low chord | the same, `medium` (5 and 6) |
| `summon_ace` | 2.4 | 305 ms | rush, impact, roar, falling stones | the same, `ace` (7 and up). `present()` plays the clip again for the camera: call it once only |
| `fire` | 1.3 | 2 ms | flames and crackle | world.js `summon(s)` and `fight()` at the hit: `sound.play(element(card), { delay: 0.1 })`, `element` from vfx.js |
| `bolt` | 0.8 | 1 ms | electric arc | the same: Tech, Arcade, THUNDER |
| `water` | 1.4 | 37 ms | splash, then drops | the same |
| `wind` | 1.2 | 125 ms | gusts from both sides | the same, all of Garden; also `e.e === 'gale'` |
| `earth` | 1.5 | 5 ms | rumble and rocks | the same |
| `light` | 1.5 | 1 ms | rising glass chord | the same; also the `light` beam of the seals, quietly |
| `dark` | 1.4 | 208 ms | swells backwards, sinks | the same |
| `soul` | 1.6 | 138 ms | cold voices | the same, all of Undead; also `e.e === 'rise'` with `e.from === 'grave'` |
| `swing` | 0.6 | 107 ms | a big weapon through air | world.js `fight()`: start of the lunge or shot, 0.15 s before the hit |
| `hit_light` | 0.7 | 1 ms | short, dry | `fight()` where `onHit` is called: the target stays |
| `hit_heavy` | 0.9 | 1 ms | deep, stones fly | the same: a monster falls (`lost`) or the blow goes at the player (`!t`) |
| `guard` | 1.0 | 1 ms | stone against glassy metal | the same: the target stands in defence and stays |
| `pierce` | 0.8 | 88 ms | cuts through, falls | the same: Crushing Advance, damage in spite of a defender |
| `fall` | 1.6 | 28 ms | a body breaks into falling glass | world.js `leave(s)` when `s.m` exists |
| `life` | 0.7 | 2 ms | two low knocks | table.js `show`: `e.e === 'life'` with `e.by < 0`, together with the number |
| `heal` | 1.6 | 2 ms | three warm bells | the same with `e.by > 0` |
| `spell` | 1.6 | 154 ms | swell into a glass chord | table.js `show`: `e.e === 'spell'`, at the banner (not for `field` and `equip`) |
| `trap` | 1.3 | 139 ms | jaws snap shut, dark | table.js `show`: `e.e === 'snare'`, at the banner |
| `equip` | 1.1 | 213 ms | blade drawn, clasp shut | `spell` with `e.kind === 'equip'`; also `boost` with `e.by > 0` at gain 0.5 |
| `field` | 2.3 | 283 ms | the ground moves, a wide chord | `spell` with `e.kind === 'field'`, where `ground()` is called |
| `seal_1` | 2.0 | 3 ms | temple bell on D | table.js `show`: `count` of Myth, `!e.out`: `sound.play('seal_' + e.now)` |
| `seal_2` | 2.1 | 1 ms | on E | the same. A seal goes out (`e.out`): `sound.play('seal_1', { rate: 0.7, gain: 0.7 })` |
| `seal_3` | 2.0 | 1 ms | on G | the same |
| `seal_4` | 2.1 | 1 ms | on A | the same |
| `seal_5` | 3.5 | 1 ms | on D, opens into a chord | the same; the duel ends with it, so let `win` or `lose` wait 1.5 s |
| `power` | 0.7 | 1 ms | two quick glass notes | table.js `show`: `e.e === 'style'`, and `count` of Magician |
| `turn_you` | 1.3 | 1 ms | three bright steps up in glass | table.js `show`: `e.e === 'turn'` with `e.p === ME` |
| `turn_foe` | 1.1 | 1 ms | a stone is set, a muted horn steps down | the same with `e.p !== ME` |
| `win` | 4.3 | 55 ms | the motif in brass, a bright chord | table.js `over()`: `winner === ME`; `sound.music(null)` with it |
| `lose` | 4.1 | 4 ms | the motif low, it stays open | the same, otherwise |
| `vs` | 2.5 | 520 ms | from left and right, they meet | table.js `meet()`, when the page with both decks appears |
| `fuse` | 3.0 | 1550 ms | two brass voices climb to each other, meet at 1.55 s, land at 2.25 s | table.js: the start of the fusion scene (`world.fuse`), undelayed |
| `ready` | 0.6 | 1 ms | two soft plucks up, a sparkle | table.js `hand()`: the golden fused card becomes playable |
| `boss_dragon` | 1.8 | 88 ms | a roar that tears open, smoke | with `summon_ace` when a boss or fused monster of this deck enters: `sound.play('boss_' + card.deck.toLowerCase(), { delay: 0.3 })` |
| `boss_magician` | 1.8 | 200 ms | a choir opens a chord, glass falls out | the same |
| `boss_fish` | 1.8 | 245 ms | a whale calls, the deep answers | the same |
| `boss_tech` | 1.8 | 1 ms | relays, a motor spins up, power | the same |
| `boss_sports` | 1.8 | 11 ms | the stadium horn twice, the crowd rises | the same |
| `boss_myth` | 1.8 | 1 ms | a temple gong that blooms | the same |
| `boss_undead` | 1.7 | 3 ms | bones rattle, a cracked bell | the same |
| `boss_garden` | 1.6 | 75 ms | a trunk creaks, leaves | the same |
| `boss_dino` | 1.8 | 67 ms | a deep bellow in two pushes | the same |
| `boss_shadow` | 1.7 | 75 ms | a bamboo flute, a blade drawn | the same |
| `boss_candy` | 1.7 | 86 ms | a music box too sweet, sugar glass breaks | the same |
| `boss_clockwork` | 1.8 | 1 ms | a ratchet winds up, the steam whistle | the same |
| `boss_arcade` | 1.8 | 4 ms | a fanfare of square waves | the same |

Newer events: `effect` (a monster's own power) `power` at gain 1.5 with its element at gain 0.5; `tire` `power` with `rate: 0.7`; `drop` `draw` with `rate: 0.85`.

Left and right: `pan: (z - 2) * 0.25` for something in zone z of your side, `pan: (2 - z) * 0.25` for the rival's.
A little variety for sounds that come often (`draw`, `lay`, `swing`, `hit_light`): `rate: 0.95 + Math.random() * 0.1`. For heavy monsters `rate: 0.9`.

### A blow, as in `fight()` of world.js

    after(run starts)   swing                     its loud moment lies 0.11 s in: start it at hit - 0.15 s
    onHit               hit_light                 the defender stays, or little damage
                        hit_heavy                 fall includes 'b', a direct attack, or level 7 and up
                        guard                     the target defends and stays
                        pierce + hit_light        damage goes through a defender (Dino)
                        element(m.card)           over it, gain 0.6
    leave()             fall

## Music

| Piece | s | Beats a minute | Key | Instruments | Place |
|---|---|---|---|---|---|
| `home` | 72.7 | 66 | D major | harp, glass, flute over a wide pad | start page and decks: `choose()`; or the chosen deck's own piece in `take()` |
| `dragon` | 68.6 | 56 | E phrygian | low drums, brass swells, the mountain breathes | Caldera Nest |
| `magician` | 80.0 | 72 | G lydian | glass bells, fives against fours | Tower of Hours |
| `fish` | 76.8 | 50 | D dorian | deep pads, drops, a far voice | Drowned Reef |
| `tech` | 80.0 | 96 | A dorian | soft pulse, sequencer that opens and closes | Orbital Dock |
| `sports` | 73.9 | 104 | G mixolydian | restrained drums, plucked bass, short brass | Floodlit Stadium |
| `myth` | 76.2 | 63 | D major | harp, choir, a low bell | Temple Steps |
| `undead` | 71.1 | 54 | D minor | limping music box, low bowed drone, wind | Lantern Graveyard |
| `garden` | 68.6 | 84 | A minor, 6/8 | wooden plucks in circles, light flute | Glass Garden |
| `dino` | 72.0 | 80 | D dorian | skin drums, bone clicks, a big horn | Fossil Canyon |
| `shadow` | 68.6 | 56 | E, dark five-step scale | koto-like plucks, breath, much silence | Moonlit Rooftops |
| `candy` | 77.1 | 112 | G with a flat sixth, 3/4 | celesta waltz over plucked strings | Sugar Palace |
| `clockwork` | 76.8 | 100 | E minor | ticking, pizzicato in canon | Steam Terminus |
| `arcade` | 76.4 | 88 | D mixolydian | round square voices, long echoes | Last Level |

In a duel: `sound.music(names[ME])` in `begin()` (table.js), because you play on your own ground; when somebody plays a field card the ground changes, and `sound.music(names[e.p])` can go with it, where `ground()` is called.

**Tension.** `tension.mp3` (20.0 s) lies over any piece while a player is below 2000 life: `sound.tension(true)`, `sound.tension(false)`, fade 1.5 s, same level and ducking as the music. A heart of skin, a trembling low string on A alone, which is in every scale. Call it after every `life` event; switch it off at `win` and in `choose()`, it does not end by itself.

All pieces share one motif of four notes: first, fifth, fourth and seventh step, long, short, middle, middle. `win` ends it in a bright chord, `lose` leaves it open. All keys lie between one flat and two sharps, so the bells of the effects (D, E, G, A) fit into every piece. Chords give way to the tune: a tone that would rub against a long note of it moves aside (`give()`).

**No seam.** A piece is written on a ring: tails and echoes run over the last bar into the first. The files carry half a second of the loop before and after it, and the player cuts inside this margin, so it does not matter how much silence a browser leaves at the start of an mp3. The player decodes a piece whole, at 32 kHz: about 20 MB of memory, two pieces only while they cross-fade. `<audio>` elements would need less but cannot loop to the sample, and iOS does not let a page set their volume.

## Measured

Effects: loudest 200 ms at -14 LUFS, music -18 LUFS, true peak below -1 dB after encoding. Phone column of `check.py`: what is lost below 350 Hz. Below 400 Hz no piece loses more than 3.3 dB (`drive` in `part()`, `speak()` in the effects: overtones of the deep notes at 400 to 1500 Hz); `glow` does the same above 2.5 kHz.
