"""Grappolin, Masked Baron of the Ring: a mighty wrestler, covered from crown to soles. His laced leather mask carries a badger's stripes, a collar of
badger fur lies on a short heavy cape, and his champion's belt is as large as a shield: he fights behind it. Attack: he charges and throws himself with
both arms; ropes of light close round what he catches. Defend: forearms crossed behind the belt, the ropes of the ring spring up.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Human('grappolin', 'Grappolin, Masked Baron of the Ring', H=1.86, build=dict(mix=1.22, wide=1.26, legs=.96, jaw=1.0, heads=7.3, arm=1.16), deck='Sports', role='small', attribute='EARTH', type='Beast-Warrior',
          level=3, atk=1200, defense=2000, accent='#ffb347', range='melee', reach=3.2,
          lore='He has lost his title only once, to a door that opened inwards. The ring he wrestles in has no fourth side: those who climb in find the ropes on every one of them.')
m.budget = 120000
U = m.U
HC = m.HC
O0, O1, O2, O3 = '#a63e08', '#ee6f17', '#ff9438', '#ffc27d'            # the deck's orange, dark to light
W0, W1 = '#cfc6bb', '#fffaf1'                                           # white leather and tape
K0, K1, K2 = '#17161d', '#2c2a36', '#57546a'                            # charcoal
G0, G1, G2 = '#94601a', '#e8b03e', '#ffe9a8'                            # gold of the belt
AMB = '#ffb52e'
SIDES = ((1, '.L'), (-1, '.R'))
gs = lambda q, s: np.exp(-(q / s) ** 2)
ux = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
hp = lambda x, y, z: HC + A(x, y, z) * U
_add = m.add


def _keep(g, *a, **kw):
    out = _add(g, *a, **kw)
    out.keep = getattr(g, 'keep', False)
    return out


m.add = _keep


def kp(g):
    g.keep = True
    return g


def turn(prof, seg=28, res=1, k=U):
    return lathe([(r * k, z * k) for r, z in prof], seg, res, 180)


def line(P, N, w, h=.006, col=K1, mat='bone', ends=True):
    """A flat raised line, open at its back: seams, laces, engraving. w = full width, h = height, in heads."""
    P, N = np.asarray(P, float), np.broadcast_to(np.asarray(N, float), np.shape(P))
    T = ux(np.gradient(P, axis=0)); N = ux(N - T * (N * T).sum(1, keepdims=True)); Sd = np.cross(T, N)
    n = len(P); k = np.linspace(0, 1, n)
    f = np.minimum(1, .25 + 6 * np.minimum(k, 1 - k)) if ends else np.ones(n)
    rows = [P + Sd * (x * w * U * .5 * f)[:, None] + N * (z * h * U * f)[:, None] for x, z in ((-1, -.6), (-.62, .8), (0, 1), (.62, .8), (1, -.6))]
    v = np.array(rows)
    i = np.arange(5 * n).reshape(5, n)
    g = Geo(v.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), mat=mat, sharp=180)
    if (g.normals() * np.tile(N, (5, 1))).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col)


def onbody(pts, off, w, col, back=False, h=.007, mat='bone', part='trunk'):
    """A line on the body through (x, z) in cm."""
    q = spline(np.array([(x, 0, z) for x, z in pts], float), 6)
    s_ = [s for s in (m.spot(x, z, back, part) for x, _, z in q) if s]
    if len(s_) < 4:
        return
    P, N, W = (np.array([x[i] for x in s_]) for i in range(3))
    P, N, W = m._smooth_line(P + N * off * U, N, W, False, 3, .05 * U)
    m._put(line(P, N, w, h, col, mat), np.tile(W, (5, 1)))


def grid(P, N, col, mat):
    """An open sheet through the points P (rows x columns x 3), its front towards N."""
    r, c = P.shape[:2]
    i = np.arange(r * c).reshape(r, c)
    g = Geo(P.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), mat=mat, sharp=180)
    if (g.normals() * N.reshape(-1, 3)).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    if col is not None:
        g.paint(col)
    return g


m.hands(left=112, right=112)
m.suit(K1, lines=False)


# ================================================================ the mask: one smooth leather head, stripes and panels laid on it
def relief(x, z):
    """How far the face stands out, in heads."""
    ax = np.abs(x)
    u = np.clip((ax - .02) / .30, 0, 1)
    zb = .070 + .115 * u
    brow = .058 * gs(z - zb, .042) * smoothstep(ax, .0, .05) * smoothstep(ax, .42, .29)
    sock = -.050 * gs(ax - .180, .105) * gs(z + .002 - .20 * (ax - .18), .055)
    nl = np.clip((.10 - z) / .26, 0, 1)
    nose = (.030 + .095 * nl ** 1.1) * np.exp(-(ax / (.046 + .040 * nl)) ** 2.4) * smoothstep(z, .16, .06) * smoothstep(z, -.215, -.165)
    cheek = .036 * gs(ax - .270, .10) * gs(z + .09 - .2 * (ax - .27), .06)
    muzz = .060 * np.exp(-(ax / .21) ** 2.6) * gs(z + .32, .13)
    return brow + sock + nose + cheek + muzz


def srf(d, h=0.0):
    """Where the direction d (any length) leaves the head, h heads above it; in heads from its middle."""
    d = ux(np.asarray(d, float))
    x, y, z = d[..., 0], d[..., 1], d[..., 2]
    low, fr = smoothstep(-z, .05, 1.0), y < 0
    r = np.stack([x * .425 * (1 - .20 * low ** 1.4), y * np.where(fr, .440, .485 * (1 - .12 * low)), z * np.where(z > 0, .555, .560)], -1)
    az = np.arctan2(x, -y)
    out = np.stack([np.sin(az), -np.cos(az), 0 * az], -1) * smoothstep(np.cos(az), .15, .55)[..., None]
    r = r + out * (relief(az * .42, r[..., 2]) * smoothstep(np.abs(z), 1.0, .80))[..., None]
    return r + d * np.asarray(h, float)[..., None] if np.ndim(h) else r + d * h


def nrm(d):
    d = ux(np.asarray(d, float))
    a = ux(np.cross(d, np.where(np.abs(d[..., 2:3]) < .9, A(0, 0, 1), A(0, 1, 0)))); b = np.cross(d, a)
    e = .02
    n = ux(np.cross(srf(d + a * e) - srf(d - a * e), srf(d + b * e) - srf(d - b * e)))
    return n * np.sign((n * d).sum(-1, keepdims=True))


dirp = lambda ph, la: np.stack([np.sin(la) + 0 * ph, -np.cos(ph) * np.cos(la), np.sin(ph) * np.cos(la)], -1)      # ph: 0 face, pi/2 crown, pi back; la: to his left
at_ = lambda x, z: (lambda az: np.stack([np.sin(az), -np.cos(az), 0 * az], -1) * np.sqrt(np.clip(1 - (z / .558) ** 2, 0, 1))[..., None] + np.stack([0 * z, 0 * z, z / .558], -1))(np.asarray(x, float) / .42)      # a direction from the place x, z on the face


def lay(dirs, h, col, mat='skin', sink=.012):
    """A panel of leather on the head: dirs = rows x columns of directions. Its rim goes down into the head."""
    r, c = dirs.shape[:2]
    D = np.concatenate([dirs[:1], dirs, dirs[-1:]]); D = np.concatenate([D[:, :1], D, D[:, -1:]], 1)
    H = np.full(D.shape[:2], h); H[0], H[-1], H[:, 0], H[:, -1] = -sink, -sink, -sink, -sink
    P = srf(D) + nrm(D) * H[..., None]
    return grid(P, D, col, mat)


def seam(d, h, w, col=K1, hh=.007, mat='bone'):
    d = np.asarray(d, float)
    n = nrm(d)
    g = line((srf(d) + n * h) * U, n, w, hh, col, mat)
    g.v /= U
    return g


def head(nu=72, nv=46, fine=True):
    """Every part of the masked head, in heads from its middle."""
    out = []
    az, el = np.linspace(-pi, pi, nu, endpoint=False), np.linspace(-pi / 2, pi / 2, nv)
    ds = [np.stack([np.sin(az) * np.cos(e), -np.cos(az) * np.cos(e), np.sin(e) + 0 * az], -1) for e in el[1:-1]]
    g = rings([srf(A(0, 0, -1.))[None]] + [srf(d) for d in ds] + [srf(A(0, 0, 1.))[None]])
    if (g.normals() * g.v).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    g.col[:, :3] = ramp([(0, W0), (1, W1)], (g.v[:, 2] + .5) / .8)
    d = ux(g.v); x_, z_ = np.arctan2(d[:, 0], -d[:, 1]) * .42, g.v[:, 2]
    g.tint('#0d0c12', (d[:, 1] < 0) * np.clip(.95 * gs(np.abs(x_) - .18, .085) * gs(z_ - .0 - .2 * (np.abs(x_) - .18), .045), 0, 1))
    out.append(kp(g.use('skin')))
    n1 = 46 if fine else 18
    for q in (1, -1):                                                   # the badger's stripes: from the snout over eye and crown to the nape
        ph = np.linspace(-.37, pi + .55, n1)
        c = np.interp(ph, (-.37, .0, .5, 1.4, 2.6, 3.7), (.31, .44, .45, .42, .43, .36))
        w = np.interp(ph, (-.37, -.2, .1, .7, 1.6, 3.0, 3.7), (.05, .13, .22, .20, .19, .20, .15))
        la = c[:, None] + w[:, None] * np.linspace(-1, 1, 9 if fine else 5)
        g = lay(dirp(ph[:, None], q * la), .022, None)
        g.col[:, :3] = ramp([(0, K0), (1, K1)], .5 + .5 * g.v[:, 2])
        x_, z_ = np.arctan2(g.v[:, 0], -g.v[:, 1]) * .42, g.v[:, 2]
        out.append(g)
        if fine:
            for s_ in (-1, 1):
                out.append(seam(dirp(ph, q * (c + s_ * w * 1.02)), .020, .020, G1, .008, 'metal'))
        ex, e0 = .196, .010                                             # the eyes: angry, lit from behind
        t = np.linspace(0, 2 * pi, 24, endpoint=False)
        ox = np.cos(t) * .108; oz = np.where(np.sin(t) > 0, .55, 1.0) * np.sin(t) * .050 * (1 - .30 * np.cos(t)) + .34 * ox
        for k, l, col, mt in ((1.36, .050, W1, 'bone'), (1.12, .058, K0, 'bone'), (.92, .065, AMB, 'glow:' + AMB), (.42, .072, '#fff6d8', 'glow:#ffe9a8')):
            d = at_(q * (ex + ox * k), e0 + oz * k)
            c0 = at_(np.array(q * ex), np.array(e0))
            n = nrm(c0)
            mid = srf(c0) + n * l
            P = np.array([mid + (p - mid) - n * ((p - mid) @ n) * .55 for p in srf(d) + n * l])
            g = Geo(np.vstack([P, P.mean(0) + n * .006]), [(i, (i + 1) % 24, 24) for i in range(24)], sharp=180)
            if (g.normals() @ n).sum() < 0:
                g.f = [f[::-1] for f in g.f]
            g = g.paint(col).use(mt); g.eye = q
            out.append(g)
    # the orange jaw guard with its mouth grille, and the orange shield on the brow
    a = np.linspace(-1, 1, 21 if fine else 11); b = np.linspace(0, 1, 9 if fine else 6)
    jw = lambda a, b: at_(a * (.29 + .05 * b), -.53 + .035 * np.abs(a) ** 2 + (.295 + .05 * np.exp(-(a / .34) ** 2) - .055 * np.abs(a) ** 2) * b)      # its corners point down: he does not smile
    g = lay(jw(*np.meshgrid(a, b)), .026, None)
    g.col[:, :3] = ramp([(0, O0), (.5, O1), (1, O2)], (g.v[:, 2] + .52) / .34)
    out.append(g)
    if fine:
        out.append(seam(jw(a, 0 * a + 1.0), .026, .026, W1, .010))
        for i in range(-2, 3):
            z = np.linspace(-.43 + .010 * abs(i), -.315 - .006 * abs(i), 6)
            out.append(seam(at_(0 * z + i * .046, z), .027, .024, K0, .006))
        for q in (1, -1):
            out.append(seam(at_(np.linspace(.17, .20, 8) * q, np.linspace(-.47, -.30, 8)), .027, .012, O0, .005))
    # the snout ends in a black nose
    a = np.linspace(-1, 1, 9)
    ns = lambda a, b: at_(a * (.098 - .030 * b), -.178 + .085 * b + .018 * np.abs(a) ** 2)
    g = lay(ns(*np.meshgrid(a, np.linspace(0, 1, 6))), .020, K0, 'bone')
    out.append(g)
    return out


for g in head():
    e_ = getattr(g, 'eye', 0)
    g.v = HC + g.v * U
    if e_ and 'eye.L' not in m.bones:
        for q, n_ in SIDES:
            c = HC + srf(at_(np.array(q * .182), np.array(.008))) * U
            m.bone('eye' + n_, c, c + A(0, 0, .12 * U), 'head')
    m.add(g, ('eye.L' if e_ > 0 else 'eye.R') if e_ and g.mat.startswith('glow') else 'head')
for b in ('mouth', 'shout'):
    m.bone(b, hp(0, -.45, -.35), hp(0, -.45, -.25), 'head')
put = lambda d, h: HC + (srf(d) + nrm(d) * h) * U
o, n = put(dirp(np.array(.80), np.array(0.)), .0), nrm(dirp(np.array(.80), np.array(0.)))
m.add(turn([(0, .045), (.075, .040), (.105, .015), (.11, -.03)], 26, 2).aim(o, n, UP).paint(G1).use('metal'), 'head')
m.add(turn([(0, .038), (.042, .030), (.060, .0)], 20, 2).aim(o + n * .034 * U, n, UP).paint(O1).use('gem'), 'head')
for q in (1, -1):                                                       # small ears laid back, with orange inside
    o = put(dirp(np.array(1.62), np.array(q * .84)), -.02)
    d, nr = unit(A(q * .78, .45, .55)), unit(A(q * .45, -.85, .30))
    m.add(tone(petal(o, d, nr, .28 * U, .28 * U, -8, bud(11, 0, .72, .48), .055 * U, .30, 16, 0), [(0, K0), (1, K1)], None, W1, .16).use('skin'), 'head')
    m.add(petal(o + (nr * .035 + d * .02) * U, d, nr, .19 * U, .165 * U, -8, bud(9, 0, .72, .48), .03 * U, .30, 12, 0).paint(O1).use('skin'), 'head')
# laced at the back: a tongue of orange leather, eyelets, white cord crossed over it
b = np.linspace(0, 1, 12)
tg = lambda a, b: dirp(1.75 + 1.95 * b, a * (.115 + .03 * b))
g = lay(tg(*np.meshgrid(np.linspace(-1, 1, 5), b)), .018, None); g.v = HC + g.v * U
g.col[:, :3] = ramp([(0, O1), (1, O2)], np.clip((g.v[:, 2] - HC[2]) / (.5 * U) * .5 + .5, 0, 1))
m.add(g, 'head')
for i in range(6):
    y0, y1 = 1.90 + .29 * i, 1.90 + .29 * (i + 1)
    for q in (1, -1):
        p = put(dirp(np.array(y0), np.array(q * .185)), .024)
        n = nrm(dirp(np.array(y0), np.array(q * .185)))
        m.add(turn([(.030, -.01), (.032, .010), (.020, .018), (.012, .006), (0, .004)], 12).aim(p, n, FRONT if abs(n[2]) > .9 else UP).paint(G1).use('metal'), 'head')
        if i < 5:
            t = np.linspace(0, 1, 9)
            d = dirp(y0 + (y1 - y0) * t, q * .185 * (1 - 2 * t))
            P = HC + (srf(d) + nrm(d) * (.030 + .018 * np.sin(pi * t) + .012 * (q > 0) * np.sin(pi * t))[:, None]) * U
            m.add(rod(P[::2], .019 * U, 7, 2).paint(W1).use('cloth'), 'head')
p, n = put(dirp(np.array(3.64), np.array(0.)), .05), nrm(dirp(np.array(3.64), np.array(0.)))
for q in (1, -1):                                                       # the bow and its two ends
    P = p + np.array([(0, 0, 0), (q * .10, .05, .07), (q * .19, .06, .01), (q * .11, .05, -.05), (0, .01, 0)]) * U
    m.add(rod(P, .019 * U, 7, 4).paint(W1).use('cloth'), 'head')
    P = p + np.array([(0, 0, 0), (q * .05, .06, -.12), (q * .09, .08, -.27)]) * U
    m.add(rod(P, np.array([.019, .019, .024]) * U, 7, 4).paint(W1).use('cloth'), 'head')
m.add(tube([m.P['neck'] - UP * .15 * U, m.P['neck'] + UP * .10 * U, HC + A(0, .06, -.30) * U], np.array([.42, .36, .34]) * U, 26, 4, sharp=180).grad(K0, K1, 'z').use('skin'), bones=['chest', 'neck', 'head'], power=5)

# ================================================================ armour of padded leather
oc = lambda t: ramp([(0, O0), (.35, O1), (.80, O2), (1, O3)], np.clip(t, 0, 1))
puff = lambda e: .060 * np.sqrt(np.clip(e / 5.5, 0, 1))
pec = lambda c: lo(c.ax - .55, 133.5 - c.z - .05 * np.maximum(c.ax - 9, 0) ** 1.4, c.z - 114.5 + .020 * np.maximum(10 - c.ax, 0) ** 2 * (c.y < 0) - .10 * np.maximum(c.ax - 8, 0), c.trunk + 1.4)
m.shell(pec, .060, lambda c: oc(.30 + .55 * (c.z - 112) / 22 + 2.2 * (puff(pec(c)) - .03)), W1, mat='skin', lift=lambda c: puff(pec(c)), relax=16, trim_mat='skin', trim_r=.018)
m.shell(lambda c: lo(118.0 - c.z, c.z - 96, c.trunk + 1.2), .034, lambda c: np.where((c.ax - 10.2 + .10 * (c.z - 106) > 0)[:, None], ramp([(0, K0), (1, K1)], (c.z - 94) / 22), ramp([(0, W0), (1, W1)], (c.z - 94) / 22)), None, mat='skin', relax=12)
for q in (1, -1):                                                       # stripes on the breast, ribs on the belly
    for i in range(2):                                                  # two broad stripes, as a badger wears them
        onbody([(q * (6.0 + 3.2 * i), 127.5), (q * (7.4 + 3.2 * i), 123.0), (q * (7.6 + 3.2 * i), 118.0 + .8 * i)], .118, .115, K1, h=.014, mat='skin')
for z in (113.4, 109.6):
    onbody([(-8.4, z + 1.2), (-4.5, z), (0, z - .4), (4.5, z), (8.4, z + 1.2)], .036, .022, K2)
onbody([(0, 116.5), (0, 111), (0, 106.5)], .036, .022, K2)
# shorts with a white stripe, knee pads, laced boots
th = lambda c: lo(100.5 - c.z, hi(c.trunk + 2.5, lo((.56 - c.th) * 40, c.leg + 5)))
m.shell(th, .078, lambda c: oc(.72 - .5 * (100 - c.z) / 35), None, mat='skin', relax=4, lift=lambda c: .030 * smoothstep(c.th, .05, .45) * (c.leg > -4))
for q, n_ in SIDES:
    t = np.linspace(.04, .47, 12)                                       # down the outermost points of the thigh
    ok = (m.C.q == q) & (m.C.leg > -3) & (m.C.arm < 0)
    P = []
    for x in t:
        k = np.where(ok & (np.abs(m.C.th - x) < .035))[0]; k = k[np.argsort(-m.V[k, 0] * q)[:4]]
        P.append(m.V[k].mean(0))
    P = np.array(P)
    for _ in range(4):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    P += A(q, 0, 0) * (.088 + .030 * smoothstep(t, .05, .45))[:, None] * U
    N = np.tile(A(q, 0, .1), (12, 1))
    m.fit(line(P, N, .20, .014, W1, 'skin', False))
    m.fit(line(P, N, .075, .022, K1, 'skin', False))
n_ = len(m.parts)
m.seam(lambda c: (.555 - c.th) * 40, lambda c: c.leg + 4, .165, W1, .048, 'skin')       # rolled hems, laid along the edge of the cloth
m.seam(lambda c: (.735 - c.up) * 29, lambda c: c.arm + 2, .044, W1, .030, 'skin')
for g in m.parts[n_:]:
    g.keep = True
m.shoes(W1, K0, heel=.10, shaft=None, toe=O1, trim=None)
m.shell(lambda c: lo((c.sh - .16) * 37, (1.03 - c.sh) * 37, c.leg), .046, lambda c: ramp([(0, W1), (1, W0)], c.sh), K1, mat='skin', relax=8, trim_mat='skin', trim_r=.024)
m.shell(lambda c: lo((c.sh - .155) * 37, (.30 - c.sh) * 37, c.leg), .062, lambda c: oc(.62 + 0 * c.sh), W1, mat='skin', relax=8, trim_mat='skin', trim_r=.012)
for q, n_ in SIDES:
    for i in range(6):                                                  # white laces on a dark tongue
        t = .36 + .105 * i
        for s_ in (1, -1):
            a = np.linspace(-.42, .42, 6) * s_
            P = m.limb('shin' + n_, t + .085 * np.linspace(0, 1, 6), a, np.full(6, (.072 + .008 * (s_ > 0)) * U))
            m.add(line(P, FRONT, .034, .012, O1, 'cloth'), 'shin' + n_)
        for s_ in (1, -1):
            p = m.limb('shin' + n_, np.array([t]), np.array([s_ * .46]), np.array([.060 * U]))[0]
            m.add(ball((.020 * U, .014 * U, .020 * U), 8, 5).move(*p).paint(G1).use('metal'), 'shin' + n_)
    t = np.linspace(.33, .97, 9)
    P = m.limb('shin' + n_, t, 0 * t, np.full(9, .056 * U)); m.add(line(P, FRONT, .17, .010, K1, 'skin', False), 'shin' + n_)
    o = m.limb('shin' + n_, np.array([.0]), np.array([0.]), np.array([.055 * U]))[0]
    d = unit(FRONT + UP * .06)
    m.add(turn([(0, .155), (.10, .145), (.185, .105), (.235, .035), (.24, -.03), (.20, -.09)], 32, 2).scale(1, 1.16, 1).aim(o, d, UP).paint(W1).tint(O1, lambda v, n: smoothstep(np.linalg.norm((v - o) - np.outer((v - o) @ d, d), axis=1), .150 * U, .138 * U)).use('skin'), 'shin' + n_)
    m.add(ring(.236 * U, .022 * U, 34, 7, sharp=180).scale(1, 1.16, 1).aim(o - d * .012 * U, d, UP).paint(K1).use('skin'), 'shin' + n_)
# arms: a white band, a padded elbow, tape wound from wrist to elbow, orange hand wraps
m.shell(lambda c: lo((c.up - .22) * 29, (.74 - c.up) * 29, c.arm + 1), .036, lambda c: oc(.6 + 0 * c.up), W1, mat='skin', relax=6, trim_mat='skin', trim_r=.020)
m.shell(lambda c: lo((c.fo - .10) * 24, (1.00 - c.fo) * 24, c.arm), .044, lambda c: ramp([(0, W1), (1, W0)], c.fo), None, mat='cloth', relax=8, lift=lambda c: .010 * np.cos(c.fo * 2 * pi * 8.0))
m.shell(lambda c: lo((c.fo - .98) * 24, (1.46 - c.fo) * 24, c.arm, (np.abs(c.fo - 1.2) < 9) * 9.), .022, lambda c: oc(.60 + 0 * c.fo), None, mat='skin', relax=3)
for q, n_ in SIDES:
    e_, w_ = m.P['elbow'] * [q, 1, 1], m.P['wrist'] * [q, 1, 1]
    for t0 in (0, .5):                                                  # the edge of the tape winds round
        t = np.linspace(.13 + t0 * .10, .97, 60)
        a = q * 2 * pi * 4.0 * t + t0 * 2 * pi
        P = m.limb('fore' + n_, t, a, np.full(60, .050 * U))
        if t0 == 0:
            m.fit(line(P, P - (e_ + np.outer(t, w_ - e_)), .030, .005, '#a79d92', 'cloth'))
    for t, c_ in ((.10, K1), (1.0, K1)):
        a = np.linspace(0, 2 * pi, 30, endpoint=False)
        P = m.limb('fore' + n_, np.full(30, t), a, np.full(30, .048 * U))
        m.fit(cord(P, P - (e_ + (w_ - e_) * t), .026 * U, 1, True, None, c_, 8, 'skin'))
    o = m.limb('fore' + n_, np.array([.0]), np.array([pi]), np.array([.03 * U]))[0]
    d = unit(o - m.P['elbow'] * [q, 1, 1])
    m.add(turn([(0, .10), (.09, .09), (.155, .045), (.175, -.02), (.14, -.06)], 26, 2).aim(o, d, UP).paint(O1).use('skin'), 'fore' + n_)

# shoulders: great round pads, orange with a white ring and a black roll
for q, n_ in SIDES:
    s_ = m.P['shoulder'] * [q, 1, 1]
    m.bone('pad' + n_, s_, s_ + A(q * .3, 0, 0) * U, 'chest')
    e = unit(A(q * .72, -.04, .69)); o = s_ + A(q * .05, 0, -.12) * U
    R, F_ = .66, .78
    ph = np.sort(np.concatenate([np.linspace(0, 1.36, 12), [.772, .778, 1.062, 1.068]]))
    g = turn([(R * np.sin(x), R * F_ * np.cos(x)) for x in ph] + [(R * .93, R * .10), (R * .7, R * .35), (R * .3, R * F_ * .8)], 44)
    an = np.hypot(g.v[:, 0], g.v[:, 1]) / (R * U)
    g.col[:, :3] = oc(1.05 - .62 * an)
    g.tint(W1, (an > .699) * (an < .8755) * 1.0)
    Pd = lambda g_: g_.scale(1.0, .96, 1).aim(o, e, FRONT)
    m.add(kp(Pd(g).use('skin')), 'pad' + n_)
    a = np.linspace(0, 2 * pi, 44, endpoint=False)
    crc = lambda x, h=0.0: np.stack([(R + h) * np.sin(x) * np.cos(a), (R + h) * np.sin(x) * np.sin(a), 0 * a + (R + h) * F_ * np.cos(x)], 1) * U
    m.add(Pd(cord(crc(1.36), np.stack([np.cos(a), np.sin(a), 0 * a], 1), .046 * U, 1, True, None, K1, 9, 'skin')), 'pad' + n_)
    m.add(Pd(turn([(0, .045), (.105, .040), (.145, .015), (.15, -.03)], 26, 2).move(0, 0, R * F_ * U)).paint(G1).use('metal'), 'pad' + n_)
    m.add(Pd(turn([(0, .034), (.06, .028), (.085, .0)], 20, 2).move(0, 0, (R * F_ + .034) * U)).paint(O1).use('gem'), 'pad' + n_)

# ================================================================ the cape: short and heavy, orange with the badger's stripes, a collar of thick fur
ZT = m.M(A(0, 0, 1.36))[2]
YB = m.torso(pi, 124)[1]
CL, CB, CF, CTH = 3.05, 3, 5, .030 * U


def cape_pt(uu, qq, o=0.0):
    uu, qq = np.broadcast_arrays(np.asarray(uu, float), np.asarray(qq, float))
    k = qq ** .8
    x = uu * (1.02 * (1 - k) + 1.52 * k) * U
    z = ZT - .02 * U - .26 * U * np.abs(uu) ** 2 * (1 - qq) - qq * CL * (1 - .05 * uu ** 2) * U
    y = YB + (.16 + .16 * qq ** .5 + .50 * qq ** 1.4) * U - .62 * U * np.abs(uu) ** 2.6 * (1 - .62 * qq)
    ph = uu * CF * pi
    am = .075 * U * (.08 + .92 * qq ** .7)
    return np.stack([x + .02 * U * np.sin(ph) * qq, y + am * np.cos(ph) + o, z], -1)


CH = {}
for nm, x in (('capeL', .78), ('capeM', 0), ('capeR', -.78)):
    CH[nm] = m.chain(nm, [cape_pt(x, v) for v in np.linspace(.04, 1, CB + 1)], 'chest')
    m.soft.append(dict(bones=CH[nm], w=.40, gain=.8, amp=1.6, phase=x, most=46))


def cape_w(uu, qq):
    uu, qq = np.ravel(uu), np.ravel(qq)
    f = np.clip((qq - .04) / .96, 0, 1) * CB
    L = {'capeL': np.clip(uu / .78, 0, 1), 'capeR': np.clip(-uu / .78, 0, 1)}
    L['capeM'] = 1 - L['capeL'] - L['capeR']
    w = {'chest': 1 - smoothstep(f, 0, .5)}
    for nm, C in CH.items():
        for i, b in enumerate(C):
            a = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)
            e = smoothstep(f, i + .5, i + 1.5) if i < CB - 1 else 0
            w[b] = a * (1 - e) * L[nm]
    t_ = sum(w.values())
    return {b: v / t_ for b, v in w.items()}


cu, cq = np.linspace(-1, 1, 61), np.linspace(0, 1, 17)
rows = [np.vstack([cape_pt(cu, a, CTH), cape_pt(1.012, a)[None], cape_pt(cu, a, -CTH)[::-1], cape_pt(-1.012, a)[None]]) for a in cq]
g = _stitch(rows, True, 180)
k, n = len(rows[0]), len(cu)
uu = np.concatenate([np.tile(np.concatenate([cu, [1], cu[::-1], [-1]]), len(cq)), [0, 0]])
qq = np.concatenate([np.repeat(cq, k), [0, 1]])
out = np.concatenate([np.tile(np.concatenate([np.ones(n + 1, bool), np.zeros(k - n - 1, bool)]), len(cq)), [True, True]])
fold = .5 + .5 * np.cos(uu * CF * pi)
g.col[:, :3] = oc(.22 + .42 * fold + .22 * (1 - qq))
g.col[~out, :3] = ramp([(0, K0), (1, K1)], fold[~out])
g.w = ('map', cape_w(uu, qq), 0)
m.add(kp(g.use('cloth')))


def on_cape(uu, qq, h, col, mat='cloth'):
    """A second layer on the back of the cape, uu and qq as grids."""
    r, c = uu.shape
    pad = lambda q: (lambda a: np.concatenate([a[:, :1], a, a[:, -1:]], 1))(np.concatenate([q[:1], q, q[-1:]]))
    H = np.full((r + 2, c + 2), CTH + h * U); H[0], H[-1], H[:, 0], H[:, -1] = 0, 0, 0, 0
    u_, q_ = pad(uu), pad(qq)
    P = cape_pt(u_, q_, H)
    g = grid(P, np.broadcast_to(A(0, 1, 0), P.shape), None, mat)
    f = .5 + .5 * np.cos(np.ravel(u_) * CF * pi)
    g.col[:, :3] = ramp([(0, col[0]), (1, col[1])], .25 + .75 * f)
    g.w = ('map', cape_w(u_, q_), 0)
    return m.add(kp(g))


def cape_line(uu, qq, w, col=G1, lift=.0, h=.012, mat='metal'):
    uu, qq = np.broadcast_arrays(np.asarray(uu, float), np.asarray(qq, float))
    g = line(cape_pt(uu, qq, CTH + lift * U), A(0, 1, .05), w, h, col, mat, False)
    g.w = ('map', cape_w(np.tile(uu, 5), np.tile(qq, 5)), 0)
    m.add(g)


q_ = np.linspace(0, .90, 15)[:, None]                                    # white down the middle, a black stripe on either side, as on his mask
wd = lambda q: .17 + .03 * q
on_cape(np.linspace(-1, 1, 9) * wd(q_), q_ + 0 * np.linspace(-1, 1, 9), .020, (W0, W1))
for s_ in (1, -1):
    on_cape(s_ * (wd(q_) + .012 + np.linspace(0, 1, 6) * (.17 + .06 * q_)), q_ + 0 * np.linspace(-1, 1, 6), .014, (K0, K1))
    cape_line(s_ * (wd(q_[:, 0]) + .012 + .182 + .06 * q_[:, 0]), q_[:, 0], .050, G1, .010)
u_ = np.linspace(-.985, .985, 57)
cape_line(u_, .925, .085, K1, .012, .014, 'cloth'); cape_line(u_, .925, .030, G1, .024)
for uu_, qq_, r in ((cu, 1.0, .038), (1.0, cq, .032), (-1.0, cq, .032)):
    uu_, qq_ = np.broadcast_arrays(np.asarray(uu_, float), np.asarray(qq_, float))
    g = cord(cape_pt(uu_, qq_), A(0, 1, .05), r * U, 1, False, None, K1, 8, 'cloth')
    g.w = ('map', cape_w(np.concatenate([np.repeat(uu_, 8), uu_[:1], uu_[-1:]]), np.concatenate([np.repeat(qq_, 8), qq_[:1], qq_[-1:]])), 0)
    m.add(g)

# the collar: three rows of thick locks from the neck over shoulders and back, dark at the root, white at the tips
rnd = np.random.default_rng(7)
SX = m.P['shoulder'][0] / U
YN = m.P['neck'][1] / U
FUR = (((K1, '#8f8791', W1), .20, 24, .47, .62, .16), ((K0, K1, '#8b8494'), .17, 27, .60, .60, .07), (('#8f8791', W1, '#ffffff'), .16, 26, .38, .50, .27))
for j, (cols, W, n, r0, L, z0) in enumerate(FUR):
    for i in range(n):
        a = .24 + (2 * pi - .48) * (i + .5 * (j % 2) * 0 + .5) / n
        sa, ca = np.sin(a), np.cos(a)
        L_ = L * rnd.uniform(.94, 1.08) * (1 + .12 * (ca < -.2) - .22 * max(ca, 0) ** 3)
        out_ = unit(A(sa * 1.12, -ca * .86, 0))
        o = A(sa * r0 * 1.18, YN - ca * r0 * .92, ZT / U + z0 - .05 * abs(sa) + .05 * (ca < 0) - .20 * max(ca, 0))
        q = np.linspace(0, 1, 10)
        P = o + np.outer(q * L_, out_) + np.outer(.10 * np.sin(q * pi * .75) - .62 * L_ * q ** 1.9, A(0, 0, 1))
        P += np.outer(.05 * np.sin(q * 3 + i * 2.1) * q, A(-out_[1], out_[0], 0))
        P[:, 1] = np.where(ca > .3, np.minimum(P[:, 1], YN - .34 * q - .20), P[:, 1])
        g = lock(P * U, np.outer(1 - .55 * q, A(0, 0, 1)) + np.outer(.3 + q, out_), W * 1.75 * U, .085 * U, cols, 4, seed=j * 50 + i, sheen=.62, taper=.34, root=.8, cup=-.22)
        g.surface('smooth')
        m.add(kp(g), 'chest')
g = rings([np.stack([np.sin(a) * r * 1.2, YN - np.cos(a) * r * .92 * (1 - .30 * np.clip(np.cos(a), 0, 1) ** 2), 0 * a + z - .10 * np.clip(np.cos(a), 0, 1) ** 2], 1) * U for a in [np.linspace(0, 2 * pi, 40, endpoint=False)] for r, z in ((.36, ZT / U + .16), (.46, ZT / U + .15), (.66, ZT / U + .0), (.68, ZT / U - .12), (.40, ZT / U - .10))], False, 180)
if (g.normals()[40:80, 2]).mean() < 0:
    g.f = [f[::-1] for f in g.f]
m.add(g.paint(K1).use('cloth'), 'chest')
for q in (1, -1):                                                       # two round clasps and a chain hold it
    p, n_, w_ = m.spot(q * 6.4, 131.0)
    n_ = unit(n_ + FRONT); o = p + n_ * .22 * U
    m.add(turn([(0, .05), (.085, .045), (.125, .02), (.13, -.05)], 26, 2).aim(o, n_, UP).paint(G1).use('metal'), 'chest')
    m.add(turn([(0, .04), (.05, .032), (.07, 0)], 18, 2).aim(o + n_ * .045 * U, n_, UP).paint(O1).use('gem'), 'chest')
P0, P1 = (m.spot(q * 6.4, 131.0)[0] + unit(m.spot(q * 6.4, 131.0)[1] + FRONT) * .24 * U for q in (1, -1))
for i in range(9):
    t = (i + .5) / 9
    c = P0 * (1 - t) + P1 * t - UP * .20 * U * np.sin(pi * t) + FRONT * .06 * U * np.sin(pi * t)
    d = unit(P1 - P0 - UP * .20 * U * pi * np.cos(pi * t))
    g = ring(.045 * U, .017 * U, 14, 6, sharp=180).scale(.8, 1.4, 1)
    s0 = unit(np.cross(d, FRONT if i % 2 else UP + FRONT * .3)); g.v = g.v @ np.array([s0, d, np.cross(s0, d)]) + c
    m.add(g.paint(G1 if i % 2 else G2).use('metal'), 'chest')

# ================================================================ the champion's belt
m.belt(99.5, .34, .085, K1, G1, tilt=0, thick=.045)
BC = m.torso(np.zeros(1), 99.0, np.array([.19 * U]))[0]
m.bone('plate', BC, BC + UP * .3 * U, 'hips')
B_ = lambda g: m.add(g, 'plate')
CURV = 1.35                                                              # the plate bends round him: radius in heads


def on_plate(x, z, h=0.0):
    x, z, h = (np.asarray(v, float) for v in np.broadcast_arrays(x, z, h))
    a = x / CURV
    r = CURV + h - .10 * (z / .6) ** 2
    return BC + np.stack([np.sin(a) * r, CURV - np.cos(a) * r, z], -1) * U


pn = lambda x, z=0: ux(np.stack([np.sin(np.asarray(x, float) / CURV), -np.cos(np.asarray(x, float) / CURV), 0 * np.asarray(x, float) + .10 * np.asarray(z, float)], -1))
AX_, AZ_ = .98, .60


def disc(fr, hs, n=88, scal=None, col=None):
    """A domed plate of the outline of the belt: rings at the fractions fr with heights hs, closed behind."""
    t = np.linspace(0, 2 * pi, n, endpoint=False)
    sq = lambda v, p: np.sign(v) * np.abs(v) ** p
    ox, oz = sq(np.cos(t), .86) * AX_, sq(np.sin(t), .86) * AZ_
    oz = oz + .13 * np.exp(-(ox / .30) ** 2) * (oz > 0)                   # it rises to a crown in the middle
    s_ = 1 + (0 if scal is None else scal[1] * np.abs(np.cos(t * scal[0] / 2)) ** .7)
    rows = [on_plate(ox * f * (s_ if f > .9 else 1), oz * f * (s_ if f > .9 else 1), h) for f, h in zip(fr, hs)]
    g = rings(rows, True, 180)
    if (g.normals()[-2 * n - 2: -2] @ FRONT).mean() < 0:
        g.f = [f[::-1] for f in g.f]
    return g


g = disc((.55, .96, 1.0, 1.0, .965, .90, .5), (-.06, -.06, -.03, .03, .06, .065, .07), 96, (24, .055))
g.col[:, :3] = ramp([(0, G0), (.6, G1), (1, G2)], np.clip(.5 + (g.v[:, 2] - BC[2]) / U * .8, 0, 1))
B_(kp(g.use('metal')))
g = disc((.60, .86, .875, .86, .82, .55, .25, .02), (.0, .05, .075, .100, .112, .150, .172, .176), 72)
g.col[:, :3] = oc(.45 + .75 * (g.v[:, 2] - BC[2]) / U)
B_(kp(g.use('bone')))
t = np.linspace(0, 2 * pi, 72, endpoint=False)
sq = lambda v, p: np.sign(v) * np.abs(v) ** p
ox, oz = sq(np.cos(t), .86) * AX_, sq(np.sin(t), .86) * AZ_
oz = oz + .13 * np.exp(-(ox / .30) ** 2) * (oz > 0)
P = on_plate(ox * .875, oz * .875, .095)
B_(cord(P, pn(ox * .875), .032 * U, 1, True, None, G2, 7))
for i in range(20):                                                     # polished studs in the rim
    j = int((i + .5) / 20 * 72)
    B_(ball((.034 * U, .034 * U, .024 * U), 10, 6).aim(on_plate(ox[j] * .955, oz[j] * .955, .070), pn(ox[j]), UP).paint(W1 if i % 2 else O1).use('gem'))
for i in range(14):                                                     # rays behind the emblem
    a = pi * (i + .5) / 14 * 2
    d = unit(A(np.cos(a) * 1.35, 0, np.sin(a)))
    o = on_plate(np.cos(a) * .30, np.sin(a) * .22, .165)
    g = petal(o, d + FRONT * -.10 * abs(d[0]), FRONT, (.36 if i % 2 == 0 else .27) * U, .115 * U, 3, bud(8, .75, .75, .35), .030 * U, -.1, 10, 0, .012 * U)
    B_(tone(g, [(0, G0), (.5, G1), (1, G2)]).use('metal'))
for g in head(40, 26, False):                                           # the badger himself, small
    v = g.v * [1, .62, 1] * .56
    g.v = BC + (v + A(0, -.20, .02)) * U
    if g.mat == 'skin':
        g.use('bone')
    B_(kp(g))
for q in (1, -1):
    d, o = unit(A(q * .75, .0, .75)), BC + A(q * .155, -.20, .195) * U
    B_(tone(petal(o, d, FRONT, .13 * U, .15 * U, -8, bud(8, 0, .72, .48), .035 * U, .25, 12, 0), [(0, K0), (1, K1)], None, W1, .18).use('bone'))
    # round plates on the strap at either side
    a = q * 1.12
    p = m.torso(np.array([a]), 99.5, np.array([.155 * U]))[0]; n = A(np.sin(a), -np.cos(a), 0)
    m.add(turn([(0, .06), (.15, .055), (.205, .04), (.225, .0), (.21, -.05)], 34, 2).aim(p, n, UP).paint(G1).use('metal'), 'hips')
    m.add(turn([(0, .055), (.09, .045), (.135, .010)], 26, 2).aim(p + n * .045 * U, n, UP).paint(O1).use('gem'), 'hips')
    for i in range(8):
        b = 2 * pi * i / 8
        m.add(ball(.020 * U, 8, 5).move(.178 * U * np.cos(b), .178 * U * np.sin(b), .050 * U).aim(p, n, UP).paint(W1).use('gem'), 'hips')


# ================================================================ postures
def pads(D):
    """The shoulder pads follow the arms part of the way, without their twist."""
    C = D('chest').to_quaternion()
    o = {}
    for n in ('.L', '.R'):
        d0 = Vector(m.bones['upper' + n][1]) - Vector(m.bones['upper' + n][0])
        d1 = C.inverted() @ (D('upper' + n).to_quaternion() @ d0)
        o['pad' + n] = C @ Quaternion().slerp(d0.rotation_difference(d1), .55)
    return o


def grab(q, along, palm):
    """True rotation of a hand whose fingers point along `along`, its palm looking to `palm`."""
    n = '.L' if q > 0 else '.R'
    d0 = unit(np.array(m.bones['hand' + n][1]) - np.array(m.bones['hand' + n][0])); p0 = m.grip[q][2]
    fr = lambda y, z: (lambda y, z: Matrix([list(y), list(z), list(np.cross(y, z))]).transposed())(unit(y), unit(np.asarray(z, float) - unit(y) * np.dot(unit(y), z)))
    return (fr(along, palm) @ fr(d0, p0).transposed()).to_quaternion()


def arms(p, L, R, La=None, Ra=None, lp=(1, .5, -.4), rp=(-1, .5, -.4)):
    """Wrists at L and R (metres); La, Ra = (where the fingers point, where the palm looks)."""
    m.place(p, 'arm.L', L, lp, grab(1, *La) if La else None)
    m.place(p, 'arm.R', R, rp, grab(-1, *Ra) if Ra else None)
    return p


def wide_stand(turn=0, sink=.16, lean=2, head=0, at=(0, 0), wide=1.0, chest=0, shift=0.0):
    """Square and heavy on both feet, chest out."""
    U_, P, p = m.U, m.P, {}
    p['hips'] = dict(rot=(lean, 0, turn), loc=((at[0] + shift) * U_, (at[1] + .02) * U_, -sink * U_))
    p['spine'] = (-lean * .6 + chest * .5, 0, -turn * .3); p['chest'] = (-lean * .4 + chest * .5, 0, -turn * .3)
    p['neck'] = (-chest * .4 + 4, 0, -turn * .2 + head * .4); p['head'] = (-chest * .6 - 2, 0, -turn * .2 + head * .6)
    for q, n in SIDES:
        m.place(p, 'leg' + n, ((q * .86 * wide + at[0]) * U_, (-.12 * q * .6 + at[1]) * U_, P['ankle'][2]), (q * .75, -1, .05), q * 34)
    p['shout'] = dict(scale=.001)
    return p


def ready(b=0.0):
    p = wide_stand(8, .20 + .03 * b, 2, 4 + 6 * b, chest=-5 - 2 * b)
    return arms(p, A(.60 + .008 * b, -.20, .99 + .012 * b), A(-.62 - .008 * b, -.12, .96 + .012 * b), ((.25, -.45, -1), (-1, -.25, 0)), ((-.25, -.40, -1), (1, -.25, 0)), (1, .55, .15), (-1, .55, .15))


READY = ready()
m.stance(READY)

# ================================================================ effects: ropes of light
FAR = A(0, 9, .5)
L0, L1, L2, L3 = '#e0601a', '#ffa63c', '#ffd88a', '#fffaf0'
fxs = {}


def fxnew(n, parts, d=UP, L=.4):
    m.bone(n, FAR, FAR + unit(d) * L, 'root')
    for g in parts:
        m.add(g.move(*FAR), n)
    return n


def shine(g, c, al=1.0):
    return g.paint(c, alpha=al).use('fx')


def lrope(P, r, turns, closed=False, a=.95):
    """A rope of light: a bright core and two strands wound round it."""
    P = np.asarray(P, float); n = int(turns * 8) + 1
    Q = np.vstack([P, P[:1]]) if closed else P
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    x = np.linspace(0, d[-1], n)
    P = np.stack([np.interp(x, d, Q[:, i]) for i in range(3)], 1)
    T, S0, N0 = frame_along(P, UP + A(.1, .2, 0) if abs(ux((P[1] - P[0])[None])[0][2]) < .8 else FRONT)
    out = []
    for i in range(3):
        b = 2 * pi * (turns * x / d[-1] + i / 3)
        g = tube(P + (S0 * np.cos(b)[:, None] + N0 * np.sin(b)[:, None]) * r * .52, r * .56, 6, 1, sharp=180, cap='flat')
        out.append(shine(g, (L1, L2, L3)[i], a))
    return out


for i, (z, bow) in enumerate(((.62, .10), (1.10, .14), (1.58, .10))):      # the ropes of the ring, bent round him
    x = np.linspace(-1, 1, 25)
    fxnew(f'fx_rope{i}', lrope(np.stack([1.55 * x, -.55 * (1 - x ** 2) - bow * 0, 0 * x], 1), .038, 13))
for q, n in SIDES:                                                      # its corner posts
    g = turn([(.055, 0), (.075, .04), (.055, .10), (.042, .16), (.042, 1.72), (.062, 1.77), (.070, 1.83), (.045, 1.89), (0, 1.91)], 20, 1, 1)
    g.col[:, :3] = ramp([(0, L0), (.6, L1), (1, L2)], g.v[:, 2] / 2); g.col[:, 3] = .92
    fxnew('fx_post' + n, [g.use('fx')] + [shine(turn([(.075, z - .05), (.095, z), (.075, z + .05)], 16, 1, 1), L0, .95) for z in (.62, 1.10, 1.58)])
a = np.linspace(0, 2 * pi, 40, endpoint=False)
for i in range(3):                                                      # the loops that bind what he has caught
    fxnew(f'fx_loop{i}', lrope(np.stack([.62 * np.cos(a), .62 * np.sin(a), .03 * np.sin(2 * a)], 1), .040, 11, True))


def burst(n, L, W, c, up=0.0, al=(1, .95, .5), seg=8):
    o = []
    for i in range(n):
        b = 2 * pi * i / n; d = A(np.cos(b), np.sin(b), up); k = 1 if i % 2 == 0 else .62
        g = petal(d * .16 * L, d, UP, L * k, W, -8, bud(seg, .8, .30, .40), .06 * W, 0, 8)
        g.col[:, :3] = ramp([(0, c[0]), (.5, c[1]), (1, c[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), al)
        o.append(g.use('fx'))
    return o


fxnew('fx_hit', burst(14, 1.15, .26, (L3, L2, L1)) + [shine(ball(.20, 14, 8), L3, .95)])
fxnew('fx_boom', burst(16, 1.45, .30, (L2, L1, L0), .32))
fxnew('fx_ring', [disc_ring(1.0, .10, 56, L2, L1, .9, .0), disc_ring(1.12, .04, 56, L1, L0, .9, .6)])
fxnew('fx_ring2', [disc_ring(1.0, .10, 56, L3, L1, 1, .2)])
fxnew('fx_flash', burst(10, .80, .20, (L3, L2, L1)) + [disc_ring(.62, .08, 40, L3, L1, 1, .3)])
for i in range(6):                                                      # streaks of the charge
    y = np.linspace(0, 1, 9)
    g = sweep(np.stack([0 * y, y * 1.5, 0 * y], 1), UP, .055 * np.sin(np.clip(y * pi, .05, pi - .02)) ** .7, .012, 0, 8)
    g.col[:, :3] = ramp([(0, L3), (1, L1)], g.t); g.col[:, 3] = .85 * (1 - g.t)
    fxnew(f'fx_dash{i}', [g.use('fx')])
for i in range(8):                                                      # flat stones of dust and light
    fxnew(f'fx_chip{i}', [shine(ball((.075, .075, .05), 10, 6), (L2, L1)[i % 2], .95)])
loc = lambda p: tuple(np.asarray(p, float) - FAR)


# ================================================================ moves
def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def live(shield=None):
    """The pads follow the arms; the cape hangs plumb; shield(f) -> (0..1, place, size, lean) lifts the belt."""
    def run(a, f):
        for b, w in pads(a.d).items():
            a.turn(b, w)
        c = a.d('chest').to_quaternion()
        fw = c @ Vector((0, 1, 0)); yaw = Quaternion(Vector((0, 0, 1)), math.atan2(-fw.x, fw.y))
        for b in ('capeL1', 'capeM1', 'capeR1'):
            a.turn(b, c.slerp(yaw, .7 if fw.z < .35 else .35))
        if shield:
            k, at, sc, lean = shield(f)
            p = a.at('hips', BC)
            q0 = a.d('hips').to_quaternion()
            a.put('plate', p.lerp(Vector(at), k), q0.slerp(Quaternion(Vector((1, 0, 0)), math.radians(lean)), k), 1 + (sc - 1) * k)
    return run


m.play('idle', 90, {0: READY, 45: ready(1.0)}, m.blink({}, 30, 72, shut=.15), live(), loop=True, step=3)

ATT, HIT = 66, 29
BIG = lambda p, y, z, w=.62, d=-.10: arms(p, A(w, y, z), A(-w, y, z), ((-.25, -1, .1), (-1, -.2, 0)), ((.25, -1, .1), (1, -.2, 0)), (1, .3, .1), (-1, .3, .1))
COIL = BIG(wide_stand(0, .75, 16, 0, (0, .55), 1.0, chest=6), .22, .96, .70)
STEP = m.fight(1, .45, .9, 10, 26, (0, -1.4)); STEP = BIG(STEP, -.62, 1.10, .74)
STEP2 = m.fight(-1, .50, .9, 8, 32, (0, -3.2)); STEP2 = BIG(STEP2, -1.20, 1.12, .78)


def fly(y, z, lean, reach, w, hz, feet=.0):
    """In the air, stretched out: hips at y, z (metres), body leaning forward by `lean` degrees."""
    p = dict(hips=dict(rot=(lean, 0, 0), loc=(0, y - m.P['hips'][1], z - m.P['hips'][2])), spine=(4, 0, 0), chest=(0, 0, 0), neck=(-lean * .30, 0, 0), head=(-lean * .42, 0, 0), shout=dict(scale=.001))
    b = math.radians(lean)
    for q, n in SIDES:
        L = np.linalg.norm(m.P['ankle'] - m.P['thigh']) * (.93 - .10 * (q < 0))
        t_ = A(q * .16, y + np.sin(b) * L * (1 - feet) + feet * .3, z - np.cos(b) * L)
        t_[2] = max(t_[2], m.P['ankle'][2] + .02)
        m.place(p, 'leg' + n, t_, (q * .3, -1, -.4), quat((min(lean * .9, 70), 0, 0)))
    return arms(p, A(w, y - reach, hz), A(-w, y - reach, hz), ((-.5, -1, 0), (-1, .1, 0)), ((.5, -1, 0), (1, .1, 0)), (1, .1, .25), (-1, .1, .25))


AIR = fly(-1.30, 1.12, 52, .86, .66, 1.55)
CLAMP = fly(-1.72, 1.02, 58, .84, .16, 1.38)
LAND = m.fight(1, .95, 1.0, 6, 34, (0, -6.2)); LAND = arms(LAND, A(.16, -2.34, .86), A(-.18, -2.30, .80), ((-1, -.3, 0), (0, .3, -1)), ((1, -.3, 0), (0, .3, -1)), (1, .1, .2), (-1, .1, .2))
HOLD = m.fight(1, .80, 1.0, 6, 24, (0, -5.9)); HOLD = arms(HOLD, A(.22, -2.18, 1.00), A(-.24, -2.14, .94), ((-1, -.3, 0), (0, .3, -1)), ((1, -.3, 0), (0, .3, -1)), (1, .1, .2), (-1, .1, .2))
RISE = wide_stand(6, .30, 4, 0, (0, -3.0), 1.0, chest=-4); RISE = BIG(RISE, -.95, 1.16, .66)
K = {}
TG = A(0, -2.75, 0)
show(K, 'fx_ring', (6, .3, loc(A(0, .2, .03))), (9, .9, loc(A(0, .2, .03))), (13, 1.1, loc(A(0, .2, .03))), (16, 0, loc(A(0, .2, .03))), (HIT, .4, loc(TG + UP * .03)), (HIT + 4, 1.55, loc(TG + UP * .03)), (HIT + 9, 1.9, loc(TG + UP * .03)), (HIT + 13, 0, loc(TG + UP * .03)))
K[17] = {'fx_ring': dict(scale=HIDDEN, loc=loc(TG + UP * .03))}
for i in range(6):
    x, z = (-.62, .62, -.42, .42, -.2, .3)[i], (.7, .85, 1.45, 1.6, .5, 1.85)[i]
    show(K, f'fx_dash{i}', (15 + i % 3, (.7, .3, .7), loc(A(x, -.4, z))), (20 + i % 3, (1, 1, 1), loc(A(x, -1.1, z))), (25 + i % 2, (.8, .7, .8), loc(A(x, -1.7, z))), (28 + i % 3, 0, loc(A(x, -2.0, z))))
h_ = loc(TG + UP * 1.15)
show(K, 'fx_hit', (HIT - 1, .3, h_, (70, 0, 0)), (HIT + 1, 1.1, h_, (70, 0, 12)), (HIT + 5, .8, h_, (70, 0, 26)), (HIT + 8, 0, h_, (70, 0, 34)))
show(K, 'fx_boom', (HIT, .3, loc(TG + UP * .08)), (HIT + 3, 1.0, loc(TG + UP * .08), (0, 0, 10)), (HIT + 8, 1.15, loc(TG + UP * .08), (0, 0, 20)), (HIT + 13, 0, loc(TG + UP * .08), (0, 0, 28)))
for i in range(3):                                                      # the ropes close, one after the other, and hold
    z = (.55, 1.05, 1.52)[i]; s = 1 if i % 2 else -1; t0 = HIT - 1 + 2 * i
    show(K, f'fx_loop{i}', (t0, 2.1, loc(TG + UP * (z + .25)), (12 * s, 8, 0)), (t0 + 3, 1.35, loc(TG + UP * (z + .06)), (8 * s, 5, 60 * s)), (t0 + 6, .88, loc(TG + UP * z), (5 * s, -4, 110 * s)), (t0 + 9, .96, loc(TG + UP * z), (5 * s, -4, 130 * s)), (50, .94, loc(TG + UP * z), (5 * s, -4, 220 * s)), (55 + i, 0, loc(TG + UP * z), (5 * s, -4, 260 * s)))
for i in range(8):
    b = 2 * pi * i / 8 + .3; d = A(np.cos(b), np.sin(b) * .8, 0)
    show(K, f'fx_chip{i}', (HIT, .4, loc(TG + UP * .1)), (HIT + 5, 1.1, loc(TG + d * .9 + UP * (.55 + .15 * (i % 3)))), (HIT + 11, .9, loc(TG + d * 1.4 + UP * (.40 + .1 * (i % 3)))), (HIT + 16, 0, loc(TG + d * 1.6 + UP * .05)))
m.play('attack', ATT, {7: COIL, 11: COIL, 16: STEP, 21: STEP2, 25: AIR, HIT: CLAMP, HIT + 5: LAND, 42: HOLD, 52: RISE}, K, live(), step=1, hit=HIT)

DEF, GA, GB = 66, 13, 47
SH = A(0, -.60, 1.20)


def brace(sink, y, lean=8, dz=0.0):
    """Low behind the belt, forearms crossed against it."""
    p = m.fight(1, sink, 1.05, 12, lean, (0, y))
    c = A(0, -.375 + y * U, 1.26 + dz)
    return arms(p, c + A(-.13, -.02, .15), c + A(.13, .035, .13), ((-.55, 0, 1), (0, -1, 0)), ((.55, 0, 1), (0, -1, 0)), (1, -.1, -.75), (-1, -.1, -.75))


LIFT = brace(.25, .1, 4, -.10); GUARD = brace(.50, .30, 10, -.12); BLOW = brace(.62, .70, 15, -.16); HOLDG = brace(.48, .36, 9, -.12)


def shield(f):
    k = curve(f, {0: 0, 5: 0, GA - 1: 1, GB: 1, GB + 10: 0, DEF: 0})
    b = curve(f, {0: 0, 26: 0, 29: 1, 37: .1, 42: 0, DEF: 0})
    return float(k), tuple(SH + A(0, .12 * b, .10 * np.sin(pi * min(k, 1)) - .03 * b)), 1.36, 6 + 6 * b


K = m.blink({}, 29, shut=.35)
for q, n in SIDES:
    p = A(q * 1.55, -.95, 0)
    show(K, 'fx_post' + n, (GA - 6, (1, 1, .05), loc(p)), (GA - 1, (1, 1, 1.06), loc(p)), (GA + 2, 1.0, loc(p)), (GB, 1.0, loc(p)), (GB + 4, (1, 1, 1.05), loc(p)), (GB + 9, 0, loc(p)))
for i, z in enumerate((.62, 1.10, 1.58)):
    p = A(0, -.95, z)
    t0 = GA - 1 + i
    show(K, f'fx_rope{i}', (t0, (.05, .4, .6), loc(p)), (t0 + 4, (1, 1.18, 1), loc(p)), (t0 + 7, 1.0, loc(p)), (26, 1.0, loc(p)), (29, (1, .25, 1.05), loc(p)), (33, (1, 1.45, 1), loc(p)), (37, (1, .85, 1), loc(p)), (41, 1.0, loc(p)), (GB, 1.0, loc(p)), (GB + 5, (1, 1.1, .8), loc(p)), (GB + 8, 0, loc(p)))
p = loc(A(0, -1.45, 1.22))
show(K, 'fx_flash', (27, .3, p, (80, 0, 0)), (29, 1.15, p, (80, 0, 14)), (34, .5, p, (80, 0, 30)), (36, 0, p, (80, 0, 34)))
p = loc(A(0, -.3, .03))
show(K, 'fx_ring', (GA - 4, .3, p), (GA + 1, 1.35, p), (GA + 6, 1.6, p), (GA + 9, 0, p))
p2 = loc(A(0, -1.5, 1.22))
show(K, 'fx_ring2', (28, .4, p2, (85, 0, 0)), (32, 1.15, p2, (85, 0, 0)), (36, 1.4, p2, (85, 0, 0)), (38, 0, p2, (85, 0, 0)))
m.play('defend', DEF, {8: LIFT, GA + 1: GUARD, 26: GUARD, 29: BLOW, 37: HOLDG, GB: HOLDG, GB + 7: LIFT}, K, live(shield), step=1, guard=(GA, GB))

# summon: he stands with bowed head, wrapped in his cape; lifts the belt over his head to the crowd, buckles it on, stamps
SUM = 60
BOWED = wide_stand(6, .34, 12, 0, wide=.86, chest=14); BOWED['head'] = (20, 0, 0)
arms(BOWED, A(.24, -.40, .98), A(-.24, -.40, .98), ((-.6, -.3, -1), (0, 1, 0)), ((.6, -.3, -1), (0, 1, 0)), (1, .2, -.3), (-1, .2, -.3))
UPB = lambda s, z, c: arms(wide_stand(4, s, -2, 0, chest=c), A(.50, -.28, z), A(-.50, -.28, z), ((.1, -.2, 1), (-.4, -1, 0)), ((-.1, -.2, 1), (.4, -1, 0)), (1, .25, .1), (-1, .25, .1))
TOP, TOP2 = UPB(.10, 2.02, -14), UPB(.16, 1.98, -11)
DOWN = arms(wide_stand(4, .38, 6, 0, chest=4), A(.36, -.36, 1.02), A(-.36, -.36, 1.02), ((-.5, -1, -.3), (-1, 0, 0)), ((.5, -1, -.3), (1, 0, 0)), (1, .3, -.2), (-1, .3, -.2))
FLEX = arms(wide_stand(8, .30, 2, 4, chest=-10), A(.62, -.24, 1.12), A(-.64, -.18, 1.10), ((.1, -.6, 1), (-1, -.2, 0)), ((-.1, -.6, 1), (1, -.2, 0)), (1, .5, -.3), (-1, .5, -.3))


def crown(f):
    k = curve(f, {0: 0, 13: 0, 21: 1, 30: 1, 38: 0, SUM: 0})
    return float(k), (0, -.42 - .30 * np.sin(pi * min(k, 1)), 2.10), 1.22, -10


K = m.blink({}, 8, shut=.3)
p = loc(A(0, -.50, 2.10))
show(K, 'fx_flash', (21, .3, p, (78, 0, 0)), (24, 1.35, p, (78, 0, 14)), (29, 1.0, p, (78, 0, 34)), (33, 0, p, (78, 0, 44)))
p = loc(A(0, 0, .03))
show(K, 'fx_ring', (41, .3, p), (45, 1.35, p), (49, 1.7, p), (52, 0, p))
for i in range(8):
    b = 2 * pi * i / 8 + .3; d = A(np.cos(b), np.sin(b), 0)
    show(K, f'fx_chip{i}', (41, .3, loc(d * .5 + UP * .06)), (45, 1.0, loc(d * 1.0 + UP * (.40 + .1 * (i % 3)))), (50, .8, loc(d * 1.3 + UP * .28)), (54, 0, loc(d * 1.45 + UP * .05)))
m.play('summon', SUM, {0: BOWED, 8: BOWED, 14: DOWN, 21: TOP, 30: TOP2, 38: DOWN, 42: FLEX, 48: FLEX, SUM: READY}, K, live(crown), step=2)


def cull(near=.13, rays=20):
    """Leave out faces that lie close under other parts, whatever the pose: the dome under the hat, the suit under the plates. Cloth that swings,
    the ship and the weapon never count as cover."""
    from mathutils.bvhtree import BVHTree
    loose = ('cape', 'plate', 'hand', 'pad', 'fx')
    names = lambda g: list(g.w[1])
    still = lambda g: not g.fx and not any(b.startswith(loose) for b in names(g))
    V, F_, n = [], [], 0
    for g in m.parts:
        if still(g):
            V.append(g.v); F_ += [tuple(i + n for i in f) for f in g.f]; n += len(g.v)
    tree = BVHTree.FromPolygons([tuple(v) for v in np.vstack(V)], F_)
    D = fib(rays * 2)
    for g in m.parts:
        if not still(g) or g.mat.startswith('glow') or getattr(g, 'keep', False):
            continue
        open_ = np.zeros(len(g.v), bool)
        N = g.normals()
        for i, (v, nn) in enumerate(zip(g.v, N)):
            o = Vector(v + nn * .004)
            for d in D[D @ nn > .12]:
                if tree.ray_cast(o, Vector(d), near)[0] is None:
                    open_[i] = True
                    break
        keep = [f for f in g.f if open_[list(f)].any()]
        if len(keep) == len(g.f) or not keep:
            continue
        use = np.unique(np.concatenate([list(f) for f in keep]))
        re_ = -np.ones(len(g.v), int); re_[use] = np.arange(len(use))
        g.p0 = g._p0()[use]
        g.f = [tuple(int(re_[i]) for i in f) for f in keep]
        g.v, g.col = g.v[use], g.col[use]
        if g.w[0] == 'map':
            g.w = ('map', {b: np.asarray(w)[use] for b, w in g.w[1].items()}, 0)


def thin(g, ratio):
    """Fewer triangles for a dense part, the form kept (Blender's edge collapse); colour and weights come from the nearest old point."""
    import bpy
    from mathutils.kdtree import KDTree
    me = bpy.data.meshes.new('thin')
    me.from_pydata([tuple(map(float, v)) for v in g.v], [], [list(map(int, f)) for f in g.f])
    ob = bpy.data.objects.new('thin', me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = ratio
    out = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V, F_ = np.array([v.co[:] for v in out.vertices]), [tuple(p.vertices) for p in out.polygons]
    ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    kd = KDTree(len(g.v))
    for i, v in enumerate(g.v):
        kd.insert(v, i)
    kd.balance()
    N, M = g.normals(), Geo(V, F_).normals()
    near = []
    for v, n in zip(V, M):                                                # the nearest point of the same side: thin cloth has two colours
        c = kd.find_n(v, 10)
        near.append(min(c, key=lambda x: x[2] + .06 * (1 - float(N[x[1]] @ n)))[1])
    near = np.array(near)
    g.p0 = g._p0()[near] + (V - g.v[near])
    g.v, g.f, g.col = V, F_, g.col[near]
    if g.w[0] == 'map':
        g.w = ('map', {b: np.asarray(w)[near] for b, w in g.w[1].items()}, 0)


def dress():
    """Everything the kit adds late, then the cuts that keep the count in budget."""
    m._dress()
    for f_ in m._forms:
        f_._dress()
    cull()
    count = lambda g: sum(len(f) - 2 for f in g.f)
    cloth = lambda g: g.mat == 'cloth' and any(x.startswith(('cape',)) for x in g.w[1]) and count(g) > 2000
    free = [g for g in m.parts if not (g.fx or getattr(g, 'keep', False) or any(x.startswith('fx') for x in g.w[1]) or cloth(g) or count(g) < 170)]
    rest, most = sum(count(g) for g in m.parts) - sum(count(g) for g in free), sum(count(g) for g in free)
    share = lambda g: 1.1 if count(g) > 2600 and g.mat == 'skin' and 'hand.L' in g.w[1] else .45 if count(g) > 2600 else .75 if count(g) > 1300 else 1.0 if count(g) > 420 else 1.6      # calm cloth gives most, small round things least
    a, b = 0, 1
    for _ in range(30):                                                  # find the measure that meets the budget
        r = (a + b) / 2
        a, b = (a, r) if rest + sum(count(g) * min(1, r * share(g)) for g in free) > m.budget - 1200 else (r, b)
    print('thin', round(r, 2), 'fixed', rest, 'free', most, sorted(((count(g), g.mat, list(g.w[1])[0]) for g in free), key=lambda x: -x[0])[:30])
    for g in free:
        if r * share(g) < 1:
            thin(g, r * share(g))


CARD = dict(clip='idle', frame=0, yaw=20, pitch=-5, zoom=1.15)

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    dress()
    if 'sizes' in args:
        L = sorted(((sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[0]) for g in m.parts), key=lambda x: -x[0])
        D = {}
        for n_, mt, b in L:
            D[b.split('.')[0][:5]] = D.get(b.split('.')[0][:5], 0) + n_
        print(sorted(D.items(), key=lambda x: -x[1]))
        print(sum(x[0] for x in L), 'fx', sum(x[0] for x in L if x[2].startswith('fx')), L[:40])
    elif args and args[0].endswith('.png'):
        clip, *fr = args[1:] or ['']
        V = dict(body=(('body', 20, 3), ('body', -135, 58), ('body', 45, 58), ('body', 160, 8)), close=(('head', 20, 2), ('head', 75, 4), ('chest', 20, 4), ('chest', 170, 15)))
        if clip in V:
            v, clip = V[clip], ''
        else:
            v = V['body']
        m.preview(args[0], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if fr else 760)
    else:
        m.finish(card=eval(os.environ['CARD']) if 'CARD' in os.environ else CARD, ao_tint='#4a2418', ao=0 if '--draft' in sys.argv else .45, soft=1)
