"""Pyrelle, Ember Apprentice: a grown fire mage in a long violet robe whose hem burns away into embers. A tall bent hat with a brim of layered cloth and
gold buckles, a veil of smoke before the face with two orange eyes over it, braids of real fire. A gold chain circles her, and on it an open book that
burns and the pages it has already lost.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk
from mathutils.bvhtree import BVHTree as _BVH

DRAFT = '--draft' in sys.argv


class Mage(Human):
    """The card has a pose of its own, made after the export: card() below defines the clip 'card'."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


m = Mage('pyrelle', 'Pyrelle, Ember Apprentice', H=1.80, heads=7.7, build='f', attribute='FIRE', type='Spellcaster', level=4, atk=1600, defense=1500,
         range='ranged', deck='Magician', role='small', accent='#ff8a2a',
         lore='The archive allowed her every book but one, and she has read that one by its own light. '
              'She still calls herself an apprentice, for the last chapter has not finished burning.')
m.budget = 120000
U, P_ = m.U, m.P
V0, V1, V2, V3 = '#1f0d47', '#41208a', '#6b3cbd', '#a27fe6'              # violet, dark to light
G0, G1, G2 = '#a8761c', '#f2c14e', '#ffe39a'
INK, CHAR = '#1a0f33', '#2a0d18'
E0, E1, E2, E3 = '#a3200f', '#ff5a14', '#ffa62e', '#fff0b4'              # embers, from the last glow to white heat
F0, F1, F2, F3 = '#a3200f', '#ff6a1a', '#ffb43a', '#fff4c4'
GF = 'glow:#ff9a2e'
PAPER, PAPER2 = '#f8e8c6', '#d9b98a'

m.hands(left=24, right=24, spread=.35)

