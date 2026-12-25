"""Draxelor, the First Boss: a dragon of cubes whose breath is made of the same cubes as itself."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('draxelor', 'Draxelor, the First Boss', attribute='FIRE', type='Arcade Dragon', level=8, atk=3000, defense=2300,
          accent='#ff7a2e', range='ranged',
          lore='Before there was a second screen there was only this one, and it was at the end of it. Every hero since has been drawn a little braver because of it.')
m.bone('root', (0, 0, 0), (0, 0, .3))
LOW = 2                                       # the trunk was drawn two cubes higher: legs of a lizard, not of a horse
_b, _p, _i, _l = m.bone, m.part, m.ink, m.loose
low3 = lambda q: (q[0], q[1], q[2] - LOW * S)
m.bone = lambda n, h, t, up=None: _b(n, low3(h), low3(t), up)
m.part = lambda n, v, bone, chunks=1, **k: _p(n, v.copy().move(z=-LOW), bone, chunks, **k)
m.ink = lambda n, view, rows, at, **k: _i(n, view, rows, at if view == 'top' else (at[0], at[1] - LOW), **k)
m.loose = lambda n, v, bone, o: _l(n, v.copy().move(z=-LOW), bone, o)
m.bone('hips', (0, .48, 1.32), (0, .48, 1.7), 'root')
m.bone('chest', (0, 0, 1.38), (0, -.4, 1.5), 'hips')
neck = m.chain('neck', [(0, -.60, 1.62), (0, -.84, 1.98), (0, -.96, 2.34), (0, -.96, 2.70)], 'chest')
m.bone('head', (0, -.96, 2.76), (0, -1.5, 2.8), neck[-1])
m.bone('jaw', (0, -1.14, 2.70), (0, -1.9, 2.6), 'head')
tail = m.chain('tail', [(0, 1.14, 1.40), (0, 1.62, 1.36), (0, 2.10, 1.32), (0, 2.58, 1.32), (0, 3.06, 1.32)], 'hips')
m.bone = _b
m.bone('fore1.L', (.66, -.36, 1.14), (.66, -.34, .66), 'chest')
m.bone('fore2.L', (.66, -.34, .66), (.66, -.36, .24), 'fore1.L')
m.bone('paw.L', (.66, -.36, .24), (.66, -.7, .06), 'fore2.L')
m.bone('leg1.L', (.66, .84, 1.08), (.66, .80, .60), 'hips')
m.bone('leg2.L', (.66, .80, .60), (.66, .84, .24), 'leg1.L')
m.bone('foot.L', (.66, .84, .24), (.66, .5, .06), 'leg2.L')
m.bone = lambda n, h, t, up=None: _b(n, low3(h), low3(t), up)
m.chain('wing', [(.42, 0, 1.92), (1.26, 0, 1.92), (2.10, 0, 1.92), (3.0, 0, 1.92)], 'chest', '.L')
m.bone = _b
m.mirror_bones()

# ---- trunk: shoulders in front, haunches behind; white plates below, scales above
tr = Vox().ball((0, -1, 11), (5.4, 5.6, 5.0), 'c', 2.6).ball((0, 6, 11), (4.6, 5.6, 4.2), 'c', 2.6)
tr.swap('s', lambda x, y, z: z >= 13).swap('w', lambda x, y, z: abs(x) <= 2 and (z <= 8 or y <= -5 and z <= 13))
tr.swap('d', lambda x, y, z: abs(x) == 3 and z <= 9)
tr.draw('top', ['kkkkkkk'] + ['kdddddk'] * 6 + ['kkkkkkk'], at=(-3, 6))
fr = Vox({q: l for q, l in tr.c.items() if q[1] <= 2})
bk = Vox({q: l for q, l in tr.c.items() if q[1] > 2})
fr.draw('front', ['.aaa.', 'aeeea', 'aeeea', '.aea.', '..a..'], at=(-2, 13))
m.part('front', fr, 'chest', chunks=11)
m.part('back', bk, 'hips', chunks=9)
for n in ('front', 'back'):
    m.ink(n, 'top', [''.join(ch * 2 for ch in r).replace('a', 'w') for r in SIGN for _ in (0, 1)], at=(-1.5, 4.5))
m.ink('front', 'front', ['dddddddddddddddddddd', '....................', '....................', '....................'] * 3, at=(-2, 9))

# ---- neck, a stack of three blocks, each a little further back or forward
N = [((-3, 3), (-9, -4), (13, 16)), ((-2, 2), (-10, -6), (16, 19)), ((-2, 2), (-10, -6), (19, 22))]
for i, (x, y, z) in enumerate(N):
    v = Vox().box(x, y, (z[0] + (i > 0), z[1]), 's').cut(lambda a, b, c: abs(a) == x[1] and b in y)
    v.swap('w', lambda a, b, c: abs(a) <= 1 and b == y[0])
    v.box(0, (y[1] + 1, y[1] + 2), (z[1] - 1, z[1]), 'a').box(0, y[1] + 1, z[1] - 2, 'a')
    m.part(f'neck{i}', v, neck[i], chunks=2)
    m.ink(f'neck{i}', 'front', ['dddddddddddd', '............', '............', '............'] * 5, at=(-1, z[1]))
    m.joint(neck[i], m.bones[neck[i]][0], size=3.2, letter='d')

# ---- head: long muzzle, white brows and horns, eyes that look out from under them
hd = Vox().box((-3, 3), (-12, -7), (23, 26), 'c').box((-2, 2), (-19, -13), (23, 24), 'c').box((-2, 2), (-16, -13), 25, 'c').box((-1, 1), (-13, -7), 27, 's')
hd.cut(lambda x, y, z: abs(x) == 3 and (y == -7 or z == 23 and y < -9)).box((-1, 1), (-19, -18), 25, 'c')
hd.box((2, 3), (-13, -9), 27, 'w').box((-3, -2), (-13, -9), 27, 'w').box((-1, 1), (-15, -14), 26, 'c')
for q in (1, -1):
    hd.box(3 * q, -12, (25, 26), 'k').box(3 * q, (-11, -10), (25, 26), 'k')
    hd.c[3 * q, -12, 25] = hd.c[3 * q, -11, 25] = 'e'
    hd.c[3 * q, -12, 24] = 'k'
    hd.c[2 * q, -19, 24] = 'k'
    hd.box((2 * q, 3 * q), (-8, -4), 28, 'w').box((2 * q, 3 * q), (-6, -2), 29, 'w').box(3 * q, (-3, 0), 30, 'w').box((3 * q, 4 * q), (-7, -4), 24, 'd').box(4 * q, (-5, -2), 25, 'a')
    for y in (-19, -17, -15):
        hd.c[2 * q, y, 22] = 'w'
hd.box(0, (-11, -8), 28, 'a').box(0, (-9, -6), 29, 'a')
m.part('head', hd, 'head', chunks=11)
m.ink('head', 'side', ['kk..', 'k...'], at=(-18, 24.5), lift=-.006)
m.ink('head', 'front', ['ww..'], at=(3, 25), x='#fff2da')
m.ink('head', 'front', ['..ww'], at=(-3, 25), x='#fff2da')
m.ink('head', 'side', ['ww..'], at=(-12, 25))
jw = Vox().box((-1, 1), (-18, -9), 22, 'a').box((-2, 2), (-18, -8), 21, 'd').cut(lambda x, y, z: abs(x) == 2 and y == -18).box((-1, 1), (-16, -10), 20, 'd')
jw.box((-2, 2), (-10, -8), 22, 'k')
m.part('jaw', jw, 'jaw', chunks=2)
for q, a in ((1, 'L'), (-1, 'R')):
    for i, (x, y, z, o) in enumerate(((3, 1, 31, (.05 * q, .12, .10)), (3, 2, 31, (.14 * q, .28, .12)), (4, -1, 26, (.18 * q, .12, .08)))):
        m.loose(f'bit{i}{a}', Vox({(x * q, y, z): 'wwa'[i]}), 'head', o)

# ---- tail
T = [((-2, 2), (9, 12), (9, 12)), ((-2, 2), (13, 16), (9, 12)), ((-1, 1), (17, 20), (9, 11)), ((-1, 1), (21, 25), (10, 11))]
for i, (x, y, z) in enumerate(T):
    v = Vox().box(x, y, z, 's').cut(lambda a, b, c: abs(a) == 2 and c in z).swap('w', lambda a, b, c: c == z[0] and abs(a) < 2)
    if i < 3:
        v.box(0, (y[0] + 1, y[1]), z[1] + 1, 'a').box(0, y[1], z[1] + 2, 'a')
    else:
        v.slab('top', ['...a...', '..aaa..', '.aawaa.', '.aawaa.', 'aa.w.aa', 'a..w..a'], (-3, 30), (10, 10)).box((-1, 1), (24, 26), 11, 'w')
    m.part(f'tail{i}', v, tail[i], chunks=2 if i < 3 else 3)
    m.joint(tail[i], m.bones[tail[i]][0], size=2.4 if i < 3 else 1.8, letter='d')

# ---- legs: heavy above, dark below
m.part = _p
for q, a in ((1, 'L'), (-1, 'R')):
    put = lambda name, v, bone, n: m.part(name + a, v if q > 0 else v.mirror(), f'{bone}.{a}', n)
    corner = lambda x, y, z, ys, top: x == 7 and (z == top or y in ys) or z == top and y in ys
    put('fup', Vox().box((4, 7), (-5, -1), (5, 11), 'c').cut(lambda x, y, z: corner(x, y, z, (-5, -1), 11) or z < 7 and y == -5).swap('s', lambda x, y, z: z > 8), 'fore1', 2)
    put('flow', Vox().box((4, 7), (-4, -2), (2, 4), 'd').box((4, 7), -5, (4, 5), 'w'), 'fore2', 1)
    put('paw', Vox().box((4, 7), (-6, -2), (0, 1), 'k').cut(lambda x, y, z: z == 1 and y == -6).box(4, -7, 0, 'w').box(7, -7, 0, 'w'), 'paw', 1)
    put('thigh', Vox().box((4, 7), (4, 9), (4, 10), 'c').cut(lambda x, y, z: corner(x, y, z, (4, 9), 10) or z < 6 and y == 9).swap('s', lambda x, y, z: z > 7), 'leg1', 2)
    put('hock', Vox().box((4, 7), (6, 8), (2, 3), 'd').box((4, 7), 5, (3, 4), 'w'), 'leg2', 1)
    put('foot', Vox().box((4, 7), (4, 8), (0, 1), 'k').cut(lambda x, y, z: z == 1 and y == 4).box(4, 3, 0, 'w').box(7, 3, 0, 'w'), 'foot', 1)
    m.joint(f'fore2.{a}', (q * .66, -.34, .60), size=2.7, letter='d')
    m.joint(f'leg2.{a}', (q * .66, .84, .48), size=2.7, letter='d')
m.part = lambda n, v, bone, chunks=1, **k: _p(n, v.copy().move(z=-LOW), bone, chunks, **k)

# ---- wings: a white arm in front, black fingers, a skin that burns along its rim
ribs, W = (4, 11, 18, 25), {}
for x in range(4, 29):
    y0 = round(-4 + .011 * (x - 8) ** 2) if x > 8 else -4
    i = max(k for k in range(4) if x >= ribs[k])
    t = (x - ribs[i]) / 7 if i < 3 else 0
    y1 = round(12 - .30 * (x - 4) - 3.0 * math.sin(math.pi * t) ** .8 + (1 if x in ribs else 0))
    for y in range(y0, y1 + 1):
        W[x, y, 15] = 'a' if y >= y1 else 'k' if x in ribs else 'd' if (y - y0) / max(y1 - y0, 1) > .62 - .1 * ((x + y) % 2) else 'c'
    for y in (y0, y0 + 1):
        W[x, y, 15] = W[x, y, 16] = 'w'
for x in (11, 18):
    W[x, round(-4 + .011 * (x - 8) ** 2) - 1, 16] = 'a'
for q, a in ((1, 'L'), (-1, 'R')):
    for i in range(3):
        v = Vox({c: l for c, l in W.items() if ribs[i] <= c[0] < (ribs[i + 1] if i < 2 else 99)})
        m.part(f'wing{i}{a}', v if q > 0 else v.mirror(), f'wing{i + 1}.{a}', chunks=3)

P = {'hips': dict(loc=(0, .05, -.04), rot=(-8, 0, 0)), 'chest': (-6, 0, 0), 'neck1': (2, 0, 6), 'neck2': (12, 0, 8), 'neck3': (-2, 0, 8), 'head': (12, 0, 6), 'jaw': (8, 0, 0),
     'tail1': (-8, 0, 14), 'tail2': (0, 0, 20), 'tail3': (6, 0, 22), 'tail4': (8, 0, 20),
     **both('wing1', 0, -58, 16), **both('wing2', 0, 34, 10), **both('wing3', 0, 30, 8), **m.hovering()}
m.plant(P, '.L', (.80, -.66), 8, legs=('fore1', 'fore2', 'paw'), bend=1)
m.plant(P, '.R', (-.78, -.26), -10, legs=('fore1', 'fore2', 'paw'), bend=1)
m.plant(P, '.L', (.82, 1.0), 12)
m.plant(P, '.R', (-.82, .70), -14)
m.stance(P)
for q in ('.L', '.R'):
    m.ik('paw' + q, ('fore1' + q, 'fore2' + q, 'paw' + q))
    m.ik('foot' + q, ('leg1' + q, 'leg2' + q, 'foot' + q))

# ---- effects: the breath, four lengths of it, and where it lands
FIRE = ('#ff7a2e', '#ffb03a', '#ffe08a', '#ff5a1e', '#35d0f2')
BLOW = {'hips': dict(loc=(0, -.26, -.12), rot=(6, 0, 0)), 'chest': (7, 0, 0), 'neck1': (14, 0, -6), 'neck2': (10, 0, -8), 'neck3': (2, 0, -8), 'head': (-22, 0, -6)}
A, Z = m.where(P, BLOW, 'head', (0, -2.35, 2.44)), np.array([0, -6.4, .5])
rs = np.random.RandomState(4)
for i in range(4):
    p = A + (Z - A) * i / 4
    m.bone(f'fx_fire{i}', p, p + (0, 0, .3), 'root')
    pts = []
    for k in range(30):
        t = (i + rs.uniform(0, 1)) / 4
        w = .10 + .50 * t
        g, r = rs.uniform(0, 6.28), w * rs.uniform(.1, 1) ** .6
        c = A + (Z - A) * t
        pts.append((*np.round((c + (math.cos(g) * r, 0, math.sin(g) * r)) / .03) * .03, .10 + .15 * t * rs.uniform(.6, 1.2)))
    m.cubes_fx(f'fx_fire{i}', pts, colours=FIRE, seed=i)
m.bone('fx_land', (0, -6.4, .1), (0, -6.4, .5), 'root')
m.fx_ring('fx_land', (0, -6.4, .08), 1.3, 26, .17, colours=FIRE)
m.fx_crumbs('fx_land', (0, -6.4, .6), 1.0, 30, (.08, .18), colours=FIRE)
m.bone('fx_ward', (0, 0, .06), (0, 0, .4), 'root')
m.fx_ring('fx_ward', (0, .3, .08), 2.3, 44, .16)

wag = lambda a, c=1: [dict(bones=tail, axis='z', amp=a, cycles=c, lag=.13)]
fl = lambda a, b=0, c=0, y=0: {**both('wing1', y, a, 0), **both('wing2', 0, b, 0), **both('wing3', 0, c, 0)}
bob = {f'bit{i}{a}': dict(loc=(0, .03, (.06, -.05, .05)[i]), rot=(30, 0, 40)) for i in range(3) for a in 'LR'}
m.clip('idle', 90, {45: {'hips': dict(loc=(0, 0, -.04)), 'chest': (2, 0, 0), 'neck1': (3, 0, -2), 'neck2': (-2, 0, -3), 'head': (3, 0, -4), 'jaw': (4, 0, 0), **fl(7, 4, 5), **bob}}, wave=wag(6), loop=True)
m.clip('attack', 74, keys({
    10: {'hips': dict(loc=(0, .16, -.08), rot=(-5, 0, 0)), 'chest': (-6, 0, 0), 'neck1': (-10, 0, 0), 'neck2': (-14, 0, 0), 'neck3': (-8, 0, 0), 'head': (18, 0, -4), 'jaw': (-6, 0, 0), **fl(-12, -10, -8)},
    20: {'hips': dict(loc=(0, .30, -.04), rot=(-11, 0, 0)), 'chest': (-10, 0, 0), 'neck1': (-16, 0, -4), 'neck2': (-18, 0, -6), 'neck3': (-8, 0, -6), 'head': (24, 0, -6), 'jaw': (-6, 0, 0), **fl(-22, -22, -16)},
    27: {**BLOW, 'jaw': (30, 0, 0), **fl(34, 14, 14)},
    44: {**BLOW, 'jaw': (33, 0, 0), **fl(26, 8, 8)},
    54: {'hips': dict(loc=(0, -.05, -.04), rot=(1, 0, 0)), 'chest': (2, 0, 0), 'neck1': (4, 0, 0), 'neck2': (2, 0, 0), 'head': (-4, 0, 0), 'jaw': (6, 0, 0), **fl(4)}}, m.click(26, 46)), wave=wag(9),
    fx=[*(dict(bone=f'fx_fire{i}', start=25 + i * 2, peak=28 + i * 2, hold=42 + i, end=47 + i) for i in range(4)), dict(bone='fx_land', start=31, peak=37, hold=44, end=52)], hit=33)
low = {'hips': dict(loc=(0, .10, -.12)), 'chest': (4, 0, 0), 'neck1': (-10, 0, 0), 'neck2': (-8, 0, 0), 'head': (16, 0, -4), 'jaw': (-6, 0, 0), **fl(-8, 20, 24)}
body = [n for n in m.chunks if n not in ('loose',) and n[:3] not in ('pawL'[:3], 'foo', 'win')]
wings = [n for n in m.chunks if n.startswith('wing')]
m.clip('defend', 72, keys({7: low, 16: low, 44: low, 60: {'hips': dict(loc=(0, 0, -.03))}},
    m.burst(9, 32, 40, body, out=.55, up=.42, stagger=9, centre=(0, .3, .9), most=.85, spin=5), m.burst(9, 32, 42, wings, out=.30, up=0, stagger=7, centre=(0, .3, 1.9), most=.7, spin=6)),
    wave=wag(4), fx=[dict(bone='fx_ward', start=7, peak=14, hold=40, end=49)], guard=(10, 43))
m.clip('summon', 66, keys(m.gather(52, body, far=1.9, fly=9), m.gather(56, wings, far=2.2, first=20, fly=10, seed=8),
    {0: {**fl(30), 'jaw': (0, 0, 0)}, 46: {**fl(24), 'neck1': (0, 0, 0), 'head': (0, 0, 0)}, 56: {**fl(-14, -12, -10), 'neck1': (-6, 0, 0), 'neck2': (-6, 0, 0), 'head': (-10, 0, 0), 'jaw': (24, 0, 0)}}))

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=56, yaw=34, pitch=14, zoom=1.12))
