"""Pollenna, Lady of the Seed Clock: a wind dancer of the glass garden who floats a hand above the ground. A closed mask of ivory porcelain with gold lines and two
narrow lights, under a headdress like a great dandelion clock; a moss green robe whose hem opens like dandelion leaves over a cream gown, wide sleeves, a long
sash; in her hand a staff-parasol, folded a lance, open a second clock.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk

DRAFT = '--draft' in sys.argv


class Dancer(Human):
    """The card has a pose of its own, made after the export: card() below defines the clip 'card'."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


m = Dancer('pollenna', 'Pollenna, Lady of the Seed Clock', H=1.84, heads=7.8, build='f', attribute='WIND', type='Fairy', level=4, atk=1600, defense=1800,
           range='ranged', deck='Garden', role='small', accent='#ffd84a',
           lore='She danced for the wind once, and it has followed her from meadow to meadow ever since. '
                'With every turn a seed leaves her crown, and where it lands the next dancer is already counting the beat.')
m.budget = 120000
U, P_ = m.U, m.P
M0, M1, M2, M3 = '#16261a', '#2b4527', '#4c6532', '#8f9c50'              # moss, dark to light
C0, C1, C2 = '#b9a67e', '#e9dcb8', '#fbf4e0'                             # cream
D0, D1, D2 = '#8a6420', '#c79a3e', '#ecca7c'                             # dusty gold
G0, G1, G2 = '#a8761c', '#f2c14e', '#ffe39a'
IV0, IV1, IV2 = '#b8ab92', '#efe6d2', '#fffaf0'                          # ivory
LIT, WHT = '#ffe28a', '#ffffff'
S0, S1, S2 = '#d8b25a', '#f6ecd0', '#ffffff'                             # seed silk
AIR = .15                                                                # she floats a hand above the ground
SIDES = ((1, '.L'), (-1, '.R'))

m.hands(left=30, right=232, spread=.45)
g_, a_, p_ = m.grip[-1]
c_ = m.V[list(set().union(*[m.sets[i] for f in _hk._FING[-1][1:] for i in f]))].mean(0)
m.grip[-1] = (g_ + (c_ - g_) - a_ * ((c_ - g_) @ a_), a_, p_)


# ================================================================ helpers
def raw(rows, close=False):
    return _hk._stitch([np.asarray(r, float) for r in rows], close, 180)


def outward(g, c):
    """Turns the faces so that they look away from the point c."""
    s = 0
    for f in g.f:
        p = g.v[list(f)]
        s += np.cross(p[1] - p[0], p[2] - p[0]) @ (p.mean(0) - c)
    if s < 0:
        g.f = [tuple(f)[::-1] for f in g.f]
    return g


def strip(P, N, w, col, h=.0009, mat='metal'):
    """An inlaid line: one open band on a surface, a little higher in its middle."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    N = np.tile(N, (len(P), 1)) if N.ndim == 1 else N
    T, S, N = frame_along(P, N)
    n = len(P)
    w = np.broadcast_to(np.asarray(w, float), n)
    v = np.stack([P - S * w[:, None] - N * h, P + N * h * 1.6, P + S * w[:, None] - N * h], 1).reshape(-1, 3)
    f = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in range(2)]
    g = Geo(v, f, mat=mat, sharp=180).paint(col)
    if np.cross(v[1] - v[0], v[3] - v[0]) @ N[0] < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def silk(o, d, R, rays=16, cup=.45, a0=.95, a1=.75, web=.26, cols=(S0, S1, S2), w=.045, seed=0.0):
    """The parachute of one seed: single fine hairs that open along d, and a breath of silk between them. See-through, both sides alike."""
    o, d = np.asarray(o, float), unit(d)
    a = unit(np.cross(d, (.31, .2, .93) if abs(d[2]) < .9 else (1, .2, .1))); b = np.cross(d, a)
    v, f, c = [], [], []
    for i in range(rays):
        q = 2 * pi * (i + .3 * sin(i * 5 + seed)) / rays + seed
        r_, s_ = a * cos(q) + b * sin(q), -a * sin(q) + b * cos(q)
        L = R * (1 - .16 * (i % 3 == 1) - .07 * (i % 2)); cu = cup * (1 + .55 * (i % 2))
        k = len(v)
        v += [o - s_ * w * R * .25, o + s_ * w * R * .25, o + r_ * L * .55 + d * L * cu * .42 + s_ * w * R * .5, o + r_ * L * .55 + d * L * cu * .42 - s_ * w * R * .5, o + r_ * L + d * L * cu]
        c += [(*rgb(cols[0]), a0)] * 2 + [(*rgb(cols[1]), a0)] * 2 + [(*rgb(cols[2]), a1)]
        f += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    if web:
        k, n = len(v), 10
        v.append(o); c.append((*rgb(cols[1]), web * 1.3))
        for i in range(n):
            q = 2 * pi * i / n
            v.append(o + (a * cos(q) + b * sin(q)) * R * .86 + d * R * cup * .95); c.append((*rgb(cols[2]), web * .55))
        f += [(k, k + 1 + i, k + 1 + (i + 1) % n) for i in range(n)]
    return Geo(np.array(v), f, np.array(c, float), mat='fx', sharp=180)


def hair_(p, q, w, c0=S0, c1=S1, al=.9):
    """A fine stalk: two crossed slips."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = unit(q - p)
    a = unit(np.cross(d, (.31, .2, .93) if abs(d[2]) < .9 else (1, .2, .1))); b = np.cross(d, a)
    v = [p - a * w, p + a * w, q + a * w * .6, q - a * w * .6, p - b * w, p + b * w, q + b * w * .6, q - b * w * .6]
    c = [(*rgb(c0), al)] * 2 + [(*rgb(c1), al)] * 2
    return Geo(np.array(v), [(0, 1, 2, 3), (4, 5, 6, 7)], np.array(c * 2, float), mat='fx', sharp=180)


# ================================================================ body, gloves, bodice
m.suit('#1a3322', lines=False)
m.shoes(M0, '#0d1a12')
for p in m.parts:
    if sum(len(x) - 2 for x in p.f) > 2000:
        p.decimate(700)
m.shell(lambda c: lo(c.hand, (c.fo - .90) * 24), .012, lambda c: ramp([(0, D1), (.3, M2), (1, M1)], 1.95 - c.fo), None, mat='skin', relax=1)
m.shell(lambda c: lo(c.z - 97, 135.5 - c.z - .10 * c.ax, c.trunk + 1.5), .034, lambda c: ramp([(0, C0), (.5, C1), (1, C2)], (c.z - 98) / 34), None, mat='cloth', relax=10)
# a wrapped vest over it, open to the waist, one long line of gold
vee = lambda c: np.where(c.y < 0, c.ax - .8 - .27 * np.maximum(c.z - 104, 0), 9)
m.shell(lambda c: lo(c.z - 97.5, 135 - c.z - .10 * c.ax, c.trunk + 2.5, vee(c)), .074, lambda c: ramp([(0, M0), (.55, M1), (1, M2)], (c.z - 98) / 36), G1, mat='cloth', relax=12, trim_r=.014)

# ================================================================ the robe: one surface, hung on twelve chains
Z0, NB, LEN = 99.5, 12, 4.75
TOPA = np.linspace(0, 2 * pi, 73)
TOPP = m.torso(TOPA, Z0, .055 * U)


def hang(a, q, flare=2.05, off=0.0, ln=LEN, deep=0.0, pleats=18):
    """The robe at the angle a (0 front, + her left), q = 0 waist .. 1 hem: narrow at the hip, it sweeps out below."""
    a, q, off = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float), np.asarray(off, float))
    b = a % (2 * pi)
    top = np.stack([np.interp(b, TOPA, TOPP[:, i]) for i in range(3)], -1)
    r_ = np.stack([sin(a), -cos(a), 0 * a], -1)
    back = .5 - .5 * cos(a)
    out = flare * (.46 * q + .54 * np.maximum(q, 0) ** 2.6) * (1 + .22 * back) + .16 * np.exp(-((q - .10) / .13) ** 2) * (1 - np.exp(-(q / .05) ** 2))
    out = out + deep * cos(a * pleats) * smoothstep(q, 0, .5) * (.45 + .55 * q) + off
    z = ln * (q - .045 * np.maximum(q - .78, 0) ** 1.2 * 20 * .5)
    return top + r_ * (out * U)[..., None] - np.outer(np.ravel(z * U), UP).reshape(a.shape + (3,))


def hangw(a, q):
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    f = (a.ravel() / (2 * pi) * NB) % NB
    K = q.ravel()
    j, r = f.astype(int) % NB, f % 1
    u, u2 = smoothstep(K, .02, .40), smoothstep(K, .40, .74)
    w = {'hips': 1 - u}
    for i in range(NB):
        h = (j == i) * (1 - r) + ((j + 1) % NB == i) * r
        w[f'sk{i}'] = u * (1 - u2) * h; w[f'sk{i}b'] = u * u2 * h
    return ('map', w, 0)


