"""Bambusar, Lance of the Whispering Grove: a moso bamboo (Phyllostachys edulis) that grew into a stag. Every limb is a cane: hollow joints with the double line of the node
and the white bloom beneath it; one looks between the canes of his body. Muzzle and antlers are cut on the slant, as canes are set out at the new year; the husks of the
young shoot cover his shoulders, one great leaf lies over his back, a fan of narrow ones is his tail."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('bambusar', 'Bambusar, Lance of the Whispering Grove', deck='Garden', role='medium', attribute='WIND', type='Plant', level=6, atk=2400, defense=1700, accent='#d9e87a',
            range='melee', reach=4.0, lore='He grew a hand every night and listened to the wind every day. When the storm had broken all the old trees of the valley he was still bowing, and then he stood up.')
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .62, 1.42), (0, .18, 1.46), 'root')
m.bone('chest', (0, .14, 1.46), (0, -.40, 1.54), 'hips')
m.bone('neck', (0, -.42, 1.62), (0, -.70, 2.12), 'chest')
m.bone('head', (0, -.72, 2.16), (0, -1.10, 2.02), 'neck')
LEG = ((1, 'L'), (-1, 'R'))
for q, n in LEG:
    m.bone(f'leg1.{n}', (q * .22, .62, 1.38), (q * .26, .48, .86), 'hips')
    m.bone(f'leg2.{n}', (q * .26, .48, .86), (q * .26, .72, .20), f'leg1.{n}')
    m.bone(f'foot.{n}', (q * .26, .72, .20), (q * .26, .66, .02), f'leg2.{n}')
    m.bone(f'leg1.f{n}', (q * .24, -.38, 1.42), (q * .27, -.30, .82), 'chest')
    m.bone(f'leg2.f{n}', (q * .27, -.30, .82), (q * .27, -.36, .20), f'leg1.f{n}')
    m.bone(f'foot.f{n}', (q * .27, -.36, .20), (q * .27, -.42, .02), f'leg2.f{n}')
A = Actor(m, arms=(), legs=('L', 'R', 'fL', 'fR'))
A.pole0 = {'fL': (0, 1, 0), 'fR': (0, 1, 0)}




def put(path, r, nodes, bones, **k):
    ex = k.pop('extra', None)
    g, n = culm(path, r, nodes, **k)
    g = g.paint('#ffffff').use('bone').surface('smooth')
    m.add(g.brush(culmart(n, extra=ex)), **({'bone': bones} if isinstance(bones, str) else {'bones': bones, 'power': 8}))
    return g


# ---- the body: five canes side by side, with air between them
def ends(t):
    """The canes of the body are sawn off: a pale ring round a dark hollow."""
    e = smoothstep(np.abs(t.n[:, 1]), .80, .95) * smoothstep(np.abs(t.wy - .16), .55, .62)
    rr = np.hypot(t.x, t.y)
    R = np.where(t.wy > 0, rr[t.wy > 0].max(), rr[t.wy <= 0].max())
    t.paint(t.ramp(rr / R, [(0, '#3a3320'), (.50, '#6a5a30'), (.58, '#f3ecc4'), (.9, '#fff9e0')]), e)


def throat(t):
    ends(t)
    sign(t, np.arctan2(t.wx, -(t.wz - 1.62) * 1.), t.wy + .52, .40, (t.wy < .1) * (t.wz > 1.4) * 1., wide=.62)


put([(0, .88, 1.60), (0, .50, 1.64), (0, .02, 1.60), (0, -.50, 1.70)], [.095, .135, .130, .150], (.18, .46, .74), ['hips', 'chest'], cap='flat', sides=20, extra=throat)
for q, n in LEG:
    put([(q * .15, .84, 1.44), (q * .25, .48, 1.44), (q * .24, .0, 1.42), (q * .23, -.56, 1.50)], [.085, .115, .110, .125], (.24, .52, .80), ['hips', 'chest'], cap='flat', sides=16, extra=ends)
    put([(q * .09, .72, 1.24), (q * .13, .42, 1.18), (q * .13, .0, 1.16), (q * .10, -.52, 1.26)], [.060, .085, .085, .090], (.30, .62), ['hips', 'chest'], cap='flat', sides=14, extra=ends)
    put([(q * .22, .64, 1.52), (q * .27, .58, 1.20), (q * .26, .48, .86)], [.135, .130, .078], (.50,), 'leg1.' + n, cap='round', sides=16)
    put([(q * .26, .47, .88), (q * .26, .64, .56), (q * .26, .72, .16)], [.076, .066, .056], (.12, .58), 'leg2.' + n, cap='round', sides=14)
    put([(q * .23, -.42, 1.58), (q * .28, -.36, 1.20), (q * .27, -.30, .82)], [.145, .125, .078], (.52,), 'leg1.f' + n, cap='round', sides=16)
    put([(q * .27, -.30, .84), (q * .27, -.32, .52), (q * .27, -.36, .16)], [.076, .066, .056], (.12, .58), 'leg2.f' + n, cap='round', sides=14)
    for y, k in ((.72, ''), (-.36, 'f')):                                   # hooves: the foot of a cane, cut on the slant
        g, nn = culm([(q * .265, y - .04, .0), (q * .265, y - .01, .10), (q * .265, y, .22)], [.096, .086, .060], (.80,), sides=16)
        g.warp(lambda v, y=y: np.stack([v[:, 0], v[:, 1] - .10 * smoothstep(-v[:, 2], -.12, 0) * (v[:, 1] < y), np.maximum(v[:, 2], 0)], 1))
        m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(culmart(nn, extra=lambda t: t.paint(t.ramp(t.wz, [(0, H0), (.09, H1), (.15, H2)]), smoothstep(-t.wz, -.15, -.10)))), 'foot.' + k + n)

# ---- neck and head
put([(0, -.38, 1.56), (0, -.54, 1.80), (0, -.64, 2.02), (0, -.70, 2.20)], [.150, .125, .110, .115], (.20, .50, .80), ['chest', 'neck'], sides=20, cap='round')
MZ = A_(0, -1.26, 1.90)
HP = [A_(0, -.58, 2.26), A_(0, -.78, 2.20), A_(0, -1.02, 2.06), A_(0, -1.34, 1.86)]
g, nd = culm(HP, [.105, .150, .125, .100], (.22, .62), sides=30)
hd_ = unit(HP[-1] - HP[-2])
CN = unit(A_(0, -.55, 1.))                                                  # the slanting cut looks up and forward: the bridge of his nose


def cutnose(v):
    """The muzzle ends in the slanting cut of a cane."""
    c0 = A_(0, -1.20, 2.015)
    d = (v - c0) @ CN
    return np.where(((d > 0) & (v[:, 1] < -.98))[:, None], v - CN * d[:, None], v)


g.warp(cutnose)
EX, EZ, EW, EH = .086, 2.215, .100, .044


def headart(t):
    culmart(nd)(t)
    p = np.stack([t.wx, t.wy, t.wz], 1)
    lid = smoothstep(-np.abs((p - A_(0, -1.20, 2.015)) @ CN), -.012, -.004) * smoothstep(t.n @ CN, .8, .93) * (t.wy < -.98)
    x_, z_ = t.wx / .098, (t.wy + 1.215) / .185
    r = np.hypot(x_, z_)
    t.paint(t.ramp(r, [(0, '#3a3320'), (.56, '#6a5a30'), (.62, '#f3ecc4'), (1, '#fff9e0')]), lid)
    # the husk as a mask over cheek and brow
    mk = smoothstep(-t.wy, .70, .73) * smoothstep(t.wy, -1.07, -1.04) * smoothstep(np.abs(t.n[:, 0]), .30, .42)
    fr = smoothstep(np.abs(((np.arctan2(t.y, t.x) * 14 / (2 * pi)) % 1) - .5) * 2, .5, 1)
    t.paint(t.ramp(t.wz, [(1.95, H1), (2.1, H2), (2.3, H3)]), mk).shade(.30, mk * fr, H0).raise_(.008, mk)
    d = np.hypot((t.wy + .845) / .105, (t.wz - 2.195 - .32 * (t.wy + .845)) / .046)
    t.paint(DEEP, smoothstep(-d, -1.12, -1.0) * smoothstep(np.abs(t.n[:, 0]), .15, .35))


SKH = Skin(g)
m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(headart), 'head')
from forge import _stitch
for q, nn in ((1, '.L'), (-1, '.R')):
    o = spline(np.array([(-.5, -.10), (-.15, .42), (.22, .46), (.5, .20), (.18, -.34), (-.22, -.40), (-.5, -.10)]) * [.150, .056], 4)[:-1]
    RR = []
    for k in np.linspace(1, 0, 5):
        pp = []
        for u, v in (o * k if k else np.zeros((1, 2))):
            h, _ = SKH.hit((q, -.845 + u, 2.195 + v + .32 * u), (-q, 0, 0))
            pp.append(h + A_(q, -.1, .1) * (.004 + .010 * math.sqrt(1 - k * k)))
        RR.append(np.array(pp))
    e = _stitch(RR, False, 180)
    if e.normals()[-1][0] * q < 0:
        e.f = [f[::-1] for f in e.f]
    c = RR[-1][0]
    m.bone('eye' + nn, c - A_(q * .03, 0, 0), c - A_(q * .03, 0, -.1), 'head')
    e.col[:, :3] = mix('#fffbe0', EYE, smoothstep(np.linalg.norm(e.v - c, axis=1), .01, .06))
    m.add(e.use('glow:' + EYE), 'eye' + nn)
    # ears: two small leaves
    p = A_(q * .10, -.66, 2.30)
    m.add(strip([p, p + A_(q * .14, .05, .05), p + A_(q * .28, .12, .02)], UP + A_(0, -.8, 0), .13, 'leaf', cup=5, thick=.014, n=8, k=7).brush(leafart(.30, .13, 'parallel', (G1, G2, G3), pairs=2, vw=.008, rim=None, mid=.012)), 'head')

# ---- the antlers: canes that branch at their nodes, every end cut on the slant
def tip(g, d, L):
    """Presses the end of a cane onto a slanting plane."""
    e = g.v @ unit(d)
    top = e.max()
    s = unit(np.cross(d, (0, 1, .2)))
    k = e > top - .03
    g.v[k] += np.outer((g.v[k] - g.v[k].mean(0)) @ s * 2.4, unit(d))
    return g


for q, n in LEG:
    beam = [A_(q * .08, -.62, 2.30), A_(q * .42, -.40, 2.56), A_(q * .84, .04, 2.70), A_(q * 1.08, .66, 2.76)]       # swept back and flat, so that they spread for whoever looks from above
    tines = [([A_(q * .16, -.58, 2.38), A_(q * .27, -.95, 2.52), A_(q * .24, -1.24, 2.78)], .050), ([A_(q * .56, -.27, 2.61), A_(q * .94, -.42, 2.78), A_(q * 1.26, -.42, 3.02)], .054), ([A_(q * .84, .04, 2.70), A_(q * 1.24, .06, 2.80), A_(q * 1.54, .22, 3.02)], .050)]
    for P, r, nds in [(beam, [.082, .080, .070, .050], (.16, .42, .70))] + [(P, [r, r * .92, r * .75], (.12, .55)) for P, r in tines]:
        g, nn = culm(P, r, nds, sides=12)
        d = unit(P[-1] - P[-2])
        tip(g, d, 1)
        L_ = Lay(P, (0, 1, 0)).L

        def ant(t, nn=nn, L_=L_):
            culmart(nn)(t)
            t.paint(t.ramp(t.z / L_, [(.66, H1), (.80, H3), (1.0, '#fff9e0')]), smoothstep(t.z / L_, .68, .78))
        m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(ant), 'head')


# ---- the leaf over the back, the husks
# one great leaf over the whole back: a calm surface, its midrib along the spine
OL = heart(1.78, 1.52, .16)
BP = [A_(0, -.44, 1.90), A_(0, -.05, 1.83), A_(0, .55, 1.86), A_(0, 1.02, 1.72), A_(0, 1.30, 1.44)]


def blanket(t):
    """Few veins, a wide quiet gradient, a pale rim."""
    x, z, ax = t.x, t.z, np.abs(t.x)
    up = t.soft(t.y, .05)
    t.paint(t.ramp(z / 1.78 + .20 * ax, [(-.1, G0), (.25, G1), (.62, G2), (1.1, G3)]))
    sp = .30
    d = np.abs(((z - .62 * ax - .25 * ax * ax + .10) / sp) % 1 - .5)
    d = (.5 - d) * sp / 1.18
    v = np.maximum(t.soft(.016 * np.clip(1.1 - ax / .8, .2, 1) - d, .003), t.soft(.030 * np.clip(1.15 - z / 1.78, .25, 1) - ax, .003))
    t.shade(.22, np.exp(-(d / .045) ** 2) * up, G0).paint(PALE2, v * .9).raise_(.007, v)
    e = OL(np.arctan2(x, z)) - np.hypot(x, z)
    t.paint(PALE2, t.soft(.020 - e, .003) * .9).paint(PALE2, (1 - up) * .5)
    t.light(.14, np.exp(-((ax - .34) / .12) ** 2) * up)


m.add(disc(OL, BP, UP, 8, 64, .026, cup=-1.75).brush(blanket), bones=['hips', 'chest'], power=5)
for q, n in LEG:                                                            # a husk on each shoulder, below the leaf
    p, p2 = A_(q * .20, -.44, 1.72), A_(q * .37, -.42, 1.50)
    m.add(strip([p, p * .4 + p2 * .6 + A_(q * .03, 0, .04), p2, p2 + A_(q * .03, .02, -.44)], UP + A_(q * .8, 0, 0), .46, HS, cup=-2.4, thick=.020, n=11, k=9).brush(husk(.72, .46)), 'leg1.f' + n)

# ---- the tail


def fan(p, z, y, specs, W, bone, prefix, bend=.30, lag=0):
    """Narrow leaves from one point; z the way of the middle one, y its upper side."""
    z, y = unit(z), unit(y)
    x = np.cross(y, z)
    for i, (a, L) in enumerate(specs):
        d = z * cos(math.radians(a)) + x * sin(math.radians(a))
        g_ = -UP * bend * L * .5
        P = [p, p + d * L * .33 + y * .03, p + d * L * .70 + g_ * .45, p + d * L + g_ * 1.3]
        c = m.chain(f'{prefix}{i}_', [P[0], (np.array(P[1]) + P[2]) / 2, P[3]], bone)
        A.follow(c, .35, 2.5, 3.5, 'y', phase=i * .9 + lag)
        m.add(strip(P, y, W * L, 'blade', cup=1.2, thick=.012, n=11, k=7).brush(BL(L, W * L)), bones=c, power=3)


fan(A_(0, .92, 1.62), (0, 1, .45), (0, -.45, 1), ((-64, .90), (-22, 1.15), (22, 1.15), (64, .90)), .24, 'hips', 'tal', .60, 1)

# ---- effects: leaves in the wind, the ring of the blow, shoots out of the ground
HITP = A_(0, -3.1, 1.5)
LEAVES = petals_fx(m, 'lf', HITP, 10, .32, .085, BL(.32, .085), 'blade')
fxbone(m, 'fx_hit', HITP); m.add(fxring(.9, .14, '#f6ffd0', '#9fd85a', .8).rot(90, 0, 0).move(*HITP), 'fx_hit')
RING = []
for i in range(8):
    a = 2 * pi * (i + .5) / 8
    p = A_(sin(a) * 1.0, -cos(a) * 1.35 + .1, 0)
    b = fxbone(m, f'fx_shoot{i}', p)
    h = 1.05 + .25 * (i % 3)
    g, nn = culm([p, p + UP * h * .5, p + UP * h], [.085, .070, .014], (.22, .45, .68), sides=10, cap='round')
    m.add(g.paint('#ffffff').use('bone').brush(culmart(nn, extra=lambda t, h=h: t.paint(t.ramp(t.z / h, [(.5, H1), (1, H0)]), smoothstep(t.z / h, .5, .62)))), b)
    RING.append(b)

# ---- moves
KN = {'knee.L': (.2, -1, 0), 'knee.R': (-.2, -1, 0), 'knee.fL': (.2, 1, 0), 'knee.fR': (-.2, 1, 0)}
A.ready = {'@hips': (0, 0, -.03), 'hips': (0, 0, 5), 'chest': (-2, 0, -5), 'neck': (-4, 0, -6), 'head': (6, 0, -6), 'foot.L': (.27, .84, .20), 'foot.R': (-.27, .60, .20), 'foot.fL': (.26, -.50, .20), 'foot.fR': (-.28, -.28, .20)} | KN
A.play('idle', 104, {26: {'neck': (-2, 0, 2), 'head': (8, 0, 4)}, 52: {'@hips': (0, 0, -.05), 'chest': (0, 0, -4), 'neck': (-6, 0, 6), 'head': (4, 2, 8)}, 78: {'neck': (-3, 0, 0), 'head': (7, 0, 0)}}, loop=True, blink=(34, 82), step=4)
HIT = 27
low = {'@hips': (0, .26, -.18), 'hips': (6, 0, 0), 'chest': (8, 0, 0), 'neck': (38, 0, 0), 'head': (34, 0, 0), 'foot.L': (.28, .84, .20), 'foot.R': (-.28, .66, .20), 'foot.fR': (-.28, -.44, .62)}
run = {'@hips': (0, -.62, .22), 'hips': (-6, 0, 0), 'chest': (0, 0, 0), 'neck': (42, 0, 0), 'head': (36, 0, 0), 'foot.L': (.27, .62, .52), 'foot.R': (-.27, .46, .44), 'foot.fL': (.27, -1.42, .74), 'foot.fR': (-.27, -1.24, .60)}
ram = {'@hips': (0, -1.22, -.08), 'hips': (6, 0, 0), 'chest': (10, 0, 0), 'neck': (46, 0, 0), 'head': (30, 0, 0), 'foot.L': (.30, -.10, .20), 'foot.R': (-.30, -.38, .20), 'foot.fL': (.30, -1.84, .20), 'foot.fR': (-.30, -1.62, .20)}
toss = ram | {'@hips': (0, -1.24, .06), 'hips': (-6, 0, 0), 'chest': (-10, 0, 0), 'neck': (-16, 0, 0), 'head': (-10, 0, 0)}
K = {}
show(K, 'fx_hit', (HIT, .2), (HIT + 6, 1.0), (HIT + 13, 1.3), (HIT + 17, .02))
fly(K, LEAVES, HIT, HIT + 28, far=1.4, fall=.7, size=1.1)
A.play('attack', 72, {10: low, 15: low, 21: run, HIT: ram, 34: toss, 42: toss, 55: {'@hips': (0, -.55, .04), 'foot.L': (.27, .40, .44), 'foot.R': (-.27, .10, .20), 'foot.fL': (.26, -1.10, .44), 'foot.fR': (-.28, -1.00, .20)}}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .14, -.20), 'hips': (4, 0, 0), 'chest': (6, 0, 0), 'neck': (40, 0, 0), 'head': (30, 0, 0), 'foot.L': (.32, .80, .20), 'foot.R': (-.32, .76, .20), 'foot.fL': (.32, -.46, .20), 'foot.fR': (-.32, -.42, .20)}
K = {}
for i, b in enumerate(RING):
    q = (i * 3) % 8 // 2
    show(K, b, (5 + q, .05), (13 + q, 1.15), (17 + q, 1.05), (46 + q, 1.05), (54 + q, .02, (0, 0, -.1)))
A.play('defend', 64, {12: g_, 20: g_ | {'@hips': (0, .22, -.22)}, 44: g_}, guard=(12, 45), fxkeys=K)
K = {}
for i, b in enumerate(RING):
    q = (i * 3) % 8 // 2
    show(K, b, (q, .05), (11 + q, 1.2), (30 + q, 1.1), (42 + q, .02, (0, 0, -.1)))
fly(K, LEAVES, 32, 62, at=A_(0, -.3, 2.4) - HITP, far=1.1, fall=1.1)
bud = {'*root': .46, 'root': (0, 0, -60), '@hips': (0, 0, -.62), 'hips': (0, 0, 0), 'chest': (10, 0, 0), 'neck': (52, 0, 0), 'head': (30, 0, 0), 'foot.L': (.28, .62, .20), 'foot.R': (-.28, .62, .20), 'foot.fL': (.26, -.46, .20), 'foot.fR': (-.26, -.46, .20)}
A.play('summon', 68, {0: bud, 8: bud | {'*root': .52}, 26: bud | {'*root': 1.02, 'root': (0, 0, 0), '@hips': (0, 0, -.44)}, 40: {'*root': 1., '@hips': (0, .10, .06), 'hips': (-12, 0, 0), 'chest': (-14, 0, 0), 'neck': (-14, 0, 0), 'head': (4, 0, 0), 'foot.fL': (.27, -.86, .86), 'foot.fR': (-.27, -.74, .66)}, 47: {'*root': 1., '@hips': (0, .06, .03), 'hips': (-8, 0, 0), 'chest': (-10, 0, 0), 'neck': (-14, 0, 0), 'head': (0, 0, 0), 'foot.fL': (.27, -.80, .60), 'foot.fR': (-.27, -.60, .44)}, 56: {'*root': 1.}, 68: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=52, yaw=40, pitch=6, zoom=1.2), ao_tint='#1d4a2a', ao=.45)
