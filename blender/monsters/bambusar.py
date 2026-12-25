"""Bambusar, Lance of the Whispering Grove: a moso bamboo (Phyllostachys edulis) that grew into a stag. Every limb is a cane: hollow joints with the double line of the node
and the white bloom beneath it; one looks between the canes of his body. Muzzle and antlers are cut on the slant, as canes are set out at the new year; the husks of the
young shoot lie over shoulder and flank, fans of narrow leaves are his mane and his tail."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('bambusar', 'Bambusar, Lance of the Whispering Grove', deck='Garden', role='medium', attribute='WIND', type='Plant', level=6, atk=2400, defense=1700, accent='#d9e87a',
            range='melee', reach=4.0, lore='He grew a hand every night and listened to the wind every day. When the storm had broken all the old trees of the valley he was still bowing, and then he stood up.')
H0, H1, H2, H3 = '#5a3350', '#a8784e', '#e6cd96', '#f7ecc4'                 # the husk: violet root, straw, cream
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


def culm(path, r, nodes, res=9, sides=20, cap='flat', flare=1.13):
    """Joints of bamboo along a path; nodes: shares of the length where a node sits. Returns the part and its nodes in metres."""
    P = spline(path, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    L = d[-1]
    z = set(np.linspace(0, L, 14))
    for n in nodes:
        z |= {n * L + o for o in (-.034, -.018, -.007, .0, .012, .024, .040) if 0 < n * L + o < L}
    z = np.array(sorted(z))
    rr = np.interp(z, np.linspace(0, L, len(np.atleast_1d(r))), r) if not np.isscalar(r) else np.full(len(z), r)
    k = np.ones(len(z))
    for n in nodes:
        e = z - n * L
        k *= 1 + (flare - 1) * np.exp(-(e / .016) ** 2) + .05 * np.exp(-((e - .024) / .012) ** 2)
    g = tube(np.stack([np.interp(z, d, P[:, i]) for i in range(3)], 1), rr * k, sides, 1, cap=cap, sharp=50)
    return g, [n * L for n in nodes]


def culmart(nodes, stripe=0., dark=0., cut=None, extra=None):
    def fn(t):
        a = np.arctan2(t.y, t.x)
        t.paint(G2)
        ns = [-9] + list(nodes) + [99]
        for lo_, hi_ in zip(ns[:-1], ns[1:]):                                # each joint runs from yellow green above its node to deep green
            on = (t.z >= lo_) & (t.z < hi_)
            q = (t.z - max(lo_, 0)) / max(min(hi_, t.z.max()) - max(lo_, 0), .05)
            t.paint(t.ramp(q, [(0, '#8cc54a'), (.25, G2), (.75, '#388f35'), (1, G1)]), on * 1.)
        f = np.abs((a * 22 / (2 * pi)) % 1 - .5) * 2
        t.shade(.14, smoothstep(f, .4, 1), G0)
        fl = t.noise(.05, 7, 2, on=(np.cos(a) * .3, np.sin(a) * .3, t.z), stretch=(1, 1, 9))
        t.shade(.24, smoothstep(fl, .3, .9), G0)
        s = np.abs(np.angle(np.exp(1j * (a - .6))))                          # the pale groove above every branch
        t.paint('#d9dc6a', t.soft(.17 - s, .03) * .85).shade(.5, t.band(s, .19, .035, .01), G0).raise_(-.006, t.soft(.17 - s, .05))
        for n in nodes:
            e = t.z - n
            t.paint('#eef5df', smoothstep(e, -.085, -.018) * (e < -.004) * .85)          # the white bloom below the node
            t.paint('#5b3a2a', t.band(e, -.001, .013, .003)).paint('#c9d873', t.band(e, .024, .016, .004) * .8)
            t.shade(.4, t.band(e, .010, .009, .003), G0)
        t.shade(.5, smoothstep(t.hollow, .3, .95), G0).light(.18, smoothstep(t.n[:, 2], .5, .95), '#f4ffc0')
        if extra:
            extra(t)
    return fn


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
    beam = [A_(q * .07, -.66, 2.30), A_(q * .30, -.50, 2.62), A_(q * .62, -.44, 2.86), A_(q * .80, -.52, 3.30)]
    tines = [([A_(q * .22, -.56, 2.50), A_(q * .27, -.82, 2.66), A_(q * .26, -1.02, 2.94)], .036), ([A_(q * .46, -.47, 2.76), A_(q * .44, -.62, 3.02), A_(q * .40, -.66, 3.36)], .036), ([A_(q * .64, -.45, 2.88), A_(q * .88, -.42, 2.98), A_(q * 1.08, -.46, 3.22)], .032)]
    for P, r, nds in [(beam, [.058, .056, .048, .036], (.16, .42, .70))] + [(P, [r, r * .92, r * .75], (.12, .55)) for P, r in tines]:
        g, nn = culm(P, r, nds, sides=12)
        d = unit(P[-1] - P[-2])
        tip(g, d, 1)
        L_ = Lay(P, (0, 1, 0)).L

        def ant(t, nn=nn, L_=L_):
            culmart(nn)(t)
            t.paint(t.ramp(t.z / L_, [(.66, H1), (.80, H3), (1.0, '#fff9e0')]), smoothstep(t.z / L_, .68, .78))
        m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(ant), 'head')


# ---- the husks over shoulders and flanks
def husk(L, W):
    base = leafart(L, W, 'parallel', (H0, H1, H2), vein=H3, under=H3, pairs=6, vw=.008, rim=None, mid=.0, quilt=.30)

    def fn(t):
        base(t)
        q = t.z / L
        s, _ = t.spots(.055, .012, 5, on=(t.x, t.z, t.z * 0), vary=.8)
        t.paint(H0, s * smoothstep(-q, -.75, -.1) * (t.y > 0) * .75)
        t.paint(H0, smoothstep(-q, -.12, 0) * .8).paint(G2, smoothstep(q, .82, .95) * .9)       # the green blade at its tip
    return fn


HS = lambda t: (.72 + .28 * np.sin(pi * np.clip(t, 0, 1) ** .7)) * np.maximum(1 - (np.maximum(t - .52, 0) / .48) ** 1.7, 0) ** .8
for q, n in LEG:
    for (x, y, z), (x2, y2, z2), L, W, b in (((.06, -.30, 1.86), (.36, -.34, 1.60), .86, .62, 'leg1.f' + n), ((.05, .56, 1.80), (.36, .58, 1.52), .80, .58, 'leg1.' + n)):
        p, p2 = A_(q * x, y, z), A_(q * x2, y2, z2)
        m.add(strip([p, p * .45 + p2 * .55 + A_(q * .03, 0, .09), p2, p2 + A_(q * .05, .05, -.46)], UP + A_(q * .6, 0, 0), W, HS, cup=-2.2, thick=.022, n=13, k=11).brush(husk(L, W)), b)

# ---- mane and tail
BL = lambda L, W: leafart(L, W, 'parallel', (G0, G1, G3), vein=PALE2, pairs=3, vw=.007, rim=None, mid=.016, stripe=None)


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


fan(A_(0, -.44, 1.86), (0, .95, .75), (0, -.55, 1), ((-58, .70), (-22, .88), (22, .88), (58, .70)), .20, 'neck', 'man', .55)
fan(A_(0, .86, 1.64), (0, 1, .55), (0, -.5, 1), ((-62, .74), (-22, .98), (22, .98), (62, .74)), .20, 'hips', 'tal', .60, 1)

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