for i in range(NB):
    b = 2 * pi * i / NB
    e = [hang(np.array([b]), np.array([k]), 1.5)[0] for k in (0, .5, 1)]
    m.bone(f'sk{i}', e[0], e[1], 'hips'); m.bone(f'sk{i}b', e[1], e[2], f'sk{i}')
    m.soft.append(dict(bones=[f'sk{i}', f'sk{i}b'], w=.50, gain=.36, amp=1.9, phase=-b, axis=(cos(b), sin(b), 0), most=26))
m._sk.append(('sk', [2 * pi * i / NB for i in range(NB)], 16))

# the gown beneath: cream, many soft pleats, dusty gold towards the hem
n = 108
aa = np.linspace(0, 2 * pi, n, endpoint=False)
qs = np.array([0, .05, .12, .22, .34, .46, .58, .70, .80, .89, .95, 1.0])
hemw = 1 + .022 * sin(aa * 5 + 1) + .014 * sin(aa * 9)
kw = dict(flare=1.18, deep=.050, pleats=18, ln=LEN * 1.05)
rows = [hang(aa, q * hemw, off=.012, **kw) for q in qs] + [hang(aa, 1.006 * hemw, off=0, **kw)] + [hang(aa, q * hemw, off=-.014, **kw) for q in qs[::-1]]
g = raw(rows)
kk = np.concatenate([qs, [1], qs[::-1]]); K_, A_ = np.repeat(kk, n), np.tile(aa, len(kk))
fold = .5 + .5 * cos(A_ * 18)
g.col[:, :3] = ramp([(0, C1), (.55, C2), (.80, C1), (.93, D2), (1, D1)], K_)
g.tint(C0, (1 - fold) * .55 * smoothstep(K_, .1, .5))
inn = np.repeat(np.arange(len(kk)) > len(qs), n)
g.tint(D0, inn * .55)
g.w = hangw(A_, K_)
m.add(outward(g, A(0, 0, .6)).use('cloth'))
for q_, r in ((1.0, .015), (.935, .008), (.915, .005)):
    a2 = np.linspace(pi, 3 * pi, n + 1)
    P = hang(a2, q_ * (1 + .022 * sin(a2 * 5 + 1) + .014 * sin(a2 * 9)), off=.016 if q_ < 1 else 0, **kw)
    N = np.stack([sin(a2), -cos(a2), 0 * a2 + .2], 1)
    if q_ == 1:
        c = cord(P, N, r * U, 1, False, None, G1, 5); c.w = hangw(np.concatenate([np.repeat(a2, 5), [pi, pi]]), np.full(len(c.v), q_))
    else:
        c = strip(P, N, r * U, G1); c.w = hangw(np.repeat(a2, 3), np.full(len(c.v), q_))
    m.add(c)

# the robe: nine gores, sewn as far as the knee, then every one a dandelion leaf that opens outward
GAP, NG = .52, 9
HW = (2 * pi - 2 * GAP) / NG / 2
MID = [GAP + HW * (2 * i + 1) for i in range(NG)]
QL = np.array([0, .42, .475, .53, .575, .635, .69, .735, .79, .84, .875, .925, .965, 1.0])
WL = np.array([1, 1.0, .97, .68, .74, .96, .74, .52, .72, .56, .40, .34, .20, .015])
gq = np.unique(np.concatenate([np.linspace(0, .42, 8), np.linspace(.42, 1, 31)]))
gx = np.linspace(-1, 1, 9)


def gore(i, x, q, o=0.0):
    """Point of the gore i: x -1..1 across, q along."""
    x, q = np.broadcast_arrays(np.asarray(x, float), np.asarray(q, float))
    w = pchip(QL, WL, np.clip(q, 0, 1).ravel()).reshape(q.shape)
    a = MID[i] + x * HW * 1.03 * w
    back = .5 - .5 * cos(MID[i])
    ln = LEN * (.93 + .10 * back + .05 * (i % 2))
    lay = .030 + .022 * (i % 2)
    cup_ = -.10 * (x * w) ** 2 * smoothstep(q, .42, .8)
    curl = .34 * np.maximum(q - .72, 0) ** 1.5 * 6 * (.7 + .3 * (i % 2))
    return hang(a, q, 2.05, lay + cup_ + curl + o, ln), a


for i in range(NG):
    t_ = .010
    rows, AA, QQ = [], [], []
    for q in gq:
        p1, a1 = gore(i, gx, np.full(9, q), t_); p2, a2 = gore(i, gx[::-1], np.full(9, q), -t_)
        rows.append(np.vstack([p1, p2])); AA += [*a1, *a2]; QQ += [q] * 18
    g = raw(rows, True)
    AA, QQ = np.array(AA + [MID[i]] * 2), np.array(QQ + [0, 1])
    X = np.concatenate([np.tile(np.concatenate([gx, gx[::-1]]), len(gq)), [0, 0]]); IN = np.concatenate([np.tile(np.arange(18) >= 9, len(gq)), [False, False]])
    g.col[:, :3] = ramp([(0, M0), (.30, M1), (.62, M2), (.86, M2), (.96, M3), (1, D2)], QQ)
    g.tint(M0, smoothstep(np.abs(X), .55, 1.0) * .45 * (QQ < .97))
    g.tint(M3, np.exp(-(X / .16) ** 2) * .30 * smoothstep(QQ, .3, .6))
    if IN.any():
        g.col[IN, :3] = ramp([(0, D0), (.5, D1), (1, D2)], QQ[IN])
    g.w = hangw(AA, QQ)
    m.add(outward(g, hang(np.array([MID[i]]), np.array([.6]), .5)[0]).use('cloth'))
    # its gold edge, open bands, and the ribs of the leaf
    nrm = A(sin(MID[i]), -cos(MID[i]), .35)
    qe = gq[2:]
    for s_ in (1, -1):
        P, a1 = gore(i, np.full(len(qe), s_ * .985), qe, .012)
        c = cord(P, nrm, .0105 * U, 1, False, None, G1, 4); c.w = hangw(np.concatenate([np.repeat(a1, 4), a1[[0, -1]]]), np.concatenate([np.repeat(qe, 4), qe[[0, -1]]]))
        m.add(c)
    ql = np.linspace(.40, .965, 16)
    P, a1 = gore(i, np.zeros(16), ql, .017)
    c = strip(P, nrm, np.linspace(.004, .013, 16)[::-1] * U * np.minimum(1, np.linspace(0, 6, 16) + .1), D2); c.w = hangw(np.repeat(a1, 3), np.repeat(ql, 3)); m.add(c)
    for q0, q1 in ((.50, .625), (.67, .785)):
        for s_ in (1, -1):
            t = np.linspace(0, 1, 5)
            P, a1 = gore(i, s_ * .80 * t, q0 + (q1 - q0) * t ** .8, .016)
            c = strip(P, nrm, .0075 * U * (1.1 - t), D2); c.w = hangw(np.repeat(a1, 3), np.repeat(q0 + (q1 - q0) * t ** .8, 3)); m.add(c)


def sewn(a0, q0, size, lean, surf, wfn, rays=11, tail=1.6, col=G1):
    """One seed in gold thread: grain, stalk, silk. size = radius of the silk in heads; lean = angle of the wind."""
    def thread(pts, w):
        pts = np.array(pts, float)
        c_, s_ = cos(lean), sin(lean)
        x, y = pts[:, 0] * c_ + pts[:, 1] * s_, -pts[:, 0] * s_ + pts[:, 1] * c_
        got = surf(x, y)
        if got is None:
            return
        P, N, w_ = got
        g = strip(P, N, np.asarray(w) * U * 1.55, col, .0014); g.w = w_
        m.add(g)
    t = np.linspace(0, 1, 5)
    thread(np.stack([.05 * sin(t * 3) * size, -tail * size * (1 - t)], 1), [.006] * 5)
    thread([(-.0, -tail * size - .30 * size), (0, -tail * size - .15 * size), (0, -tail * size)], [.003, .020, .005])
    for i in range(rays):
        an = math.radians(-88 + 176 * i / (rays - 1))
        L = size * (1 - .14 * (i % 2))
        thread([(sin(an) * L * k, cos(an) * L * k * .92 + .10 * size * k * k) for k in (.06, .5, 1)], [.0075, .0062, .0022])


def onrobe(a0, q0, o=.072):
    def surf(x, y):
        q = q0 - y / LEN
        r = np.hypot(*(hang(np.array([a0]), np.array([q0]))[0][:2] - A(0, P_['hips'][1]))) / U
        a = a0 + x / r
        k = [int(np.argmin([abs((v - MID[i] + pi) % (2 * pi) - pi) for i in range(NG)])) for v in a]
        ln = lambda i: LEN * (.93 + .10 * (.5 - .5 * cos(MID[i])) + .05 * (i % 2))
        P = np.array([gore(k[i], (v - MID[k[i]]) / HW / 1.03 / max(float(pchip(QL, WL, np.array([min(q[i], 1)]))[0]), .3), q[i] * LEN / ln(k[i]), .018)[0] for i, v in enumerate(a)])
        N = np.stack([sin(a), -cos(a), 0 * a + .25], 1)
        return P, N, hangw(np.repeat(a, 3), np.repeat(q, 3))
    return surf


