"""Pendulux, Keeper of the Hour: a guardian built like a longcase clock that rose from its corner. A tall narrow helm under a broken
pediment of two brass scrolls, bells for shoulders, a glass door in the chest with the pendulum swinging behind it, the three weights on his
back. The round dial is his shield and its two blued hands are his swords. Attack: both hands strike twelve; defend: the dial grows before
him, the hands fly back to it, run round and stand still.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch

_Form = human.Form
human.Form = lambda m_, fn, nu=96, nv=54: _Form(m_, fn, min(nu, 88), min(nv, 50))       # a coarser head: the triangles are needed elsewhere

m = Human('pendulux', 'Pendulux, Keeper of the Hour', H=1.62, build=dict(mix=1.12, wide=1.17, legs=1.02, jaw=.9, heads=7.4, arm=1.08), deck='Clockwork', role='small',
          attribute='LIGHT', type='Machine', level=3, atk=900, defense=2100, accent='#a8dcff', range='melee', reach=3.0,
          lore='He was built to mark the last hour of a kingdom, and he judged that it had not come. The kingdom is gone, and he is still holding the hour back.')
U, S = m.U, m.S
C0, C1, C2, C3 = '#a4502b', '#d47c50', '#f2a077', '#ffd6bb'             # polished copper, dark to light
BR0, BR, BR1 = '#b87a2c', '#edbb58', '#ffe6a6'                          # brass
IV0, IV, IV1 = '#d8c6a8', '#f6ecd6', '#fffaf0'                          # the ivory enamel of the dial
B0, B1, B2 = '#16265c', '#2f5cc0', '#8fc0ff'                            # night blue enamel and blued steel
W0, W1, W2 = '#4a261a', '#7c4129', '#b0693f'                            # leather
MID, INK = '#9a5a40', '#22305c'
EM, EM1 = '#8fd0ff', '#e4f5ff'                                          # moonlight
SUIT = '#6a4434'
CU = lambda t: ramp([(0, C0), (.5, C1), (1, C2)], np.clip(t, 0, 1))
SIDES = ((1, '.L'), (-1, '.R'))
unitr = lambda P: P / (np.linalg.norm(P, axis=-1, keepdims=True) + 1e-12)
ZC = lambda z: m.M(np.stack([0 * np.asarray(z, float), 0 * np.asarray(z, float), np.asarray(z, float) / 100], -1))[..., 2]      # height of the 164 cm person -> metres


# ---------------------------------------------------------------- shapes of our own (as in fusilex.py)
def gearring(R, r_in, n, h, t, bev=.16, k=6):
    """A cog about z with softly rounded teeth: R root radius, h tooth height, t thickness."""
    k = n * k
    a = np.linspace(0, 2 * pi, k, endpoint=False)
    s = np.clip(cos(a * n) * 1.7, -1, 1) * .5 + .5
    ro = R + h * smoothstep(s, 0, 1)
    b = t * bev * 2
    rows = [(r_in + 0 * a, -t / 2), (r_in + 0 * a, t / 2), (np.full(k, R * .93), t / 2), (ro - b, t / 2), (ro, t / 2 - b), (ro, -t / 2 + b), (ro - b, -t / 2), (np.full(k, R * .93), -t / 2)]
    v = np.concatenate([np.stack([r * cos(a), r * sin(a), np.full(k, z)], 1) for r, z in rows])
    M_ = len(rows)
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % M_) * k + (j + 1) % k, ((i + 1) % M_) * k + j) for i in range(M_) for j in range(k)]
    g = Geo(v, f, sharp=180)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def turned(prof, seg=28, col=BR, mat='metal', res=1):
    return lathe(prof, seg, res, 180).paint(col).use(mat)


def knob(p, n, r, bone=None, w=None, col=BR, seg=12):
    """A domed button with a rolled foot; r in heads."""
    r = r * U
    g = lathe([(r, -.35 * r), (r * 1.05, .02 * r), (r * .80, .30 * r), (r * .48, .54 * r), (0, .64 * r)], seg, 1, 180)
    g = g.aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(col).use('metal')
    return m.add(g, bone) if bone else m._put(g, np.tile(w, (len(g.v), 1)))


def ember(p, n, r, bone=None, w=None, set_=BR):
    """A round light in a rolled brass setting; r in heads."""
    r = r * U
    up = UP if abs(unit(n)[2]) < .9 else FRONT
    put = (lambda g: m.add(g, bone)) if bone else (lambda g: m._put(g, np.tile(w, (len(g.v), 1))))
    put(lathe([(1.30 * r, -.4 * r), (1.38 * r, .0), (1.25 * r, .24 * r), (1.02 * r, .16 * r), (.96 * r, -.1 * r)], 22, 1, 180).aim(p, n, up).paint(set_).use('metal'))
    g = lathe([(1.0 * r, .0), (.88 * r, .26 * r), (.55 * r, .46 * r), (0, .54 * r)], 20, 1, 180)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.45, EM1), (1, '#4f9cf0')], np.hypot(g.v[:, 0], g.v[:, 1]) / r)
    put(g.aim(p, n, up).use('glow:' + EM))


def dish(fn, hw, hh, bone=None, t=.050, col=None, groove=.075, corner=.20, n=60, crown=.0, out=None, weights=None, inner=4, mat='metal', rim=BR, rimr=.014, under=MID, etch=C0):
    """One large curved shell on the surface fn(x, y) -> points; x, y run in heads over -hw..hw, -hh..hh (y down). Corners of radius `corner`,
   , a rolled brass rim, one shallow groove inside it, a soft swell (crown). -> place(x, y, h) for what lies on it."""
    e = 4e-3

    def place(x, y, h=0.0):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        P = fn(x, y)
        N = np.cross(fn(x + e, y) - fn(x - e, y), fn(x, y + e) - fn(x, y - e))
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
        N *= np.where((N * out(P)).sum(-1) < 0, -1, 1)[..., None]
        return P + N * (np.asarray(h, float) * U)[..., None], N
    wide = hw >= hh
    L, S_ = (hw, hh) if wide else (hh, hw)
    rc = min(corner, S_ * .98)                                           # a rectangle with round corners of radius `corner`
    th_ = np.linspace(0, pi / 2, 9)
    qd = np.concatenate([[[L, 0]], np.stack([L - rc + rc * cos(th_), S_ - rc + rc * sin(th_)], 1), [[0, S_]]])
    q = np.concatenate([qd, qd[-2::-1] * [-1, 1], qd[1:] * [-1, -1], qd[-2::-1] * [1, -1]])
    d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    k = (np.arange(n) + .5) / n * d_[-1]
    q = np.stack([np.interp(k, d_, q[:, c]) for c in (0, 1)], 1)
    q = .5 * (q + (q * [1, -1])[::-1])
    core = np.stack([np.clip(q[:, 0], -(L - S_ * .96), L - S_ * .96), 0 * q[:, 1]], 1)
    dist = np.linalg.norm(q - core, axis=1, keepdims=True)
    d0 = groove + .016 if groove else t * .85

    def at(i):
        f = np.maximum(1 - np.minimum(i, d0) / dist, .1)
        w = max(i - d0, 0) / (S_ - d0)                                   # inwards the corners melt into a round end
        v = (q - core) * f
        v = v + (unitr(q - core) * (S_ - d0) - v) * min(1, w * 2.2)
        return core + v * (1 - w)
    roll = [(1 - cos(x), sin(x)) for x in np.radians([-90, -45, 0, 45, 90])]
    prof = [(d0 + (S_ - d0) * x, -t, 'u') for x in (.78, .4)] + [(t * 1.3, -t, 'u')] + [(t * .85 * c, -t / 2 + t / 2 * z, 'r') for c, z in roll]
    if groove:
        prof += [(groove - .016, 0, 't'), (groove, -.012, 'g'), (groove + .016, 0, 't')]
    prof += [(d0 + (S_ - d0) * x, 0, 't') for x in np.linspace(0, .60, inner + 1)[1:]]
    rows, tag, yy = [], [], []
    sw_ = lambda i: crown * (1 - np.clip(1 - np.minimum(i, S_) / S_, 0, 1) ** 2)
    for ins, h, kind in prof:
        o = at(ins)
        x, y = (o[:, 0], o[:, 1]) if wide else (o[:, 1], o[:, 0])
        rows.append(place(x, y, np.full(n, h + (sw_(ins) if kind in 'tg' else 0)))[0]); tag += [kind] * n; yy.append(y / hh)
    g = _stitch(rows, False, 180)
    for r_, flip in ((0, True), (len(rows) - 1, False)):
        b = r_ * n
        for j in range(n // 2 - 1):
            f = (b + j, b + j + 1, b + n - 2 - j, b + n - 1 - j)
            g.f.append(f[::-1] if flip else f)
    g.f = [f[::-1] for f in g.f] if (g.normals()[-n:] * out(rows[-1])).sum() < 0 else g.f
    tag, yy = np.array(tag), np.concatenate(yy)
    g.col[:, :3] = (col or (lambda y: CU(.80 - .35 * y)))(yy)
    g.tint(etch, (tag == 'g') * .8)
    g.tint(under, (tag == 'u') * 1.0)

    def put(g_, y):
        if weights:
            g_.w = ('map', weights(np.asarray(y)), 0); m.add(g_)
        else:
            m.add(g_, bone)
    put(g.use(mat), yy)
    if rim:
        o = at(t * .30)
        x, y = (o[:, 0], o[:, 1]) if wide else (o[:, 1], o[:, 0])
        P, N = place(x, y, np.full(n, -.004))
        put(cord(P, N, rimr * U, 1, True, None, rim), np.repeat(y / hh, 6))

    def draw_(pts, r=.0075, col=None, mat='bone', lift=.0, flat=.35, fine=10):
        """A line on the plate through (x, y) in -1..1."""
        c = spline(np.asarray(pts, float), fine) if len(pts) > 2 else np.linspace(pts[0], pts[1], fine)
        P, N = place(c[:, 0] * hw, c[:, 1] * hh, lift + crown * (1 - (np.abs(c)).max(1) ** 2))
        k = np.linspace(0, 1, len(c))
        put(cord(P, N, r * U * np.minimum(1, .25 + 7 * np.minimum(k, 1 - k)), flat, False, None, col or etch, 6, mat), np.concatenate([np.repeat(c[:, 1], 6), c[[0, -1], 1]]))
    place.draw, place.put = draw_, put
    return place


# ---------------------------------------------------------------- body
m.hands(left=205, right=205)
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37, hi(4 - c.trunk, 95.6 - c.z)), .006, SUIT, None, mat='skin', relax=1)      # the case needs no suit inside
H = m.HC

# ---- the helm: tall and narrow, a dark slit with two cold lights, a keyhole where the mouth would be
F = m.helm((C0, C1, C2), eye=EM, trim=BR, slant=.34, slit=1.15, crest=False, holes=False, mat='metal', void='#0a0d18', visor=lambda c: ramp([(0, C0), (.5, C1), (1, C3)], (c.z - 139) / 12),
           keel=.045, muzzle=.030, wide=.90, jaw=.10, top=.62, brow=.03)
for q_ in (1, -1):                                                       # breathing slots: tall and narrow, like the sound holes of a clock
    for i in range(3):
        hk = [F.spot(q_ * (1.05 + 1.35 * i), z) for z in np.linspace(147.6 - .1 * i, 142.9 + .9 * i, 9)]
        P, N = np.array([a[0] for a in hk if a]), np.array([a[1] for a in hk if a])
        m.add(cord(P + N * .060 * U, N, .017 * U * np.interp(np.linspace(0, 1, len(P)), [0, .1, .9, 1], [.5, 1, 1, .5]), .5, False, None, '#0a0d18', 8, 'bone'), 'head')
P, N = (np.array([x[k] for x in (F.spot(0, z) for z in np.linspace(149.4, 142.4, 12)) if x]) for k in (0, 1))
m.add(cord(P + N * .062 * U, N, .015 * U, .8, False, None, BR, 8), 'head')
# the bonnet of the clock: a moulded cornice, a low drum above it
HO = H + A(0, .015, .27) * U


def oblong(prof, n=52, sq=2.7, kx=1.0, ky=1.0):
    """Rings of a rounded square about z: prof = (radius, height) in heads."""
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    ca, sa = np.sign(cos(a)) * np.abs(cos(a)) ** (2 / sq), np.sign(sin(a)) * np.abs(sin(a)) ** (2 / sq)
    return rings([np.stack([r * kx * U * ca, r * ky * U * sa, 0 * a + z * U], 1) for r, z in prof], True)


g = oblong([(.40, -.02), (.47, .0), (.490, .035), (.475, .07), (.50, .095), (.545, .12), (.560, .155), (.545, .19), (.49, .205), (.46, .22), (.440, .50), (.462, .525), (.468, .55), (.445, .57), (.36, .62), (.20, .66), (.02, .67)], kx=1.08, ky=1.14)
z_ = g.v[:, 2] / U
g.col[:, :3] = CU(.45 + .9 * z_)
g.tint(BR, ((z_ > .08) & (z_ < .20)) * 1.0)
g.tint(BR, ((z_ > .515) & (z_ < .56)) * 1.0)
m.add(g.move(*HO).use('metal'), 'head')
# the broken pediment: two brass scrolls that rise to the middle and roll in like horns, a light on a turned finial between them
for q_ in (1, -1):
    t = np.linspace(0, 1, 14)
    base = np.stack([.55 - .32 * t, .20 + .88 * (.50 * t + .50 * t ** 2.0)], 1)
    d = base[-1] - base[-2]; d /= np.linalg.norm(d)
    c0 = base[-1] + .135 * np.array([d[1], -d[0]])                       # it rolls outwards round this point
    a = np.linspace(0, 1.45 * pi, 22)
    r_ = .135 * (1 - .60 * a / a[-1])
    a = math.atan2(-(c0 - base[-1])[1], -(c0 - base[-1])[0]) - a
    roll = c0 + np.stack([r_ * cos(a), r_ * sin(a)], 1)
    Q = np.vstack([base[:-1], roll])
    for _ in range(3):
        Q[1:-1] = .25 * Q[:-2] + .5 * Q[1:-1] + .25 * Q[2:]
    P = HO + np.stack([q_ * Q[:, 0], 0 * Q[:, 0] - .10, Q[:, 1]], 1) * U
    k = np.linspace(0, 1, len(P))
    w = np.interp(k, [0, .12, .45, .75, 1], [.050, .105, .095, .060, .040]) * U
    T = np.gradient(P, axis=0)
    nr = unitr(np.cross(T, A(0, 1, 0))) * q_
    g = sweep(P, FRONT, w, .150 * U * np.interp(k, [0, .2, 1], [.7, 1, .8]), 0, 16, 0, True, .72)
    g.col[:, :3] = ramp([(0, BR0), (.45, BR), (1, BR1)], np.clip(.25 + .8 * g.t, 0, 1))
    m.add(g.use('metal'), 'head')
    knob(P[-1] + FRONT * .105 * U, FRONT, .050, 'head', col=C1)
    knob(P[-1] - FRONT * .105 * U, -FRONT, .050, 'head', col=C1)
fo_ = HO + A(0, .0, .63) * U
m.add(turned([(.13 * U, .0), (.14 * U, .03 * U), (.085 * U, .06 * U), (.055 * U, .12 * U), (.085 * U, .17 * U), (.125 * U, .20 * U), (.13 * U, .23 * U), (.10 * U, .25 * U)], 24, BR, res=2).move(*fo_), 'head')
g = lathe([(.095 * U, .23 * U), (.135 * U, .32 * U), (.115 * U, .46 * U), (.060 * U, .62 * U), (.028 * U, .72 * U), (0, .75 * U)], 22, 3, 180)
g.col[:, :3] = ramp([(0, '#4f9cf0'), (.4, EM1), (1, '#ffffff')], (g.v[:, 2] / U - .23) / .4)
m.add(g.use('glow:' + EM).move(*fo_), 'head')

# the sides of the hood: a rounded box behind and beside the head, two turned columns where it opens to the face
hood_ = lambda a, z, o=0.0: H + A(0, .015, 0) * U + np.stack([np.sign(sin(a)) * np.abs(sin(a)) ** .72 * (.515 + o + .05 * smoothstep(-z, .15, .55)), -np.sign(cos(a)) * np.abs(cos(a)) ** .72 * (.545 + o + .05 * smoothstep(-z, .15, .55)), z + 0 * a], -1) * U
aa = np.linspace(1.02, 2 * pi - 1.02, 46)
rows = [np.vstack([hood_(aa, z, .0), hood_(aa[-1:], z, -.025), hood_(aa[::-1], z, -.05), hood_(aa[:1], z, -.025)]) for z in np.concatenate([[-.565, -.56], np.linspace(-.54, .27, 13), [.28]])]
g = rings(rows, True)
g.col[:, :3] = CU(.55 + .55 * (g.v[:, 2] - H[2]) / U)
m.add(g.use('metal'), 'head')
P = hood_(aa, -.555, .0); m.add(cord(P, unitr((P - H) * [1, 1, 0]), .020 * U, 1, False, None, BR, 8), 'head')
P = hood_(np.linspace(1.35, 2 * pi - 1.35, 40), -.02, .006)
for dz in (0, -.045):
    m.add(cord(P + UP * dz * U, unitr((P - H) * [1, 1, 0]), .0085 * U, .8, False, None, C0 if dz else BR, 6), 'head')
for q_ in (1, -1):
    c = hood_(np.array(q_ * 1.00), -.57, .005)
    g = turned([(0, 0), (.060 * U, .0), (.068 * U, .025 * U), (.060 * U, .050 * U), (.042 * U, .065 * U), (.040 * U, .10 * U), (.050 * U, .22 * U), (.046 * U, .52 * U), (.038 * U, .70 * U), (.042 * U, .735 * U), (.060 * U, .75 * U), (.066 * U, .78 * U), (.058 * U, .86 * U), (0, .86 * U)], 18, BR)
    m.add(g.move(*c), 'head')

# ---- a broad smooth collar
m.gorget((C0, C2), 1, BR, high=140.6, wide=1.22, mat='metal', point=.8)

# ---------------------------------------------------------------- the case: one smooth rounded box from hips to collar
CZ = np.array([95.5, 96.0, 97.5, 101, 106, 112, 118, 124, 129, 132.5, 135.0, 136.6])
CA = np.array([.68, .725, .725, .70, .69, .76, .84, .88, .86, .77, .58, .40])
CB = np.array([.44, .495, .50, .50, .515, .56, .605, .625, .600, .53, .43, .34])
SQ = 3.0
cy = lambda z: np.interp(np.asarray(z) / 100, [.90, 1.03, 1.13, 1.25, 1.375], [m.P[k][1] for k in ('hips', 'waist', 'chest', 'chest', 'neck')])


def case(a, z, off=0.0):
    """Point on the case: angle a (0 front, + her left), height z in cm of the 164 cm person, off in heads."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    hw, hd = np.interp(z, CZ, CA) + off, np.interp(z, CZ, CB) + off
    s_, c_ = sin(a), cos(a)
    return np.stack([np.sign(s_) * np.abs(s_) ** (2 / SQ) * hw * U, cy(z) - np.sign(c_) * np.abs(c_) ** (2 / SQ) * hd * U, ZC(z)], -1)