# ================================================================ helpers
arcp = lambda cx, cy, r, a0, a1, n=12, ry=None: [(cx + r * cos(math.radians(a)), cy + (ry or r) * sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
astro = lambda r, n=32, e=2.4: np.array([(r * np.sign(cos(x)) * abs(cos(x)) ** e, r * np.sign(sin(x)) * abs(sin(x)) ** e) for x in np.linspace(0, 2 * pi, n, endpoint=False)])
_flat0 = flat


def flat(*a, **kw):
    g = _flat0(*a, **kw)
    g.sharp = 180
    return g


def gem(p, n, r, col, bone, up=None, tall=1.0, rim=True):
    """A round stone in a rolled gold ring."""
    R = r * U
    n = unit(n)
    up = up if up is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    if rim:
        m.add(ring(R * 1.12, R * .24, 28, 8, sharp=180).scale(1, tall, 1).aim(p + n * R * .06, n, up).paint(G1).use('metal'), bone)
    g = ball((R, R * tall, R * .62), 22, 11).grad(tuple(np.array(rgb(col)) * .35), tuple(mix(col, '#ffffff', .5)), 'y')
    m.add(g.aim(p, n, up).use('bone'), bone)


def line(S, pts, off=.03, r=.009, col=G1, back=False, mirror=False, ends=.25, n=None, mat='metal', bone=None):
    """Fine raised line work on the body or a head cover, thin at both ends. pts in cm as seen from the front."""
    Q = spline(np.array([(x, 0, z) for x, z in pts], float), 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    n = n or int(np.clip(d[-1] * 1.7, 14, 60))
    Q = np.stack([np.interp(np.linspace(0, d[-1], n), d, Q[:, i]) for i in range(3)], 1)
    for sx in ((1, -1) if mirror else (1,)):
        h = [S.spot(sx * x + .017, z + .011, back) for x, _, z in Q]
        h = [x for x in h if x is not None]
        if len(h) < 6:
            print('  a line misses the surface', pts[0]); continue
        P, N, Wt = (np.array([x[i] for x in h]) for i in range(3))
        for _ in range(3):
            P[1:-1] += ((P[:-2] + P[2:]) / 2 - P[1:-1]) * .5; N[1:-1] += ((N[:-2] + N[2:]) / 2 - N[1:-1]) * .7
        k = np.linspace(0, 1, len(P))
        g = cord(P + N * off * U, N, r * U * np.minimum(1, ends + 5 * np.minimum(k, 1 - k)), .8, False, Wt, col, 6, mat)
        m.add(g, bone) if bone else m._put(g, g.cordw)


def cloth_(g):
    """A garment that can be embroidered: its surface, its weights, its nearest points."""
    t = KDTree(len(g.v))
    for i, v in enumerate(g.v):
        t.insert(v, i)
    t.balance()
    return _BVH.FromPolygons([tuple(v) for v in g.v], g.f), {k: np.broadcast_to(v, len(g.v)) for k, v in g.w[1].items()}, t


def stitch(on, a0, z0, pts, r, off=.008, closed=False, col=G1, sides=4, mat='metal', solid=False):
    """Embroidery on hanging cloth: pts (across, up) in heads round the angle a0 at the height z0 (heads above the ground)."""
    P, N, I = [], [], []
    sb, sw, st = on
    r_, t_ = A(sin(a0), -cos(a0), 0), A(cos(a0), sin(a0), 0)
    for x, y in pts:
        o = A(0, P_['hips'][1], (z0 + y) * U) + t_ * x * U
        h_, n_, _, _ = sb.ray_cast(Vector(o + r_ * 2.6 * U), Vector(-r_))
        if h_ is None or (np.array(h_) - o) @ r_ < .15 * U:
            continue
        n_ = np.array(n_); n_ = n_ if n_ @ r_ > 0 else -n_
        P.append(np.array(h_)); N.append(n_); I.append(st.find(h_)[1])
    if len(P) < 5:
        print('  a line misses the cloth', a0, z0); return
    P, N, I = np.array(P), np.array(N), np.array(I)
    for _ in range(3):
        N[1:-1] = (N[:-2] + N[1:-1] + N[2:]) / 3
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    k_ = np.linspace(0, 1, len(P))
    if solid:                                                            # a filled shape: a thin pillow
        c0 = P.mean(0); n0 = unit(N.mean(0)); k = len(P)
        R = [P - N * .004 * U, P + N * off * U, c0 + (P - c0) * .55 + n0 * (off + .012) * U]
        g = _hk._stitch(R, True, 180); J = np.concatenate([np.tile(I, 3), [st.find(c0)[1]] * 2])
        g.paint(col).use(mat)
    else:
        g = cord(P + N * off * U, N, r * U * (1 if closed else np.minimum(1, .35 + 5 * np.minimum(k_, 1 - k_))), .8, closed, None, col, sides, mat)
        J = np.repeat(I, sides)
        J = J if closed else np.concatenate([J, I[[0, -1]]])
    g.w = ('map', {k: v[J] for k, v in sw.items()}, 0)
    m.add(g)


def tendril(cx, cy, R0, tn, fl, coils=1.2, tail=1.5, n=16):
    b_ = np.linspace(0, 2 * pi * coils, n); rr_ = R0 * (.10 + .90 * (b_ / b_[-1]) ** 1.2); an = math.radians(tn) + fl * (b_ - b_[-1])
    P = [(cx + r * cos(w), cy + r * sin(w)) for r, w in zip(rr_, an)]
    e, d, o = np.array(P[-1]), np.array([-sin(an[-1]), cos(an[-1])]) * fl, np.array([cos(an[-1]), sin(an[-1])])
    return P + [tuple(e + d * R0 * k + o * R0 * .4 * k * k) for k in np.linspace(.3, tail, 5)]


def flame(L, R, seg=16, n=13, lean=.10):
    """A calm candle flame standing on the origin: a drop that swells low and ends in a long soft point. L high, R its radius."""
    t = np.linspace(0, 1, n)
    r = R * pchip((0, .10, .30, .55, .80, 1), (.30, .72, 1.0, .72, .28, .0), t)
    rows = [np.array([[lean * L * .3, 0, L]]) if i == n - 1 else np.stack([r[i] * cos(a) + lean * L * .3 * t[i] ** 2, r[i] * sin(a), np.full(seg, L * t[i])], 1) for i in range(n) for a in [np.linspace(0, 2 * pi, seg, endpoint=False)]]
    g = _hk._stitch(rows, True, 180)
    z = np.clip(g.v[:, 2] / L, 0, 1)
    g.col[:, :3] = ramp([(0, F0), (.10, '#c85a50'), (.22, F2), (.42, F3), (.66, F2), (1, F1)], z)
    return g


def raw(rows, close=False):
    return _hk._stitch([np.asarray(r, float) for r in rows], close, 180)


def buckle(w, h, r):
    """A rounded frame with its tongue, looking along +Z, up is +Y."""
    a = np.linspace(0, 2 * pi, 22, endpoint=False)
    sx, sy = np.sign(cos(a)) * np.abs(cos(a)) ** .45 * w / 2, np.sign(sin(a)) * np.abs(sin(a)) ** .45 * h / 2
    f = cord(np.stack([sx, sy, 0 * a], 1), UP, r, .9, True, None, G1, 6)
    t = tube([(-w * .52, 0, r * .4), (0, 0, r * 1.2), (w * .50, 0, r * .8)], [r * .75, r * .62, r * .5], 8, 3, sharp=180).paint(G2).use('metal')
    return [f, t]


def page(w, h, seed=0, bend=.25, lines=5, hot='glow:#ff9a2e', nu=6, nv=8):
    """A burning page round the origin in the XZ plane, its written side towards -Y. The lower edge and one corner are eaten by fire. -> parts"""
    rnd = np.random.default_rng(seed)
    ph = rnd.uniform(0, 6, 3)
    u, v = np.linspace(-1, 1, nu * 2 + 1), np.linspace(0, 1, nv + 1)
    low = lambda x: .16 + .09 * sin(x * 4 + ph[0]) + .07 * sin(x * 9 + ph[1]) + .13 * smoothstep(x * (1 if seed % 2 else -1), .2, 1)   # how far the fire has come
    wv = lambda x, y: bend * h * (.22 * x ** 2 + .10 * sin(y * 4 + ph[2]) - .05)

    def pt(x, q, o=0.0):
        y = low(x) * (1 - q) + q
        return np.stack([x * w / 2, wv(x, y) * np.ones_like(x) + o, (y - .5) * h * np.ones_like(x)], -1)
    G = [np.vstack([pt(u, np.full(len(u), q), -.003 * h - .001), pt(u[::-1], np.full(len(u), q), .003 * h + .001)]) for q in v]
    g = raw(G, True)
    qq = np.concatenate([np.repeat(v, 2 * len(u)), [0, 1]])
    g.col[:, :3] = ramp([(0, E1), (.05, CHAR), (.13, '#8a5a34'), (.28, PAPER2), (.5, PAPER), (1, '#fff3d8')], qq)
    out = [g.use('cloth')]
    P = pt(u, np.zeros(len(u)))
    out.append(cord(P, FRONT, (.013 * h + .002), 1, False, None, E2, 4, hot))
    for i in range(lines):                                               # writing
        y = .92 - i * .11
        x = np.linspace(-.74, .74 - .5 * rnd.random(), 5)
        P = np.stack([x * w / 2, wv(x, np.full(5, y)) - .005 * h - .002, (y - .5) * h + .008 * h * sin(np.arange(5) * 2.4 + i)], -1)
        out.append(cord(P, FRONT, .0085 * h, .5, False, None, V1, 3, 'cloth'))
    for x0, L_ in ((-.62, .20), (-.12, .28), (.55, .22)):    # little flames on the burning edge
        p = pt(np.array([x0]), np.zeros(1))[0]
        out.append(flame(L_ * h * .9, L_ * h * .17, 6, 5, .5 * (1 if seed % 2 else -1)).move(*(p + A(0, -.006, -.02 * h))).use(hot))
    return out


# ================================================================ body: neck, boots, gown under robe
m.shell(lambda c: lo(c.headless, 140.4 - c.z, c.z - 133), .006, INK, None, mat='skin', relax=1)
m.shoes(V0, INK)
for p in m.parts:
    if sum(len(x) - 2 for x in p.f) > 2000:
        p.decimate(700)
an, to = P_['ankle'], P_['toe']
f_ = unit((to - an) * [1, 1, 0])
m.add(tube([to + f_ * .10 * U + UP * .02 * U, to + f_ * .30 * U + UP * .05 * U, to + f_ * .42 * U + UP * .16 * U], [.085 * U, .050 * U, .012 * U], 10, 3, sharp=180).paint(V0).use('skin'), 'foot.L', mirror=True)
b_ = (lambda c: ramp([(0, V0), (.5, V1), (1, V2)], np.where(c.arm > 0, 1 - .8 * c.ar, (c.z - 92) / 44)))
m.shell(lambda c: lo(c.z - 96, 139 - c.z, hi(c.trunk, c.arm) + 2, (.92 - c.fo) * 24 + 30 * (c.arm < -2)), .034, b_, None, mat='cloth', relax=10)
# the bodice: one firm shell with a gold edge, laced in the middle
m.shell(lambda c: lo(c.z - 98.5, 126.5 + .16 * c.ax - 5.0 * np.exp(-(c.ax / 3.2) ** 2) * (c.y < 0) - c.z, c.trunk + 1, 13.2 - c.ax), .064, lambda c: ramp([(0, V0), (1, V1)], (c.z - 98) / 26), G1, mat='bone', relax=14, trim_r=.013)
for i, z in enumerate((103.6, 107.6, 111.6, 115.6)):
    for q in (1, -1):
        line(m, [(q * 2.5, z + 1.6), (0, z), (q * -2.5, z - 1.6)], off=.105, r=.0125, col=G1, ends=.8, n=8)
        p, n, w = m.spot(q * 2.6, z + 1.7)
        m.stick(ball((.026 * U, .026 * U, .016 * U), 12, 7).paint(G2).use('metal'), (p + n * .10 * U, n, w))
# sleeves: a long cuff that opens like a flame, buckled at the wrist
m.shell(lambda c: lo((c.fo - .28) * 24 + 1.6 * sin(np.arctan2(c.y, c.z - 118) * 5), (.90 - c.fo) * 24, c.arm), .066, lambda c: ramp([(0, E1), (.10, CHAR), (.30, V1), (1, V2)], (c.fo - .27) / .55), None, mat='cloth', relax=4,
        lift=lambda c: .15 * smoothstep(c.fo, .84, .30))
m.seam(lambda c: (c.fo - .285) * 24 + 1.6 * sin(np.arctan2(c.y, c.z - 118) * 5), lambda c: c.arm + 1, .215, E2, .013, GF)
m.shell(lambda c: lo((c.fo - .80) * 24, (1.0 - c.fo) * 24, c.arm), .088, lambda c: ramp([(0, INK), (1, V0)], c.fo), G1, mat='skin', relax=3, trim_r=.011)
m.shell(lambda c: lo(c.hand, (c.fo - .94) * 24), .012, lambda c: ramp([(0, E1), (.25, '#4a1c3a'), (.6, V0), (1, V1)], 1.95 - c.fo), None, mat='skin', relax=1)

# ---- robe
NB = 12


def burnt(z0, length, flare, gap, pleats, off, deep, seg, hem, cols, ember, prefix='sk'):
    """A skirt whose hem burns: violet, then charred, then glowing. -> (part, hem points, their weights)"""
    n0 = len(m.parts)
    m.skirt(z0, length, flare, gap=gap, pleats=pleats, col=('#000000', '#ffffff'), inside='#ff0000', off=off, deep=deep, nb=NB, seg=seg, hem=hem, prefix=prefix, trim=None)
    g = m.parts[n0:][0]
    n = next(k for k in range(20, 200) if len(g.v) % k == 0 and len(g.v) // k == 27)
    lum = np.clip(g.col[:, 1], 0, 1) ** .6
    inner = (g.col[:, 0] > .5) & (g.col[:, 1] < .2)
    V = g.v.reshape(27, n, 3)
    zh = np.tile(V[13, :, 2], 27)
    up = (g.v[:, 2] - zh) / U                                            # heads above its own hem
    body_ = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], np.clip(.08 + .62 * lum + .25 * smoothstep(up, 0, 3), 0, 1))
    hot = ramp([(0, E3), (ember * .16, E2), (ember * .36, E1), (ember * .62, E0), (ember * 1.0, CHAR)], up)
    k = smoothstep(up, ember * 1.55, ember * .75)[:, None]
    g.col[:, :3] = body_ * (1 - k) + hot * k
    g.col[inner, :3] = (ramp([(0, E2), (.5, E1), (1.3, E0), (2.4, '#4a1650'), (4, V0)], up))[inner]
    W = {b: np.broadcast_to(w, len(g.v)).reshape(27, n)[13] for b, w in g.w[1].items()}
    return g, V[13].copy(), W, n


tongue = lambda a, s=1.0: .055 * sin(a * 9 + s) + .045 * sin(a * 14 + 2.2 * s) + .025 * sin(a * 23 + s)
gown, gp, gw, gn = burnt(101, 4.22, .78, 0, 8, .045, .045, 72, lambda a: 1.0 + tongue(a, 1.0), (V0, '#331870', V1), .85)
over_, op, ow, on_ = burnt(102, 3.75, 1.42, 1.5, 7, .080, .080, 93, lambda a: .92 + .16 * float(smoothstep(abs(a), .8, 2.7)) + 1.2 * tongue(a, 2.4), (V1, V2, V3), 1.05)


def ownw(W, idx, reps, tail=0):
    J = np.repeat(np.asarray(idx), reps)
    J = np.concatenate([J, [idx[0], idx[-1]]]) if tail else J
    return ('map', {b: w[J] for b, w in W.items()}, 0)


# the glowing edge itself, and tongues of fire that still eat at it
for P, W, n, full, r in ((gp, gw, gn, True, .020), (op, ow, on_, False, .024)):
    N = P - A(0, P[:, 1].mean(), 0); N[:, 2] = .2 * U
    ix = np.arange(n) if not full else np.concatenate([np.arange(n), [0]])
    c = cord(P[ix], N[ix], r * U, 1, False, None, E3, 5, GF)
    c.w = ownw(W, ix, 5, 1)
    m.add(c)
rf = np.random.default_rng(3)
for P, W, n, cnt, s0 in ((op, ow, on_, 19, 1.0), (gp, gw, gn, 11, .8)):
    for i in range(cnt):
        j = int((i + .5) / cnt * n + rf.integers(-2, 3)) % n
        o_ = unit((P[j] - A(0, P[:, 1].mean(), 0)) * [1, 1, 0])
        L_ = U * s0 * rf.uniform(.30, .62)
        g = flame(L_, L_ * .20, 7, 7, .6 * rf.choice([-1, 1])).aim(P[j] - UP * .07 * U + o_ * .035 * U, UP + o_ * .30, o_).use(GF)
        g.w = ('map', {b: np.full(len(g.v), w[j]) for b, w in W.items()}, 0)
        m.add(g)
ovc = cloth_(over_)
for q in (1, -1):                                                        # embroidery: flames climb the front edges, a sun of fire behind
    e_ = [j for j in range(on_)][0 if q > 0 else -1]
    V = over_.v.reshape(27, on_, 3)
    WW = {b: np.broadcast_to(w, len(over_.v)).reshape(27, on_) for b, w in over_.w[1].items()}
    for k_, r in ((1, .013), (5, .008)):
        j = k_ if q > 0 else on_ - 1 - k_
        c = cord(V[:11, j] + A(0, -.012, .0) * U, A(q * .3, -1, .2), r * U, .9, False, None, G1, 6)
        c.w = ('map', {b: np.concatenate([np.repeat(w[:11, j], 6), [w[0, j], w[10, j]]]) for b, w in WW.items()}, 0)
        m.add(c)
    for z, s_ in ((2.55, .16), (3.25, .125), (3.85, .095)):
        stitch(ovc, q * 1.12, z, tendril(0, 0, s_, 90, -q, tail=2.1), .012)
    for z in (2.15, 2.75):
        stitch(ovc, q * 1.75, z, tendril(0, 0, .13, 90, -q, tail=2.0), .010)
stitch(ovc, pi, 2.75, arcp(0, 0, .30, 0, 356, 28), .015)
o = np.array([(0, .19), (.055, .06), (.085, -.03), (.055, -.13), (0, -.17), (-.055, -.13), (-.085, -.03), (-.045, .05)])
stitch(ovc, pi, 2.75, spline(np.vstack([o, o[:1]]), 3)[:-1], .01, off=.014, solid=True, col=G2)
for i in range(12):
    a = 2 * pi * i / 12
    r1 = .56 if i % 2 == 0 else .45
    stitch(ovc, pi, 2.75, [((.35 + (r1 - .35) * t) * cos(a) - .03 * sin(a) * sin(t * 6), (.35 + (r1 - .35) * t) * sin(a) + .03 * cos(a) * sin(t * 6)) for t in np.linspace(0, 1, 6)], .012)
# ---- belt: broad, three buckles; on it an ink bottle, a quill, keys
m.belt(101.6, .24, .085, INK, tilt=0, thick=.034, trim=None)
for e in (-.105, .105):
    a = np.linspace(0, 2 * pi, 37)
    P = m.torso(a, 101.6 + e * U / m.S * 100, .122 * U)
    m.add(cord(P, np.stack([sin(a), -cos(a), 0 * a], 1), .012 * U, 1, False, None, G1, 6), 'hips')
for a_ in (0, .62, -.62):
    o = m.torso(np.array([a_]), 101.6, np.array([.155 * U]))[0]
    d = A(sin(a_), -cos(a_), 0)
    for g in buckle(.25 * U if a_ == 0 else .17 * U, .27 * U if a_ == 0 else .20 * U, .024 * U):
        m.add(g.aim(o, d, UP), 'hips')
o = m.torso(np.zeros(1), 101.6, np.array([.150 * U]))[0]
m.add(ball((.060 * U, .075 * U, .035 * U), 18, 10).aim(o - FRONT * -.0, FRONT, UP).grad(E0, E3, 'z').use(GF), 'hips')
hp = m.torso(np.array([1.25]), 100.2, np.array([.20 * U]))[0]
sd = unit(A(sin(1.25), -cos(1.25), 0) * .42 - UP)
m.bone('ink', hp, hp + sd * .4 * U, 'hips')
m.soft.append(dict(bones=['ink'], w=.35, gain=.8, amp=3.0, phase=.7, most=28))
m.add(tube([hp, hp + sd * .10 * U], .010 * U, 8, 1, sharp=180).paint(G1).use('metal'), 'ink')
m.add(lathe([(0, 0), (.035 * U, 0), (.040 * U, -.045 * U), (.032 * U, -.055 * U), (.085 * U, -.10 * U), (.105 * U, -.18 * U), (.098 * U, -.26 * U), (0, -.28 * U)], 22, 3, 180).aim(hp + sd * .09 * U, -sd, FRONT).grad(E1, '#4a1650', 'z').use('bone'), 'ink')
m.add(ring(.040 * U, .012 * U, 14, 5, sharp=180).aim(hp + sd * .125 * U, -sd).paint(G1).use('metal'), 'ink')
q0 = hp + sd * .12 * U                                                   # the quill stands in it
g = petal(q0, unit(A(.55, .15, 1)), A(.2, -1, 0), .50 * U, .13 * U, 18, bud(10, .7, .3, .55), .010 * U, 0, 10, 0, .01 * U)
g.col[:, :3] = ramp([(0, V3), (.7, '#efe4ff'), (1, E2)], g.t)
m.add(g.use('cloth').surface('feather', .3), 'ink')
kp = m.torso(np.array([-1.15]), 100.2, np.array([.20 * U]))[0]
sd2 = unit(A(sin(-1.15), -cos(-1.15), 0) * .42 - UP)
m.bone('keys', kp, kp + sd2 * .4 * U, 'hips')
m.soft.append(dict(bones=['keys'], w=.4, gain=.9, amp=3.4, phase=2.0, most=30))
m.add(ring(.075 * U, .012 * U, 20, 6, sharp=180).aim(kp + sd2 * .07 * U, A(-1, -.4, 0)).paint(G1).use('metal'), 'keys')
for i, t in enumerate((-.28, .0, .30)):
    d = unit(sd2 + A(0, -1, 0) * t * .8)
    o = kp + sd2 * .13 * U
    L_ = (.26 + .05 * (i == 1)) * U
    m.add(tube([o, o + d * L_], .012 * U, 7, 1, sharp=180).paint(G2 if i == 1 else G1).use('metal'), 'keys')
    m.add(ring(.030 * U, .010 * U, 12, 5, sharp=180).aim(o + d * .02 * U, A(-1, -.3, 0)).paint(G1).use('metal'), 'keys')
    w_ = unit(np.cross(d, A(-1, -.3, 0)))
    for k_ in (.80, .95):
        m.add(tube([o + d * L_ * k_, o + d * L_ * k_ + w_ * .055 * U], .011 * U, 6, 1, sharp=180).paint(G1).use('metal'), 'keys')

# ---- the shoulders: two rows of cloth leaves with burning tips, a high soft collar
sh_ = P_['shoulder']
for row, (n, r0, z, L, W, el, off_) in enumerate(((13, .60, 133.4, .98, .56, -.95, 0.0), (11, .46, 136.6, .74, .50, -.62, .0))):
    for i in range(n):
        a = 2 * pi * (i + .5 * (row % 2)) / n
        d0 = A(sin(a), -cos(a), 0)
        k = abs(sin(a))
        o = A(0, P_['neck'][1], m.M(A(0, 0, z / 100))[2]) + d0 * [1.15, .80, 0] * r0 * U * (.80 + .25 * k) + UP * .02 * U * k
        d = unit(d0 * [1.25, 1, 0] + UP * (el - .15 * (1 - k)))
        nr = unit(d0 * .5 + UP)
        g = petal(o - d * .10 * U, d, nr, (L + .12 * k) * (1 - .30 * max(cos(a), 0) ** 2) * U, W * U, 40, bud(11, .75, .70, .42), .022 * U, -.20, 10)
        g.col[:, :3] = ramp([(0, V1), (.45, V2), (.72, V1), (.83, CHAR), (.92, E0), (.97, E1), (1, E3)], g.t)
        kk = (len(g.v) - 2) // 10
        G = g.v[:kk * 10].reshape(kk, 10, 3)
        bn = 'chest' if k < .62 else ('upper.L' if sin(a) > 0 else 'upper.R')
        kw = dict(bones=['chest', bn], power=2) if bn != 'chest' else dict(bone='chest')
        m.add(g.use('cloth'), **kw)
        s_ = kk - 6                                                      # gold up to where the fire has come, then embers
        for a_, b_, col, mt, rr in ((1, s_ + 1, G1, 'metal', .010),):
            for j in (0, 5):
                m.add(cord(G[a_:b_, j], nr, rr * U, 1, False, None, col, 4, mt), **kw)
        E = np.vstack([G[s_:-1, 0], G[-1:].mean(1), G[s_:-1, 5][::-1]])
        m.add(cord(E, nr, .013 * U, 1, False, None, E3, 4, GF), **kw)
CA = np.linspace(0, 2 * pi, 49)[:-1]
zc_ = lambda z: m.M(A(0, 0, z / 100))[2]


def collar(a, k, o=0.0):
    b = .5 - .5 * cos(a)
    r = (.32 + (.10 + .22 * b) * k ** 1.2) * U + o
    return np.stack([sin(a) * r * 1.10, P_['neck'][1] - cos(a) * r, zc_(137.6) + (.20 + .50 * b) * U * k], -1)


ks = np.linspace(0, 1, 6)
g = raw([collar(CA, k, .018 * U) for k in ks] + [collar(CA, 1.03, 0)] + [collar(CA, k, -.018 * U) for k in ks[::-1]])
kk = np.repeat(np.concatenate([ks, [1], ks[::-1]]), 48)
g.col[:, :3] = ramp([(0, V0), (1, V2)], kk)
g.w = ('map', {'chest': 1 - .5 * kk, 'neck': .5 * kk}, 0)
m.add(g.use('cloth'))
c = cord(collar(np.append(CA, 0), 1.03, 0), np.stack([np.append(sin(CA), 0), np.append(-cos(CA), -1), np.full(49, .4)], 1), .015 * U, 1, False, None, G1, 6)
c.w = ('map', {'chest': np.full(len(c.v), .5), 'neck': np.full(len(c.v), .5)}, 0)
m.add(c)

# ================================================================ head: darkness, two eyes, a veil of smoke
HC = m.HC
g = rings([m.skull(np.linspace(-pi, pi, 30, endpoint=False), e, .004 * U) for e in np.linspace(-1.35, 1.35, 15)], True)
m.add(g.paint('#0b0514').use('cloth').surface('smooth', 0, 0), 'head')
for q, n in ((1, '.L'), (-1, '.R')):
    x, z, w, h, SL = .178, -.045, .118, .046, .40
    f = lambda a, b: m.on_face(a / U, b / U)
    c = m.on_face(q * x, z)
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 18, endpoint=False)
    ex, e_ = cos(t) * w, np.where(sin(t) > 0, .62, 1.0) * sin(t) * h * (1 - .45 * cos(t))
    for k, cc, l in ((1.0, E1, .020), (.78, E2, .030), (.38, '#fff6d0', .040)):
        o = np.stack([(q * (x + ex * k)), z + e_ * k + SL * ex * k], 1) * U
        g = onto(flat(o, .006 * U, .004 * U), f, l * U); g.sharp = 180
        m.add(g.paint(cc).use('glow:#ff8a1e' if k > .5 else 'glow:#ffffff'), 'eye' + n)
for n_ in ('mouth', 'shout'):
    m.bone(n_, m.on_face(0, -.3), m.on_face(0, -.3) + A(0, 0, .08 * U), 'head')
VT = m.skull(0., -.62) + A(0, -.05, 0) * U
m.bone('veil1', VT, VT + A(.55, -.10, -.32) * U, 'head'); m.bone('veil2', VT + A(.55, -.10, -.32) * U, VT + A(1.45, .10, -.10) * U, 'veil1')
m.soft.append(dict(bones=['veil1', 'veil2'], w=.34, gain=.9, amp=5.0, phase=.4, axis=(0, 1, 0), most=30))
SM = ('#2c1f4a', '#5c4a88', '#9a88c6', '#dccff5')                        # smoke
rv = np.random.default_rng(8)
for lay, (n, off_, ln, W) in enumerate(((6, .050, 1.45, .42), (5, .085, 1.15, .34), (4, .115, .80, .26))):
    for i in range(n):
        x = (i - (n - 1) / 2) / ((n - 1) / 2)
        az = x * (1.30 - .22 * lay)
        el = np.linspace(-.30 - .03 * lay + .10 * abs(x), -1.02, 7)
        P1 = m.skull(np.full(7, az), el, (off_ + .02) * U)
        e = P1[-1]; r_ = unit(A(sin(az), -cos(az) * .9, 0))
        L_ = ln * rv.uniform(.85, 1.15)
        t = np.linspace(0, 1, 11)[1:]
        up_ = .16 * (1 - lay * .4) * sin(i * 2.4 + lay)                     # it does not hang: it drifts off over her left shoulder, and curls
        z_ = -.42 * sin(pi * np.minimum(t * .62, .5)) * (1 - .15 * lay) + (.34 + up_) * t ** 2.2 + .07 * sin(t * 8 + i * 1.7) * t
        x_ = (L_ * 1.12 + .30 * (1 - x) * .5) * t ** 1.35
        y_ = -.30 * sin(pi * t ** .7) * (.5 + .5 * abs(cos(az))) + .42 * t ** 2 + .05 * sin(t * 7 + i)
        P2 = e + np.stack([x_, y_, z_], 1) * U
        P = np.vstack([P1, P2])
        tt = np.linspace(0, 1, len(P))
        w = W / 2 * U * pchip((0, .2, .5, .8, 1), (.80, 1.0, .82, .40, .04), tt)
        nn = np.vstack([P1 - HC, np.outer(1 - t, r_) + np.outer(t, A(.1, -1, .35))])
        g = sweep(P, nn, w, np.minimum(.022 * U, w * .5), -.18, 9, .012 * U * np.minimum(1, w / (.05 * U)))
        g.col[:, :3] = ramp([(0, SM[0]), (.35, SM[1]), (.75, SM[2]), (1, SM[3])], np.clip(g.t * .95 + .10 * lay - .16 * np.abs(g.u), 0, 1))
        u, u2 = smoothstep(g.t, .30, .52), smoothstep(g.t, .56, .82)
        g.w = ('map', {'head': 1 - u, 'veil1': u * (1 - u2), 'veil2': u * u2}, 0)
        m.add(g.use('glow:#a893d8'))                                         # smoke lit by her own fire: it keeps its colour in the shadow of the hat

# ---- hair of fire: two braids over the breast, tongues at the temples
FIRE = ('#8f1c04', '#ff6410', '#ffd65e')
for q in (1, -1):
    n_ = 'L' if q > 0 else 'R'
    o = HC + A(q * .36, .02, -.14) * U
    p = np.array([o, o + A(q * .11, -.34 - .10 * (q > 0), -.40) * U, o + A(q * .13, -.74 - .12 * (q > 0), -.92) * U, o + A(q * .13, -.90 - .04 * (q > 0), -1.60) * U, o + A(q * .24, -.86, -2.30) * U, o + A(q * .36, -.92, -2.95) * U])
    fine = spline(p, 8)
    C_ = m.chain('br' + n_, [fine[0], fine[10], fine[20], fine[30], fine[-1]], 'head')
    m.soft.append(dict(bones=C_, w=.40, gain=.9, amp=2.4, phase=q + 1, most=34))
    for g in braid(p, A(0, -1, .1), .165 * U, FIRE, 5 + q, 4, 2, 0):
        z = np.clip((o[2] - g.v[:, 2]) / (3.0 * U), 0, 1)
        g.col[:, :3] = g.col[:, :3] * (1 - .16 * (1 - z)[:, None]) + rgb('#ffd04a') * .16 * (1 - z)[:, None]
        m._hang(g.use(GF), C_, p)
    for t, r in ((.0, .15), (.50, .125), (.985, .105)):                    # gold rings that hold it
        i = int(t * (len(fine) - 2)); d = unit(fine[i + 1] - fine[i])
        g = lathe([(r * .80 * U, -.05 * U), (r * U, -.045 * U), (r * 1.12 * U, 0), (r * U, .045 * U), (r * .80 * U, .05 * U), (r * .7 * U, 0), (r * .80 * U, -.05 * U)], 20, 1, 180).aim(fine[i], d).paint(G1).use('metal')
        m._hang(g, C_, p)
    e = fine[-1]; d = unit(fine[-1] - fine[-3])
    for i, (tl, L_, R_) in enumerate(((0, .75, .105), (28, .50, .07), (-30, .56, .07))):
        dd = unit(d + A(math.tan(math.radians(tl)), 0, 0))
        g = flame(L_ * U, R_ * U, 10, 9, .25 * (1 if i % 2 else -1)).aim(e - d * .05 * U, dd, FRONT)
        m.add(g.use(GF), C_[-1])
    for i, (az, L_) in enumerate(((1.15, .62), (1.55, .78), (2.0, .9), (2.5, 1.0), (3.0, 1.05))):            # loose fire under the brim
        o2 = m.skull(q * az, .05, .02 * U)
        r_ = unit(A(q * sin(az), -cos(az), 0))
        P = np.array([o2, o2 + r_ * .10 * U - UP * .25 * U, o2 + r_ * .16 * U - UP * L_ * .6 * U, o2 + r_ * (.30 + .05 * i) * U - UP * L_ * U])
        P = spline(P, 3); tt = np.linspace(0, 1, len(P))
        w = .12 * U * pchip((0, .3, .8, 1), (.7, 1, .4, .04), tt)
        g = sweep(P, r_, w, np.minimum(.04 * U, w * .6), 0, 8)
        g.col[:, :3] = ramp([(0, E3), (.4, F2), (.8, F1), (1, E0)], np.clip(g.t + .25 * np.abs(g.u) - .1, 0, 1))
        m.add(g.use(GF), 'head')

# ================================================================ the hat
HO = HC + A(0, .03, .17) * U                                             # where the brim meets the head
tilt = quat((-7, 7, 0))
HT = lambda v: np.array([list(tilt @ Vector(x)) for x in np.atleast_2d(v)]) + HO
path = np.array([(0, .0, .0), (0, .02, .32), (.01, .07, .72), (.05, .20, 1.10), (.17, .43, 1.40), (.40, .66, 1.52), (.66, .78, 1.38)]) * U
hf = spline(path, 5)
hr = pchip(np.linspace(0, 1, 7), np.array([.60, .50, .375, .27, .175, .10, .035]) * U, np.linspace(0, 1, len(hf)))
m.bone('hat1', HT(hf[10])[0], HT(hf[19])[0], 'head'); m.bone('hat2', HT(hf[19])[0], HT(hf[-1])[0], 'hat1')
m.soft.append(dict(bones=['hat1', 'hat2'], w=.42, gain=.7, amp=1.6, phase=1.1, most=20))
T, S, N = frame_along(hf, A(1, 0, 0))
aa = np.linspace(0, 2 * pi, 34, endpoint=False)
rows, tt = [], np.linspace(0, 1, len(hf))
for i in range(len(hf)):                                                 # folds run round it where it bends
    fold = .055 * sin(tt[i] * 34 + 1.2 * cos(aa - .6)) * float(smoothstep(tt[i], .22, .5)) * float(smoothstep(1.02, tt[i], .8) if False else 1 - smoothstep(tt[i], .85, 1))
    rr = hr[i] * (1 + fold + .02 * sin(aa * 3 + tt[i] * 5))
    rows.append(HT(hf[i] + np.outer(rr * cos(aa), S[i]) + np.outer(rr * sin(aa), N[i])))
g = raw(rows, True)
ti = np.concatenate([np.repeat(tt, 34), [0, 1]]); al = np.concatenate([np.tile(aa, len(hf)), [0, 0]])
g.col[:, :3] = ramp([(0, V0), (.5, V1), (1, V2)], np.clip(.30 + .55 * ti + .28 * sin(ti * 34 + 1.2 * cos(al - .6)) * smoothstep(ti, .2, .5), 0, 1))
u, u2 = smoothstep(ti, .34, .62), smoothstep(ti, .62, .85)
hatw = lambda t: ('map', {'head': 1 - smoothstep(t, .34, .62), 'hat1': smoothstep(t, .34, .62) * (1 - smoothstep(t, .62, .85)), 'hat2': smoothstep(t, .34, .62) * smoothstep(t, .62, .85)}, 0)
g.w = hatw(ti)
m.add(g.use('cloth'))


def hatring(t, k=1.0, n=35):
    """A closed run of points round the hat at the height t."""
    i = t * (len(hf) - 1)
    c, s_, n_ = (np.array([np.interp(i, np.arange(len(hf)), M[:, j]) for j in range(3)]) for M in (hf, S, N))
    a = np.linspace(0, 2 * pi, n) + math.atan2(unit(n_)[1], unit(s_)[1])
    r = np.interp(i, np.arange(len(hf)), hr) * k
    P = np.outer(cos(a), unit(s_)) + np.outer(sin(a), unit(n_))
    return HT(c + P * r), np.array([list(tilt @ Vector(x)) for x in P])


for t0, t1, col, k in ((.035, .155, INK, 1.045), (.36, .425, '#3a1220', 1.085), (.565, .615, INK, 1.10)):          # three straps with buckles
    R1 = [hatring(t, kk_)[0][:-1] for t, kk_ in ((t0, k - .05), (t0, k), ((t0 + t1) / 2, k + .025), (t1, k), (t1, k - .05))]
    g = raw(R1).paint(col)
    g.w = hatw(np.repeat([t0, t0, (t0 + t1) / 2, t1, t1], 34)); m.add(g.use('skin'))
    for t in (t0, t1):
        P, NN = hatring(t, k + .012)
        c = cord(P, NN, .012 * U, 1, False, None, G1, 6); c.w = hatw(np.full(len(c.v), t)); m.add(c)
    P, NN = hatring((t0 + t1) / 2, k + .05, 73)
    fr = NN @ A(.30, -1, 0)
    j = int(np.argmax(fr))
    up_ = hatring(t1, 1)[0].mean(0) - hatring(t0, 1)[0].mean(0)
    h_ = np.linalg.norm(up_)
    for g in buckle(h_ * 1.35, h_ * 1.45, .024 * U * (1 if t0 < .1 else .8)):
        g = g.aim(P[j] + NN[j] * .012 * U, NN[j], up_); g.w = hatw(np.full(len(g.v), (t0 + t1) / 2)); m.add(g)


def brim(R, a, k, lay, o=0.0):
    """The brim: k 0 at the head .. 1 at the edge; it swings up over the eyes and hangs behind."""
    a, k = np.broadcast_arrays(np.asarray(a, float), np.asarray(k, float))
    e = 1 + .035 * sin(a * 5 + lay * 2) + .030 * sin(a * 8 + 1 + lay) + .018 * sin(a * 13 + lay * 3)
    r = (.50 + (R * e - .50) * k) * U
    kr = (r / U - .50) / 1.12                                            # the layers follow one surface, each a little higher
    z = (.10 * np.exp(-(adiff(a, 0) / .9) ** 2) * kr ** 1.5 - .30 * kr ** 2.2 * (.5 - .5 * cos(a)) + .085 * kr ** 1.6 * sin(a * 3 + .6) - .06 * kr + lay * (.050 + .045 * kr * (1 + .6 * sin(a * 4 + lay * 2)))) * U + o
    return HT(np.stack([sin(a) * r, -cos(a) * r * 1.02, z], -1).reshape(-1, 3)).reshape(np.shape(a) + (3,))


adiff = lambda a, b: (a - b + pi) % (2 * pi) - pi
ab = np.linspace(0, 2 * pi, 69)[:-1]
for lay, (R, c0, c1, c2) in enumerate(((1.62, V0, V1, V1), (1.36, V1, V2, V2), (1.08, V2, V3, V3))):
    kk_ = np.array([0, .3, .55, .75, .87, .95, 1.0]); nk = len(kk_)
    rows = [brim(R, ab, k, lay, .016 * U) for k in kk_] + [brim(R, ab, 1.012, lay, 0)] + [brim(R, ab, k, lay, -.016 * U) for k in kk_[::-2]]
    g = raw(rows)
    kq = np.repeat(np.concatenate([kk_, [1], kk_[::-2]]), 68); top = np.arange(len(g.v)) < (nk + 1) * 68
    aq = np.tile(ab, len(g.v) // 68)
    f_ = .10 * sin(aq * 24) * smoothstep(kq, .25, .9)
    g.col[:, :3] = np.where(top[:, None], ramp([(0, c0), (.55, c1), (.86, c2), (.93, CHAR if lay == 0 else c2), (1, E1 if lay == 0 else c2)], np.clip(kq + f_ * (kq < .9), 0, 1)), ramp([(0, '#5a2450'), (.7, V0), (1, V1)], kq))
    m.add(g.use('cloth'), 'head')
    a2 = np.linspace(pi, 3 * pi, 69)                                     # the seam of every cord lies behind
    up_ = np.array(list(tilt @ Vector((0, 0, 1))))
    m.add(cord(brim(R, a2, 1.012, lay), up_, (.020 if lay == 0 else .015) * U, 1, False, None, E2 if lay == 0 else G1, 6, GF if lay == 0 else 'metal'), 'head')
    if lay:                                                              # stitching inside the edge
        m.add(cord(brim(R, a2, .90, lay, .022 * U), up_, .0070 * U, .8, False, None, G1, 5), 'head')
for i in range(9):                                                       # small flames that live on the brim, thicker behind
    a = 1.1 + (2 * pi - 2.2) * i / 8
    p = brim(1.62, np.array([a]), np.array([1.0]), 0)[0]
    L_ = U * (.26 + .12 * (i % 3 == 1))
    m.add(flame(L_, L_ * .22, 8, 8, .4 * (1 if i % 2 else -1)).aim(p - UP * .02 * U, UP + A(sin(a), -cos(a), 0) * .15, FRONT).use(GF), 'head')
for i in range(8):                                                       # stars of gold on the middle cloth
    a = 2 * pi * (i + .5) / 8
    p = brim(1.38, np.array([a]), np.array([.93]), 1, .020 * U)[0]
    m.add(ball((.024 * U, .024 * U, .014 * U), 10, 6).aim(p, UP).paint(G2).use('metal'), 'head')
# a small lantern on the tip
tp = HT(hf[-1])[0]
m.bone('lamp', tp, tp - UP * .5 * U, 'hat2')
m.soft.append(dict(bones=['lamp'], w=.45, gain=1.1, amp=4.5, phase=2.4, most=40))
for i in range(4):
    m.add(ring(.026 * U, .009 * U, 10, 5, sharp=180).scale(1, 1.4, 1).aim(tp - UP * (.03 + .058 * i) * U, (1, 0, 0) if i % 2 else (0, 1, 0), UP).paint(G1).use('metal'), 'lamp')
lc = tp - UP * .42 * U
m.add(lathe([(0, .17 * U), (.03 * U, .155 * U), (.075 * U, .11 * U), (.10 * U, .095 * U), (.095 * U, .08 * U), (0, .08 * U)], 14, 1, 180).move(*lc).paint(G1).use('metal'), 'lamp')
m.add(lathe([(0, -.08 * U), (.085 * U, -.08 * U), (.095 * U, -.10 * U), (.07 * U, -.125 * U), (0, -.135 * U)], 14, 1, 180).move(*lc).paint(G1).use('metal'), 'lamp')
for i in range(4):
    a = 2 * pi * i / 4
    m.add(tube([lc + A(.082 * cos(a), .082 * sin(a), .085) * U, lc + A(.098 * cos(a), .098 * sin(a), 0) * U, lc + A(.082 * cos(a), .082 * sin(a), -.085) * U], .0085 * U, 6, 3, sharp=180).paint(G1).use('metal'), 'lamp')
m.add(flame(.15 * U, .045 * U, 10, 8, 0).move(*(lc - UP * .075 * U)).use(GF), 'lamp')

# ================================================================ the ring that circles her: a gold chain, the burning book, the pages it has lost
OC, OR = A(0, -.02, 1.02), .86
m.bone('orb', OC, OC + UP * .3, 'root')
NL = 36
for i in range(NL):
    a = 2 * pi * i / NL
    if abs(adiff(a, 0)) < .20:                                           # here hangs the book
        continue
    d, r_ = A(cos(a), sin(a), 0), A(-sin(a), cos(a), 0)
    g = ring(.027, .0072, 10, 4, sharp=180).scale(1, 2.8, 1).aim(OC + d * OR, d if i % 2 else UP, r_)
    m.add(g.paint(G1 if i % 2 else G2).use('metal'), 'orb')
BKC = OC + A(OR, 0, 0)
m.bone('book', BKC, BKC + UP * .2, 'orb')
BW, BH_, OPA = .235, .34, math.radians(24)                               # half open, spine towards her, the pages look outwards
for q in (1, -1):
    d = unit(A(sin(OPA), q * cos(OPA), 0)); n = unit(A(cos(OPA), -q * sin(OPA), 0))           # along the cover, out of the pages
    cv = lambda s, z, h: BKC + np.outer(s, d) + np.outer(z, UP) + np.outer(h, n)
    o = np.array([(0, -1), (1, -1), (1.06, -.94), (1.06, .94), (1, 1), (0, 1)])
    rows = [cv(o[:, 0] * BW * k, o[:, 1] * BH_ / 2 * k_, np.full(6, h)) for k, k_, h in ((.9, .9, -.016), (1.04, 1.06, -.013), (1.06, 1.08, -.006), (1.04, 1.06, .001), (.9, .9, .002))]
    m.add(raw(rows, True).paint(V1).use('bone'), 'book')
    sx = np.linspace(0, 1, 9)                                            # the block of pages, arched
    arch = .036 * np.sqrt(np.maximum(1 - (sx * 1.0) ** 4, .02)) + .008
    G = [np.vstack([cv(sx * BW, np.full(9, z), arch), cv(sx[::-1] * BW, np.full(9, z), np.full(9, .002))]) for z in np.linspace(-.5, .5, 7) * BH_]
    g = raw(G, True)
    zz = (g.v[:, 2] - BKC[2]) / BH_ + .5
    g.col[:, :3] = ramp([(0, PAPER2), (.2, PAPER), (.72, PAPER), (.86, '#8a5a34'), (.95, CHAR), (1, E1)], zz)
    m.add(g.use('cloth'), 'book')
    for i in range(5):
        y = np.linspace(.16, .86 - .12 * (i % 2), 7)
        m.add(cord(cv(y * BW, np.full(7, (.24 - i * .13) * BH_), np.interp(y, sx, arch) + .003), n, .0036, .5, False, None, V1, 4, 'cloth'), 'book')
    y = np.linspace(.02, .98, 9)
    m.add(cord(cv(y * BW, np.full(9, .5 * BH_), np.interp(y, sx, arch)), UP, .0060, 1, False, None, E2, 6, GF), 'book')
    for i, (s_, L_) in enumerate(((.16, .15), (.42, .20), (.68, .16), (.92, .12))):
        m.add(flame(L_, L_ * .20, 9, 8, .35 * q * (1 if i % 2 else -1)).move(*cv(np.array([s_ * BW]), np.array([.49 * BH_]), np.array([.022]))[0]).use(GF), 'book')
    for z in (-1, 1):                                                    # corners and a boss of gold on the cover
        c = cv(np.array([.93 * BW]), np.array([z * .46 * BH_]), np.array([-.018]))[0]
        m.add(ball((.030, .030, .010), 12, 6).aim(c, -n, UP).paint(G1).use('metal'), 'book')
    c = cv(np.array([.50 * BW]), np.array([0]), np.array([-.017]))[0]
    m.add(ring(.052, .0065, 22, 6, sharp=180).aim(c, -n).paint(G1).use('metal'), 'book')
    m.add(ball((.026, .034, .014), 14, 8).aim(c, -n, UP).paint(E1).use('bone'), 'book')
m.add(tube([BKC + A(-.012, 0, -BH_ * .54), BKC + A(-.020, 0, 0), BKC + A(-.012, 0, BH_ * .54)], .020, 12, 4, sharp=180).paint(V0).use('bone'), 'book')
for z in (-.34, 0, .34):
    m.add(ring(.024, .006, 14, 5, sharp=180).move(*(BKC + A(-.016, 0, z * BH_))).paint(G1).use('metal'), 'book')
for q in (1, -1):                                                        # its clasps to the chain
    a = q * .20
    m.add(tube([OC + A(OR * cos(a), OR * sin(a), 0), OC + A(OR * cos(a * .7) - .01, OR * sin(a * .7), .01), BKC + A(-.03, q * .03, 0)], .0075, 7, 4, sharp=180).paint(G1).use('metal'), 'orb')
PG = []
for i in range(6):                                                       # the pages follow
    a = .80 + (2 * pi - 1.45) * i / 5.6
    d = A(cos(a), sin(a), 0)
    c = OC + d * (OR + .015) + UP * (.05 * sin(i * 2.1))
    b = m.bone(f'pg{i}', c, c + UP * .15, 'orb')
    ax_ = unit(UP + d * .25 * (-1) ** i + A(-sin(a), cos(a), 0) * .35 * sin(i * 1.7))
    for g in page(.17, .25, i, .30, 4, GF, 4, 6):
        m.add(g.aim(c + UP * .02, ax_, d), b)
    PG.append((b, a))


# ---- a flame she carries in the right hand
gp_ = m.grip[-1][0]
m.bone('hf', gp_, gp_ + UP * .1, 'root')
m.add(flame(.25, .058, 14, 12, .3).move(*gp_).use(GF), 'hf')

# ================================================================ effects
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


WHT, YEL, ORA, RED, VIO = '#ffffff', '#ffe08a', '#ff9a34', '#e0482c', '#8a4dff'


def fxflame(L, R, al=1.0, seg=12, n=11, cols=None, lean=.10):
    g = flame(L, R, seg, n, lean)
    z = np.clip(g.v[:, 2] / L, 0, 1)
    if cols:
        g.col[:, :3] = ramp(cols, z)
    g.col[:, 3] = al
    return g.use('fx')


END = A(0, -5.9, 1.35)
EMB = []
for i in range(7):                                                       # embers that always rise from the hem
    EMB.append(fxb(f'fx_e{i}', (0, 0, 1)))
    m.add(fxflame(.085, .020, .95, 7, 7, [(0, ORA), (.4, YEL), (1, RED)]).move(0, 0, 1), EMB[-1])
# the page she tears out: two halves with a hinge between them
SHW, SHH = .34, .48
for q, n in ((1, 'fx_shL'), (-1, 'fx_shR')):
    fxb(n, (0, 0, 1))
    u, v = np.linspace(0, 1, 6), np.linspace(-.5, .5, 8)
    pt = lambda x, y, o: np.stack([q * x * SHW / 2, o - .02 * sin(x * pi) + 0 * y, 1 + y * SHH + 0 * x], -1)
    g = raw([np.vstack([pt(u, np.full(6, y), -.0015), pt(u[::-1], np.full(6, y), .0015)]) for y in v], True)
    yy = (g.v[:, 2] - 1) / SHH + .5; xx = np.abs(g.v[:, 0]) / SHW * 2
    e_ = np.minimum(np.minimum(yy, 1 - yy) * 1.4, 1 - xx)
    g.col[:, :3] = ramp([(0, E2), (.05, E1), (.10, CHAR), (.18, PAPER2), (.36, PAPER), (1, '#fff3d8')], e_)
    m.add(g.use('cloth'), n)
    for k in range(5):
        x = np.linspace(.10, .74 - .1 * (k % 2), 5)
        m.add(cord(pt(x, np.full(5, .28 - .13 * k), -.006), FRONT, .0042, .5, False, None, V1, 4, 'cloth'), n)
    for x0, y0 in ((.5, .5), (1.0, .2), (1.0, -.3), (.45, -.5)):
        m.add(fxflame(.13, .026, .95, 7, 7).move(*(pt(np.array([x0]), np.array([y0]), 0)[0] - UP * .015)), n)
# the bird: folded paper, on fire at every edge
fxb('fx_bird', (0, 0, 1)); O1 = A(0, 0, 1)
g = sweep(O1 + np.array([(0, -.36, .10), (0, -.27, .105), (0, -.17, .05), (0, -.02, .0), (0, .16, .0), (0, .30, .02)]), UP, np.array([.004, .030, .040, .075, .055, .012]), np.array([.004, .032, .042, .062, .040, .008]), 0, 14)
g.col[:, :3] = ramp([(0, E2), (.12, PAPER), (.7, PAPER), (.9, E1), (1, E3)], g.t)
g.tint('#c98f52', smoothstep(-(g.v[:, 2] - 1), -.02, .05) * .6)
m.add(g.use('fx'), 'fx_bird')
m.add(tube(O1 + np.array([(0, -.33, .105), (0, -.41, .095), (0, -.46, .06)]), [.022, .015, .002], 10, 3, sharp=180).paint(E1).use('bone'), 'fx_bird')
for q in (1, -1):
    m.add(ball((.006, .012, .007), 8, 5).move(*(O1 + A(q * .029, -.29, .118))).paint('#ffffff', alpha=1).use('fx'), 'fx_bird')
    for k in range(3):                                                   # crest
        if q > 0:
            m.add(fxflame(.15 - .025 * k, .022, .95, 8, 7, lean=.0).rot(-52 - 16 * k, 0, 0).move(*(O1 + A(0, -.28 + .05 * k, .125 - .012 * k))), 'fx_bird')


def feather_(o, d, n_, L, W, bone, bend=12):
    """A strip of folded paper that burns away at its tip."""
    g = petal(o, d, n_, L, W, bend, bud(9, .6, .45, .45), .006, -.10, 8, 0, .006)
    g.col[:, :3] = ramp([(0, '#e9cf9c'), (.12, PAPER), (.58, '#fff1cf'), (.70, '#d99a50'), (.77, '#7a2a14'), (.86, E1), (1, E3)], np.clip(g.t + .05 * np.abs(g.u), 0, 1))
    g.tint('#c98f52', smoothstep(np.abs(g.u), .80, 1.0) * .8 * (g.t < .7))
    m.add(g.use('fx'), bone)
    e = np.asarray(o) + unit(d) * L * .84
    f_ = fxflame(L * .62, W * .34, .90, 8, 8, [(0, YEL), (.3, ORA), (1, RED)], 0)
    m.add(f_.aim(e, unit(d) + A(0, .25, 0), UP), bone)


for q, n in ((1, 'fx_wgL'), (-1, 'fx_wgR')):
    fxb(n, (0, 0, 1))
    for k in range(5):
        an = math.radians(8 + 18 * k)
        d = A(q * cos(an), sin(an), .02 * k)
        feather_(O1 + A(q * (.03 + .035 * (4 - k)), .10 * (k / 4) - .06, .004 * k), d, UP, .56 - .035 * k, .15, n)
for k in (-1, 0, 1):
    feather_(O1 + A(.02 * k, .24, .01), A(.34 * k, 1, .05), UP, .46 - .06 * abs(k), .11, 'fx_bird', 6)
fxb('fx_blaze', (0, 0, 1))                                               # the fire of the dive
for L_, R_, al, co in ((1.9, .26, .38, [(0, ORA), (.3, ORA), (.7, RED), (1, VIO)]), (1.2, .16, .75, [(0, YEL), (.3, WHT), (.6, YEL), (1, ORA)])):
    m.add(fxflame(L_, R_, al, 12, 11, co, 0).rot(-90, 0, 0).move(*(O1 + A(0, -.30, .02))), 'fx_blaze')


def rays(o, n, L, W, cols, alt=.6, al=(1, .9, .3)):
    out = []
    for i in range(n):
        a = 2 * pi * i / n
        d = A(cos(a), 0, sin(a))
        g = petal(o + d * .10 * L, d, FRONT, L * (1 if i % 2 == 0 else alt), W, 0, bud(8, .75, .30, .42), .05 * W, 0, 8)
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), al)
        out.append(g.use('fx'))
    return out