def onback(x0, z0, off=.092):
    def surf(x, y):
        h = [m.spot((x0 + a * U / m.S * 100), z0 + b * U / m.S * 100, True) for a, b in zip(x, y)]
        if any(v is None for v in h):
            return None
        P, N = np.array([v[0] + v[1] * off * U for v in h]), np.array([v[1] for v in h])
        return P, N, ('skin', ['chest'], 4) if False else ('map', {'chest': np.full(len(x) * 3, 1.0)}, 0)
    return surf


# seeds rise from the hem to the shoulder, smaller and more leaning as the wind takes them
for a0, q0, s_, ln_ in ((pi, .66, .34, .0), (pi - 2 * HW, .56, .28, .25), (pi + 2 * HW, .60, .30, -.15), (pi - .20, .40, .25, .35), (pi + .42, .35, .22, .15), (pi - .62, .30, .20, .55), (pi + .10, .20, .17, .45), (pi - 4 * HW, .60, .25, .2), (pi + 4 * HW, .60, .25, -.2)):
    sewn(a0, q0, s_, ln_, onrobe(a0, q0), None)
for x0, z0, s_, ln_ in ((3.5, 113, .16, .45), (-3.0, 118.5, .14, .5), (5.0, 124.5, .12, .7)):
    sewn(0, 0, s_, ln_, onback(-x0, z0), None, 9)


def ongown(a0, q0):
    def surf(x, y):
        q = q0 - y / LEN
        a = a0 + x / 1.55
        P = hang(a, q, off=.082, **{**kw, 'deep': 0})
        return P, np.stack([sin(a), -cos(a), 0 * a + .2], 1), hangw(np.repeat(a, 3), np.repeat(q, 3))
    return surf


for a0, q0, s_, ln_ in ((.0, .70, .36, .10), (.12, .40, .26, .3)):
    sewn(a0, q0, s_, ln_, ongown(a0, q0), None, 11, col=D1)

# ================================================================ sash: broad round the waist, two long tails behind
m.belt(101.4, .34, .085, D1, tilt=0, thick=.030, trim=None)
for e, r, c in ((-.165, .013, G1), (.165, .013, G1), (-.05, .006, C2), (.05, .006, C2)):
    a = np.linspace(pi, 3 * pi, 49)
    P = m.torso(a, 101.4 + e * U / m.S * 100, .122 * U)
    m.add(cord(P, np.stack([sin(a), -cos(a), 0 * a], 1), r * U, 1, False, None, c, 5), 'hips')
o = m.torso(np.zeros(1), 101.4, np.array([.150 * U]))[0]                 # the clasp: a dandelion in gold
m.add(ball((.070 * U, .070 * U, .035 * U), 20, 10).aim(o, FRONT, UP).paint(G1).use('metal'), 'hips')
for i in range(12):
    a = 2 * pi * i / 12; d = A(cos(a), 0, sin(a))
    m.add(petal(o + d * .05 * U, d, FRONT, .115 * U, .050 * U, 10, bud(6, .5, .5, .6), .012 * U, .1, 8).paint(G2 if i % 2 else G1).use('metal'), 'hips')
KN = m.torso(np.array([pi]), 101.0, np.array([.14 * U]))[0]
m.add(ball((.085 * U, .065 * U, .11 * U), 20, 12).move(*KN).grad(D0, D2, 'z').use('cloth'), 'hips')
m.add(cord(KN + np.stack([.088 * U * cos(np.linspace(0, 2 * pi, 20)), .068 * U * sin(np.linspace(0, 2 * pi, 20)), 0 * np.linspace(0, 1, 20)], 1), UP, .010 * U, 1, False, None, G1, 5), 'hips')
TAILS = []
for q, pts, W in ((1, [(.01, .02, 0), (.12, .16, .02), (.27, .33, -.17), (.40, .46, -.44), (.50, .52, -.70), (.66, .62, -.84), (.86, .66, -.76)], .165),
                  (-1, [(-.01, .02, 0), (-.10, .17, -.01), (-.20, .38, -.20), (-.26, .54, -.50), (-.32, .62, -.80), (-.46, .74, -.97), (-.64, .84, -.92)], .150)):
    P = spline(KN + np.array(pts), 6)
    n = 'L' if q > 0 else 'R'
    ix = [0, 7, 14, 21, 28, len(P) - 1]
    C_ = m.chain('sash' + n, [P[j] for j in ix], 'hips')
    TAILS.append(C_)
    m.soft.append(dict(bones=C_, w=.34, gain=1.0, amp=4.6, phase=q + 1.4, axis=(.8, .5 * q, 0), most=38, lag=.9))
    k = np.linspace(0, 1, len(P))
    N = A(q * .35, .9, .55) + np.outer(sin(k * 5 + q), A(.35, -.2, .1))
    w = W / 2 * pchip([0, .10, .35, .8, .95, 1], [.22, .55, .95, 1.05, .62, .10], k)
    g = sweep(P, N, w, np.full(len(P), .0035), -.12, 14, .004)
    g.col[:, :3] = ramp([(0, D1), (.30, '#e0b45a'), (.7, '#f5d283'), (1, '#ffe9b4')], np.clip(g.t, 0, 1))
    g.tint(D1, .40 * (.5 + .5 * cos(g.u * 7)) * (1 - g.t))
    lens = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); lens /= lens[-1]
    cut = [lens[j] for j in ix]

    def tw(t):
        t = np.interp(np.asarray(t, float), k, lens)
        x = np.clip(np.interp(t, cut, range(6)) - .5, 0, 4)
        j = np.minimum(x.astype(int), 3); r = smoothstep(x - j)
        root = smoothstep(t, .0, .06)
        W_ = {b: root * ((j == i) * (1 - r) + (j + 1 == i) * r) for i, b in enumerate(C_)}
        W_['hips'] = 1 - root
        return ('map', W_, 0)
    g.w = tw(g.t); m.add(g.use('cloth'))
    T, S_, N_ = frame_along(P, N)
    for s_ in (1, -1):
        c = cord(P + S_ * (w * s_)[:, None], N_, .0036, 1, False, None, G1, 4); c.w = tw(np.concatenate([np.repeat(k, 4), [0, 1]])); m.add(c)
    for i in range(5):                                                   # it ends in seeds, too
        x = (i / 4 - .5) * 2
        d = unit(P[-1] - P[-3]); e0 = P[-1] + S_[-1] * w[-1] * x * .9
        e1 = e0 + (d + S_[-1] * x * .45) * (.13 - .04 * abs(x) + .03 * (i % 2))
        m.add(many([hair_(e0, e1, .0016), silk(e1, d + S_[-1] * x * .6, .050, 13, seed=i)]), C_[-1])

# ================================================================ wide sleeves
SLV = {}
for q, n in SIDES:
    sh, el, wr = (P_[k] * [q, 1, 1] for k in ('shoulder', 'elbow', 'wrist'))
    d0, d1 = unit(el - sh), unit(wr - el)
    dn = unit(A(0, 1, 0) - d1 * d1[1])                                   # the side of the little finger: it hangs down when the arm is lifted
    sd = np.cross(d1, dn)
    L0, L1 = np.linalg.norm(el - sh), np.linalg.norm(wr - el)
    m.bone('slv' + n, wr - d1 * .05 + dn * .03, wr - d1 * .05 + dn * .33, 'fore' + n)
    m.soft.append(dict(bones=['slv' + n], w=.42, gain=.8, amp=2.6, phase=q, most=30))
    SLV[n] = dn
    ts = np.array([-.62, -.50, -.34, -.16, .02, .20, .38, .55, .70, .82, .92, 1.0])      # below 0 the upper arm
    an = np.linspace(0, 2 * pi, 40, endpoint=False)

    rows, KT, KX, INN = [], [], [], []
    for t, o, inn in [(t, .003, 0) for t in ts] + [(1.0, 0, 0)] + [(t, -.009, 1) for t in ts[::-1][:9]]:
        x = cos(an); k = float(smoothstep(t, -.55, 1.0))
        c = el + (d0 * L0 * t if t < 0 else d1 * L1 * t)
        rs = .058 + .052 * k ** 1.3 + o
        drop, near = .058 + .40 * max(k - .12, 0) ** 1.9, .056 + .022 * k
        b_ = float(smoothstep(t, -.2, .2)); d_ = unit(d0 * (1 - b_) + d1 * b_)
        s2 = unit(np.cross(d_, dn)); dn2 = unit(dn - d_ * (dn @ d_))
        h = np.where(x > 0, x * drop, x * near) + o * x
        wd = rs * sin(an) * (1 - .35 * np.clip(x, 0, 1) ** 2 * k) + .008 * k * sin(an * 8 + 1) * np.abs(sin(an))
        sl = .030 * k ** 3 * np.clip(-x, 0, 1) - .13 * k ** 4 * np.clip(x, 0, 1) ** 2
        rows.append(c + np.outer(h, dn2) + np.outer(wd, s2) + np.outer(sl, d1))
        KT += [t] * 40; KX += list(np.clip(x, 0, 1) * k); INN += [inn] * 40
    g = raw(rows)
    KT, KX, INN = np.array(KT), np.array(KX), np.array(INN) > 0
    g.col[:, :3] = ramp([(0, M1), (.45, M2), (.80, M2), (.90, M3), (.93, D2), (1, C1)], (KT + .62) / 1.62 + .03 * KX)
    g.tint(M0, .4 * (.5 + .5 * sin(np.tile(an, len(rows)) * 8 + 1)) * smoothstep(KT, -.1, .6) * (KT < .8))
    g.col[INN, :3] = ramp([(0, D0), (1, C1)], (KT[INN] + .3) / 1.3)

    def sw(t, x):
        e = smoothstep(t, -.16, .16); h_ = smoothstep(x, .12, .75) * e
        return ('map', {'upper' + n: 1 - e, 'fore' + n: e - h_, 'slv' + n: h_}, 0)
    g.w = sw(KT, KX)
    m.add(outward(g, el + (wr - el) * .5 + dn * .05).use('cloth'))
    j = len(ts)
    E_ = np.vstack([rows[j], rows[j][:1]])
    x2 = np.append(np.clip(cos(an), 0, 1), 1)
    c = cord(E_, d1, .0042, 1, False, None, G1, 5); c.w = sw(np.full(len(c.v), 1.0), np.concatenate([np.repeat(x2, 5), [1, 1]])); m.add(c)

