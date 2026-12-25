"""Nepelikar, Keeper of the Sweet Well: a tropical pitcher plant (Nepenthes) as a pelican. The pouch of the beak is the pitcher: a jug with a ribbed, glossy lip, wine-red freckles
and a lid that never quite closes, which is the upper beak. Leaves whose midrib runs on as a tendril are the wings and the tail."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *
from forge import _stitch

m = Monster('nepelikar', 'Nepelikar, Keeper of the Sweet Well', deck='Garden', role='small', attribute='WATER', type='Plant', level=4, atk=1600, defense=1800, accent='#ffb03a',
            range='ranged', reach=5.9, lore='The well in his beak has never run dry, and travellers praise its sweetness. He listens politely until they lean over the edge to praise it once more.')
W0, W1, W2 = '#5a0c1e', '#a81c34', '#e8485a'
A = rig(m, hip=.66, waist=.74, chest=.98, neck=1.06, head=1.62, top=1.8, sh=.20, armz=1.04, elbow=(0.579, 0.205, 0.984), hand=(0.922, 0.442, 0.773), fist=(1.134, 0.601, 0.614), leg=.13, knee=.36, ankle=.09, foot=.2, y=.10)
m.bones['neck'] = (A_(0, -.02, 1.08), A_(0, -.10, 1.56), 'chest')
m.bones['head'] = (A_(0, -.10, 1.58), A_(0, -.36, 1.64), 'neck')
RIM, AX = A_(0, -.50, 1.56), unit(A_(0, -.34, -1))                          # the mouth of the jug and the way it hangs
m.bone('jug', A_(0, -.24, 1.56), A_(0, -.5, 1.2), 'head')
m.bone('lid', A_(0, -.22, 1.63), A_(0, -.7, 1.85), 'head')

# ---- the bird: an egg of a body, a bent neck, a small head
parts = [tube([(0, .52, .78), (0, .38, .80), (0, .14, .84), (0, -.10, .96), (0, -.20, 1.10), (0, -.12, 1.28), (0, -.02, 1.44), (0, -.06, 1.58), (0, -.20, 1.62)], [.06, (.18, .16), (.275, .25), (.235, .23), .145, .092, .082, .105, .115], 20, 5)]
for q in (1, -1):
    parts += [tube([(q * .11, .12, .74), (q * .135, .09, .54), (q * .13, .08, .34), (q * .13, .10, .10)], [.125, .078, .048, .046], 12, 4)]
    parts += rootfoot(q, .13, .10, .09, .24, .050, toes=(-26, 6, 40))
EX, EZ, EW, EH = .084, 1.665, .090, .044


def bodyart(t):
    stemart((G0, G1, G2), .1, 1.3, .05)(t)
    t.paint(G3, smoothstep(-t.wy, -.02, .16) * smoothstep(t.wz, .70, .9) * smoothstep(-t.wz, -1.12, -1.0) * .6)
    ang = np.arctan2(t.wx, -(t.wy + .06))
    sign(t, ang, 1.27 - t.wz, .30, ((t.wz > .85) & (t.wz < 1.3)) * 1., wide=.62)
    s, k = t.spots(.10, .020, 3, vary=.9)
    t.paint(W1, s * smoothstep(t.wz, 1.30, 1.45) * .8)
    t.paint(BARK1, smoothstep(-t.wz, -.16, -.03) * .75)
    for z in (.34,):
        t.paint(PALE2, t.band(t.wz, z, .02, .003)).raise_(.008, t.band(t.wz, z, .05, .014))


body = fuse(parts, voxel=.018, smooth=5, tris=7500).paint('#ffffff').surface('smooth')
m.add(body.brush(bodyart), bones=['hips', 'chest', 'neck', 'head'] + [f'{b}.{n}' for b in ('leg1', 'leg2', 'foot') for n in 'LR'], power=6)

# ---- the jug
D = .78


def ringpts(c, x, y, r, n=30, ry=1.):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return c + np.outer(np.cos(a) * r, x) + np.outer(np.sin(a) * r * ry, y), a


SD = A_(1, 0, 0)
rows, flat = [], []
Pc = spline([RIM, RIM + AX * D * .3, RIM + AX * D * .62 + A_(0, .02, 0), RIM + AX * D * .88 + A_(0, .10, 0), RIM + AX * D + A_(0, .24, .04)], 5)
rc = np.interp(np.linspace(0, 1, len(Pc)), [0, .12, .35, .60, .80, .93, 1], [.225, .205, .225, .260, .215, .12, .02])
T = unit(np.gradient(Pc, axis=0))
for p, r, tt, q in list(zip(Pc, rc, T, np.linspace(0, 1, len(Pc)))):
    y = unit(np.cross(tt, SD))
    v, a = ringpts(p, SD, y, r, ry=1.0)
    rows.append(v); flat.append(np.stack([a / (2 * pi), np.full(30, 1.), np.full(30, q)], 1))
inner = []
for k in range(9):                                                          # and back inside, down to the water
    p, r, tt = Pc[k], rc[k] - .022, T[k]
    v, a = ringpts(p, SD, unit(np.cross(tt, SD)), r)
    inner.append((v, np.stack([a / (2 * pi), np.full(30, -1.), np.full(30, k / len(Pc))], 1)))
R_ = [v for v, _ in inner[::-1]] + rows
F_ = [f for _, f in inner[::-1]] + flat
jug = _stitch(R_, False, 180, F_).use('bone').surface('smooth').paint('#ffffff')


def jugart(t):
    out = t.soft(t.y, .05)
    q = t.z
    t.paint(t.ramp(q, [(0, W2), (.25, W1), (.60, '#8a1a30'), (.80, W0), (.93, '#4a5a24'), (1, G1)]))
    s, k = t.spots(.085, .026, 4, vary=.95, jitter=.9)
    t.paint(t.pick(k, ['#ffb03a', '#ffcf6a', '#ff9a2a']), s * out * smoothstep(-q, -.80, -.45) * .95).raise_(.003, s * out)
    wing = np.minimum(np.abs(t.wx - .085), np.abs(t.wx + .085))             # the two fringed wings down the front of the real one
    f = t.soft(.010 - wing, .003) * smoothstep(-t.n[:, 1], .1, .4) * out * (q < .85)
    t.shade(.4, t.soft(.030 - wing, .012) * smoothstep(-t.n[:, 1], .1, .4) * out, W0).paint('#ffcf7a', f).raise_(.012, f)
    t.shade(.35, smoothstep(np.abs(t.n[:, 0]), .75, 1) * out * .6, W0)
    t.paint(t.ramp(q, [(0, '#ffe9a0'), (.35, '#ffb84a'), (.6, W1)]), 1 - out)


m.add(jug.brush(jugart), 'jug')
# the lip: thick, ribbed, rolled outwards and higher at the back
n = 44
a = np.linspace(0, 2 * pi, n, endpoint=False)
y0 = unit(np.cross(T[0], SD))
sec = np.linspace(0, 2 * pi, 10, endpoint=False)
V_, FF, P0 = [], [], []
for i, w in enumerate(a):
    o = SD * cos(w) + y0 * sin(w)
    big = .050 + .016 * max(0, -o[1])                                       # wider in front, where the prey slips
    c = RIM + o * .232 - AX * .012
    for s in sec:
        V_.append(c + o * cos(s) * big - AX * sin(s) * big * .62); P0.append((w, s, big))
for i in range(n):
    for j in range(10):
        FF.append((i * 10 + j, ((i + 1) % n) * 10 + j, ((i + 1) % n) * 10 + (j + 1) % 10, i * 10 + (j + 1) % 10))
lip = Geo(np.array(V_), FF, sharp=180)
if (lip.normals()[0] @ (lip.v[0] - lip.v[:10].mean(0))) < 0:
    lip.f = [f[::-1] for f in lip.f]


def lipart(t):
    p = np.stack([t.wx, t.wy, t.wz], 1) - RIM
    w = np.arctan2(p @ y0, p @ SD)
    r = np.hypot(p @ y0, p @ SD)
    t.paint(t.ramp(r, [(.17, '#a85a10'), (.23, '#ffa52e'), (.29, '#ffd070')]))
    k = np.abs(((w * 26 / (2 * pi)) % 1) - .5) * 2
    t.paint(W1, (1 - smoothstep(k, .25, .5)) * .75).shade(.4, smoothstep(k, .7, 1), W0).raise_(.006, 1 - smoothstep(k, .3, .9))
    t.light(.35, np.exp(-((r - .245) / .012) ** 2), '#ffe6d0')


m.add(lip.paint('#ffffff').use('gem').surface('smooth').brush(lipart).tile('lacquer', plain=True), 'jug')
wt = Geo(np.vstack([ringpts(RIM + AX * .10, SD, y0, .195)[0], RIM + AX * .095]), [(i, (i + 1) % 30, 30) for i in range(30)], sharp=180)
if wt.normals()[-1] @ AX > 0:
    wt.f = [f[::-1] for f in wt.f]
wt.col[:, :3] = mix('#ffd877', '#f08a1e', np.append(np.ones(30), 0.))
m.add(wt.use('glow:#ffb03a'), 'jug')

# ---- the lid: the upper beak, with the eyes at its root
LP = [A_(0, -.16, 1.66), A_(0, -.34, 1.77), A_(0, -.62, 1.80), A_(0, -.94, 1.72)]
LW = lambda t: (.52 + .48 * np.sin(pi * np.clip(t, 0, 1) ** .55)) * np.maximum(1 - (np.maximum(t - .55, 0) / .45) ** 2.0, 0) ** .7


def lidart(t):
    leafart(.85, .52, 'parallel', (G1, G2, G3), pairs=3, vw=.012, mid=.03, rim=None, under='#c8d86a')(t)
    up = t.soft(t.y, .05)
    s, k = t.spots(.09, .022, 9, on=(t.x, t.z, t.z * 0), vary=.95)
    t.paint(W1, s * (1 - up) * .85).paint(W1, smoothstep(np.abs(t.x) / .26, .72, 1.0) * up * .55)
    t.paint(W1, smoothstep(t.z, .70, .86) * .8)


m.add(strip(LP, UP, .50, LW, cup=-1.7, thick=.035, n=16, k=11).brush(lidart), 'lid')
brow = tube([(0, -.02, 1.66), (0, -.16, 1.69), (0, -.30, 1.735)], [(.10, .07), (.155, .085), (.150, .055)], 18, 4)
bw = brow.paint('#ffffff').surface('smooth')
SB = Skin(brow)


def browart(t):
    t.paint(t.ramp(t.wz, [(1.60, G1), (1.78, G2)])).light(.2, smoothstep(t.n[:, 2], .6, 1))
    d = np.hypot((t.wy + .185) / .105, (t.wz - 1.693 + .10 * (t.wy + .185)) / .052)
    t.paint(DEEP, smoothstep(-d, -1.08, -.96) * smoothstep(np.abs(t.n[:, 0]), .1, .3))


m.add(bw.brush(browart), 'lid')
for q, nn in ((1, '.L'), (-1, '.R')):
    o = np.array([(-.5, .30), (-.15, .52), (.20, .40), (.5, -.12), (.15, -.40), (-.25, -.30)]) * [.135, .062]
    o = spline(np.vstack([o, o[:1]]), 4)[:-1]
    RR = []
    for s in np.linspace(1, 0, 5):
        pp = []
        for u, v in (o * s if s else np.zeros((1, 2))):
            h, _ = SB.hit((q * 1.0, -.185 - u * -1, 1.695 + v), (-q, 0, 0))
            pp.append(h + A_(q, 0, .15) * (.004 + .010 * math.sqrt(1 - s * s)))
        RR.append(np.array(pp))
    g = _stitch(RR, False, 180)
    if g.normals()[-1][0] * q < 0:
        g.f = [f[::-1] for f in g.f]
    c = RR[-1][0]
    m.bone('eye' + nn, c - A_(q * .03, 0, 0), c - A_(q * .03, 0, -.1), 'lid')
    r = np.linalg.norm(g.v - c, axis=1)
    g.col[:, :3] = mix('#fffbe0', EYE, smoothstep(r, .01, .06))
    m.add(g.use('glow:' + EYE), 'eye' + nn)

# ---- wings and tail: leaves whose midrib runs on as a tendril
WG = lambda t: (.28 + .72 * smoothstep(t, 0, .35)) * np.maximum(1 - (np.maximum(t - .45, 0) / .55) ** 1.8, 0) ** .75
for q, nn in ((1, '.L'), (-1, '.R')):
    P = [A_(q * .17, .02, 1.05), A_(q * 0.5, 0.152, 1.116), A_(q * 0.87, 0.39, 0.878), A_(q * 1.16, 0.654, 0.456)]
    L = Lay(P, UP).L
    m.add(strip(P, UP * .6 + A_(q * .7, .1, 0), .77, WG, cup=-.9, thick=.024, n=15, k=9).brush(leafart(L, .77, pairs=7, slope=.9, vw=.014, mid=.040, rim=None, speck=.5)), bones=['arm1' + nn, 'arm2' + nn, 'hand' + nn], power=5)
    tg = tendril(P[-1] - (P[-1] - P[-2]) * .08, unit(P[-1] - P[-2]), .20, .075, 1.6, .016, up=(0, 1, .2), n=30)
    m.add(tg.paint(W1).use('skin').surface('smooth'), 'hand' + nn)
TL = []
for i, (x, L) in enumerate(((0, .62), (.17, .50), (-.17, .50))):
    P = [A_(x * .4, .44, .84), A_(x * .9, .62, .90), A_(x * 1.5, .82, .80), A_(x * 1.9, .44 + L, .58)]
    b = m.bone(f'tl{i}', P[0], P[2], 'hips')
    A.follow([b], .5, 2.5, 3, 'x', phase=i)
    m.add(strip(P, UP, .24, WG, cup=-1.2, thick=.018, n=10, k=7).brush(leafart(L, .24, pairs=5, slope=.9, vw=.012, mid=.026, rim=None)), b)

# ---- shorter legs: everything above the hip comes down, the painters still see the bird as it was drawn
LOW, HIP = .19, .66
down = lambda z: np.where(np.asarray(z) < HIP, np.asarray(z) * (HIP - LOW) / HIP, np.asarray(z) - LOW)


def drawn(fn):
    def art(t):
        t.wz = np.where(t.wz < HIP - LOW, t.wz * HIP / (HIP - LOW), t.wz + LOW).astype(np.float32)
        t.w = np.stack([t.wx, t.wy, t.wz], 1)
        fn(t)
    return art


for g in m.parts:
    g.v[:, 2] = down(g.v[:, 2])
    g.art = drawn(g.art) if g.art else None
for b, (h, t, par) in list(m.bones.items()):
    if b != 'root':
        m.bones[b] = (A_(h[0], h[1], down(h[2])), A_(t[0], t[1], down(t[2])), par)
RIM = RIM - UP * LOW


def fit(p):
    """The poses are written for the first drawing: hands go out by a third, hands and feet come down."""
    out = dict(p)
    for k, v in p.items():
        if k.startswith('hand.'):
            s_ = 1 if k.endswith('L') else -1
            c = A_(s_ * .17, .02, 1.05)
            out[k] = tuple(c + (A_(*v) - c) * 1.32 - UP * LOW)
        elif k.startswith('foot.'):
            out[k] = (v[0], v[1], float(down(v[2])))
    return out


# ---- effects: a globe of nectar, drops, rings
HITP = A_(0, -5.9, 1.2)
MO = RIM - AX * .22
fxbone(m, 'fx_globe', MO)
g = ball(.24, 24, 16).move(*MO)
g.col[:, :3] = mix('#fff0b4', '#f2901e', smoothstep(np.linalg.norm(g.v - MO - A_(-.08, -.09, .11), axis=1), .08, .36))
m.add(g.use('glow:#ffb03a'), 'fx_globe')
DR = []
for i in range(11):
    b = fxbone(m, f'fx_drop{i}', HITP)
    m.add(ball(.040 + .020 * (i % 3), 10, 7).move(*HITP).paint('#ffcf66').use('glow:#ffb03a'), b)
    w = 2 * pi * i / 11
    DR.append((b, A_(cos(w), .3 * sin(2 * w), .55 * abs(sin(w)) + .45)))
fxbone(m, 'fx_hit', HITP * [1, 1, 0] + UP * .04); m.add(fxring(1.2, .26, '#fff0b4', '#ffa030', .75).move(*(HITP * [1, 1, 0] + UP * .04)), 'fx_hit')
fxbone(m, 'fx_wall', (0, 0, .03)); m.add(fxring(1.05, .14, '#fff0b4', '#ffa030', .7).move(0, 0, .03), 'fx_wall')
RING = leafring_fx(m, 6, .85, .46, .21)

# ---- moves
A.ready = {'@hips': (0, 0, -.03), 'hips': (0, 0, -8), 'chest': (0, 0, -4), 'neck': (0, 0, -8), 'head': (0, 0, -18), 'jug': (0, 0, 0), 'lid': (0, 0, 0), 'hand.L': (.62, .42, .82), 'hand.R': (-.62, .42, .82), 'pole.L': (1, 0, .6), 'pole.R': (-1, 0, .6),
           'foot.L': (.17, .00, .09), 'foot.R': (-.17, .20, .09), 'sole.L': (0, 0, 8), 'sole.R': (0, 0, -22), 'knee.L': (.2, -1, 0), 'knee.R': (-.4, -1, 0)}
A.ready = fit(A.ready)
play = lambda name, L, keys, **k: A.play(name, L, {f: fit(p) for f, p in keys.items()}, **k)
play('idle', 92, {23: {'jug': (3, 0, 0), 'lid': (-4, 0, 0)}, 46: {'@hips': (0, 0, -.05), 'neck': (3, 0, -6), 'head': (-3, 0, -12), 'lid': (-8, 0, 0), 'hand.L': (.65, .40, .86), 'hand.R': (-.65, .40, .86)}, 69: {'jug': (-3, 0, 0), 'lid': (-2, 0, 0)}}, loop=True, blink=(30, 72), step=4)
HIT = 38
lift = {'@hips': (0, .10, -.10), 'hips': (-12, 0, 0), 'chest': (-14, 0, 0), 'neck': (-14, 0, 0), 'head': (-8, 0, 0), 'jug': (-8, 0, 0), 'lid': (-34, 0, 0), 'hand.L': (.80, .22, 1.40), 'hand.R': (-.80, .22, 1.40), 'pole.L': (.4, .3, 1), 'pole.R': (-.4, .3, 1)}
fling = {'@hips': (0, -.14, -.06), 'hips': (16, 0, 0), 'chest': (14, 0, 0), 'neck': (20, 0, 0), 'head': (12, 0, 0), 'jug': (-30, 0, 0), 'lid': (-44, 0, 0), 'hand.L': (.74, .46, 1.06), 'hand.R': (-.74, .46, 1.06), 'pole.L': (.4, .3, 1), 'pole.R': (-.4, .3, 1)}
K = {}
d = HITP - MO
show(K, 'fx_globe', (9, .1, (0, .10, -.10)), (18, .85, (0, .22, .12)), (22, .9, (0, .24, .14)), (26, 1.0, d * .10 + UP * .28), (32, 1.05, d * .55 + UP * .85), (HIT, 1.05, d + UP * .02), (HIT + 2, .02, d - UP * .2))
for i, (b, w) in enumerate(DR):
    show(K, b, (HIT, .3), (HIT + 6, 1.1, w * .6), (HIT + 13, 1.0, w * .95 - UP * .1), (HIT + 21, .02, w * 1.2 - UP * .95))
show(K, 'fx_hit', (HIT, .2), (HIT + 7, 1.0), (HIT + 15, 1.3), (HIT + 20, .02))
play('attack', 72, {13: lift, 20: lift, 26: fling, 40: fling | {'lid': (-30, 0, 0)}, 54: {'lid': (6, 0, 0)}}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .06, -.20), 'hips': (4, 0, 0), 'chest': (8, 0, 0), 'neck': (16, 0, 0), 'head': (4, 0, 0), 'lid': (13, 0, 0), 'hand.L': (.24, -.52, 1.02), 'hand.R': (-.24, -.50, .98), 'pole.L': (1, -.2, .2), 'pole.R': (-1, -.2, .2)}
K = {}
show(K, 'fx_wall', (8, .4), (16, 1.0), (28, .94), (42, 1.0), (50, .02))
ring_up(K, RING, 5, 14, 51, 1.15)
play('defend', 60, {12: g_, 20: g_ | {'@hips': (0, .14, -.22)}, 42: g_}, guard=(12, 43), fxkeys=K)
K = {}
ring_up(K, RING, 0, 10, 42, 1.2, 40)
bud = {'*root': .46, 'root': (0, 0, -90), '@hips': (0, 0, -.34), 'chest': (12, 0, 0), 'neck': (26, 0, 0), 'head': (18, 0, 0), 'lid': (13, 0, 0), 'hand.L': (.24, -.46, .95), 'hand.R': (-.24, -.46, .92), 'pole.L': (1, -.2, .2), 'pole.R': (-1, -.2, .2)}
play('summon', 62, {0: bud, 8: bud | {'*root': .52}, 25: bud | {'*root': 1.03, 'root': (0, 0, 4), '@hips': (0, 0, -.20)}, 36: lift | {'*root': 1., '@hips': (0, 0, 0)}, 47: lift | {'*root': 1., '@hips': (0, 0, -.02), 'lid': (-20, 0, 0), 'hand.L': (.84, .24, 1.22), 'hand.R': (-.84, .24, 1.22)}, 62: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=46, yaw=34, pitch=8, zoom=1.08), ao_tint='#1d4a2a', ao=.45)
