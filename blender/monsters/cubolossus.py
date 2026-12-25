"""Cubolossus, the Walking Fortress: a giant of blocks that hover apart, with a gate in its chest and fists like towers."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('cubolossus', 'Cubolossus, the Walking Fortress', attribute='EARTH', type='Arcade Giant', level=7, atk=2700, defense=2700,
          accent='#ffbe2e', range='melee', reach=4.3,
          lore='They built the last wall so high that it could see over the edge of the map. It looked for a long time. Then the wall stood up and went to find out.')
m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hips', c(0, 0, 13), c(0, 0, 16), 'root')
m.bone('chest', c(0, 0, 18), c(0, 0, 24), 'hips')
m.bone('head', c(0, -1, 30), c(0, -1, 35), 'chest')
for q, s_ in ((1, '.L'), (-1, '.R')):
    m.bone('leg' + s_, c(6.5 * q, 0, 0), c(6.5 * q, 0, 6), 'root')           # the feet stand, whatever the blocks above them do
    m.bone('pad' + s_, c(16 * q, 0, 26), c(16 * q, 0, 30), 'chest')
    m.bone('fist' + s_, c(16.5 * q, -2, 17), c(16.5 * q, -2, 10), 'pad' + s_)
    m.bone('hand' + s_, c(16.5 * q, -4, 11), c(16.5 * q, -9, 9), 'fist' + s_)

# ---- legs: two towers on broad feet
for q, a in ((1, 'L'), (-1, 'R')):
    ft = Vox().box((3, 10), (-7, 5), (0, 3), 'c').cut(lambda x, y, z: z == 3 and y < -4 or y == -7 and x in (3, 10)).swap('k', lambda x, y, z: z == 0).box((4, 9), -7, (1, 2), 'w')
    lg = Vox().box((4, 9), (-3, 3), (4, 10), 'd').box((3, 10), (-4, 4), (8, 10), 'c').box((4, 9), -5, (7, 10), 'w').box((6, 7), -5, (8, 9), 'a')
    m.part('leg' + a, lg if q > 0 else lg.mirror(), 'leg.' + a, chunks=2)
    m.part('foot' + a, ft if q > 0 else ft.mirror(), 'leg.' + a, 0)

# ---- hips and the light between the blocks
hp = Vox().box((-8, 8), (-4, 4), (12, 14), 'c').cut(lambda x, y, z: abs(x) == 8 and abs(y) == 4).box((-3, 3), -5, (11, 14), 'w').box((-1, 1), -5, (12, 13), 'a').box((-3, 3), 5, (12, 14), 'd')
hp.box((-3, 3), (-3, 3), 15, 'k').box((-2, 2), (-2, 2), (16, 17), 'o')
m.part('hips', hp, 'hips', chunks=3)

# ---- chest: a keep with a gate, lit windows and battlements
ch = Vox().box((-11, 11), (-6, 6), (18, 28), 'c').cut(lambda x, y, z: abs(x) == 11 and abs(y) == 6 or z == 18 and (abs(x) == 11 or abs(y) == 6))
ch.swap('w', lambda x, y, z: z in (19, 27) and (abs(x) == 11 or abs(y) == 6)).swap('d', lambda x, y, z: z == 18)
ch.box((-5, 5), -7, (18, 27), 'w').draw('front', ['..wwwwwww..',
                                                  '.wwkkkkkww.',
                                                  'wwkkaaakkww',
                                                  'wkkaeeeakkw',
                                                  'wkkaeeeakkw',
                                                  'wkkaeeeakkw',
                                                  'wkkkaaakkkw',
                                                  'wkkkkkkkkkw',
                                                  'wkwkwkwkwkw',
                                                  'wkwkwkwkwkw'], at=(-5, 27))
ch.cut(lambda x, y, z: y == -7 and abs(x) == 5 and z == 27)
for x in (-9, -7, 7, 9):
    ch.box(x, -6, (22, 23), 'e')
for y in (-3, 0, 3):
    ch.box((11, 11), y, (22, 23), 'e').box((-11, -11), y, (22, 23), 'e')
ch.box((-5, 5), 7, (19, 27), 'k').box((-4, 4), 7, (20, 26), 'd')
teeth = Vox()
for x in range(-11, 12):
    for y in range(-6, 7):
        if (abs(x) == 11) != (abs(y) == 6) and ((x + 11) if abs(y) == 6 else (y + 6)) % 4 in (1, 2):
            teeth.box(x, y, (29, 30), 'w' )
ch = ch + teeth.cut(lambda x, y, z: abs(x) <= 4 and y < 0)
m.part('chest', ch, 'chest', chunks=11)
three = [''.join(l * 3 for l in r).replace('a', 'w') for r in SIGN for _ in range(3)]
m.ink('chest', 'back', three, at=(2.5, 25.5), lift=.008)
m.ink('chest', 'top', ['kkkkkkkkkkkk'] * 2 + ['kk........kk'] * 8 + ['kkkkkkkkkkkk'] * 2, at=(-8, 1.5))
m.ink('chest', 'top', ['kkkkkkkkkkkk'] * 2 + ['kk........kk'] * 8 + ['kkkkkkkkkkkk'] * 2, at=(6, 1.5))

# ---- head: a helm like a watchtower, one visor, two lights
hd = Vox().box((-3, 3), (-5, 2), (30, 35), 'c').cut(lambda x, y, z: abs(x) == 3 and y in (-5, 2)).box((-2, 2), (-4, 1), 29, 'k')
hd.draw('front', ['.wwwww.', 'wwwwwww', 'kkkkkkk', 'keekeek', 'wwwwwww', '.wwwww.'], at=(-3, 35)).draw('side', ['.......', 'www....', 'kkkk...', 'kkkk...', 'www....', '.......'], at=(-5, 35))
hd.box(0, (-6, 1), 36, 'a').box(0, (-4, 2), 37, 'a').box(0, -6, (34, 35), 'a').box(0, 3, (33, 37), 'a')
m.part('head', hd, 'head', chunks=4)
for x in (-2, 1):
    m.ink('head', 'front', ['xxx.....', 'xxx.....', 'xxx.....'], at=(x, 32), x='#fff6dc')

# ---- shoulders and fists hover beside the keep, a thread of light between them
for q, a in ((1, 'L'), (-1, 'R')):
    pd = Vox().box((13, 20), (-5, 5), (23, 29), 'c').cut(lambda x, y, z: (x == 20) + (abs(y) == 5) + (z == 29) > 1).swap('w', lambda x, y, z: z == 23)
    pd.box((15, 18), (-3, 3), 30, 'k').box((16, 17), (-2, 2), 31, 'a').box((15, 18), (-2, 2), 22, 'k').box((16, 17), (-1, 1), (20, 21), 'o')
    m.part('pad' + a, pd if q > 0 else pd.mirror(), 'pad.' + a, chunks=3)
    m.ink('pad' + a, 'left' if q > 0 else 'right', ['aaaa....aaaa....', '.aaaa....aaaa...', '..aaaa....aaaa..', '...aaaa....aaaa.', '....aaaa....aaaa', '...aaaa....aaaa.', '..aaaa....aaaa..', '.aaaa....aaaa...', 'aaaa....aaaa....'], at=(-2, 27))
    cu = Vox().box((13, 20), (-6, 3), (12, 18), 'c').cut(lambda x, y, z: x in (13, 20) and y in (-6, 3)).swap('w', lambda x, y, z: z >= 17).swap('k', lambda x, y, z: z == 12)
    cu.box((15, 18), (-3, 0), 19, 'k').box(21, (-4, 1), (13, 16), 'a')
    m.part('cuff' + a, cu if q > 0 else cu.mirror(), 'fist.' + a, chunks=3)
    fi = Vox().box((12, 21), (-8, 3), (4, 11), 'c').cut(lambda x, y, z: x in (12, 21) and (y == 3 or z == 4) or y == 3 and z == 4)
    fi.box((12, 21), (-9, -8), (4, 10), 'w').swap('k', lambda x, y, z: y <= -7 and x in (14, 17) or y <= -7 and z == 4 and False)
    fi.cut(lambda x, y, z: y == -9 and x in (14, 17)).box((11, 11), (-8, -4), (6, 9), 'w')
    m.part('fist' + a, fi if q > 0 else fi.mirror(), 'hand.' + a, chunks=4)
for i, (x, z, o) in enumerate(((-13, 9, (.2, -.1, .3)), (-16, 9, (.1, -.3, .4)), (-19, 9, (-.1, -.2, .3)), (-13, 6, (.3, -.3, -.1)), (-16, 6, (0, -.5, 0)), (-19, 6, (-.2, -.4, -.1)))):
    m.loose(f'bit{i}', Vox().box((x, x + (0 if i % 3 == 0 else 0)), -10, (z - 1, z), 'a'), 'hand.R', o)

# ---- effects: where the fist comes down
COL = ('#ffbe2e', '#ffe9a8', '#ffffff', CYAN)
D = lambda loc=(0, 0, 0), rot=(0, 0, 0): dict(loc=loc, rot=rot)
A = lambda hips=D(), chest=D(), head=D(), pr=D(), fr=D(), hr=D(), pl=D(), fl=D(), hl=D(): {'hips': hips, 'chest': chest, 'head': head, 'pad.R': pr, 'fist.R': fr, 'hand.R': hr, 'pad.L': pl, 'fist.L': fl, 'hand.L': hl}
BLOW = A(D((0, -.16, -.12), (6, 0, 9)), D((0, -.10, -.02), (10, 0, 9)), D((0, 0, 0), (-8, 0, -12)), D((.15, -.25, -.10), (8, 0, 0)), D((.75, -2.35, .02), (-22, 0, -14)), D((0, 0, 0), (0, 0, 0)), D((0, .10, .10)), D((0, .25, .10)))
HIT = tuple(np.round(m.where({}, BLOW, 'hand.R', c(-16.5, -6, 4))[:2], 2))      # where the fist stands on the floor
m.bone('fx_ring', (*HIT, .06), (*HIT, .5), 'root')
m.bone('fx_wide', (*HIT, .05), (*HIT, .5), 'root')
m.bone('fx_crumb', (*HIT, .2), (*HIT, .7), 'root')
m.fx_ring('fx_ring', (*HIT, .10), 1.35, 26, .20, colours=COL)
m.fx_ring('fx_wide', (*HIT, .07), 2.0, 40, .12, colours=COL)
m.fx_crumbs('fx_crumb', (*HIT, .5), 1.5, 34, (.10, .24), flat=.55, colours=COL)
m.bone('fx_guard', (0, 0, .06), (0, 0, .4), 'root')
m.fx_ring('fx_guard', (0, -.1, .08), 2.4, 46, .17)

m.stance(m.hovering())
m.clip('idle', 96, {24: {'pad.L': D((0, 0, .05)), 'pad.R': D((0, 0, -.03)), 'fist.L': D((0, 0, -.06)), 'fist.R': D((0, 0, .05))},
                    48: {'hips': D((0, 0, -.05)), 'chest': D((0, 0, -.05)), 'head': D((0, 0, .04)), **{f'bit{i}': dict(loc=(0, 0, (.07, -.07)[i % 2])) for i in range(6)}},
                    72: {'pad.L': D((0, 0, -.04)), 'pad.R': D((0, 0, .05)), 'fist.L': D((0, 0, .06)), 'fist.R': D((0, 0, -.06))}}, loop=True)
m.clip('attack', 76, keys({
    12: A(D((0, .10, -.05), (-2, 0, -8)), D((0, 0, .02), (-4, 0, -8)), D((0, 0, 0), (4, 0, 12)), D((0, .05, .20), (-10, 0, 0)), D((0, .10, .50), (-30, 0, 0)), D((0, 0, .1), (-10, 0, 0)), D((0, 0, -.05)), D((0, -.2, 0))),
    22: A(D((0, .18, -.08), (-4, 0, -12)), D((0, .05, .03), (-7, 0, -12)), D((0, 0, 0), (6, 0, 18)), D((-.05, .15, .42), (-16, 0, 0)), D((0, .10, 1.35), (-70, 0, 0)), D((0, 0, .1), (-20, 0, 0)), D((.05, 0, -.08)), D((0, -.35, .05))),
    27: A(D((0, 0, -.02), (0, 0, -4)), D((0, -.05, 0), (0, 0, -4)), D((0, 0, 0), (2, 0, 6)), D((0, -.05, .40), (-10, 0, 0)), D((.2, -.7, 1.5), (-64, 0, 0)), D((0, 0, .05), (-14, 0, 0)), D((.05, 0, -.08)), D((0, -.2, .05))),
    32: BLOW,
    44: A(D((0, -.15, -.11), (5, 0, 8)), D((0, -.10, -.02), (9, 0, 8)), D((0, 0, 0), (-7, 0, -11)), D((.15, -.25, -.10), (8, 0, 0)), D((.75, -2.35, .05), (-21, 0, -13)), D((0, 0, 0), (0, 0, 0)), D((0, .10, .08)), D((0, .22, .08))),
    60: A(D((0, 0, -.02)), D(), D(), D((0, 0, .08)), D((.10, -.5, .35), (-10, 0, 0)), D(), D(), D()),
    68: A(D((0, 0, 0)), D(), D(), D((0, 0, -.02)), D((0, 0, -.06)), D(), D(), D())}, m.click(29, 46)),
    fx=[dict(bone='fx_ring', start=31, peak=37, hold=41, end=51), dict(bone='fx_wide', start=33, peak=41, hold=44, end=54), dict(bone='fx_crumb', start=31, peak=37, hold=40, end=50)], hit=32)
body = [n for n in m.chunks if n != 'loose']
G = A(D((0, .06, -.06)), D((0, .04, -.04), (3, 0, 0)), D((0, 0, -.06), (5, 0, 0)), D((.1, -.1, 0)), D((.35, -.45, .25)), D(), D((-.1, -.1, 0)), D((-.35, -.45, .25)), D())
m.clip('defend', 72, keys({8: G, 16: G, 44: G, 58: A(D((0, 0, -.03)))}, m.burst(9, 32, 40, body, out=.42, up=.34, stagger=10, centre=(0, 0, .4), most=.9)),
    fx=[dict(bone='fx_guard', start=7, peak=14, hold=40, end=49)], guard=(10, 43))
m.clip('summon', 66, keys(m.gather(54, body, far=2.1, fly=10), {0: A(), 54: A(), 60: A(D((0, 0, -.08)), D((0, 0, -.06), (3, 0, 0)), D((0, 0, -.03)), D((0, 0, .10)), D((0, -.15, .20)), D(), D((0, 0, .10)), D((0, -.15, .20)), D())}))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=21, yaw=30, pitch=8))