def front(x, z, off=0.0, back=False):
    """The same surface by x (heads) instead of the angle."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    hw, hd = np.interp(z, CZ, CA) + off, np.interp(z, CZ, CB) + off
    return np.stack([x * U, cy(z) - (-1 if back else 1) * hd * U * (1 - np.minimum(np.abs(x / hw), .999) ** SQ) ** (1 / SQ), ZC(z)], -1)


def trunk(g, z=None):
    """Weights of the case: hips, spine, chest by height."""
    z = g.v[:, 2] if z is None else np.full(len(g.v), z)
    a, b = smoothstep(z, ZC(97.5), ZC(105)), smoothstep(z, ZC(106), ZC(114))
    return weigh(g, hips=1 - a, spine=a * (1 - b), chest=a * b)


an = np.linspace(0, 2 * pi, 64, endpoint=False)
zz = np.concatenate([[95.5, 95.7], np.linspace(97, 135, 22), [136.6]])
CZs = spline(np.stack([CZ, CA, CB], 1), 6)
CZ, CA, CB = CZs.T
g = rings([case(an, z) for z in zz], True)
g.col[:, :3] = CU(.18 + .85 * (g.v[:, 2] - ZC(96)) / (ZC(134) - ZC(96)))
m.add(trunk(g.use('metal')))
for z, r, c in ((97.0, .050, BR), (102.6, .013, BR), (131.6, .016, BR)):
    P = case(an, z, .004)
    m.add(trunk(cord(P, unitr((P - P.mean(0)) * [1, 1, 0]), r * U, 1, True, None, c, 8), ZC(z)))

# the glass door: a deep brass frame with an arched head, night behind it, the pendulum between
WX, WZ0, WZ1 = .335, 104.6, 123.0                                       # half width in heads, foot and spring of the arch in cm
arch_ = [(WX * cos(t), WZ1 + WX * sin(t) * 22.16 * .92) for t in np.linspace(0, pi, 19)]
low_ = [(-WX, z) for z in np.linspace(WZ1, WZ0 + 2, 10)[1:]] + [(-WX + .06 * (1 - cos(t)) , WZ0 + 2 - 2 * sin(t)) for t in np.linspace(.4, pi / 2, 4)]
low_ += [(x, WZ0) for x in np.linspace(-WX + .09, WX - .09, 7)[1:-1]] + [(-x, z) for x, z in low_[::-1]]
OUT = np.array(arch_ + low_[:-0 or None])
_, ix = np.unique(np.round(OUT, 4), axis=0, return_index=True); OUT = OUT[np.sort(ix)]
wc = np.array([0, 114.5])
lay = lambda k, h: front(((OUT - wc) * (1 + np.array([k / WX, k * 22.16 / 13]) * 1) + wc)[:, 0], ((OUT - wc) * (1 + np.array([k / WX, k * 22.16 / 13])) + wc)[:, 1], h)
rows = [lay(.130, -.03), lay(.128, .035), lay(.112, .075), lay(.090, .095), lay(.060, .105), lay(.035, .135), (lay(.012, .150)), lay(-.004, .140), lay(-.010, .10), lay(-.010, .0)]
g = rings(rows)
if (g.normals() @ FRONT)[len(OUT) * 4:len(OUT) * 5].mean() < 0:
    g.f = [f[::-1] for f in g.f]
q = np.repeat(np.arange(len(rows)), len(OUT))
g.col[:, :3] = ramp([(0, C1), (.40, C2), (.45, BR), (1, BR)], q / 9)
g.tint(BR0, (q >= 8) * .8)
m.add(trunk(g.use('metal')))
xs, zs = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 17))       # night blue enamel with a few stars
top_ = WZ1 + WX * 22.16 * .92 * np.sqrt(np.maximum(1 - xs ** 2, 0))
Zp = WZ0 + (top_ - WZ0) * zs
v = front(xs * (WX + .02), Zp, .010)
g = Geo(v.reshape(-1, 3), [(i * 15 + j, i * 15 + j + 1, (i + 1) * 15 + j + 1, (i + 1) * 15 + j) for i in range(16) for j in range(14)], sharp=180)
g.col[:, :3] = ramp([(0, '#2c57b8'), (.55, B0), (1, '#0f1a44')], ((g.v[:, 2] - ZC(WZ0)) / (ZC(130) - ZC(WZ0))))
m.add(trunk(g.use('bone')))
for x, z, r in ((-.17, 125.5, .016), (.10, 127.4, .020), (.21, 122.8, .015), (-.06, 121.6, .014), (-.24, 118.8, .015), (.20, 116.2, .013)):
    p = front(x, z, .014)
    g = lathe([(r * U, 0), (r * .5 * U, .010 * U), (0, .012 * U)], 5, 1, 180).paint(BR1).use('bone').aim(p, FRONT, UP)
    m.add(trunk(g, p[2]))
PV = front(0., 127.6, .085)                                             # the pivot
m.bone('pend', PV, PV - UP * .3 * U, 'chest')
bob = PV - UP * (PV[2] - ZC(110.0))
m.add(rod(np.array([PV, bob]), .014 * U, 10, 1).paint(BR1).use('metal'), 'pend')
m.add(turned([(0, -.035 * U), (.165 * U, -.030 * U), (.190 * U, -.005 * U), (.180 * U, .018 * U), (.150 * U, .030 * U), (.135 * U, .024 * U), (0, .030 * U)], 34, BR).aim(bob, FRONT, UP), 'pend')
m.add(gearring(.085 * U, .040 * U, 10, .022 * U, .022 * U, k=4).paint(C1).use('metal').aim(bob + FRONT * .036 * U, FRONT, UP), 'pend')
ember(bob + FRONT * .032 * U, FRONT, .038, 'pend')
knob(PV + FRONT * .004 * U, FRONT, .035, 'chest')
# glass: a clear sheet with two bands of light, always there
m.bone('fx_glass', front(0., 114, .12), front(0., 114, .12) + UP * .1, 'chest')
v = front(xs * WX, Zp, .128)
g = Geo(v.reshape(-1, 3), [(i * 15 + j, i * 15 + j + 1, (i + 1) * 15 + j + 1, (i + 1) * 15 + j) for i in range(16) for j in range(14)], sharp=180)
d_ = (xs * .8 + (zs - .5) * 1.5).ravel()
g.paint('#dff0ff', .07)
g.col[:, 3] += .34 * smoothstep(np.abs(d_ - .42), .20, .06) + .22 * smoothstep(np.abs(d_ + .35), .11, .03)
m.add(g.use('fx'), 'fx_glass')
for z in (106.5, 113.5, 120.5):                                         # two rows of bolts beside the door
    for q_ in (1, -1):
        p = front(q_ * .575, z, .0); n = unit(p - front(q_ * .575, z, -.1))
        g = knob(p, n, .040, 'chest'); m.parts.pop(); m.add(trunk(g, ZC(z)))

# ---------------------------------------------------------------- his back: three weights on their chains under a brass bar
BO = front(0., 128.6, .015, True)
bar = np.array([front(x, 128.6, .10, True) for x in np.linspace(-.46, .46, 11)])
m.add(rod(bar, .045 * U, 12, 1).paint(BR).use('metal'), 'chest')
for q_ in (1, -1):
    knob(bar[0 if q_ < 0 else -1] + A(q_ * .02, 0, 0) * U, A(q_, 0, 0), .075, 'chest')
WT = []
for i, (x, dz) in enumerate(((-.27, .20), (0, .40), (.27, .28))):
    p = front(x, 128.6, .20, True)
    b = m.bone(f'wt{i}', p, p - UP * .5 * U, 'chest'); WT.append(b)
    m.soft.append(dict(bones=[b], w=.45, gain=.8, amp=1.6, phase=i * 1.3, axis=(1, .4, 0), most=22))
    L_ = dz * U
    for k in range(int(L_ / (.062 * U)) + 1):                            # a chain of round links
        g = ring(.030 * U, .0105 * U, 12, 6, sharp=180).scale(.75, 1.25, 1)
        m.add(g.aim(p - UP * (.02 + .062 * k) * U, A(1, 0, 0) if k % 2 else A(0, 1, 0), UP).paint(BR).use('metal'), b)
    g = turned([(0, .0), (.045 * U, -.005 * U), (.105 * U, -.030 * U), (.118 * U, -.055 * U), (.112 * U, -.080 * U), (.108 * U, -.52 * U), (.118 * U, -.545 * U), (.105 * U, -.575 * U), (.04 * U, -.60 * U), (0, -.605 * U)], 24, C2)
    zq = g.v[:, 2] / U
    g.col[:, :3] = CU(1.0 + .9 * zq); g.tint(BR, ((zq > -.085) | (zq < -.52)) * 1.0)
    m.add(g.move(*(p - UP * (L_ + .03 * U))), b)
m.add(gearring(.15 * U, .06 * U, 12, .034 * U, .045 * U, k=5).paint(BR).use('metal').aim(front(0., 131.8, .10, True), unit(A(0, 1, .30)), UP), 'chest')
ember(front(0., 131.8, .125, True), unit(A(0, 1, .30)), .062, 'chest')

# ---------------------------------------------------------------- shoulders: two bells
for q_, sfx in SIDES:
    s_ = m.P['shoulder'] * [q_, 1, 1]
    e = unit(A(q_ * .60, -.02, .80))
    o = s_ + A(q_ * .06, 0, -.20) * U
    BS = 1.10
    half = lambda g_: weigh(g_, chest=.40, **{'upper_' + sfx[1]: .60})
    pf = spline(np.array([(.0, .80), (.22, .775), (.42, .68), (.54, .50), (.60, .28), (.66, .12), (.76, .0), (.80, -.03), (.79, -.065), (.74, -.055), (.60, .10), (.45, .42), (.05, .64)]), 3) * U * BS
    pf[:, 0] = np.maximum(pf[:, 0], 0)
    g = lathe(pf, 44, 1, 180).scale(1, .84, 1)
    z_ = g.v[:, 2] / U / BS
    g.col[:, :3] = CU(.30 + .85 * z_)
    m.add(half(g.use('metal').aim(o, e, FRONT)))
    t = np.linspace(0, 2 * pi, 48, endpoint=False)
    for r_, zr, w_ in ((.785, -.04, .030), (.628, .20, .012), (.605, .255, .012)):
        P = np.stack([r_ * U * cos(t), r_ * U * .84 * sin(t), 0 * t + zr * U], 1) * BS
        m.add(half(cord(P, np.stack([cos(t), sin(t), 0 * t], 1), w_ * U, 1, True, None, BR, 8).aim(o, e, FRONT)))
    m.add(half(turned([(.15 * U, .77 * U), (.16 * U, .81 * U), (.09 * U, .84 * U), (.06 * U, .87 * U), (.10 * U, .92 * U), (.10 * U, .96 * U), (.05 * U, .99 * U), (0, 1.0 * U)], 22, BR).scale(BS).aim(o, e, FRONT)))
# ---- arms: smooth sleeves of copper, broad cuffs
m.shell(lambda c: lo((c.up - .30) * 29, (.92 - c.up) * 29, c.arm + 1.5), .046, lambda c: CU(1.0 - .6 * c.up), BR, mat='metal', relax=8)
m.shell(lambda c: lo((c.fo - .10) * 24, (.98 - c.fo) * 24, c.arm), .056, lambda c: CU(.85 - .4 * c.fo), BR, mat='metal', relax=8, trim_r=.014, lift=lambda c: .070 * smoothstep(c.fo, .60, .10))
for q_, sfx in SIDES:
    o = m.limb('upper' + sfx, np.array([1.0]), np.array([pi]), np.array([.02 * U]))[0]
    n = unit(o - m.P['elbow'] * [q_, 1, 1])
    m.add(turned([(.15 * U, -.06 * U), (.165 * U, -.01 * U), (.12 * U, .055 * U), (.05 * U, .085 * U), (0, .09 * U)], 24, C2, res=2).aim(o, n, UP), 'fore' + sfx)

# ---------------------------------------------------------------- hips and legs: five broad tassets, column greaves
Z0 = ZC(98.0)
CY_ = m.P['hips'][1]
LEN = 1.72
PL = ((0, 25, .06, 1.12), (52, 32, .0, 1.0), (108, 34, .06, .95), (180, 38, .02, 1.05), (-108, 34, .06, .95), (-52, 32, .0, 1.0))
for i, (deg_, half_, lay_, ln) in enumerate(PL):
    a0 = math.radians(deg_)
    hw, hh = .50, LEN * ln / 2

    def fn(x, y, a0=a0, half_=half_, lay_=lay_, hh=hh, hw=hw):
        k = np.clip((y + hh) / (2 * hh), -.05, 1.05)
        a = a0 + math.radians(half_) * x / hw * (1 - .20 * k)
        rx, ry = .75 + .30 * k + lay_, .60 + .30 * k + lay_
        return np.stack([sin(a) * rx * U, CY_ - cos(a) * ry * U, Z0 - k * 2 * hh * U], -1)
    tp, md, bt = (fn(np.array(0.), np.array(v_)) for v_ in (-hh, 0, hh))
    b = f'ta{i}'
    m.bone(b, tp, md, 'hips'); m.bone(b + 'b', md, bt, b)
    m.soft.append(dict(bones=[b, b + 'b'], w=.8, gain=.15, amp=.5, phase=-a0, axis=(cos(a0), sin(a0), 0), most=10))

    def weights(y, b=b):
        u = smoothstep(np.asarray(y), -1.0, -.86); u2 = smoothstep(np.asarray(y), -.25, .35)
        return {'hips': 1 - u, b: u * (1 - u2), b + 'b': u * u2}
    pl = dish(fn, hw, hh, None, .060, lambda y: CU(.90 - .50 * y), .080, .19, 56, .035, out=lambda P: (P - A(0, CY_, 0)) * [1, 1, 0], weights=weights, inner=4)
    if i == 0:                                                           # the moon of the clock on the middle one
        c, n = pl(0, .22, .02); c, n = np.ravel(c), np.ravel(n)
        g = turned([(0, 0), (.20 * U, 0), (.215 * U, .016 * U), (.200 * U, .034 * U), (.182 * U, .026 * U), (0, .026 * U)], 34, BR)
        r_ = np.hypot(g.v[:, 0], g.v[:, 1]) / U
        g = [g, ]
        disc = lathe([(.182 * U, .027 * U), (.10 * U, .031 * U), (0, .032 * U)], 30, 1, 180).paint(B1).use('bone')
        moon = lathe([(.115 * U, .030 * U), (.105 * U, .044 * U), (.06 * U, .056 * U), (0, .060 * U)], 28, 1, 180).paint(BR1).use('bone')
        shade = lathe([(.105 * U, .030 * U), (.095 * U, .056 * U), (.05 * U, .068 * U), (0, .072 * U)], 28, 1, 180).move(.060 * U, .030 * U, 0).paint(B1).use('bone')
        for g_ in (*g, disc, moon, shade):
            g_ = g_.aim(c, n, UP); g_.w = ('map', weights(np.full(len(g_.v), .22 / hh)), 0); m.add(g_)
    else:
        pl.draw([(x, .74) for x in np.linspace(-.66, .66, 7)], .012, BR, 'metal', .004, .7, 3)
m._sk = [('ta', [math.radians(d % 360) for d, *_ in PL], -6)]
m.shell(lambda c: lo(96.0 - c.z, (1.0 - c.th) * 40, 26 - c.ax), .018, W1, None, mat='skin', relax=6)
m.shell(lambda c: lo((c.th - .30) * 40, (.86 - c.th) * 40, c.leg + 3), .052, lambda c: CU(1.05 - .7 * c.th), BR, mat='metal', relax=8, trim_r=.013)
m.shell(lambda c: lo((c.sh - .10) * 37, (.95 - c.sh) * 37, c.leg), .064, lambda c: CU(1.05 - .7 * c.sh), BR, mat='metal', relax=8, trim_r=.018, lift=lambda c: .045 * smoothstep(c.sh, .62, .95) + .02 * smoothstep(c.sh, .35, .1))
for t_ in (.30, .84):
    m.seam(lambda c, t_=t_: (c.sh - t_) * 37, lambda c: c.leg, .068, BR, .012, 'metal', lift=lambda c: .045 * smoothstep(c.sh, .62, .95) + .02 * smoothstep(c.sh, .35, .1))
_n0 = len(m.parts)
m.shoes(C0, '#3a2018', trim=BR)
for g in m.parts[_n0:_n0 + 2]:
    g.decimate(1700)
    g.col[:, :3] = CU(.25 + 3.2 * g.v[:, 2] / U); g.use('metal')
for q_, sfx in SIDES:
    o = m.limb('shin' + sfx, np.array([.0]), np.array([0.]), np.array([.055 * U]))[0]
    m.add(turned([(.20 * U, -.10 * U), (.225 * U, -.04 * U), (.19 * U, .035 * U), (.10 * U, .070 * U), (0, .078 * U)], 28, C2, res=2).scale(1, 1.12, 1).aim(o, FRONT, UP), 'shin' + sfx)
    t = np.linspace(0, 2 * pi, 32, endpoint=False)
    m.add(cord(np.stack([.226 * U * cos(t), .253 * U * sin(t), 0 * t - .040 * U], 1), np.stack([cos(t), sin(t), 0 * t], 1), .016 * U, 1, True, None, BR).aim(o, FRONT, UP), 'shin' + sfx)
    m.add(gearring(.085 * U, .030 * U, 10, .022 * U, .030 * U, k=5).paint(BR).use('metal').aim(o + FRONT * .082 * U, FRONT, UP), 'shin' + sfx)

# ---------------------------------------------------------------- the dial, on his left arm
RD = .485                                                               # its radius, metres
SC = A(.62, -.40, 1.0)
m.bone('shield', SC, SC + FRONT * .2, 'fore.L')
DI = lambda g_: m.add(g_.scale(.84).rot(0, 0, 180).aim(SC, FRONT, UP), 'shield')                    # parts are built looking along +z, twelve at +y
DI(turned([(0, -.045), (.30, -.040), (.43, -.030), (.470, -.020), (.488, .0), (.490, .018), (.478, .034), (.456, .040), (.440, .034), (.434, .022), (.42, .018)], 72, C1))
t = np.linspace(0, 2 * pi, 72, endpoint=False)
DI(cord(np.stack([.462 * cos(t), .462 * sin(t), 0 * t + .040], 1), A(0, 0, 1), .0100, 1, True, None, BR, 8))
DOME = lambda r: .018 + .030 * (1 - (np.asarray(r) / .434) ** 2)
g = lathe([(r, DOME(r)) for r in (.436, .40, .34, .27, .20, .13, .06, 0)], 72, 1, 180)
r_ = np.hypot(g.v[:, 0], g.v[:, 1])
g.col[:, :3] = ramp([(0, IV1), (.75, IV), (1, IV0)], r_ / .434)
DI(g.use('bone'))


def inlay(P2, w, col, mat='bone', lift=.0015, closed=False):
    """A fine raised line on the dial through 2D points."""
    P2 = np.asarray(P2, float)
    P = np.column_stack([P2, DOME(np.hypot(P2[:, 0], P2[:, 1])) + lift])
    return cord(P, A(0, 0, 1), w, .45, closed, None, col, 6, mat)


for r, w in ((.412, .0040), (.292, .0040)):
    DI(inlay(np.stack([r * cos(t), r * sin(t)], 1), w, INK if r > .3 else BR, 'bone' if r > .3 else 'metal', .0015, True))
STROKES = {0: 'XII', 3: 'III', 6: 'VI', 9: 'IX'}
for h in range(12):                                                      # the hours: clean strokes, true numerals at the four quarters
    a = pi / 2 - h * pi / 6
    e_, s2 = A(cos(a), sin(a)), A(sin(a), -cos(a))
    r0, r1 = .312, .392
    if h in STROKES:
        x, sp = 0, []
        for ch in STROKES[h]:
            wd = dict(I=.024, V=.046, X=.048)[ch]; sp.append((ch, x + wd / 2)); x += wd + .008
        for ch, xc in sp:
            xc -= (x - .008) / 2
            lines = dict(I=[(0, 0)], V=[(-.017, .0), (.017, .0)], X=[(-.017, .017), (.017, -.017)])[ch]
            for xt, xb in lines:
                DI(inlay([e_ * (r1 + (r0 - r1) * k) + s2 * (xc + xt + (xb - xt) * k) for k in np.linspace(0, 1, 5)], .0068, B0))
    else:
        DI(inlay([e_ * r for r in np.linspace(r0 + .012, r1 - .006, 5)], .0115, B0))
g = gearring(.150, .085, 16, .024, .014, k=5).paint(C1).use('metal'); g.v[:, 2] += DOME(.12) + .004
DI(g)
g = turned([(.105, 0), (.112, .012), (.100, .022), (.080, .022), (.072, .012), (0, .016)], 34, BR); g.v[:, 2] += DOME(.09)
DI(g)
g = lathe([(.060, .0), (.050, .016), (.028, .026), (0, .029)], 26, 1, 180)
g.col[:, :3] = ramp([(0, '#ffffff'), (.5, EM1), (1, '#4f9cf0')], np.hypot(g.v[:, 0], g.v[:, 1]) / .060); g.v[:, 2] += DOME(.05) + .010
DI(g.use('glow:' + EM))
DI(cord(np.stack([.385 * cos(t), .385 * sin(t), 0 * t - .034], 1), A(0, 0, -1), .0085, 1, True, None, BR, 8))      # its back is what his owner sees: a great wheel
g = gearring(.245, .195, 24, .026, .020, k=5).paint(BR).use('metal'); g.v[:, 2] -= .046
DI(g)
for k in range(6):
    a = k * pi / 3 + pi / 6
    DI(rod(np.array([(.05 * cos(a), .05 * sin(a), -.050), (.205 * cos(a), .205 * sin(a), -.046)]), .0125, 10, 1).paint(C2).use('metal'))
DI(turned([(0, -.082), (.030, -.080), (.052, -.070), (.064, -.054), (.066, -.040)], 26, BR))
for k in range(0):                                                      # behind: straps to the arm, four bolts
    a = pi / 4 + k * pi / 2
    knob(SC - FRONT * .031 + (A(1, 0, 0) * cos(a) + UP * sin(a)) * .28, -FRONT, .085, 'shield')


# ---------------------------------------------------------------- the two hands: blued steel with an open moon near the point
def hand_sword(name, side_, L, W):
    """A clock hand as a short sword, along the grip of a hand. L length of the blade, W its half width."""
    g_, ax, pn = m.grip[side_]
    sd = np.cross(ax, pn)
    B = lambda x, y, z: g_ + sd * x + pn * y + ax * z
    hb = 'hand.L' if side_ > 0 else 'hand.R'
    m.bone(name, B(0, 0, 0), B(0, 0, .5), hb)
    put = lambda g: m.add(g, name)
    put(turned([(0, -.105), (.018, -.103), (.024, -.092), (.018, -.080), (.0145, -.072), (.0155, .0), (.0145, .060), (.022, .066), (.022, .074)], 18, W1, 'skin').aim(B(0, 0, 0), ax, pn))
    put(turned([(0, -.112), (.020, -.108), (.027, -.095), (.020, -.080), (.013, -.076)], 18, BR).aim(B(0, 0, 0), ax, pn))
    put(gearring(.036, .012, 10, .012, .020, k=5).paint(BR).use('metal').aim(B(0, 0, .082), ax, pn))
    ember(B(0, 0, .082) + pn * .032, pn, .050, name); ember(B(0, 0, .082) - pn * .032, -pn, .050, name)
    zr = .10 + L * .70; R = W * 1.55                                       # the open moon
    def bl(z, w, th):
        P = np.array([B(0, 0, q) for q in z])
        g = sweep(P, pn, np.asarray(w), np.asarray(th), 0, 14, 0, True, .85)
        g.col[:, :3] = ramp([(0, B1), (.62, B1), (.80, B2), (1, '#e8f4ff')], np.abs(g.u))
        put(g.use('metal'))
    q = np.linspace(0, 1, 12)
    bl(.088 + q * (zr - R - .088 + .008), np.interp(q, [0, .10, .5, 1], [.55 * W, W, .86 * W, .48 * W]), np.interp(q, [0, 1], [.0105, .0085]))
    t_ = np.linspace(0, 2 * pi, 36, endpoint=False)
    P = np.array([B(R * .86 * sin(x), 0, zr + R * .86 * cos(x)) for x in t_])
    N_ = np.array([sd * sin(x) + ax * cos(x) for x in t_])
    g = cord(P, N_, .0125, 1.15, True, None, B1, 10)
    dd = ((g.v - B(0, 0, zr)) @ ax) ** 2 + ((g.v - B(0, 0, zr)) @ sd) ** 2
    g.col[:, :3] = ramp([(0, B1), (.6, B2), (1, '#e8f4ff')], np.clip((np.sqrt(dd) - R * .86 + .004) / .014, 0, 1))
    put(g)
    q = np.linspace(0, 1, 12)
    zt = zr + R * .92
    bl(zt - .004 + q * (.10 + L - zt), W * np.interp(q, [0, .28, .7, .93, 1], [.42, .92, .52, .20, .05]), np.interp(q, [0, .8, 1], [.0095, .007, .003]))
    return B, L


MB, ML = hand_sword('minute', -1, .80, .034)
HB_, HL = hand_sword('hour', 1, .56, .042)


# ---------------------------------------------------------------- effects: light of the hour
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


L0, L1, L2 = '#ffffff', '#bfe4ff', '#3f8cff'                            # light: core, body, edge


def cogline(R, w, teeth=0, h=.10, n=72, al=1.0, cols=(L0, L1, L2)):
    """A cog drawn in light in the XY plane: a bright line w wide with soft edges that runs round R, with round teeth of height h * R."""
    n = teeth * 8 if teeth else n
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rr = R * (1 + h * smoothstep(np.clip(cos(a * teeth) * 1.8, -1, 1) * .5 + .5, 0, 1)) if teeth else R + 0 * a
    P = np.stack([rr * cos(a), rr * sin(a)], 1)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([T[:, 1], -T[:, 0]], 1)
    v, c = [], []
    for k, col, a_ in ((-1, cols[2], 0), (-.42, cols[1], .9), (0, cols[0], 1), (.42, cols[1], .9), (1, cols[2], 0)):
        v.append(np.column_stack([P + N * w * k, 0 * a])); c.append(np.tile(np.append(rgb(col), a_ * al), (n, 1)))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)




L0_ = L0


def light(outline, z=0.0, c0=None, c1=None, al=.95):
    """A flat shape of light in the XY plane, bright in the middle."""
    o = np.asarray(outline, float); c = o.mean(0); k = len(o)
    v = np.vstack([[*c, z], np.column_stack([o, np.full(k, z)])])
    col = np.vstack([np.append(rgb(c0 or L0), al), np.tile(np.append(rgb(c1 or L1), al * .75), (k, 1))])
    return Geo(v, [(0, i + 1, (i + 1) % k + 1) for i in range(k)], col, mat='fx', sharp=180)


def dial_light(R, w=.045, ticks=True):
    """The face of the clock drawn in light, twelve at +y."""
    g = [cogline(R, w, n=60), cogline(R * .66, w * .45, n=48)]
    for h in range(12):
        a = pi / 2 - h * pi / 6
        e_, s2 = np.array([cos(a), sin(a)]), np.array([sin(a), -cos(a)])
        big = h % 3 == 0
        for off in ((-.045, .045) if big else (0,)):
            r0, r1, b = R * .73, R * .92, R * (.018 if big else .026)
            g.append(light([e_ * r0 + s2 * (off * R - b), e_ * r0 + s2 * (off * R + b), e_ * r1 + s2 * (off * R + b), e_ * r1 + s2 * (off * R - b)]))
    return many(g)


def hand_light(L, W):
    """A clock hand of light along +y, with its open moon."""
    zr, R = L * .70, W * 1.7
    t = np.linspace(0, 2 * pi, 24, endpoint=False)
    g = [light([(-W * .5, 0), (-W, L * .12), (-W * .5, zr - R), (W * .5, zr - R), (W, L * .12), (W * .5, 0)]), light([(-W * .5, zr + R), (-W, zr + R + L * .06), (0, L), (W, zr + R + L * .06), (W * .5, zr + R)])]
    o, i = np.stack([R * sin(t), zr + R * cos(t)], 1), np.stack([R * .55 * sin(t), zr + R * .55 * cos(t)], 1)
    v = np.vstack([np.column_stack([o, 0 * t]), np.column_stack([i, 0 * t])])
    g.append(Geo(v, [(k, (k + 1) % 24, 24 + (k + 1) % 24, 24 + k) for k in range(24)], np.vstack([np.tile(np.append(rgb(L1), .9), (24, 1)), np.tile(np.append(rgb(L0), .9), (24, 1))]), mat='fx', sharp=180))
    return many(g)


CK = A(0, .16, 1.34)                                                     # the clock of light that stands behind him at twelve
fxb('fx_clock', CK)
m.add(dial_light(1.02).aim(CK, FRONT, -UP), 'fx_clock')
for n, L_, W_, dy in (('fx_hm', .84, .030, .02), ('fx_hh', .58, .040, .04)):
    fxb(n, CK - FRONT * -dy)
    m.add(hand_light(L_, W_).aim(CK + FRONT * dy, FRONT, -UP), n)
END = A(0, -2.95, .03)
fxb('fx_floor', END)
m.add(dial_light(1.0, .055).move(*END), 'fx_floor')
for k in range(3):
    fxb(f'fx_wave{k}', END)
    m.add(cogline(1.0, .075 - .016 * k, n=64).move(*(END + UP * .01 * (k + 1))), f'fx_wave{k}')
fxb('fx_star', END + UP * .35)
g = [star(1.15, 4, .10, L0, L1).aim((0, 0, 0), FRONT, UP), star(.70, 8, .16, L0, L1).rot(0, 0, 22).aim(FRONT * .02, FRONT, UP), star(1.0, 4, .10, L0, L1).aim((0, 0, 0), A(1, 0, 0), UP)]
m.add(many(g).move(*(END + UP * .35)), 'fx_star')
BITS = []
for i in range(12):                                                      # the twelve hours fly up out of the blow
    fxb(f'fx_bit{i}', END + UP * .1)
    t = 2 * pi * i / 12
    BITS.append(A(sin(t), -cos(t), 0))
    g = petal((0, 0, -.11), UP, FRONT, .22, .055, 0, bud(8, .5, .6, .5), .026, 0, 8).paint(L1)
    m.add(g.use('glow:' + EM).rot(0, 0, 30 * i).move(*(END + UP * .1)), f'fx_bit{i}')
for k, (x, al) in enumerate(((-.10, 1), (.10, 1))):                      # the two cuts, from twelve down to the floor
    fxb(f'fx_cut{k}', (x, -1.45, 1.10))
    c = crescent(1.36 if k == 0 else 1.14, -4, 112, .42, (L0, L1, L2), 36, .92)
    c.v = np.stack([0 * c.v[:, 0], c.v[:, 0], c.v[:, 1]], 1) + A(x, -1.45, 1.10)
    m.add(c, f'fx_cut{k}')
for k in range(4):                                                       # the bells: rings of sound from the shoulders
    q_ = (1, -1)[k % 2]
    p = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .08, 0, .08)
    n = unit(A(q_ * .60, -.02, .80))
    fxb(f'fx_bell{k}', p)
    m.add(cogline(.26, .030, n=44).aim(p, n, FRONT), f'fx_bell{k}')
GC = A(.0, -.66, .98)                                                    # where the dial stands when it guards
fxb('fx_guard', GC)
m.add(many([cogline(.96, .055, n=72), cogline(1.06, .020, n=60)]).aim(GC - FRONT * .02, FRONT, UP), 'fx_guard')
fxb('fx_clash', GC)
m.add(many([star(1.05, 12, .13, L0, L1), cogline(.42, .05)]).aim(GC + FRONT * .16, FRONT, UP), 'fx_clash')
fxb('fx_ground', (0, 0, .025))
m.add(dial_light(.92, .05).rot(0, 0, 180).move(0, 0, .025), 'fx_ground')
for n, L_, W_, dz in (('fx_gm', .74, .028, .035), ('fx_gh', .50, .036, .045)):
    fxb(n, (0, 0, dz))
    m.add(hand_light(L_, W_).rot(0, 0, 180).move(0, 0, dz), n)


# ---------------------------------------------------------------- posture and moves
def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def vcurve(f, t):
    x = sorted(t)
    return np.array([pchip(x, [t[k][i] for k in x], float(f)) for i in range(3)])


def turn_to(n, up, n0=FRONT, u0=UP):
    """Rotation that carries the pair (n0, u0) to (n, up)."""
    n, up = unit(n), np.asarray(up, float); up = unit(up - n * (up @ n)); u0 = unit(u0 - n0 * (u0 @ n0))
    M0, M1 = np.stack([n0, u0, np.cross(n0, u0)], 1), np.stack([n, up, np.cross(n, up)], 1)
    return Matrix((M1 @ M0.T).tolist()).to_quaternion()


FM = m.P['elbow'] * .42 + m.P['wrist'] * .58                             # the middle of the left forearm
N0 = (.80, -.62, .24)


def shield(a, f, face=None, own=None):
    """The dial rides on the left forearm but looks where it should. own = (weight, centre, normal, scale) lets it fly."""
    n = unit(vcurve(f, face) if face else A(*N0))
    p, W, sc = np.array(a.at('fore.L', FM)) + n * .125, turn_to(n, UP), 1.0
    if own and own[0] > 1e-3:
        w, c, n1, s1 = own
        p, W, sc = p + (np.asarray(c) - p) * w, W.slerp(turn_to(n1, UP), min(max(w, 0), 1)), 1 + (s1 - 1) * w
    a.put('shield', p, W, sc)


def pendulum(a, f, L, n, amp=None):
    a._set('pend', Quaternion((0, 1, 0), math.radians(17 * (curve(f, amp) if amp else 1) * math.sin(2 * pi * n * f / L))))


GLASS = lambda L: {f: {'fx_glass': dict(scale=1)} for f in (0, L)}


def ready(k=0.0):
    p = m.fight(1, .16 + .035 * k, 1.0, 24 + 2 * k, 3)
    p['head'] = (p['head'][0] - 1 + 2 * k, 0, p['head'][2] - 2 * k)
    m.hold(p, -1, (-.47 - .006 * k, -.22, .90 + .012 * k), (-.52, -.72, -.36 + .02 * k), (.7, -.3, -.5), (-.9, .7, -.2))
    m.hold(p, 1, (.45 + .006 * k, -.27, .92 + .012 * k), (.10, -.48, -.86), (-.8, -.4, .1), (.9, .8, -.1))
    return p


READY = ready()
m.stance(READY)
m.play('idle', 90, {0: READY, 45: ready(1)}, {**m.blink(GLASS(90), 26, 70, shut=.3)}, lambda a, f: (shield(a, f), pendulum(a, f, 90, 2)), loop=True, step=3)

ATT, HIT = 78, 33
Y = lambda y: y / U


def both_up(y, deep, z=1.78, lean=-3, tilt=.08, hop=0.0, lead=1, wide=.8):
    """Both hands on twelve."""
    p = m.fight(lead, deep, wide, 6, lean, (0, Y(y)))
    if hop:
        h = p['hips']; h['loc'] = (h['loc'][0], h['loc'][1], h['loc'][2] + hop)
        an = m.P['ankle'][2]
        m.place(p, 'leg.L', (.15, y - .30, an + hop * 1.3), (.3, -1, .1), quat((14, 0, 6)))
        m.place(p, 'leg.R', (-.15, y + .26, an + hop * 1.1), (-.3, -1, .1), quat((34, 0, -8)))
    m.hold(p, -1, (-.105, y - .10, z), (tilt, .05 + lean * .01, 1), (.9, -.3, 0), (-1, -.1, .1))
    m.hold(p, 1, (.105, y - .10, z - .02), (-tilt, .05 + lean * .01, 1), (-.9, -.3, 0), (1, -.1, .1))
    p['head'] = (-10, 0, p['head'][2])
    return p


GATHER = m.fight(1, .50, .95, 34, 12, (0, Y(.12)))
m.hold(GATHER, -1, (-.44, .20, .80), (-.35, .55, -.55), (.6, 0, -.8), (-1, .5, .2)); m.hold(GATHER, 1, (.30, -.38, .82), (-.62, -.50, -.45), (-.6, .2, -.6), (1, .3, .1))
TWELVE, TWELVE2 = both_up(-.10, .06), both_up(-.04, .02, 1.80, -7, .05)
LEAP = both_up(-.72, .10, 2.02, 2, .06, .24)


def struck(k=0.0):
    p = m.fight(1, .92 + .06 * k, 1.35, 10, 24, (0, Y(-1.42)))
    m.hold(p, -1, (-.13, -2.02, .66 - .03 * k), (.10, -.94, -.42), (.9, 0, -.3), (-1, .2, .3)); m.hold(p, 1, (.13, -2.04, .62 - .03 * k), (-.10, -.92, -.46), (-.9, 0, -.3), (1, .2, .3))
    p['head'] = (-22, 0, p['head'][2])
    return p


RISE = m.fight(1, .35, 1.0, 16, 6, (0, Y(-1.38)))
m.hold(RISE, -1, (-.42, -1.66, .84), (-.45, -.75, -.30), (.7, -.3, -.5), (-.9, .7, -.2)); m.hold(RISE, 1, (.42, -1.68, .84), (.05, -.60, -.75), (-.8, -.4, .1), (.9, .8, -.1))
BACKHOP = ready()
for b in ('hips',):
    h = dict(BACKHOP[b]); h['loc'] = (h['loc'][0], h['loc'][1] - .70, h['loc'][2] + .13); BACKHOP[b] = h
an_ = m.P['ankle'][2]
m.place(BACKHOP, 'leg.L', (.10, -.92, an_ + .16), (.4, -1, .1), quat((22, 0, 8))); m.place(BACKHOP, 'leg.R', (-.14, -.50, an_ + .13), (-.6, -.9, .1), quat((26, 0, -40)))
m.hold(BACKHOP, -1, (-.49, -.92, 1.02), (-.55, -.70, -.25), (.7, -.3, -.5), (-.9, .7, -.2)); m.hold(BACKHOP, 1, (.47, -.95, 1.04), (.10, -.52, -.80), (-.8, -.4, .1), (.9, .8, -.1))

K = m.blink(GLASS(ATT), HIT + 1, shut=.4)
show(K, 'fx_clock', (9, .25, (0, 0, 0), (0, -40, 0)), (15, 1.0, (0, 0, 0), (0, 0, 0)), (24, 1.04, (0, 0, 0), (0, 0, 0)), (28, 1.35, (0, -.15, 0), (0, 0, 0)), (31, 0, (0, -.3, 0), (0, 0, 0)))
show(K, 'fx_hm', (10, .4, (0, 0, 0), (0, -250, 0)), (15, 1.0, (0, 0, 0), (0, -130, 0)), (21, 1.0, (0, 0, 0), (0, 0, 0)), (24, 1.1, (0, 0, 0), (0, 0, 0)), (28, 1.3, (0, -.15, 0), (0, 0, 0)), (30, 0, (0, -.2, 0), (0, 0, 0)))
show(K, 'fx_hh', (10, .4, (0, 0, 0), (0, -110, 0)), (15, 1.0, (0, 0, 0), (0, -60, 0)), (21, 1.0, (0, 0, 0), (0, 0, 0)), (24, 1.1, (0, 0, 0), (0, 0, 0)), (28, 1.3, (0, -.15, 0), (0, 0, 0)), (30, 0, (0, -.2, 0), (0, 0, 0)))
for k in range(4):                                                       # the stroke of twelve, heard before it falls
    t = 21 + 3 * (k // 2)
    show(K, f'fx_bell{k}', (t, .5, (0, -.10, .05)), (t + 4, 1.25, (0, -.40 if k > 1 else -.10, .10)), (t + 7, 1.7, (0, -.70 if k > 1 else -.35, .15)), (t + 8, 0, (0, -.75 if k > 1 else -.4, .15)))
for k in range(2):
    show(K, f'fx_cut{k}', (HIT - 3, (1, .8, .8), (0, .10, .10), (-40, 0, 0)), (HIT - 1, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 2, 1.05, (0, 0, 0), (6, 0, 0)), (HIT + 6, (.2, 1.08, 1.08), (0, 0, 0), (10, 0, 0)), (HIT + 7, 0, (0, 0, 0), (10, 0, 0)))
show(K, 'fx_floor', (HIT - 1, .15, (0, 0, 0), (0, 0, 0)), (HIT + 4, 1.05, (0, 0, 0), (0, 0, 0)), (HIT + 14, 1.10, (0, 0, 0), (0, 0, 0)), (HIT + 21, 0, (0, 0, 0), (0, 0, 0)))
for k in range(3):
    t = HIT + 3 * k
    show(K, f'fx_wave{k}', (t, .15), (t + 5, 1.15 + .15 * k), (t + 10, 1.65 + .15 * k), (t + 13, (1.8 + .15 * k, 1.8 + .15 * k, .2)), (t + 14, 0))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 1, 1.2), (HIT + 4, 1.0, (0, 0, .05)), (HIT + 10, 0, (0, 0, .15)))
for i, d in enumerate(BITS):
    show(K, f'fx_bit{i}', (HIT, .4, tuple(d * .15)), (HIT + 5, 1.1, tuple(d * .70 + UP * .75)), (HIT + 12, 1.0, tuple(d * .98 + UP * (1.05 + .12 * (i % 2)))), (HIT + 21, 0, tuple(d * 1.12 + UP * .95)))
BKP = A(0, m.P['chest'][1], 0) + UP * ZC(117)                             # while both hands strike, the dial hangs on his back


def twelve(a, f):
    w = curve(f, {0: 0, 4: 0, 14: 1, 54: 1, 67: 0, ATT: 0})
    c = a.d('chest')
    R3 = c.to_quaternion()
    p = np.array(c @ Vector(BKP + A(0, .31, 0))) + A(.42, .10, 0) * math.sin(pi * w)
    shield(a, f, None, (w, p, np.array(R3 @ Vector((.06, 1, .05))), .92))
    pendulum(a, f, ATT, 2)


m.play('attack', ATT, {8: GATHER, 17: TWELVE, 24: TWELVE2, 29: LEAP, HIT: struck(), HIT + 4: struck(1), 48: struck(.6), 56: RISE, 64: BACKHOP, 70: READY}, K, twelve, hit=HIT)

DEF, GA, GB, BL = 68, 14, 48, 30


def guard(y, sq):
    p = m.fight(1, sq, 1.05, 14, 10, (0, Y(y)))
    p['head'] = (-4, 0, p['head'][2])
    for q_, l in ((1, 'arm.L'), (-1, 'arm.R')):
        m.place(p, l, (q_ * .20, -.40 + y, 1.02), (q_ * 1, .3, -.5), quat((-72, 0, q_ * 20)) if q_ > 0 else quat((-72, 0, q_ * 20)))
    return p


RAISE, PUSH = guard(0, .42), guard(.13, .58)
AXES = {'minute': m.grip[-1], 'hour': m.grip[1]}


def stopped(a, f):
    """The dial leaves his arm, stands before him and grows; the swords fly back to it as its hands, run round, and stop at the blow."""
    w = curve(f, {0: 0, 3: 0, 11: 1, GB + 3: 1, GB + 13: 0, DEF: 0})
    push = .13 * curve(f, {0: 0, BL - 1: 0, BL + 2: 1, BL + 12: .3, GB: 0, DEF: 0})
    big = 1.95 + .10 * curve(f, {0: 0, BL - 1: 0, BL + 2: -1, BL + 7: .4, BL + 12: 0, DEF: 0})
    n = unit(FRONT + UP * .06)
    C = GC + A(0, push, 0)
    shield(a, f, None, (w, C, n, big))
    v = curve(f, {0: 0, 5: 0, GA: 1, GB + 1: 1, GB + 10: 0, DEF: 0})
    if v > 1e-3:
        for name, side_, ang, lift, sc in (('minute', -1, {0: -110, 8: -110, GA: -60, BL - 1: 720, BL: 720, DEF: 720}, .120, .80), ('hour', 1, {0: 40, 8: 40, GA: 70, BL - 1: 360, BL: 360, DEF: 360}, .150, .84)):
            t = math.radians(curve(f, ang))
            u = unit(UP - n * (UP @ n)); s_ = np.cross(u, n)
            d = u * math.cos(t) + s_ * math.sin(t)
            g_, ax, pn = AXES[name]
            p0, q0 = a.at(name, a.h[name]), a.d(name).to_quaternion()
            Q = turn_to(n, d, pn, ax)
            if q0.dot(Q) < 0:
                Q = -Q
            k = min(max(v, 0), 1)
            a.put(name, p0.lerp(Vector(C + n * lift), k) + Vector((0, -.35, .1)) * math.sin(pi * k), q0.slerp(Q, k), 1 + (sc - 1) * k)
    pendulum(a, f, DEF, 3, {0: 1, 10: 1, BL - 1: .8, BL + 1: 0, GB: 0, GB + 6: 1, DEF: 1})


K = m.blink(GLASS(DEF), BL, 60, shut=.3)
show(K, 'fx_guard', (GA - 3, .3, (0, 0, 0), (0, 0, 0)), (GA + 3, 1.0), (BL - 1, .98), (BL + 2, 1.12, (0, .13, 0)), (BL + 10, 1.0, (0, .05, 0)), (GB, 1.0), (GB + 6, 0))
show(K, 'fx_clash', (BL - 1, .3, (0, 0, 0), (0, 0, 0)), (BL + 1, 1.15, (0, .05, 0), (0, 0, 0)), (BL + 4, .9, (0, .13, 0), (0, 0, 0)), (BL + 9, 0, (0, .1, 0), (0, 0, 0)))
for k in range(4):
    t = BL + 1 + 3 * (k // 2)
    show(K, f'fx_bell{k}', (t, .5, (0, -.05, 0)), (t + 4, 1.2, (0, -.05, .04)), (t + 7, 1.6, (0, -.05, .08)), (t + 8, 0, (0, -.05, .08)))
m.play('defend', DEF, {12: RAISE, BL - 1: RAISE, BL + 3: PUSH, BL + 13: RAISE, GB: RAISE}, K, stopped, guard=(GA, GB))


# ---- summon: the clock stands shut, head bowed behind its crossed hands. On the floor the hour runs round to twelve; it strikes, and he opens
def shut_(k=0.0):
    p = m.stand(1, 0, .75, 0, .4)
    p['hips'] = dict(rot=(2, 0, 0), loc=(0, .03, -.035 * U)); p['spine'], p['chest'] = (5, 0, 0), (5 - 2 * k, 0, 0)
    p['neck'], p['head'] = (12, 0, 0), (16 - 5 * k, 0, 0)
    for q_, l in ((1, 'leg.L'), (-1, 'leg.R')):
        m.place(p, l, (q_ * .15, .02, m.P['ankle'][2]), (q_ * .2, -1, 0), q_ * 14)
    m.hold(p, -1, (-.09, -.40, 1.10), (.38, -.02, .92), (.2, 1, 0), (-1, .1, -.6))
    m.hold(p, 1, (.09, -.46, 1.10), (-.38, -.02, .92), (-.2, 1, 0), (1, .1, -.6))
    return p


SUM, ST = 58, 23
OPEN = m.stand(1, -6, 1.35, 4, .5); OPEN['chest'] = (-9, 3, 4); OPEN['head'] = (-10, 0, 3)
m.hold(OPEN, -1, (-.50, -.16, 1.28), (-.55, -.20, .85), (.5, -.8, .1), (-.8, .5, -.7))
m.hold(OPEN, 1, (.50, -.22, 1.12), (.55, -.35, .70), (-.6, -.6, .3), (.9, .6, -.6))
K = GLASS(SUM)
for f_, v in ((0, .02), (ST - 1, .02), (ST + 1, 1.5), (ST + 8, 1.1), (44, 1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_ground', (1, .2), (6, 1.0), (ST - 1, 1.0), (ST + 3, 1.2), (40, 1.08), (47, 0))
show(K, 'fx_gm', (3, .4, (0, 0, 0), (0, 0, 0)), (7, 1.0, (0, 0, 0), (0, 0, -100)), *[(f_, 1.0, (0, 0, 0), (0, 0, -100 - 620 * float(smoothstep(f_, 7, ST - 1)))) for f_ in range(9, ST - 1, 2)], (ST - 1, 1.0, (0, 0, 0), (0, 0, -720)), (ST + 3, 1.2, (0, 0, 0), (0, 0, -720)), (40, 1.05, (0, 0, 0), (0, 0, -720)), (46, 0, (0, 0, 0), (0, 0, -720)))
show(K, 'fx_gh', (3, .4, (0, 0, 0), (0, 0, 60)), (7, 1.0, (0, 0, 0), (0, 0, 55)), (ST - 1, 1.0, (0, 0, 0), (0, 0, 0)), (ST + 3, 1.2), (40, 1.05), (46, 0))
for k in range(4):
    t = ST + 2 * (k // 2)
    show(K, f'fx_bell{k}', (t, .5), (t + 4, 1.1, (0, 0, .05)), (t + 7, 1.45, (0, 0, .10)), (t + 8, 0, (0, 0, .11)))
home = tuple(CK * 0 + A(0, .30, .08))
show(K, 'fx_clock', (ST - 1, .3, home), (ST + 4, 1.06, home), (ST + 13, 1.0, home), (ST + 20, 0, home))
S0 = shut_()
m.play('summon', SUM, {0: S0, ST - 5: shut_(1), ST - 1: S0, ST + 5: OPEN, 40: OPEN, SUM: READY}, K,
       lambda a, f: (shield(a, f, {0: (.35, -.9, .1), ST - 1: (.35, -.9, .1), ST + 5: (.75, -.62, .25), 40: (.75, -.62, .25), SUM: N0}), pendulum(a, f, SUM, 3, {0: 0, ST - 1: 0, ST + 3: 1.2, SUM: 1})))

def thin(ratio=.41, least=900):
    """Dense tailored parts give up triangles; colours stay, weights are read from the nearest old point."""
    m._dress(); [f._dress() for f in m._forms]
    for g in m.parts:
        n = sum(len(q) - 2 for q in g.f)
        if g.fx or g.mat in ('hair', 'cloth') or n < least or g.w[1] == ['shield'] or any(b.startswith('ta') for b in g.w[1]):
            continue
        v0, w0 = g.v.copy(), g.w
        g.decimate(int(n * ratio))
        if w0[0] == 'map':
            kd = KDTree(len(v0))
            for i, p in enumerate(v0):
                kd.insert(p, i)
            kd.balance()
            near = [kd.find(p)[1] for p in g.v]
            g.w = ('map', {b: np.broadcast_to(x, len(v0))[near] for b, x in w0[1].items()}, 0)


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    if 'sizes' in args:
        thin()
        L = sorted(((sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[0] if g.w else '') for g in m.parts), key=lambda x: -x[0])
        print(sum(x[0] for x in L), 'fx', sum(x[0] for x in L if 'fx' in x[2]), L[:36])
    elif args and args[0].endswith('.png'):
        clip, *fr = [x for x in args[1:] if x not in ('body', 'close')] or ['']
        v = (('body', 25, 5), ('body', 155, 10), ('body', 90, 5), ('head', 25, 3), ('chest', 20, 4), ('chest', 160, 10))
        v = v[:3] if 'body' in args else v[3:] if 'close' in args else v
        m.preview(args[0], [('body', 40, 14)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if fr else 640)
    else:
        thin(.74, 800)
        m.finish(card=eval(os.environ['CARD']) if 'CARD' in os.environ else dict(clip='summon', frame=36, yaw=16, pitch=-4, zoom=1.2, shift=(0, .0)), ao=0 if '--draft' in sys.argv else .35, ao_tint='#7a3a26', soft=1)