# ---- shoulders: one row of slim leaves, a high collar
zc_ = lambda z: m.M(A(0, 0, z / 100))[2]
for row, (n, r0, z, L, W, el_) in enumerate(((13, .52, 135.6, .92, .42, -.85),)):
    for i in range(n):
        a = 2 * pi * (i + .5 * (row % 2) + (.0 if row else .5)) / n
        d0 = A(sin(a), -cos(a), 0); k = abs(sin(a))
        o = A(0, P_['neck'][1], zc_(z)) + d0 * [1.12, .80, 0] * r0 * U * (.80 + .25 * k) + UP * .02 * U * k
        d = unit(d0 * [1.25, 1, 0] + UP * (el_ - .15 * (1 - k))); nr = unit(d0 * .5 + UP)
        g = petal(o - d * .10 * U, d, nr, (L + .14 * k) * U, W * U, 42, bud(12, .85, .60, .40), .020 * U, -.18, 10, -18)
        g.col[:, :3] = ramp([(0, M0), (.5, M1), (.85, M2), (1, D2)] if row == 0 else [(0, C0), (.5, C1), (1, C2)], g.t)
        kk_ = (len(g.v) - 2) // 10; G = g.v[:kk_ * 10].reshape(kk_, 10, 3)
        bn = 'chest' if k < .62 else ('upper.L' if sin(a) > 0 else 'upper.R')
        ks = dict(bones=['chest', bn], power=2) if bn != 'chest' else dict(bone='chest')
        m.add(g.use('cloth'), **ks)
        for j in (0, 5):
            m.add(cord(np.vstack([G[1:, j], G[-1:].mean(1)]), nr, .0095 * U, 1, False, None, G1, 4), **ks)
CA = np.linspace(0, 2 * pi, 49)[:-1]


def collar(a, k, o=0.0):
    b = .5 - .5 * cos(a)
    r = (.33 + (.06 + .12 * b) * k ** 1.2) * U + o
    return np.stack([sin(a) * r * 1.08, P_['neck'][1] - cos(a) * r, zc_(137.4) + (.20 + .26 * b) * U * k], -1)


ks = np.linspace(0, 1, 6)
g = raw([collar(CA, k, .016 * U) for k in ks] + [collar(CA, 1.03, 0)] + [collar(CA, k, -.016 * U) for k in ks[::-1]])
kk = np.repeat(np.concatenate([ks, [1], ks[::-1]]), 48)
g.col[:, :3] = ramp([(0, M0), (1, M2)], kk)
g.w = ('map', {'chest': 1 - .5 * kk, 'neck': .5 * kk}, 0)
m.add(outward(g, A(0, 0, zc_(139))).use('cloth'))
CB = np.linspace(pi, 3 * pi, 49)
c = cord(collar(CB, 1.03, 0), np.stack([sin(CB), -cos(CB), np.full(49, .4)], 1), .014 * U, 1, False, None, G1, 6)
c.w = ('map', {'chest': np.full(len(c.v), .5), 'neck': np.full(len(c.v), .5)}, 0); m.add(c)

# ================================================================ head: the gilded heart of the flower, a mask of porcelain
HC = m.HC


def heart(az, el, o=0.0):
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    low = smoothstep(-z, .1, 1.0)
    return HC + np.stack([x * (.440 * (1 - .22 * low) + o), y * (np.where(y < 0, .425, .505) * (1 - .22 * low) + o), z * (.545 + o) + .02], -1) * U


g = rings([heart(np.linspace(-pi, pi, 40, endpoint=False), e) for e in np.linspace(-1.30, 1.45, 20)], True)
z = (g.v[:, 2] - HC[2]) / U
g.col[:, :3] = ramp([(-.5, D0), (.0, '#b5842c'), (.5, G1)], z)
m.add(g.use('metal'), 'head')

