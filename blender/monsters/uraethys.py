"""Uraethys, the cobra from a king's brow: one coil, one great painted hood. The body is two tubes; every scale and stone is paint."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Quad('uraethys', 'Uraethys, Cobra of the Brow', deck='Egypt', role='small', attribute='FIRE', type='Reptile', level=4, atk=1600, defense=1500, accent='#ffc63a', range='ranged',
         lore='For three hundred years she sat on the foreheads of kings and heard what they were thinking. She came down of her own accord.')
# the raised part, in the plane x = 0: (y, z), half width, half depth
RP = [((.16, .10), .125, .125), ((.20, .30), .130, .125), ((.16, .50), .135, .115), ((.08, .70), .175, .100), ((.02, .90), .290, .078), ((.0, 1.08), .340, .068), ((-.02, 1.26), .275, .072), ((-.07, 1.40), .150, .085), ((-.16, 1.50), .095, .085)]
P3 = [(0, y, z) for (y, z), _, _ in RP]
m.bone('root', (0, 0, 0), (0, 0, .2))
nb = m.chain('r', [P3[0], P3[2], P3[3], P3[4], P3[6]], 'root')
m.bone('neck', P3[6], P3[8], nb[-1])
HD = A(0, -.24, 1.555)
m.bone('head', P3[8], (0, -.30, 1.60), 'neck'); m.bone('jaw', (0, -.17, 1.50), (0, -.40, 1.48), 'head')
up = tube(P3, [(w, d) for _, w, d in RP], 44, 8, up=(0, 1, 0), sharp=180)
cz = spline(np.array(P3), 8)
SL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cz, axis=0), axis=1))])
wd = spline(np.array([[w, d] for _, w, d in RP]), 8)[:, 0]
up.v[:, 1] -= .55 * np.maximum(np.abs(up.v[:, 0]) - .12, 0) ** 2 / .2       # the edges of the hood curl forward
LT = SL[-1]


def hood(t):
    s, x, ax = t.z, t.wx, np.abs(t.wx)
    k = np.clip(s / LT, 0, 1)
    front = t.n[:, 1] < 0
    w = np.interp(s, SL, wd)
    lapis(t, .30 + .6 * k)
    # back: rows of scales, small and even
    r_, sh, id_ = t.scales(t.around('z', on=(t.x, t.y, t.z)) if False else x, s, .062, 1.2)
    back = 1 - front * 1.0
    quiet = t.soft(.62 - k, .1)
    t.shade(.45, sh * back * (1 - quiet * .0), '#0a0a40'); t.raise_(.006, r_ * back)
    # a plain gold sign on the back: a sun over a lotus
    # front: belly plates of sandstone and gold
    b = t.soft(.085 + .02 * k - ax) * front
    f = (s / .066) % 1
    t.paint(t.ramp(f, [(0, SAND0), (.25, SAND1), (1, SAND2)]), b); t.raise_(.007, f * b)
    # the hood: three columns of cells on each side, in the family's order, following its edge
    on = t.soft(np.minimum(s - .56, 1.42 - s)) * front
    inn, out = .085 + .02 * k, np.maximum(w * .93, .09)
    q = np.clip((ax - inn) / np.maximum(out - inn, 1e-3), 0, 1.2)
    wide = out - inn
    c = np.floor(np.clip(q, 0, .999) * 3)
    d = np.minimum((.5 - np.abs(np.clip(q, 0, 1) * 3 - c - .5)) * wide / 3, cells(s + ax * .45, s, .092, 9, 0)[0])
    m_ = on * t.soft(ax - inn) * t.soft(out - ax)
    inlay(t, d, THREE, m_, .012, (c + .5) / 3)
    ridge(t, ax - inn, .018, .008, front * t.soft(1.46 - s))
    e = t.soft(ax - out + .004) * t.soft(np.minimum(s - .50, 1.44 - s)); gold(t, e); t.raise_(.008, e)
    # the collar, where the hood begins
    a = np.arctan2(x, -(t.wy - np.interp(s, SL, cz[:, 1]) ))
    t.r = np.full(len(s), .14, np.float32)
    v = .575 - s
    collar(t, a, np.clip(v, .001, .229), .23, t.soft(np.minimum(v, .23 - v)), n=26)


m.add(up.paint('#ffffff').use('bone').surface('smooth').brush(hood), bones=nb + ['neck'], power=5)

# ---- a gold sun over a lotus on the back of the hood would look like a face; a column of signs does not
# ---- the coil on the ground
a = np.linspace(-.35, 2 * pi * 1.42, 26)
rr = np.interp(a, [a[0], .6, 4.5, a[-1]], [.10, .26, .46, .72])
zz = np.interp(a, [a[0], .5, 3.2, a[-1]], [.16, .13, .125, .045])
Cp = np.stack([rr * sin(a), .20 + rr * cos(a), zz], 1)
rad = np.interp(a, [a[0], .5, 5.0, 8.0, a[-1]], [.115, .125, .120, .060, .012])
co = tube(Cp, rad, 26, 5, sharp=180)
CL = co.p0[:, 2].max()


def coil(t):
    s = t.z
    a_ = np.arctan2(t.n[:, 2], 1e-3 + np.hypot(t.n[:, 0], t.n[:, 1]))
    lapis(t, np.clip(.45 + .4 * t.n[:, 2], 0, 1))
    u = np.arctan2(t.y, t.x) * .11
    r_, sh, id_ = t.scales(u, s, .062, 1.2)
    t.shade(.40, sh, '#0a0a40'); t.raise_(.006, r_)
    b = t.soft(-.55 - t.n[:, 2], .04); t.paint(SAND1, b)
    for i in range(6):
        bands(t, s, .55 + i * .56, t.soft(s - .3), .036, .012)
    gold(t, t.soft(s - CL + .30)); 
    for q in (.30, .24, .18):
        ridge(t, s - CL + q, .02, .006)


m.bone('coil', (0, .2, .02), (0, .2, .2), 'root')
tb = m.chain('tl', [Cp[14], Cp[18], Cp[21], Cp[25]], 'coil')
kk = co.p0[:, 2]
c14, c18, c21 = (np.interp(i, np.arange(26), np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Cp, axis=0), axis=1))])) for i in (15, 18, 21))
w1, w2, w3 = smoothstep(kk, c14 - .15, c14 + .15), smoothstep(kk, c18 - .12, c18 + .12), smoothstep(kk, c21 - .10, c21 + .10)
co.w = ('map', {'coil': 1 - w1, tb[0]: w1 * (1 - w2), tb[1]: w1 * w2 * (1 - w3), tb[2]: w1 * w2 * w3}, 0)
m.add(co.paint('#ffffff').use('bone').surface('smooth').brush(coil))

# ---- the head: a flat wedge, broad behind the eyes
q_ = lambda x, y, z: HD + A(x, y, z)
sk = [ball((.118, .135, .078), 28, 18).move(*q_(0, .03, .0)), tube([q_(0, .04, .0), q_(0, -.10, -.005), q_(0, -.21, -.022)], [(.115, .072), (.098, .060), (.062, .036)], 24, 6)]
for s_ in (1, -1):
    sk.append(tube([q_(s_ * .085, .06, .052), q_(s_ * .092, -.04, .058), q_(s_ * .062, -.14, .035)], [.020, .030, .014], 10, 5))


def crown(t):
    x, y, z = np.abs(t.wx), t.wy - HD[1], t.wz - HD[2]
    lapis(t, np.clip(.55 + 4 * z, 0, 1))
    lip = t.soft(-.022 - z) * t.soft(-t.n[:, 2] + .3); t.paint(CARN0, t.soft(-t.n[:, 2] - .72))
    gold(t, t.soft(.012 - np.abs(z + .030 + .10 * np.clip(-y - .1, 0, 1) * .4)) * (np.abs(t.n[:, 2]) < .8))
    r = np.hypot(x, y + .03); top = t.n[:, 2] > .3
    gold(t, t.soft(.045 - r) * top); inlay(t, .040 - r, REDS, t.soft(.040 - r) * top, .010)
    l = t.line([(.0, -.085), (.030, -.12), (.050, -.09), (.075, .0), (.070, .09)], .014, 'top', on=(x, y, z), soft=.003); gold(t, l); t.raise_(.004, l)
    kohl(t, [(-.16, .000), (-.11, .024), (-.05, .020), (.02, -.004), (.08, -.002)], 'side', .022, (0 * y, y, z))
    n = t.soft(.010 - np.hypot(y + .185, z + .002)) * (x > .03); t.paint(KOHL, n)


m.add(beast(sk, .0115, 5, 3600).brush(crown), 'head')
jw = beast([tube([q_(0, .06, -.045), q_(0, -.08, -.058), q_(0, -.195, -.056)], [(.095, .030), (.078, .024), (.046, .016)], 22, 5)], .010, 3, 1400)
m.add(jw.brush(lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, SAND2), (.2, SAND1), (.5, CARN), (1, CARN0)])), ridge(t, t.wz - HD[2] + .040, .012, .003, (t.n[:, 2] < .6) * 1.0))), 'jaw')
for s_ in (1, -1):
    almond(m, q_(s_ * .100, -.075, .022), (s_ * .85, -.50, .15), (0, .05, 1), 'head', .075)
    m.add(tube([q_(s_ * .038, -.165, -.030), q_(s_ * .038, -.170, -.058), q_(s_ * .036, -.155, -.088)], [.011, .008, 0], 8, 4, sharp=180).paint('#fff6dc').use('bone'), 'head')

# ---------------------------------------------------------------- effects: a sun that she breathes
fxbone(m, 'fx_orb', d=(0, 0, 1)); m.add(ball(.15, 20, 14).move(0, 0, .5).paint('#fff0b0', alpha=.95).use('fx'), 'fx_orb')
g = ball(.23, 20, 14).move(0, 0, .5).paint('#ffb53c', alpha=.38).use('fx'); m.add(g, 'fx_orb')
for i in range(3):
    fxbone(m, f'fx_ring{i}'); m.add(sunring(.34 + .12 * i, .10).move(0, 0, .5), f'fx_ring{i}')
fxbone(m, 'fx_sun'); m.add(sunring(.80, .16).move(0, 0, .5), 'fx_sun'); m.add(sunring(.55, .05, al=.75).move(0, 0, .5), 'fx_sun')
fxbone(m, 'fx_dust'); m.add(sandring(.80, .4, .20, 44, 2).move(0, 0, .5), 'fx_dust')
fxbone(m, 'fx_swirl'); m.add(swirl(.85, 1.3, 1.5, .15, 40).move(0, 0, .5), 'fx_swirl')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(14, .42, .028, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement
def bend(a, head=None, y=0, jaw=0, z=0):
    """a: how far each part of the raised body leans forward."""
    p = {n: (v, 0, z / 4) for n, v in zip(nb, a)}
    p['neck'] = (a[4], y * .3, z * .3); p['head'] = ((-sum(a) if head is None else head), 0, y); p['jaw'] = (jaw, 0, 0)
    return p


def merged(keys, extra):
    out = {f: dict(p) for f, p in keys.items()}
    for f, p in extra.items():
        out.setdefault(f, {}).update(p)
    return out


m.stance({'head': (4, 0, 0)})
sway = dict(bones=nb + ['neck'], axis='z', amp=2.4, cycles=1, lag=.08)
tailw = dict(bones=tb, axis='z', amp=7, cycles=2, lag=.12)
m.clip('idle', 96, {0: {}, 48: bend((-2, 1, 2, 1, 1), -3, 0), 96: {}}, wave=[sway, dict(bones=nb + ['neck'], axis='y', amp=2.2, cycles=1, lag=.10, phase=.25), tailw], loop=True)

ATT, HIT = 62, 34
fx = {}
MO = A(0, -1.10, 1.02); T_ = A(0, -6.2, 1.25)
show(fx, 'fx_orb', (15, .1, to((0, .22, 1.58))), (21, .75, to((0, .26, 1.60))), (24, .85, to((0, -.55, 1.45))), (26, 1.0, to(MO)), (HIT, 1.35, to(T_)), (HIT + 4, 1.7, to(T_)), (HIT + 7, .05, to(T_)))
for i in range(3):
    f0 = 26 + 2 * i; p = MO + (T_ - MO) * (.12 + .3 * i)
    show(fx, f'fx_ring{i}', (f0, .3, to(p)), (f0 + 4, 1.0, to(p)), (f0 + 10, 1.35, to(p)), (f0 + 13, .03, to(p)))
show(fx, 'fx_sun', (HIT, .3, to(T_)), (HIT + 5, 1.0, to(T_)), (HIT + 12, 1.5, to(T_)), (HIT + 16, .03, to(T_)))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(T_)), (HIT + 6, 1.3, to(T_ + A(0, .1, .2))), (HIT + 15, 1.8, to(T_ - A(0, 0, .3))), (HIT + 19, .05, to(T_ - A(0, 0, .8))))
show(fx, 'fx_dust', (22, .5, to((0, .1, .02))), (27, 1.1, to((0, .1, .02))), (35, (1.5, 1.5, .5), to((0, .1, .02))), (39, (1.7, 1.7, .03), to((0, .1, .02))))
m.clip('attack', ATT, merged({14: bend((-12, -8, -8, -4, 4), 6, jaw=4), 20: bend((-14, -10, -9, -4, 4), 4, jaw=30), 26: bend((26, 16, 14, 8, 4), -52, jaw=42), 33: bend((24, 15, 12, 8, 4), -50, jaw=36), 42: bend((14, 8, 6, 4, 2), -28, jaw=6)}, fx), wave=[tailw], hit=HIT)

DEF, GA, GB = 58, 11, 43
FL = lambda k: {nb[3]: dict(rot=(-4, 0, 0), scale=(k, 1, 1)), nb[2]: dict(rot=(-4, 0, 0), scale=(1 + (k - 1) * .5, 1, 1))}
D0 = {**bend((-6, -4, -4, -4, 6), 10, jaw=22), **FL(1.16)}
D1 = {**bend((-14, -8, -4, -4, 6), 18, jaw=26), **FL(1.2)}
fx = {}
SP = A(0, -.62, 1.02)
show(fx, 'fx_sun', (GA - 2, .2, to(SP)), (GA + 5, 1.0, to(SP)), (GB - 2, 1.04, to(SP)), (GB + 6, 1.4, to(SP)), (GB + 7, .03, to(SP)))
show(fx, 'fx_dust', (7, .5, to((0, .1, .02))), (12, 1.15, to((0, .1, .02))), (20, (1.5, 1.5, .5), to((0, .1, .02))), (24, (1.7, 1.7, .03), to((0, .1, .02))))
m.clip('defend', DEF, merged({GA: D0, 25: D0, 28: D1, 35: D0, GB: D0}, fx), wave=[tailw], guard=(GA, GB))

SUM = 60
LOW = {**bend((-40, 62, 46, 30, 14), -84), nb[3]: dict(rot=(30, 0, 0), scale=(.62, 1, 1)), nb[2]: dict(rot=(46, 0, 0), scale=(.8, 1, 1))}
TOP = {**bend((-8, -4, -4, -2, 4), 8, jaw=24), **FL(1.14)}
fx = {}
show(fx, 'fx_swirl', (3, (1, 1, .1), to((0, .15, 0))), (16, (1, 1, .8), to((0, .15, 0)), (0, 0, 100)), (30, (1.15, 1.15, 1.1), to((0, .15, 0)), (0, 0, 200)), (42, (1.7, 1.7, .05), to((0, .15, 0)), (0, 0, 260)))
show(fx, 'fx_sun', (28, .3, to((0, .16, 1.15))), (35, 1.0, to((0, .16, 1.15))), (45, 1.6, to((0, .16, 1.15))), (48, .03, to((0, .16, 1.15))))
m.clip('summon', SUM, merged({0: LOW, 14: LOW, 32: TOP, 42: TOP}, fx), wave=[tailw])

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=49, yaw=28, pitch=5, zoom=1.12), ao=0 if '--draft' in sys.argv else .5)