fxb('fx_flash', (0, 0, 1))
for g in rays(O1, 8, .55, .12, (WHT, YEL, ORA)):
    m.add(g, 'fx_flash')
# where it strikes a greater bird of fire stands up: two wings, a body, a head
GRD = END * [1, 1, 0]
fxb('fx_phx', GRD)
m.add(fxflame(2.5, .36, .75, 14, 13, [(0, RED), (.25, ORA), (.6, YEL), (1, ORA)], 0).move(*GRD), 'fx_phx')
m.add(fxflame(1.8, .22, 1.0, 12, 11, [(0, ORA), (.3, YEL), (.55, WHT), (1, YEL)], 0).move(*(GRD + A(0, -.03, 0))), 'fx_phx')
for q, n in ((1, 'fx_phL'), (-1, 'fx_phR')):
    s0 = GRD + A(q * .10, 0, 1.15)                                        # its picture plane is turned by PH when it is shown
    fxb(n, s0)
    for lay, (cnt, L0, W, cs, al) in enumerate(((7, 1.85, .34, (ORA, RED, VIO), (.95, .85, .1)), (5, 1.25, .25, (WHT, YEL, ORA), (1, .95, .35)))):
        for k in range(cnt):
            an = math.radians(-34 + (112 if lay == 0 else 104) * k / (cnt - 1))
            d = A(q * cos(an), 0, sin(an))
            L_ = L0 * (.62 + .38 * sin(pi * (.18 + .72 * k / (cnt - 1))))
            g = petal(s0 + A(0, -.02 * lay - .004 * k, 0), d, FRONT, L_, W, 0, bud(8, .8, .28, .50), .02, 0, 6)
            g.v += np.outer(.20 * L_ * g.t ** 2, A(-q * sin(an), 0, cos(an)) * (1 if k < cnt * .6 else -.6))     # a gentle bow in the picture plane
            g.col[:, :3] = ramp([(0, cs[0]), (.5, cs[1]), (1, cs[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), al)
            m.add(g.use('fx'), n)
for i, (R_, w, c) in enumerate(((1.0, .15, ORA), (1.3, .05, VIO))):
    fxb(f'fx_ring{i}', END)
    m.add(disc_ring(R_, w, 52, WHT, c, 1, .05).aim(END, FRONT, UP), f'fx_ring{i}')
fxb('fx_floor', GRD + UP * .03)
m.add(disc_ring(1.1, .13, 52, WHT, ORA, 1, .1).move(*(GRD + UP * .03)), 'fx_floor')
for i in range(6):
    fxb(f'fx_sp{i}', END)
    m.add(fxflame(.20, .05, 1.0, 8, 8, [(0, YEL), (.4, WHT), (1, ORA)]).move(*END), f'fx_sp{i}')
WALL = []
for i in range(16):                                                      # the pages of the wall
    b = fxb(f'fx_w{i}', (0, 0, 1))
    for g in page(.80, .98, i + 3, .36, 4, 'fx', 3, 5):
        if g.mat == 'fx':
            g.col[:, 3] = .95
        m.add(g.move(0, 0, 1), b)
    WALL.append(b)
SHF = A(0, -1.10, 1.15)
fxb('fx_hit', SHF)
m.add(disc_ring(.95, .13, 52, WHT, ORA, 1, 0).aim(SHF, FRONT, UP), 'fx_hit')
for g in rays(SHF, 6, .60, .13, (WHT, YEL, ORA)):
    m.add(g, 'fx_hit')

# ================================================================ posture and moves
curve = lambda f, t: float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f)))
TH0 = -42.0                                                              # where the book stands when all is quiet


