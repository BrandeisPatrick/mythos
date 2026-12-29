"""Draxelor, the First Boss: a dragon of cubes whose breath is made of the same cubes as itself."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('draxelor', 'Draxelor, the First Boss', attribute='FIRE', type='Arcade Dragon', level=8, atk=3000, defense=2300,
          accent='#ff7a2e', range='ranged',
          lore='Before there was a second screen there was only this one, and it was at the end of it. Every hero since has been drawn a little braver because of it.')
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', c(0, 6, 11), c(0, 6, 15), 'root')
m.bone('chest', c(0, 2, 12), c(0, -3, 14), 'hips')
neck = m.chain('neck', [c(0, -5, 16), c(0, -8, 20), c(0, -8, 23), c(0, -8, 26)], 'chest')
m.bone('head', c(0, -8, 26.5), c(0, -14, 28), neck[-1])
m.bone('jaw', c(0, -10, 25.5), c(0, -17, 25), 'head')
tail = m.chain('tail', [c(0, 12, 11), c(0, 17, 8), c(3, 22, 5), c(9, 25, 3), c(16, 24, 3)], 'hips')
STEP = {'.L': (-2, 1), '.R': (1, -1)}                                        # how far each foot stands before (-) or behind its joint: front, back
for q, side in ((1, '.L'), (-1, '.R')):
    f, h = STEP[side]
    m.bone('fore1' + side, c(5.5 * q, -3, 11), c(5.5 * q, -2 + f, 6.5), 'chest')
    m.bone('fore2' + side, c(5.5 * q, -2 + f, 6.5), c(5.5 * q, -4 + f, 1.5), 'fore1' + side)
    m.bone('paw' + side, c(5.5 * q, -4 + f, 1.5), c(5.5 * q, -7 + f, .3), 'fore2' + side)
    m.bone('leg1' + side, c(5.5 * q, 8, 10), c(5.5 * q, 7 + h, 5.5), 'hips')
    m.bone('leg2' + side, c(5.5 * q, 7 + h, 5.5), c(5.5 * q, 9 + h, 1.5), 'leg1' + side)
    m.bone('foot' + side, c(5.5 * q, 9 + h, 1.5), c(5.5 * q, 6 + h, .3), 'leg2' + side)
    m.chain('wing', [c(4 * q, 3, 17), c(11 * q, 3, 30), c(16 * q, 4, 28), c(26 * q, 5, 23)], 'chest', side)

# ---- trunk: shoulders in front, haunches behind; white plates below, scales above, a dark saddle with the sign
tr = Vox().ball((0, -1, 12), (5.4, 5.8, 5.2), 'c', 2.7).ball((0, 7, 11), (4.8, 6.0, 4.6), 'c', 2.7)
tr.swap('s', lambda x, y, z: z >= 14).swap('w', lambda x, y, z: abs(x) <= 2 and (z <= 8 or y <= -5 and z <= 14)).swap('d', lambda x, y, z: abs(x) in (3, 4) and z <= 8)
tr.box((-3, 3), (-2, 6), (14, 16), 'k').draw('top', ['ddddd'] * 6, at=(-2, 5))
tr.draw('front', ['.aaa.', 'aeeea', 'aeeea', '.aea.', '..a..'], at=(-2, 14))
fr = Vox({q: l for q, l in tr.c.items() if q[1] <= 2})
bk = Vox({q: l for q, l in tr.c.items() if q[1] > 2})
m.part('front', fr, 'chest', chunks=4)
m.part('back', bk, 'hips', chunks=3)
big = [''.join(ch * 2 for ch in r).replace('a', 'w') for r in SIGN for _ in (0, 1)]
for n in ('front', 'back'):
    m.ink(n, 'top', big, at=(-1.5, 3.5), lift=.008)

# ---- neck: three blocks, plates in front, a comb behind
for i, (y, z, w) in enumerate((((-8, -3), (16, 19), 3), ((-10, -6), (20, 22), 2), ((-10, -6), (23, 26), 2))):
    v = Vox().box((-w, w), y, z, 's').cut(lambda a, b, h: abs(a) == w and b in y)
    v.swap('w', lambda a, b, h: abs(a) <= 1 and b == y[0])
    v.box(0, (y[1] + 1, y[1] + 2), (z[1] - 1, z[1]), 'a').box(0, y[1] + 1, z[1] - 2, 'a')
    m.part(f'neck{i}', v, neck[i], chunks=2)

# ---- head: long muzzle, white brows and horns, eyes that look out from under them
hd = Vox().box((-3, 3), (-12, -7), (23, 26), 'c').box((-2, 2), (-19, -13), (23, 24), 'c').box((-2, 2), (-16, -13), 25, 'c').box((-1, 1), (-13, -7), 27, 's')
hd.cut(lambda x, y, z: abs(x) == 3 and (y == -7 or z == 23 and y < -9)).box((-1, 1), (-19, -18), 25, 'c')
hd.box((2, 3), (-13, -9), 27, 'w').box((-3, -2), (-13, -9), 27, 'w').box((-1, 1), (-15, -14), 26, 'c')
for q in (1, -1):
    hd.box(3 * q, (-12, -10), (25, 26), 'k')
    hd.c[3 * q, -12, 25] = hd.c[3 * q, -11, 25] = 'e'
    hd.c[3 * q, -12, 24] = hd.c[2 * q, -19, 24] = 'k'
    hd.box((2 * q, 3 * q), (-9, -5), 28, 'w').box((2 * q, 3 * q), (-6, -3), 29, 'w').box(3 * q, (-4, -1), 30, 'w').box((3 * q, 4 * q), (-7, -4), 24, 'd').box(4 * q, (-5, -2), 25, 'a')
    for y in (-19, -17, -15):
        hd.c[2 * q, y, 22] = 'w'
hd.box(0, (-11, -8), 28, 'a').box(0, (-9, -6), 29, 'a').move(z=4)
m.part('head', hd, 'head', chunks=3)
m.ink('head', 'front', ['xx..', 'xx..'], at=(3, 29), x='#fff2da')
m.ink('head', 'front', ['..xx', '..xx'], at=(-3, 29), x='#fff2da')
m.ink('head', 'side', ['xx..', 'xx..'], at=(-12, 29), x='#fff2da')
m.part('jaw', Vox().box((-1, 1), (-18, -10), 25, 'a').box((-2, 2), (-18, -8), 24, 'd').cut(lambda x, y, z: abs(x) == 2 and y == -18).box((-1, 1), (-16, -11), 23, 'd'), 'jaw')
for q, a in ((1, 'L'), (-1, 'R')):
    for i, (x, y, z, o) in enumerate(((3, 0, 35, (0, .1, .1)), (3, 1, 35, (0, .3, .2)), (4, -1, 30, (.1 * q, .2, 0)))):
        m.loose(f'bit{i}{a}', Vox({(x * q, y, z): 'wwa'[i]}), 'head', o)

# ---- tail: down in steps and round to its left, a blade like a flame at the end
TP, TS = [(0, 12, 11), (0, 17, 8), (3, 22, 5), (9, 25, 3), (13, 25, 3)], [(5, 3, 5), (5, 3, 4), (3, 3, 3), (3, 3, 2), (2, 3, 2)]
for i in range(4):
    v = Vox().bar(TP[i:i + 2], TS[i:i + 2], 's')
    under = {}
    for x, y, z in v.c:
        under[x, y] = min(z, under.get((x, y), 99))
    v.swap('w', lambda x, y, z: z == under[x, y])
    if i < 3:
        x, y, z = (np.add(TP[i], TP[i + 1]) / 2).round().astype(int)
        t = max(k for a, b, k in v.c if (a, b) == (x, y))
        v.box(x, (y, y + 1), t + 1, 'a').box(x, y + 1, t + 2, 'a')
    else:
        v.slab('top', ['..aa....', '...aaa..', 'wwwwaaaa', 'wwwwwaaa', '...aaa..', '..aa....'], (13, 27), (2, 3))
    m.part(f'tail{i}', v, tail[i], chunks=2 if i in (0, 3) else 1)

# ---- legs: heavy above, dark below
for q, a in ((1, 'L'), (-1, 'R')):
    f, h = STEP['.' + a]
    put = lambda name, v, bone, n=1: m.part(name + a, v if q > 0 else v.mirror(), f'{bone}.{a}', n)
    up = Vox().ball((5.5, -3, 10), (2.4, 3.4, 4.2), 'c', 3.5).bar([(5.5, -2.5, 9), (5.5, -2 + f, 6)], (4, 4, 2), 'c').swap('s', lambda x, y, z: z > 10)
    put('fup', up, 'fore1', 2)
    put('flow', Vox().bar([(5.5, -2 + f, 5), (5.5, -3.5 + f, 2)], (4, 3, 1), 'd').box((4, 7), -4 + f, (4, 6), 'w'), 'fore2')
    put('paw', Vox().box((4, 7), (-7 + f, -2 + f), (0, 1), 'k').cut(lambda x, y, z: z == 1 and y < -5 + f).box(4, -8 + f, 0, 'w').box(7, -8 + f, 0, 'w'), 'paw', 0)
    th = Vox().ball((5.5, 8, 9), (2.4, 4.0, 4.2), 'c', 3).bar([(5.5, 7.5, 8), (5.5, 7 + h, 5)], (4, 4, 2), 'c').swap('s', lambda x, y, z: z > 9)
    put('thigh', th, 'leg1', 2)
    put('hock', Vox().bar([(5.5, 7.5 + h, 4), (5.5, 9 + h, 2)], (4, 3, 1), 'd').box((4, 7), 5 + h, (4, 5), 'w'), 'leg2')
    put('foot', Vox().box((4, 7), (5 + h, 10 + h), (0, 1), 'k').cut(lambda x, y, z: z == 1 and y < 7 + h).box(4, 4 + h, 0, 'w').box(7, 4 + h, 0, 'w'), 'foot', 0)

# ---- wings, raised like a banner: one flat picture each, a white arm, black fingers, a skin that burns along its rim; every field stands one cube further back
WRIST = (11, 31)
top = lambda x: np.interp(x, (4, 11, 15, 19, 23, 27), (17, 31, 32, 31, 28, 22)) if x > 11 else np.interp(x, (4, 6, 9, 11), (17, 22, 28, 31))
RIM = [(3, 13), (10, 12), (19, 14), (27, 22)]                                # where the fingers end; between them the skin hangs in bows
def rim(x):
    i = max(k for k in range(3) if x >= RIM[k][0])
    (x0, z0), (x1, z1) = RIM[i], RIM[i + 1]
    t = (x - x0) / (x1 - x0)
    return z0 + (z1 - z0) * t + 3.6 * math.sin(math.pi * t) ** .8
cells = {}
for x in range(4, 28):
    zt, zb = int(round(top(x))), int(round(rim(x)))
    for z in range(min(zb, zt), zt + 1):
        g = (z - zb) / max(zt - zb, 1)
        cells[x, z] = 'a' if z == zb else 'd' if g < .46 + .10 * ((x + z) % 2) else 'c'
for fx_, fz in RIM[1:3]:                                                        # fingers from the wrist to the rim
    n = max(abs(fx_ - WRIST[0]), abs(fz - WRIST[1]))
    way = [(int(round(WRIST[0] + (fx_ - WRIST[0]) * t)), int(round(WRIST[1] + (fz - WRIST[1]) * t))) for t in np.linspace(0, 1, n + 1)]
    for p, q in zip(way, way[1:] + way[-1:]):
        cells[p] = cells[p[0], q[1]] = 'k'
W = [Vox(), Vox(), Vox()]
for (x, z), l in cells.items():
    i = 0 if x <= WRIST[0] - (31 - z) * .05 else 1 if x < WRIST[0] + (31 - z) * .47 + 1 else 2
    W[i].c[x, 3 + i, z] = l
    if z >= round(top(x)) - 1 or (x <= 11 and z >= round(top(min(x + 1, 11))) - 2 and x + 1 <= 11):
        W[i].c[x, 3 + i, z] = W[i].c[x, 2 + i, z] = 'w'
W[1].box((10, 12), (2, 3), (32, 33), 'a').box(11, (2, 3), 34, 'a')
for q, a in ((1, 'L'), (-1, 'R')):
    for i in range(3):
        m.part(f'wing{i}{a}', W[i] if q > 0 else W[i].mirror(), f'wing{i + 1}.{a}', chunks=1)
P = m.hovering()
m.stance(P)
for q in ('.L', '.R'):
    m.ik('paw' + q, ('fore1' + q, 'fore2' + q, 'paw' + q))
    m.ik('foot' + q, ('leg1' + q, 'leg2' + q, 'foot' + q))

# ---- effects: the breath, four lengths of it, and where it lands
FIRE = ('#ff7a2e', '#ffb03a', '#ffe08a', '#ff5a1e', '#35d0f2')
BLOW = {'hips': dict(loc=(0, -.30, -.12), rot=(4, 0, 0)), 'chest': (6, 0, 0), 'neck1': (22, 0, 0), 'neck2': (14, 0, 0), 'neck3': (4, 0, 0), 'head': (-24, 0, 0)}
A, Z = m.where(P, BLOW, 'head', c(0, -20, 25.5)), np.array([0, -6.4, .6])
rs = np.random.RandomState(4); W_ = (Z - A) / np.linalg.norm(Z - A)
m.bone('fx_fire0', A, A + W_ * .3, 'root')                                       # the stream: one body of cubes from the mouth to the ground, it grows out of the mouth
core = [(*np.round((A + (Z - A) * t + (rs.uniform(-1, 1) * .07 * t, 0, rs.uniform(-1, 1) * .07 * t)) / .03) * .03, .15 + .40 * t) for t in np.linspace(0, .98, 34)]
m.cubes_fx('fx_fire0', core, colours=('#ffe08a', '#fff2c0', '#ffc24a'), seed=1)
rim = []
for t in np.linspace(.02, 1, 52):
    g = t * 60 + rs.uniform(0, 1.5); r = .09 + .34 * t; rim.append((*np.round((A + (Z - A) * t + (math.cos(g) * r, 0, math.sin(g) * r)) / .03) * .03, .09 + .20 * t * rs.uniform(.7, 1.1)))
m.cubes_fx('fx_fire0', rim, colours=FIRE, seed=2)
for i in range(1, 4):                                                            # lumps that run along it
    m.bone(f'fx_fire{i}', A, A + (0, 0, .3), 'root')
    m.cubes_fx(f'fx_fire{i}', [(*(A + (math.cos(k * 1.05) * .30, rs.uniform(-.35, .35), math.sin(k * 1.05) * .30)), rs.uniform(.12, .24)) for k in range(12)], colours=FIRE, seed=i + 3)
m.bone('fx_land', (0, -6.4, .1), (0, -6.4, .5), 'root')
m.fx_ring('fx_land', (0, -6.4, .08), 1.3, 26, .17, colours=FIRE)
m.fx_crumbs('fx_land', (0, -6.4, .6), 1.0, 30, (.08, .18), colours=FIRE)
m.bone('fx_ward', (0, 0, .06), (0, 0, .4), 'root')
m.fx_ring('fx_ward', (0, .3, .08), 2.3, 44, .16)

wag = lambda a, c=1: [dict(bones=tail, axis='z', amp=a, cycles=c, lag=.13)]
fl = lambda a, b=0, c=0: {**both('wing1', 0, a * .3, -a), **both('wing2', 0, 0, -b), **both('wing3', 0, 0, -c)}        # they beat forward and back
bob = {f'bit{i}{a}': dict(loc=(0, .03, (.06, -.05, .05)[i])) for i in range(3) for a in 'LR'}
m.clip('idle', 90, {45: {'hips': dict(loc=(0, 0, -.04)), 'chest': (2, 0, 0), 'neck1': (3, 0, -2), 'neck2': (-2, 0, -3), 'head': (3, 0, -4), 'jaw': (4, 0, 0), **fl(4, 3, 3), **bob}}, wave=wag(4), loop=True)


def stream():
    """The fire grows out of the mouth to the ground in seven frames, stays one stream with lumps running along it, and at the end its near end follows the rest."""
    out = {}
    for f in range(24, 53):
        long = float(np.interp(f, [25, 33], [.02, 1])); wide = float(np.interp(f, [25, 28, 43, 48], [.3, 1, 1, .02])) * (1 + .06 * math.sin(f * 2.1)); gone = float(np.interp(f, [42, 49], [0, 1]))
        p = {'fx_fire0': dict(loc=tuple((Z - A) * gone * .95), scale=(wide, max(long * (1 - gone), .01), wide) if 25 <= f < 49 else .001)}
        for i in (1, 2, 3):
            u = (f - 25 - i * 2.7) / 8.5; u = u - math.floor(max(u, 0)) if f < 43 else u - 1; on = f >= 25 + i * 2.7 and f < 50 and 0 <= u < 1
            p[f'fx_fire{i}'] = dict(loc=tuple((Z - A) * min(max(u, 0), 1)), rot=(f * 31, 0, 0), scale=(.25 + .95 * u) * min(1, u * 8, (1 - u) * 6) + .001 if on else .001)
        out[f] = p
    return out


m.clip('attack', 74, keys({
    10: {'hips': dict(loc=(0, .16, -.08), rot=(-5, 0, 0)), 'chest': (-6, 0, 0), 'neck1': (-10, 0, 0), 'neck2': (-14, 0, 0), 'neck3': (-8, 0, 0), 'head': (18, 0, -4), 'jaw': (-6, 0, 0), **fl(-12, -10, -8)},
    20: {'hips': dict(loc=(0, .30, -.04), rot=(-11, 0, 0)), 'chest': (-10, 0, 0), 'neck1': (-16, 0, -4), 'neck2': (-18, 0, -6), 'neck3': (-8, 0, -6), 'head': (24, 0, -6), 'jaw': (-6, 0, 0), **fl(-14, -14, -12)},
    27: {**BLOW, 'jaw': (30, 0, 0), **fl(42, 14, 16)},
    44: {**BLOW, 'jaw': (33, 0, 0), **fl(36, 10, 12)},
    54: {'hips': dict(loc=(0, -.05, -.04), rot=(1, 0, 0)), 'chest': (2, 0, 0), 'neck1': (4, 0, 0), 'neck2': (2, 0, 0), 'head': (-4, 0, 0), 'jaw': (6, 0, 0), **fl(4)}}, m.click(26, 46), stream()), wave=wag(9),
    fx=[dict(bone='fx_land', start=31, peak=37, hold=44, end=52)], hit=33)
low = {'hips': dict(loc=(0, .10, -.12)), 'chest': (4, 0, 0), 'neck1': (-10, 0, 0), 'neck2': (-8, 0, 0), 'head': (16, 0, -4), 'jaw': (-6, 0, 0), **fl(-8, 20, 24)}
body = [n for n in m.chunks if n != 'loose' and n[:4] != 'wing']
wings = [n for n in m.chunks if n.startswith('wing')]
m.clip('defend', 72, keys({7: low, 16: low, 44: low, 60: {'hips': dict(loc=(0, 0, -.03))}},
    m.burst(9, 32, 40, body, out=.55, up=.42, stagger=9, centre=(0, .3, .8), most=.9), m.burst(9, 32, 42, wings, out=.30, up=0, stagger=7, centre=(0, .3, 1.9), most=.8)),
    wave=wag(4), fx=[dict(bone='fx_ward', start=7, peak=14, hold=40, end=49)], guard=(10, 43))
m.clip('summon', 66, keys(m.gather(52, body, far=1.9, fly=9), m.gather(56, wings, far=2.2, first=20, fly=10, seed=8),
    {0: {**fl(30), 'jaw': (0, 0, 0)}, 46: {**fl(24), 'neck1': (0, 0, 0), 'head': (0, 0, 0)}, 56: {**fl(-10, -8, -8), 'neck1': (-6, 0, 0), 'neck2': (-6, 0, 0), 'head': (-10, 0, 0), 'jaw': (24, 0, 0)}}))

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=56, yaw=34, pitch=14, zoom=1.12))