def mask(x, z, o=0.0):
    """The mask over the oval -1..1 x -1..1 (heads: .40 wide, .56 high): one calm egg, a soft ridge for the nose, a hint of brows."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    w = .405 * (1 - .17 * np.maximum(-z, 0) ** 1.6 - .03 * np.maximum(z, 0) ** 2)
    r2 = np.clip(x * x + z * z, 0, 1)
    y = -.30 - .245 * np.sqrt(np.maximum(1 - r2 * .93, 0))
    nose = .050 * np.exp(-(x / .11) ** 2) * np.exp(-((z + .16) / .23) ** 2) + .022 * np.exp(-(x / .10) ** 2) * np.exp(-((z - .22) / .30) ** 2)
    brow = .016 * np.exp(-((z - .19 - .10 * np.abs(x)) / .07) ** 2) * smoothstep(np.abs(x), .05, .25) * (1 - smoothstep(np.abs(x), .6, .9))
    sock = -.022 * np.exp(-((np.abs(x) - .42) / .24) ** 2 - ((z - .02) / .13) ** 2)
    lip = .010 * np.exp(-(x / .20) ** 2 - ((z + .50) / .07) ** 2) - .008 * np.exp(-(x / .16) ** 2 - ((z + .565) / .025) ** 2)
    return HC + np.stack([x * w, y - nose - brow - sock - lip - o, z * .56 - .015], -1) * U


ph = np.linspace(0, 2 * pi, 56, endpoint=False)
rr = np.concatenate([np.linspace(.04, .90, 20), [.96, 1.0]])
rows = [mask(r * cos(ph), r * sin(ph)) for r in rr] + [mask(cos(ph) * 1.0, sin(ph) * 1.0, -.045)]
g = raw(rows, True)
R_, T_ = np.concatenate([np.repeat(np.append(rr, 1), 56), [0, 1]]), np.concatenate([np.tile(ph, len(rows)), [0, 0]])
zz = R_ * sin(T_)
g.col[:, :3] = ramp([(-1, IV0), (-.6, IV1), (0, IV2), (1, IV1)], zz)
g.tint('#c9a98a', .30 * smoothstep(R_, .72, 1.0))
m.add(outward(g, HC).use('bone').surface('smooth', 0, 0), 'head')
c2 = np.linspace(pi / 2, pi * 2.5, 57)
m.add(cord(mask(cos(c2), sin(c2), -.008), A(0, -1, 0), .022 * U, 1, False, None, G1, 8), 'head')
fine = lambda pts, w, col=G1, o=.004: m.add(strip(mask(np.array(pts)[:, 0], np.array(pts)[:, 1], o), np.tile(FRONT, (len(pts), 1)), np.asarray(w) * U, col, .0010), 'head')
sm = lambda pts, n=5: spline(np.array([(x, z, 0) for x, z in pts], float), n)[:, :2]
tap = lambda n, w: w * np.minimum(1, .15 + 4 * np.minimum(np.linspace(0, 1, n), 1 - np.linspace(0, 1, n)))
for pts, w in (([(0, .92), (0, .55), (0, .30)], .010), ([(0, -.66), (0, -.80), (0, -.95)], .010)):
    Q = sm(pts); fine(Q, tap(len(Q), w))
for i in range(7):                                                       # a seed on the brow: its silk
    a = math.radians(-66 + 22 * i)
    Q = [(sin(a) * .30 * k * 1.1, .52 + cos(a) * .26 * k) for k in (.12, .5, 1)]; fine(Q, [.009, .007, .002])
for q in (1, -1):
    for pts, w in (([(q * .93, .25), (q * .68, .285), (q * .38, .215), (q * .12, .085)], .0085), ([(q * .30, -.10), (q * .44, -.32), (q * .40, -.60), (q * .16, -.80)], .0085),
                   ([(q * .92, -.18), (q * .70, -.24), (q * .58, -.44), (q * .62, -.70)], .0065), ([(q * .44, -.32), (q * .56, -.30), (q * .60, -.20), (q * .53, -.15)], .0055)):
        Q = sm(pts); fine(Q, tap(len(Q), w))
    n = '.L' if q > 0 else '.R'                                          # two narrow lights
    e0 = mask(q * .43, .035)
    m.bone('eye' + n, e0, e0 + A(0, 0, .12 * U), 'head')
    t = np.linspace(-1, 1, 15)
    for hgt, wd, o, col, mt in ((.056, .285, .003, '#1a140c', 'cloth'), (.030, .245, .008, '#ffb52e', 'glow:#ffb52e'), (.012, .170, .013, '#ffe9a0', 'glow:#ffe9a0')):
        xs = q * (.43 + wd * t); mid = .030 + .045 * t + .012 * (1 - t * t)
        h = hgt * np.maximum(1 - t * t, 0) ** .75
        rw = [mask(xs, mid + h * k, o + .003 * (1 - abs(k))) for k in (-1, -.5, 0, .5, 1)]
        v = np.vstack(rw); f = [(r * 15 + i, r * 15 + i + 1, r * 15 + 16 + i, r * 15 + 15 + i) for r in range(4) for i in range(14)]
        gg = Geo(v, f, mat=mt, sharp=180).paint(col)
        if np.cross(v[8] - v[7], v[22] - v[7])[1] > 0:
            gg.f = [x[::-1] for x in gg.f]
        m.add(gg, 'eye' + n)
for n_ in ('mouth', 'shout'):
    m.bone(n_, mask(0, -.55), mask(0, -.55) + A(0, 0, .08 * U), 'head')

# ---- the headdress: a dandelion clock; six tiers that can fold away
CC = HC + A(0, .10, .30) * U                                             # its middle
TIER = [m.bone(f'hd{i}', CC, CC + UP * .1, 'head') for i in range(6)]
AXIS = unit(A(0, .55, .80))
tiers = [[] for _ in range(6)]
rs = np.random.default_rng(4)
for cnt, R0, Rs, rays, w in ((235, .405, .100, 14, .0017), (80, .285, .082, 10, .0016)):
    for i, d in enumerate(fib(cnt, .5)):
        fa = d @ unit(A(0, -1, -.42))
        if fa > .52 or d[2] < -.70:                                      # free is only the face and the neck
            continue
        d = unit(d + rs.normal(0, .035, 3))
        r = R0 * rs.uniform(.965, 1.035)
        k = min(5, int(np.arccos(np.clip(d @ AXIS, -1, 1)) / 2.35 * 6))
        e = CC + d * r
        tiers[k] += [hair_(CC + d * .085, e, w), silk(e, d, Rs, rays, .42, web=.24 if cnt > 200 else .12, seed=i * .7, w=.040)]
for k, b in enumerate(TIER):
    m.add(many(tiers[k]), b)

# ================================================================ the staff-parasol
g_, a_r, p_ = m.grip[-1]
b_r = np.cross(a_r, p_)
ST = lambda x, y, z: g_ + p_ * x + b_r * y + a_r * z
HUB, BOT, TOP, RL, NR = .74, -.62, 1.10, .60, 14
m.bone('staff', ST(0, 0, 0), ST(0, 0, .4), 'hand.R')
zs = np.array([BOT, -.40, -.1, .12, .4, HUB])
m.add(tube([ST(0, 0, z) for z in zs], [.0095, .0125, .0125, .0125, .0125, .0125], 12, 2, sharp=180).paint(M1).use('bone'), 'staff')
t = np.linspace(0, 1, 60)
sp = np.array([ST(.0135 * cos(9 * pi * k), .0135 * sin(9 * pi * k), .13 + .40 * k) for k in t])
m.add(strip(sp, sp - np.array([ST(0, 0, .13 + .40 * k) for k in t]), .0028, G1), 'staff')
for z0_, pf in ((-.075, [(0, -.012), (.018, -.010), (.021, 0), (.018, .010), (0, .012)]), (.085, [(0, -.012), (.018, -.010), (.021, 0), (.018, .010), (0, .012)]),
                (BOT, [(0, -.09), (.006, -.075), (.017, -.02), (.021, 0), (.015, .020), (.018, .03), (0, .035)]), (HUB, [(0, -.05), (.022, -.045), (.030, -.02), (.034, .0), (.026, .03), (.030, .05), (.018, .075), (0, .08)])):
    m.add(lathe([(r, z) for r, z in pf], 18, 3, 180).aim(ST(0, 0, z0_), a_r, p_).paint(G1).use('metal'), 'staff')
bl = [(.012, HUB + .06), (.017, HUB + .10), (.028, HUB + .16), (.024, HUB + .23), (.012, HUB + .31), (0, TOP)]        # the point of the lance: a seed of gold
m.add(lathe([(0, HUB + .05)] + bl, 16, 4, 180).aim(ST(0, 0, 0), a_r, p_).grad(D1, G2, 'z').use('metal'), 'staff')
cup_ = [(.0125, .085), (.026, .090), (.036, .115), (.052, .150), (.060, .195), (.063, .235), (.067, .240), (.063, .246), (.056, .235), (.052, .195), (.030, .135), (.0125, .120)]
m.add(lathe(cup_, 28, 2, 180).aim(ST(0, 0, 0), a_r, p_).paint(G1).use('metal'), 'staff')       # the cup that holds the folded ribs, and guards the hand
OPA = math.radians(76)                                                   # open: the ribs stand off the shaft by so much
RIB = []


def rib(i, s, o=0.0, sc=1.0):
    """Point on the open canopy: i = which rib (may be broken), s 0 hub .. 1 edge."""
    i, s = np.broadcast_arrays(np.asarray(i, float), np.asarray(s, float))
    a = 2 * pi * i / NR
    ax = np.stack([cos(a), sin(a)], -1)
    along = RL * s * sc
    bow = .115 * sin(pi * np.clip(s, 0, 1.1) * .95) + o                  # arched towards the point
    out = along * sin(OPA) + bow * cos(OPA); back = -along * cos(OPA) + bow * sin(OPA)
    return ST(0, 0, HUB + .01) + (out * ax[..., 0])[..., None] * p_ + (out * ax[..., 1])[..., None] * b_r + back[..., None] * a_r


for i in range(NR):
    e = rib(i, 1.0)
    RIB.append(m.bone(f'rib{i}', ST(0, 0, HUB + .01), e, 'staff'))
RAX = [unit(np.cross(a_r, cos(2 * pi * i / NR) * p_ + sin(2 * pi * i / NR) * b_r)) for i in range(NR)]
fold = []
for i in range(NR):
    ss = np.array([.03, .12, .25, .40, .55, .70, .82, .91, 1.0]); xs = np.linspace(0, 1, 6)
    rows, X, S2, IN = [], [], [], []
    for s in ss:                                                         # between two ribs the silk runs out in a soft leaf
        e = s * (1 - .16 * sin(pi * xs) * s ** 3)
        sag = -.030 * sin(pi * xs) * s
        rows.append(np.vstack([rib(i + xs, e, sag + .0015), rib(i + xs[::-1], e[::-1], sag[::-1] - .0015)]))
        X += [*xs, *xs[::-1]]; S2 += [s] * 12; IN += [0] * 6 + [1] * 6
    g = raw(rows, True); X, S2, IN = np.array(X + [.5, .5]), np.array(S2 + [0, 1]), np.array(IN + [0, 0]) > 0
    g.col[:, :3] = ramp([(0, M1), (.35, M2), (.62, M3), (.74, D2), (.84, C1), (1, C2)], S2 + .10 * np.cos(X * 2 * pi) * S2)
    g.tint(D0, IN * .22)
    g.w = ('map', {RIB[i]: 1 - X, RIB[(i + 1) % NR]: X}, 0)
    m.add(outward(g, ST(0, 0, HUB - .5)).use('cloth'))
    s = np.linspace(.02, 1.05, 9)
    m.add(cord(rib(i, s, .004), a_r, np.linspace(.0050, .0026, 9), 1, False, None, G1, 5), RIB[i])
    P = np.array([rib(i + x, 1 - .16 * sin(pi * x), -.030 * sin(pi * x)) for x in np.linspace(0, 1, 9)])
    c = strip(P + a_r * .002, a_r, .0030, G1); x_ = np.repeat(np.linspace(0, 1, 9), 3); c.w = ('map', {RIB[i]: 1 - x_, RIB[(i + 1) % NR]: x_}, 0); m.add(c)
    e = rib(i, 1.05, .004); d = unit(rib(i, 1.05) - rib(i, .9))
    m.add(many([hair_(e, e + d * .085, .0018), silk(e + d * .085, d, .068, 14, .5, seed=i)]), RIB[i])
HP = ST(0, 0, HUB + .01)
m.bone('clock', HP, HP + a_r * .1, 'staff')                              # and the clock that opens on it
out = []
for cnt, R0, Rs in ((104, .50, .096), (34, .34, .075)):
    for i, d in enumerate(fib(cnt, .2)):
        d = p_ * d[0] + b_r * d[1] + a_r * d[2]
        if d @ a_r < .12:
            continue
        r = R0 * (1 + .03 * sin(i * 7)); e = HP + d * r
        out += [hair_(HP + d * .04, e, .0017), silk(e, d, Rs, 13, .42, web=.24, seed=i * .7, w=.05)]
m.add(many(out), 'clock')

gl, al_, pl = m.grip[1]                                                  # a single seed that hovers over her left hand
WI = gl + pl * .12
m.bone('wish', WI, WI + UP * .1, 'root')
m.add(many([hair_(WI - UP * .10, WI, .0022, G1, LIT, 1), silk(WI, UP, .075, 18, .5, 1, .9, .35, (G1, LIT, WHT), .06), ball((.007, .007, .016), 8, 6).move(*(WI - UP * .11)).paint(G2, alpha=1).use('fx')]), 'wish')

# ================================================================ effects
O0 = A(0, 0, 1.4)


def fxb(n, p=O0, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


GLW = ('#ffb93a', '#ffe07a', '#fffbe6')
END = A(0, -6.0, 1.35)
NS = 8
for k in range(NS):                                                      # the stream: eight flights of glowing seeds
    b, out = fxb(f'fx_sw{k}'), []
    for i, d in enumerate(fib(11, k)):
        o = O0 + d * A(.30, .36, .26) * rs.uniform(.5, 1.15)
        u = unit(d * .5 + A(0, .9, .45) + rs.normal(0, .22, 3))
        out += [silk(o, u, .100, 12, .45, 1, .85, .34, GLW, .085, i), hair_(o - u * .12, o, .0034, GLW[0], GLW[1], 1)]
    m.add(many(out), b)
fxb('fx_burst')                                                          # where they gather a clock of light opens
out = []
for i, d in enumerate(fib(64, .5)):
    e = O0 + d * .92
    out += [hair_(O0 + d * .16, e, .0065, WHT, GLW[1], .9), silk(e, d, .26, 14, .42, 1, .55, .22, (WHT, GLW[1], GLW[0]), .075, i)]
m.add(many(out), 'fx_burst')
fxb('fx_star'); m.add(star(1.45, 12, .10, WHT, GLW[1]).aim(O0, unit(A(-.6, -.6, .55)), UP), 'fx_star')
fxb('fx_star2'); m.add(star(1.45, 12, .10, WHT, GLW[1]).aim(O0, unit(A(.6, -.6, .55)), UP), 'fx_star2')
for k in range(3):
    m.add(disc_ring(1.15, (.14, .07, .10)[k], 60, '#fffbe0', '#ffc83a', 1, 0).aim(O0, FRONT, UP), fxb(f'fx_ring{k}'))
fxb('fx_floor', (0, 0, .03)); m.add(disc_ring(1.15, .12, 60, '#fffbe0', '#ffd25a', .9, 0).move(0, 0, .03), 'fx_floor')
for k in range(3):                                                       # ribbons of wind, one metre long
    q = np.linspace(0, 1, 34); an = 2 * pi * 1.3 * q + 2.1 * k
    r = .22 + .28 * q
    P = O0 + np.outer(q, FRONT) + r[:, None] * np.stack([cos(an), 0 * an, sin(an)], 1)
    g = sweep(P, P - O0 - np.outer(q, FRONT), .016 * sin(pi * np.clip(q * .94 + .03, 0, 1)) ** .8 + .0006, np.full(34, .0012), 0, 4)
    g.paint(('#ffffff', '#f3f2c0', '#ffe9a0')[k], alpha=.6); m.add(g.use('fx'), fxb(f'fx_wind{k}', O0, FRONT, 1.0))
DOME = []                                                                # tall seeds of light that stand round her
for cnt, el, off in ((10, 14, 0), (7, 46, .3), (3, 76, .1)):
    for i in range(cnt):
        a = 2 * pi * (i + off) / cnt; e = math.radians(el)
        b = fxb(f'fx_d{len(DOME)}', (0, 0, 1)); DOME.append((b, a, e))
        o = A(0, 0, 1)
        m.add(many([hair_(o - UP * .34, o, .0055, GLW[0], GLW[1], .95), silk(o, UP, .40, 20, .34, .95, .65, .20, GLW, .046, i), silk(o + UP * .01, UP, .20, 14, .6, .95, .8, 0, GLW, .06, i),
                    ball((.016, .016, .040), 8, 6).move(0, 0, .64).paint(GLW[0], alpha=1).use('fx')]), b)

# ================================================================ posture
curve = lambda f, t: float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f)))


def shift(p, dx=0.0, dy=0.0, dz=AIR):
    """The whole figure moves, hands and feet too: she floats."""
    q = {k: (dict(v) if isinstance(v, dict) else v) for k, v in p.items()}
    h_ = q['hips']; h_ = dict(h_) if isinstance(h_, dict) else dict(rot=h_)
    h_['loc'] = tuple(np.array(h_.get('loc', (0, 0, 0)), float) + [dx, dy, dz]); q['hips'] = h_
    q['_ik'] = {k: (tuple(np.array(a) + [dx, dy, dz]), b) for k, (a, b) in p['_ik'].items()}
    return q


def spin(p, deg_):
    """The whole pose turned round the upright axis."""
    q = {k: (dict(v) if isinstance(v, dict) else v) for k, v in p.items()}
    c, s_ = cos(math.radians(deg_)), sin(math.radians(deg_))
    R = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
    h = q['hips']
    q['hips'] = {**h, 'rot': (*h['rot'][:2], h['rot'][2] + deg_), 'loc': tuple(R @ np.array(h.get('loc', (0, 0, 0)), float) + R @ np.array(P_['hips']) - P_['hips'])}
    q['_ik'] = {k: (tuple(R @ np.array(a)), tuple(R @ np.array(b, float))) for k, (a, b) in p['_ik'].items()}
    return q


def drift(turn=0, lean=0, legs=0.0, head=0):
    """Hanging in the air: the body in a soft S, the legs together, the toes down."""
    p = m.stand(-1, turn, .5, head, .5)
    p['hips'] = dict(rot=(lean + 3, 4, turn), loc=(-.04 * U, 0, 0))
    an = P_['ankle'][2]
    m.place(p, 'leg.R', (-.045, .05 + .35 * legs, an + .03 + .05 * legs), (-.1, -1, 0), quat((46 + 16 * legs, 0, 4)))
    m.place(p, 'leg.L', (.050, .13 + .45 * legs, an + .09 + .12 * legs), (.2, -1, 0), quat((58 + 16 * legs, 0, -4)))
    return p


def right(p, at, along, palm=(.7, -.7, 0), pole=(-.9, .6, -.5)):
    m.hold(p, -1, at, along, palm, pole); return p


def left(p, at, palm, along=(0, -1, 0), pole=(.9, .6, -.5)):
    m.hold(p, 1, at, along, palm, pole); return p


def live(calm=lambda f: 0.0, op=lambda f: 0.0, wish=lambda f: 1.0, wide=lambda f: 0.0, hem=lambda f: 0.0, tier=None, extra=None):
    """The parasol opens (op 0..1), sleeves hang, the headdress breathes, the robe spreads (wide, hem: degrees)."""
    def run(a, f):
        w = 2 * pi * f / a.L; n = max(1, round(a.L / 48))
        o = op(f)
        for i, b in enumerate(RIB):
            k_ = .22 + .78 * float(np.clip(o, 0, 1.1)); a._set(b, Quaternion(Vector(RAX[i]), math.radians((1 - o) * -(76 - 3.4) * RS)), None, (k_, .93 + .07 * min(o, 1), k_))
        a._set('clock', quat((0, 0, 0)), None, max(float(smoothstep(o, .45, 1.0)) * (1 + .06 * sin(pi * min(o, 1))), .004))
        for i, b in enumerate(TIER):
            k = 1 if tier is None else tier(f, i)
            a._set(b, quat((1.6 * sin(w * n + i * .8), 1.6 * cos(w * n + i * .8), 0)), None, max(k * (1 + .010 * sin(w * n - i)), .004))
        for n_, dn in SLV.items():
            Q = a.d('fore' + n_).to_quaternion()
            cur = Q @ Vector(dn)
            a.turn('slv' + n_, cur.rotation_difference(cur.lerp(Vector((0, 0, -1)), .72)) @ Q)
        k1, k2, k0 = wide(f), hem(f), calm(f)
        if k0:                                                           # kneeling: the leaves behind lie down instead of standing on her heel
            for i in range(NB):
                x = k0 * float(smoothstep(-cos(2 * pi * i / NB), -.75, .1))
                for s_ in ('', 'b'):
                    a._set(f'sk{i}{s_}', a.P.get(f'sk{i}{s_}', [Quaternion()])[0].slerp(Quaternion(), x))
        if k1 or k2:
            for i in range(NB):
                b = 2 * pi * i / NB; ax = Vector((-cos(b), -sin(b), 0))
                for s_, k in (('', k1), ('b', k2)):
                    a._set(f'sk{i}{s_}', Quaternion(ax, math.radians(k)) @ a.P.get(f'sk{i}{s_}', [Quaternion()])[0])
        s_ = wish(f)
        h = Vector(a.at('hand.L', gl))
        a.put('wish', h + Vector((0, 0, .17 + .015 * sin(w * n))), quat((6 * sin(w * n), 6 * cos(w * n), 30 * sin(w))), max(s_, .004))
        if extra:
            extra(a, f)
    return run


# which way round closes the ribs?
RS = 1.0 if (np.array(Quaternion(Vector(RAX[0]), math.radians(-60)) @ Vector(rib(0, 1.0) - HP)) @ a_r) < (rib(0, 1.0) - HP) @ a_r else -1.0


def ready(t=0.0):
    p = drift(-8, 0, .15 * t, 8)
    right(p, A(-.49, -.33, 1.27 + .02 * t), (-.10, -.05, 1))
    left(p, A(.46, -.36 - .02 * t, 1.12 + .05 * t), (.05, -.12, 1), (.75, -.3, 0))
    p['chest'] = (p['chest'][0] - 2.5 * t, p['chest'][1], p['chest'][2]); p['head'] = (p['head'][0] + 1 + 2 * t, p['head'][1] - 3, p['head'][2] + 5 * t)
    return shift(p, dz=AIR + .05 * t)


READY = ready()
m.stance(READY)
IDLE = 120
m.play('idle', IDLE, {0: READY, 60: ready(1)}, m.blink({}, 38, 96), live(hem=lambda f: 1.5 * sin(2 * pi * f / IDLE)), loop=True, step=3)


def fly(a, k, pos, turn, sc):
    a.put(f'fx_sw{k}', Vector(tuple(pos)), quat(turn), sc)


# ---- attack: she turns once, the parasol opens, the seeds go out in a spiral
ATT, HIT = 80, 43
TWIRL = drift(0, 2, .7, 0)
right(TWIRL, A(-.46, -.34, 1.62), (-.55, -.20, .85), (.3, -.9, .2)); left(TWIRL, A(.62, -.10, 1.42), (.1, -.3, 1), (.75, -.4, 0), (.6, .8, -.3))
TWIRL['chest'] = (-5, 3, 0); TWIRL['head'] = (-5, 0, -8); TWIRL = shift(TWIRL, dz=AIR + .16)
COIL = drift(24, 4, .3, -14)
right(COIL, A(-.18, -.50, 1.18), (.45, -.35, .85), (.7, -.7, 0)); left(COIL, A(-.05, -.46, 1.36), (-.6, -.3, .4), (.2, -.5, .8)); COIL = shift(COIL, dz=AIR + .02)
SEND = drift(14, 10, 1.0, 0)
right(SEND, A(-.15, -.58, 1.46), (.04, -1, .10), (.8, .1, -.6), (-1, .2, -.4)); left(SEND, A(.56, .16, 1.62), (.2, .2, 1), (.7, .5, .3), (.7, .6, -.6))
SEND['chest'] = (6, 0, 6); SEND['head'] = (-4, 0, -6); SEND = shift(SEND, dy=-.14, dz=AIR + .08)
PS = {0: READY, 7: COIL}
for i in range(9):                                                       # one whole turn, and the lance swings out of it
    PS[11 + 2 * i] = spin(TWIRL, 40 + 35 * i)
PS[32] = spin(SEND, 360); PS[48] = spin(SEND, 360); PS[62] = spin(ready(1), 360); PS[ATT] = spin(READY, 360)
MOUTH = A(-.12, -1.62, 1.68)


def seeds(a, f):
    for k in range(NS):
        f0, f1 = 27 + .7 * k, 36 + .7 * k
        if f < f0 or f > HIT + 1:
            continue
        t = min((f - f0) / (HIT + 1 - f0), 1)
        th = 2 * pi * k / NS + .34 * (f - 27)
        R = .22 + 1.05 * math.sin(pi * t ** .75) ** 1.0
        way = MOUTH + (END - MOUTH) * t ** 1.12
        fly(a, k, way + A(R * cos(th), 0, R * .82 * sin(th)) * (1 if t < 1 else 0), (0, math.degrees(-th) * .3, 0), curve(f, {0: .1, f0: .2, f0 + 5: 1.05, HIT - 3: 1.1, HIT + 1: .4}))


K = m.blink({}, 60)
E_ = tuple(END - O0); MW = tuple(MOUTH - O0)
for k in range(3):
    show(K, f'fx_wind{k}', (25 + k, (.6, .3, .6), MW, (0, 0, 0)), (31 + k, (1.6, 2.2, 1.6), MW, (0, 120, 0)), (37 + k, (1.9, 3.2, 1.9), tuple(np.array(MW) + A(0, -.9, -.05)), (0, 230, 0)), (43 + k, (.05, 1.2, .05), tuple(np.array(MW) + A(0, -3.0, -.2)), (0, 300, 0)))
show(K, 'fx_burst', (HIT - 1, .06, E_, (0, 0, 0)), (HIT + 4, .95, E_, (0, 0, 24)), (HIT + 12, 1.10, E_, (0, 0, 36)), (HIT + 20, 1.22, tuple(np.array(E_) + A(0, 0, .12)), (0, 0, 46)), (HIT + 27, .02, tuple(np.array(E_) + A(0, 0, .2)), (0, 0, 60)))
for n_ in ('fx_star', 'fx_star2'):
    show(K, n_, (HIT - 1, .25, E_), (HIT + 2, 1.15, E_), (HIT + 8, 0, E_))
show(K, 'fx_ring0', (HIT, .2, E_, (0, 0, 38)), (HIT + 6, 1.2, E_, (0, 0, 38)), (HIT + 12, 1.6, E_, (0, 0, 38)), (HIT + 14, 0, E_, (0, 0, 38)))
show(K, 'fx_ring1', (HIT + 3, .3, E_, (0, 0, -38)), (HIT + 11, 1.6, E_, (0, 0, -38)), (HIT + 17, 1.8, E_, (0, 0, -38)), (HIT + 19, 0, E_, (0, 0, -38)))
show(K, 'fx_floor', (HIT + 1, .2, (0, END[1], 0)), (HIT + 9, 1.3, (0, END[1], 0)), (HIT + 17, 1.6, (0, END[1], 0)), (HIT + 20, 0, (0, END[1], 0)))


def loose(a, f):
    """After the burst the flights drift apart, up and away."""
    seeds(a, f)
    for k in range(NS):
        t = (f - HIT - 2) / 27
        if 0 < t < 1:
            th = 2 * pi * k / NS + .5
            fly(a, k, END + A(cos(th) * (.5 + 1.0 * t), .35 * sin(th * 2) * t, sin(th) * (.4 + .6 * t) + .7 * t * t), (20 * t, 0, 90 * t), .85 * sin(pi * min(t * 1.02, 1)) ** .5)


m.play('attack', ATT, PS, K, live(op=lambda f: curve(f, {0: 0, 9: .02, 24: 1.03, 28: .98, 33: 1.08, 38: 1, 56: 1, 70: 0, ATT: 0}), wish=lambda f: curve(f, {0: 1, 6: 0, 66: 0, 76: 1.1, ATT: 1}),
                                  wide=lambda f: curve(f, {0: 0, 9: -1, 20: 11, 30: 7, 44: 1, ATT: 0}), hem=lambda f: curve(f, {0: 0, 9: -2, 21: 20, 31: 12, 46: 0, ATT: 0}), extra=loose), hit=HIT, step=2)

# ---- defend: she kneels behind the open parasol, seeds of light stand round her
DEF, GA, GB = 70, 15, 47


def ward(k=0.0):
    p = m.stand(1, -4, 1, 0, .4)
    drop = 1.62 * U
    p['hips'] = dict(rot=(6 + 4 * k, 0, -6), loc=(0, .10 + .07 * k, -drop))
    p['spine'] = (6, 0, 2); p['chest'] = (5 + 4 * k, 0, 2); p['neck'] = (3, 0, 0); p['head'] = (2 + 8 * k, 0, 2)
    an = P_['ankle'][2]
    m.place(p, 'leg.L', (.15, -.22, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.12, .40, an + .06), (-.15, -1, -.8), quat((55, 0, -6)))
    right(p, A(-.12, -.48 + .06 * k, 1.04), (.10, -1, .22), (.8, .1, -.6), (-1, .3, -.5)); left(p, A(-.02, -.30 + .06 * k, 1.02), (-.8, .1, -.5), (0, -1, .1), (1, .3, -.6))
    return shift(p, dz=.02)


def dome(size, bend, ang=lambda f, i: 0.0, rad=lambda f, i: 1.22, up=lambda f, i: 0.0):
    def run(a, f):
        for i, (b, az, e) in enumerate(DOME):
            s_ = size(f, i)
            if s_ < .01:
                continue
            an = az + math.radians(ang(f, i))
            d = A(cos(an) * cos(e), sin(an) * cos(e), sin(e))
            r = rad(f, i)
            c = A(0, .02, .62) + d * r * A(1, 1, 1.02) + UP * up(f, i)
            q = Vector((0, 0, 1)).rotation_difference(Vector(d))
            bw = bend(f, i)
            q = Quaternion(Vector((1, 0, 0)), -math.radians(bw)) @ q      # the wind of the blow lays them over, away from the rival
            a.put(b, c + A(0, .32 * sin(math.radians(bw)), -.10 * abs(sin(math.radians(bw)))), q, s_)
    return run


late = lambda i: 1.6 * (1 + sin(DOME[i][1]) * cos(DOME[i][2]))           # the front ones feel it first
bend_ = lambda f, i: curve(f - late(i), {-20: 0, 27: 0, 31: 52, 36: -16, 41: 8, 46: 0, 90: 0}) + 4 * sin(f * .35 + i)
K = m.blink({}, 29, shut=.35)
FR = tuple(A(0, -1.45, 1.10) - O0)
show(K, 'fx_floor', (6, .3, (0, 0, 0)), (GA + 1, 1.15, (0, 0, 0)), (GB, 1.18, (0, 0, 0)), (GB + 8, 0, (0, 0, 0)))
show(K, 'fx_ring0', (28, .2, FR), (33, .75, FR), (39, 1.05, FR), (41, 0, FR))
show(K, 'fx_ring2', (29, .15, FR), (36, .55, FR), (43, .75, FR), (45, 0, FR))


def gust(a, f):
    dome(lambda f, i: curve(f, {0: 0, 4 + i * .3: 0, GA - 2 + i * .25: 1.08, GA + 4 + i * .25: 1, GB + i * .2: 1, GB + 9 + i * .2: 0, DEF: 0}), bend_, lambda f, i: .5 * f, lambda f, i: 1.20 + .25 * (1 - curve(f, {0: 0, GA: 1, DEF: 1})), lambda f, i: curve(f, {0: 0, GB: 0, GB + 10: .5, DEF: .6}))(a, f)
    for k in range(6):                                                   # what the blow tears off drifts away behind
        t = (f - 30 - .5 * k) / 24
        if 0 < t < 1:
            an = -pi / 2 + (k - 2.5) * .75
            fly(a, k, A(cos(an) * (1.2 + .4 * t), sin(an) * 1.2 + 2.0 * t ** 1.3, 1.1 + .14 * k + .5 * t * t), (0, 0, 80 * t), .75 * sin(pi * t) ** .6)


m.play('defend', DEF, {GA - 2: ward(), 26: ward(), 31: ward(1), 39: ward(), GB: ward()}, K,
       live(calm=lambda f: curve(f, {0: 0, GA - 4: .92, GB + 2: .92, GB + 16: 0, DEF: 0}), op=lambda f: curve(f, {0: 0, 3: 0, GA: 1.04, GA + 4: 1, 28: 1, 31: .90, 36: 1.04, 41: 1, GB: 1, GB + 14: 0, DEF: 0}), wish=lambda f: curve(f, {0: 1, 6: 0, 58: 0, 66: 1.1, DEF: 1}),
            wide=lambda f: curve(f, {0: 0, GA - 2: 9, GB: 9, GB + 14: 0, DEF: 0}), hem=lambda f: curve(f, {0: 0, GA - 2: 36, GB: 36, GB + 14: 0, DEF: 0}), extra=gust), guard=(GA, GB))

# ---- summon: seeds drift in from all sides, circle, and she is there; the headdress unfolds last
SUM = 68
FOLD = drift(-8, 8, .5, 0)
right(FOLD, A(-.17, -.42, 1.24), (.25, -.20, 1), (.7, -.7, 0)); left(FOLD, A(.16, -.40, 1.34), (-.5, .3, .4), (-.5, -.4, .7))
FOLD['head'] = (20, 0, 0); FOLD['neck'] = (10, 0, 0); FOLD['chest'] = (8, 0, 0); FOLD = shift(FOLD, dz=AIR + .20)
OPEN = drift(-4, -8, .5, 0)
right(OPEN, A(-.60, -.24, 1.60), (-.30, -.10, 1), (.5, -.8, 0)); left(OPEN, A(.62, -.24, 1.46), (.1, -.4, 1), (.75, -.3, 0))
OPEN['head'] = (-9, 0, 0); OPEN['chest'] = (-8, 0, 0); OPEN = shift(OPEN, dz=AIR + .14)


def small(p, k):
    q = dict(p); q['hips'] = {**p['hips'], 'scale': (k,) * 3}
    return q


def come(a, f):
    dome(lambda f, i: curve(f, {0: .02, 5 + i % 6: .85, 18: .80, 24 + i % 5: .62, 31 + i % 5: 0, SUM: 0}), lambda f, i: 14 * sin(f * .3 + i), lambda f, i: 7 * f + 60 * float(smoothstep(f, 12, 26)),
         lambda f, i: curve(f, {0: 2.5, 16: 1.25, 24: .75, 34: 1.5, SUM: 2}), lambda f, i: .35 + .12 * sin(f * .2 + i * 2))(a, f)
    for k in range(NS):
        t = (f - .6 * k) / 21
        if 0 < t < 1:
            an = 2 * pi * k / NS + 2.6 * t; R = 2.7 * (1 - t) ** .8 + .35
            fly(a, k, A(R * cos(an), R * sin(an), .35 + .28 * (k % 4) + .7 * t), (0, 0, 120 * t), 1.1 * sin(pi * min(t * 1.02, 1)) ** .4)
        t = (f - 25 - .4 * (k % 4)) / 24
        if 0 < t < 1:
            an = 2 * pi * k / NS + 2 + .9 * t; R = .5 + 1.25 * float(smoothstep(t))
            fly(a, k, A(R * cos(an), R * sin(an), 1.15 + .30 * (k % 3 - 1) + .75 * t), (0, 0, 120 * t), .95 * sin(pi * min(t * 1.05, 1)) ** .5 if t * 1.05 < 1 else 1e-4)


K = {}
for f_, v in ((1, .06), (32, .06), (38, 1.3), (46, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_floor', (8, .4, (0, 0, 0)), (20, 1.0, (0, 0, 0)), (30, 1.35, (0, 0, 0)), (36, 0, (0, 0, 0)))
G_ = tuple(A(0, 0, 1.25) - O0)
show(K, 'fx_star', (20, .2, G_), (24, .85, G_), (31, 0, G_)); show(K, 'fx_star2', (20, .2, G_), (24, .85, G_), (31, 0, G_))
show(K, 'fx_ring0', (23, .2, G_, (90, 0, 0)), (31, 1.2, G_, (90, 0, 0)), (37, 1.5, G_, (90, 0, 0)), (39, 0, G_, (90, 0, 0)))
m.play('summon', SUM, {0: small(spin(FOLD, -200), .01), 18: small(spin(FOLD, -200), .01), 25: small(spin(FOLD, -110), .97), 32: spin(FOLD, -30), 42: OPEN, 52: OPEN, SUM: READY}, K,
       live(op=lambda f: curve(f, {0: 0, 34: 0, 43: .55, 52: .30, 62: 0, SUM: 0}), wish=lambda f: curve(f, {0: 0, 50: 0, 60: 1.15, SUM: 1}), hem=lambda f: curve(f, {0: 0, 24: 14, 34: 12, 46: 0, SUM: 0}),
            tier=lambda f, i: curve(f, {0: .02, 31 + 2.2 * i: .02, 40 + 2.2 * i: 1.08, 46 + 2.2 * i: 1, SUM: 1}), extra=come))


def card():
    p = drift(-14, -2, .6, 10)
    right(p, A(-.50, -.30, 1.40), (-.42, .10, .9), (.6, -.8, 0)); left(p, A(.50, -.42, 1.22), (.05, -.12, 1), (.75, -.3, 0))
    p['head'] = (4, -4, 12); p = shift(p, dz=AIR)
    m.play('card', 8, {0: p, 4: p, 8: p}, {}, live(op=lambda f: 1.0, wish=lambda f: 1.5), soft=[])


m.card_pose = card
CARD = dict(clip='card', frame=4, yaw=18, pitch=0, zoom=1.18, shift=(0, 0))

if '--count' in sys.argv:
    m._dress(); C_ = {}
    for p_ in m.parts:
        w = p_.w[1]
        k_ = (max(w, key=lambda b: float(np.sum(w[b]))) if isinstance(w, dict) else w[0]).rstrip('0123456789b') + ' ' + p_.mat
        C_[k_] = C_.get(k_, 0) + sum(len(x) - 2 for x in p_.f)
    print(sum(C_.values()), len(m.bones), sorted(C_.items(), key=lambda x: -x[1])[:30]); sys.exit()
if __name__ == '__main__':
    m.finish(card=CARD, ao_tint='#2c3a24', ao=0 if DRAFT else .45, soft=1)