def arms(p, r, l):
    """Hands by place, thumb direction and palm: r = (place, thumb, palm[, elbow]), the same for l."""
    for q, (at, th, pa, *po) in ((-1, r), (1, l)):
        m.hold(p, q, at, th, pa, po[0] if po else (q * .9, .55, -.5))
    return p


def alive(th=lambda f: TH0, oz=lambda f: 0.0, osc=lambda f: 1.0, hand=lambda f: 1.0, off=None, extra=None, pages=lambda f: 1.0):
    """live(): the ring turns (th degrees, oz height, osc size), the hand flame and the embers live."""
    def live(a, f):
        w = 2 * pi * f / a.L
        n = max(1, round(a.L / 30))
        o = OC + UP * oz(f) + (np.asarray(off(f)) if off else 0)
        a.put('orb', o, quat((0, 0, th(f))) @ quat((5, 3, 0)), max(osc(f), 1e-4))
        for i, (b, a_) in enumerate(PG):
            a._set(b, quat((8 * sin(w * n + i * 1.7), 6 * sin(w * n + i), 10 * sin(w * max(1, n // 2) + i * 2.3))), None, max(pages(f), 1e-4))
        a._set('book', quat((0, 0, 0)), Vector((0, 0, .02 * sin(w * max(1, n // 2)))))
        k = max(hand(f), 1e-5)
        q = Vector(a.at('hand.R', gp_)) + Vector((0, 0, .035))
        a.put('hf', q, quat((0, 5 * sin(w * n), 0)), None)
        a._set('hf', None, None, (k, k * (1 + .10 * sin(w * n * 2)), k))
        for i, b in enumerate(EMB):
            t = (i / 7 + f / a.L * max(1, round(a.L / 60)) + .13 * i) % 1
            an = 2 * pi * i * .382 + .5
            r_ = .52 + .16 * t + .05 * sin(7 * t + i)
            a.put(b, (r_ * cos(an + .5 * t), r_ * sin(an + .5 * t), .22 + 1.15 * t), None, max(1.25 * math.sin(pi * min(1, t * 1.05)) ** .7, 1e-5) if t * 1.05 < 1 else 1e-5)
        if extra:
            extra(a, f)
    return live


HANDR = (A(-.44, -.44, 1.36), (-.72, -.12, .25), (.12, -.10, 1))
READY = arms(m.stand(1, -8, .8, 4), HANDR, (A(.46, -.36, 1.17), (-.55, -.70, .10), (.15, .0, -1)))
READY['head'] = (6, *READY['head'][1:])
m.stance(READY)
BREATH = arms(m.stand(1, -5, .8, 7), (A(-.45, -.45, 1.39), (-.72, -.12, .25), (.12, -.10, 1)), (A(.47, -.37, 1.19), (-.55, -.70, .10), (.15, .0, -1)))
BREATH['chest'] = (-1.5, *BREATH['chest'][1:]); BREATH['head'] = (4, *BREATH['head'][1:])
IDLE = 150
m.play('idle', IDLE, {0: READY, 75: BREATH}, m.blink({}, 46, 118), alive(lambda f: TH0 + 360 * f / IDLE), loop=True, step=2)

# ---- attack: the book comes before her, she tears out a page; it folds itself into a bird that burns, climbs and dives
ATT, HIT = 98, 58
SPOT = A(-.05, -1.02, 2.05)                                              # where the page folds
z0 = (0, 0, 0)
READ = arms(m.stand(1, 0, .8, 0), (A(-.17, -.60, 1.30), (0, -.3, 1), (.9, -.4, 0)), (A(.26, -.62, 1.12), (.5, .1, .5), (-.3, .1, 1)))
READ['head'] = (15, 0, 0); READ['chest'] = (5, 0, 0)
GRAB = arms(m.stand(1, 2, .8, 0), (A(-.10, -.72, 1.42), (.2, -.2, 1), (.4, -.9, 0)), (A(.26, -.62, 1.12), (.5, .1, .5), (-.3, .1, 1)))
GRAB['head'] = (13, 0, 0); GRAB['chest'] = (5, 0, 2)
TEAR = arms(m.stand(1, -12, .9, 0), (A(-.42, -.52, 1.92), (.3, .1, 1), (.3, -.9, .2), (-1, .3, -.2)), (A(.34, -.56, 1.10), (.5, .1, .5), (-.3, .1, 1)))
TEAR['head'] = (-8, 4, -8); TEAR['chest'] = (-8, 2, -6)
BID = arms(m.stand(1, -4, .9, 0), (A(-.34, -.62, 1.62), (-.5, -.2, .6), (.2, -.5, .9), (-1, .3, -.3)), (A(.36, -.62, 1.55), (.5, -.2, .6), (-.2, -.5, .9), (1, .3, -.3)))
BID['head'] = (-10, 0, 0); BID['chest'] = (-6, 0, 0)
WIND = arms(m.fight(1, .12, .85, 20, -4, (0, .15)), (A(-.42, -.10, 1.95), (.2, .4, 1), (.2, -.9, .3), (-1, .3, .1)), (A(.40, -.50, 1.45), (.2, -.3, 1), (-.3, -.9, .1)))
CAST = arms(m.fight(1, .28, 1.0, 24, 11, (0, -.45)), (A(-.16, -1.02, 1.40), (.5, 0, .85), (0, -1, .1), (-1, .2, -.4)), (A(.60, -.02, 1.15), (.3, -.4, .9), (.3, -.9, 0)))
CLOSE_ = arms(m.stand(1, -6, .85, 2), (A(-.46, -.46, 1.28), (-.72, -.12, .25), (.12, -.10, 1)), (A(.50, -.36, 1.22), (-.55, -.70, .10), (.15, .0, -1)))


def bird(f):
    """Place and heading of the bird."""
    P = {36: SPOT, 42: SPOT + A(.0, -.20, .35), 47: SPOT + A(.10, -.55, .62)}
    if f <= 47:
        x = sorted(P)
        p = A(*[float(pchip(x, [P[k][c] for k in x], float(f))) for c in range(3)])
        return p, 0.0
    t = ((f - 47) / (HIT - 47)) ** 1.45
    a_, b_ = P[47], END + A(0, .1, 0)
    c_ = A(.45, -2.6, 2.75)
    return a_ * (1 - t) ** 2 + 2 * c_ * t * (1 - t) + b_ * t ** 2, t


def fold(a, f):
    # the page
    if 15 <= f <= 37:
        k = float(smoothstep(f, 24, 29))
        h = Vector(a.at('hand.R', gp_)) + Vector((.0, -.03, .20))
        p = h.lerp(Vector(SPOT), k)
        R0 = Quaternion(a.d('hand.R').to_quaternion()).slerp(Quaternion(), 1) if False else quat((-10 * (1 - k), 0, 360 * float(smoothstep(f, 28, 37))))
        fl_ = 6 * sin(f * 1.1) + 168 * float(smoothstep(f, 28, 34.5))    # the halves close like wings
        sc = float(smoothstep(f, 14, 17)) * (1 - .55 * float(smoothstep(f, 32, 37)))
        for q, n in ((1, 'fx_shL'), (-1, 'fx_shR')):
            a.put(n, p, R0 @ quat((0, 0, q * fl_ * .5)), max(sc, 1e-4))
    if 35 <= f <= HIT:
        p, t = bird(f)
        p2, _ = bird(min(f + .5, HIT)); p1, _ = bird(max(f - .5, 36))
        d = Vector(p2 - p1)
        head = Vector((0, -1, 0))
        k = float(smoothstep(f, 45, 49))
        aim_ = head.lerp(d.normalized() if d.length > 1e-5 else head, k).normalized()
        yaw_ = math.atan2(aim_.x, -aim_.y); pit = math.asin(max(-1, min(1, aim_.z)))
        Q = Quaternion(Vector((0, 0, 1)), yaw_) @ quat((-28 * (1 - k), 0, 0)) @ Quaternion(Vector((1, 0, 0)), -pit)
        sc = (.25 + .85 * float(smoothstep(f, 35, 40)) + .55 * k) * (1 + .18 * math.exp(-((f - 40) / 1.6) ** 2))
        a.put('fx_bird', p, Q, sc)
        flap = curve(f, {35: 62, 38: -30, 41: 46, 44: -30, 47: 52, 50: 14, HIT: 6})
        for q, n in ((1, 'fx_wgL'), (-1, 'fx_wgR')):
            sweep_ = 38 * float(smoothstep(f, 47, 52))
            a.put(n, p, Q @ quat((0, -q * flap, 0)) @ quat((0, 0, q * sweep_)), sc)
        if f >= 47:
            a.put('fx_blaze', p, Q, sc * (.5 + .75 * min(1, t * 2.2)))


K = m.blink({}, 74)
o_ = lambda v: tuple(np.asarray(v, float))
show(K, 'fx_flash', (34, .3, o_(SPOT - O1), z0), (37, 1.15, o_(SPOT - O1), (0, 16, 0)), (41, .7, o_(SPOT - O1), (0, 34, 0)), (44, 0, o_(SPOT - O1), (0, 40, 0)))
show(K, 'fx_phx', (HIT, (.6, .1, .6)), (HIT + 5, (1.1, 1.10, 1.1)), (HIT + 11, (.95, .97, .95)), (HIT + 18, (1.0, 1.05, 1.0)), (HIT + 23, (.55, .55, .55)), (HIT + 27, (.02, .02, .02)))
PH = 38                                                                   # the two cameras look along the diagonal
for q, n in ((1, 'fx_phL'), (-1, 'fx_phR')):                             # it beats its wings once and is gone
    show(K, n, (HIT, .15, z0, (0, q * 70, PH)), (HIT + 6, 1.05, z0, (0, -q * 14, PH)), (HIT + 12, 1.08, (0, 0, .05), (0, q * 26, PH)), (HIT + 18, 1.12, (0, 0, .15), (0, -q * 16, PH)), (HIT + 23, .60, (0, 0, -0.52), (0, -q * 34, PH)), (HIT + 27, 0, (0, 0, -1.13), (0, -q * 50, PH)))
show(K, 'fx_ring0', (HIT, .2), (HIT + 7, 1.4), (HIT + 12, 1.7), (HIT + 15, 0)); show(K, 'fx_ring1', (HIT + 3, .2), (HIT + 11, 1.4), (HIT + 17, 1.7), (HIT + 20, 0))
show(K, 'fx_floor', (HIT + 1, .2), (HIT + 8, 1.25), (HIT + 15, 1.6), (HIT + 19, 0))
for i in range(6):
    a = 2 * pi * i / 6 + .25
    d = A(cos(a), .35 * (-1) ** i, sin(a) * .7 + .45)
    show(K, f'fx_sp{i}', (HIT + 1, .4, z0, z0), (HIT + 8, 1.2, tuple(d * 1.2), z0), (HIT + 17, 1.0, tuple(d * 1.6 + A(0, 0, .10)), z0), (HIT + 25, 0, tuple(d * 1.8 + A(0, 0, .35)), z0))
th_a = lambda f: curve(f, {0: TH0, 9: -90, 30: -90, 44: 0, 60: 120, ATT: 360 + TH0})
oz_a = lambda f: curve(f, {0: 0, 9: .20, 24: .18, 36: 0, ATT: 0})
m.play('attack', ATT, {9: READ, 13: GRAB, 16: GRAB, 21: TEAR, 27: TEAR, 34: BID, 41: BID, 46: WIND, 52: CAST, HIT + 5: CAST, 82: CLOSE_}, K,
       alive(th_a, oz_a, lambda f: curve(f, {0: 1, 9: .86, 24: .88, 36: 1.08, 50: 1.04, ATT: 1}), lambda f: curve(f, {0: 1, 6: 0, 78: 0, 88: 1.2, ATT: 1}), extra=fold), hit=HIT)

# ---- defend: the pages fly up and close round her, two storeys high, written side out
DEF, GA, GB = 74, 16, 49
WARD = arms(m.stand(1, 0, .7, 0), (A(-.36, -.46, 1.50), (.1, 0, 1), (0, -1, 0)), (A(.36, -.46, 1.50), (-.1, 0, 1), (0, -1, 0)))
WARD['head'] = (9, 0, 0)
LIFT = arms(m.stand(1, 0, .85, 0), (A(-.62, -.34, 1.30), (-.6, 0, .8), (-.2, -.5, .9)), (A(.62, -.34, 1.30), (.6, 0, .8), (.2, -.5, .9)))
WRAD = 1.02


def wall(k_of, spin, rise, jolt=lambda f: 0.0, lift=lambda f: 0.0):
    def run(a, f):
        for i, b in enumerate(WALL):
            row, j = i // 8, i % 8
            k = k_of(f, i)
            if k < .01:
                continue
            an = 2 * pi * (j + .5 * row) / 8 + math.radians(spin(f)) * (1 if row == 0 else -1)
            d = A(sin(an), -cos(an), 0)
            r = WRAD * (1 + .55 * (1 - k)) + .02 * row - jolt(f) * max(-d[1], 0) ** 2
            z = (.53 + .93 * row) * (rise + (1 - rise) * k) + lift(f)
            a.put(b, d * r + UP * z, quat((0, 0, math.degrees(an))) @ quat((-24 * (1 - k), 30 * (1 - k) * (-1) ** j, 0)), .25 + .75 * k)
    return run


kd = lambda f, i: curve(f, {0: 0, 5 + (i % 8) * .5 + (i // 8) * 2: 0, GA - 1 + (i // 8) * 1.5: 1.0, GB + (i % 4): 1, GB + 10 + (i % 4): 0, DEF: 0})
K = m.blink({}, 29, shut=.35)
show(K, 'fx_hit', (26, .35, z0, z0), (30, 1.0, z0, (0, 14, 0)), (35, 1.25, z0, (0, 24, 0)), (38, 0, z0, (0, 30, 0)))
show(K, 'fx_floor', (GA - 4, .3, o_(-GRD), z0), (GA + 4, 1.05, o_(-GRD), z0), (GB, 1.05, o_(-GRD), z0), (GB + 8, 0, o_(-GRD), z0))
for i in range(6):
    a = 2 * pi * i / 6 + .5
    d = A(cos(a), -.4, sin(a) * .8 + .3)
    show(K, f'fx_sp{i}', (27, .3, o_(SHF - END), z0), (33, 1.0, o_(SHF - END + d * .6), z0), (43, 0, o_(SHF - END + d * .95 + A(0, 0, .2)), z0))
m.play('defend', DEF, {7: LIFT, GA - 1: WARD, GB + 1: WARD, GB + 13: LIFT}, K,
       alive(lambda f: curve(f, {0: TH0, GA: 120, GB: 230, DEF: 360 + TH0}), osc=lambda f: curve(f, {0: 1, GA - 2: .84, GB: .84, GB + 14: 1.05, DEF: 1}), pages=lambda f: curve(f, {0: 1, 6: 1, 11: 0, GB + 6: 0, GB + 14: 1, DEF: 1}),
             extra=wall(kd, lambda f: curve(f, {0: -80, GA: 0, 26: 6, GB: 42, DEF: 120}), .35, lambda f: .13 * math.exp(-((f - 29) / 2.2) ** 2))), guard=(GA, GB))

# ---- summon: pages whirl over the card; when they scatter she kneels there under her hat, rises, and the ring opens round her
SUM = 66


def kneel(lift=0.0, bow=1.0):
    p = m.stand(1, -4, 1, 0, .4)
    p['hips'] = dict(rot=(8, 0, -6), loc=(0, .08, -(1.75 - lift) * U))
    p['spine'] = (12 * bow, 0, 2); p['chest'] = (12 * bow, 0, 2); p['neck'] = (14 * bow, 0, 0); p['head'] = (22 * bow, 0, 0)
    an = P_['ankle'][2]
    m.place(p, 'leg.L', (.15, -.22, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.12, .42, an + .12), (-.15, -1, -.8), quat((55, 0, -6)))
    return arms(p, (A(-.30, -.36, .80), (-.3, -.3, .6), (.3, -.2, -1)), (A(.24, -.42, .72), (.3, -.3, .5), (-.3, -.2, -1)))


KN = kneel()
RISE = arms(m.stand(1, -8, .85, 0), (A(-.50, -.42, 1.72), (-.6, -.1, .6), (.1, -.3, 1), (-1, .3, -.3)), (A(.62, -.34, 1.42), (.6, .1, .6), (-.1, -.5, .9)))
RISE['head'] = (-9, 0, 0); RISE['chest'] = (-8, 0, 2)
ks_ = lambda f, i: curve(f, {0: 1, 14 + (i % 5): 1, 27 + (i % 5): 0, SUM: 0})
K = {}
for f_, v in ((0, .04), (24, .04), (29, 1.3), (36, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_floor', (4, .4, o_(-GRD), z0), (16, .95, o_(-GRD), z0), (28, 1.3, o_(-GRD), z0), (36, 0, o_(-GRD), z0))
show(K, 'fx_ring0', (30, .2, o_(A(0, 0, 1.2) - END)), (37, 1.1, o_(A(0, 0, 1.2) - END)), (42, 1.35, o_(A(0, 0, 1.2) - END)), (45, 0, o_(A(0, 0, 1.2) - END)))
for i in range(6):
    a = 2 * pi * i / 6
    d = A(.7 * cos(a), .7 * sin(a), .4)
    show(K, f'fx_sp{i}', (20 + i % 3, .4, o_(d - END), z0), (30 + i % 3, 1.1, o_(d * 1.4 + A(0, 0, .6) - END), z0), (42 + i % 3, 0, o_(d * 1.5 + A(0, 0, 1.5) - END), z0))
m.play('summon', SUM, {0: KN, 18: KN, 25: kneel(.3, .6), 37: RISE, 45: RISE, SUM: READY}, K,
       alive(lambda f: curve(f, {0: TH0 - 540, 24: TH0 - 300, 42: TH0 - 60, SUM: TH0}), oz=lambda f: curve(f, {0: -.55, 22: -.50, 36: .10, 48: .02, SUM: 0}), osc=lambda f: curve(f, {0: .45, 20: .45, 36: 1.15, 48: .98, SUM: 1}),
             hand=lambda f: curve(f, {0: 0, 33: 0, 38: 1.7, 46: 1.1, SUM: 1}), pages=lambda f: curve(f, {0: 0, 24: 0, 34: 1.1, SUM: 1}),
             extra=wall(ks_, lambda f: curve(f, {0: 0, 14: 170, 30: 420, SUM: 460}), 1.0, lift=lambda f: curve(f, {0: 0, 14: 0, 30: .7, SUM: .8}))))


def card():
    """The hat low over the eyes, the flame in the raised hand, the book before her."""
    p = arms(m.stand(1, -12, .9, 8), (A(-.52, -.46, 1.52), (-.70, -.10, .30), (.12, -.15, 1), (-1, .4, -.5)), (A(.52, -.46, 1.12), (-.45, -.70, .20), (.3, .0, -1)))
    p['head'] = (5, -2, 10)
    m.play('card', 8, {0: p, 4: p, 8: p}, {}, alive(lambda f: -38, hand=lambda f: 1.45), soft=[])


m.card_pose = card
CARD = dict(clip='card', frame=4, yaw=16, pitch=-3, zoom=1.36, shift=(-.01, 0))

if '--count' in sys.argv:
    m._dress(); C_ = {}
    for p_ in m.parts:
        k_ = ('fx ' if str(list(p_.w[1])[0]).startswith('fx') else '') + ('map ' if p_.w[0] == 'map' else str(p_.w[1][0]) + ' ') + p_.mat
        C_[k_] = C_.get(k_, 0) + sum(len(x) - 2 for x in p_.f)
    print(sum(C_.values()), sorted(C_.items(), key=lambda x: -x[1])[:26]); sys.exit()
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        m.stance(m.stand(1))
        m.preview(sys.argv[1], (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4)), None, 0, size=800)
    else:
        m.finish(card=CARD, ao_tint='#3a1c4a', ao=0 if DRAFT else .5, soft=1)
