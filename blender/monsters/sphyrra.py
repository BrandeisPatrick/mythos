"""Sphyrra, Keeper of the Riddle: a sphinx of honey marble at rest. A pale smooth mask under a striped head cloth, folded golden wings, and a
floating tablet with three signs: four rays, two rays, three rays. A spiral, the sign of the riddle, sits on her brow and haunches.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch, Monster

m = Monster('sphyrra', 'Sphyrra, Keeper of the Riddle', deck='Myth', role='small', attribute='EARTH', type='Beast', level=3, atk=1000, defense=2000,
            accent='#8ff5dc', range='ranged',
            lore='She asks every traveller the same three signs and has never told anyone they were wrong. '
                 'The road behind her is paved with those who answered quickly.')
H0, H1, H2, H3 = '#8f6a30', '#cfa55a', '#ecd094', '#fff3d2'               # honey marble
A0, A1, A2, A3 = '#94651a', '#dfaa34', '#f8cf5c', '#fff0b8'               # gold
EDGE = '#ffdd80'
I0, I1 = '#d8a848', '#fff0c0'                                             # the mask
T0, T1 = '#16454e', '#2b7480'                                             # the dark stripe
GL, GL1, GL2 = '#8ff5dc', '#4fd6c0', '#d8fff2'
gs = lambda q, s: np.exp(-(q / s) ** 2)
KEEP = []


def add(g, bone=None, **kw):
    g = g.copy()
    if g.mat.startswith('glow'):
        g.col[:, :3] *= .72
    elif g.surf is None and not g.mat.startswith('fx'):
        g.surface('smooth')
    return m.add(g, bone, **kw)


def place(g, o, n, up, s=1.0):
    """Put a part made in the plane (x right, y up, z towards the viewer) at o, looking along n."""
    n = unit(n); up = unit(np.asarray(up, float) - n * np.dot(n, up)); x = np.cross(up, n)
    g.v = g.v * s @ np.array([x, up, n]) + np.asarray(o, float)
    return g


# ---------------------------------------------------------------- bones
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .62, .36), (0, .25, .46), 'root')
m.bone('chest', (0, .25, .46), (0, -.26, .62), 'hips')
m.bone('neck', (0, -.30, .70), (0, -.37, .90), 'chest')
m.bone('head', (0, -.37, .90), (0, -.40, 1.30), 'neck')
m.bone('arm.L', (.19, -.22, .46), (.20, -.20, .12), 'root')
m.bone('paw.L', (.20, -.20, .12), (.20, -.95, .07), 'root')
m.bone('thigh.L', (.24, .62, .40), (.30, .40, .16), 'root')
m.bone('wing.L', (.20, .02, .72), (.31, -.12, 1.08), 'chest')
for i, (a, b) in enumerate((((.31, -.10, 1.06), (.30, .60, .95)), ((.28, -.04, .94), (.28, .50, .72)), ((.24, .02, .80), (.27, .45, .50)))):
    m.bone(f'fan{i}.L', a, b, 'wing.L')
TP = np.array([(0, .84, .30), (.10, 1.06, .20), (.34, 1.14, .13), (.56, .98, .11), (.66, .70, .12), (.70, .44, .22), (.68, .26, .42)])
TB = m.chain('tail', TP, 'hips')
m.mirror_bones()

# ---------------------------------------------------------------- the body: one smooth skin of marble
parts = [tube([(0, .92, .27), (0, .76, .38), (0, .50, .42), (0, .18, .45), (0, -.10, .50), (0, -.28, .56), (0, -.34, .70), (0, -.375, .86), (0, -.39, 1.00)],
              [(.12, .13), (.25, .245), (.27, .27), (.235, .245), (.25, .265), (.235, .235), (.165, .17), (.105, .11), (.10, .105)], 28, 6)]
for q in (1, -1):
    parts += [ball((.155, .30, .235), 28, 18).rot(x=-14).move(q * .225, .60, .285),                          # thigh
              tube([(q * .30, .74, .09), (q * .33, .52, .085), (q * .33, .30, .07)], [(.075, .08), (.078, .078), (.078, .066)], 18, 5),      # hind foot
              ball((.13, .17, .20), 24, 16).move(q * .165, -.20, .44),                                      # shoulder
              tube([(q * .19, -.18, .40), (q * .205, -.17, .20), (q * .205, -.30, .115), (q * .20, -.62, .095), (q * .195, -.86, .085)],
                   [(.095, .115), (.092, .105), (.085, .085), (.080, .078), (.092, .074)], 22, 6),
              ball((.095, .075, .100), 20, 12).move(q * .095, -.44, .585)]
    for i in range(4):                                                    # toes
        x = (i - 1.5) * .053
        parts.append(ball((.036, .068, .054), 16, 10).move(q * .195 + x, -.935 + .018 * abs(i - 1.5), .046))
        parts.append(ball((.032, .060, .048), 16, 10).move(q * .33 + x * .9, .235 + .016 * abs(i - 1.5), .042))
body = fuse(parts, .017, 5, 12500)
body.v[:, 2] = np.maximum(body.v[:, 2], .002)
N_ = body.normals()
z, y, x = body.v[:, 2], body.v[:, 1], body.v[:, 0]
body.col[:, :3] = ramp([(0, H0), (.30, H1), (.68, H2), (1, H3)], np.clip(.18 + .55 * z / .8 + .30 * N_[:, 2], 0, 1))
body.use('bone', 180).surface('membrane', 3.2, .3)
from mathutils.bvhtree import BVHTree
BT = BVHTree.FromPolygons([tuple(p) for p in body.v], body.f)


def on(o, d):
    """Where a ray from o along d meets the body from outside: point, normal."""
    h, n, _, _ = BT.ray_cast(Vector(o), Vector(unit(d)))
    return (np.array(h), np.array(n)) if h is not None else (None, None)


BB = ['hips', 'chest', 'neck', 'head', 'arm.L', 'arm.R', 'paw.L', 'paw.R', 'thigh.L', 'thigh.R']


def body_w(g):
    """Weights for the body and for what lies on it: legs stay on the ground, the trunk breathes."""
    v = g.v; leg = {}
    def seg(b):
        a, e, _ = m.bones[b]; ab = e - a
        t = np.clip(((v - a) @ ab) / (ab @ ab), 0, 1)
        return np.linalg.norm(v - (a + t[:, None] * ab), axis=1)
    r = dict(hips=.24, chest=.24, neck=.12, head=.12, arm=.10, paw=.08, thigh=.17)
    d = {b: np.maximum(seg(b) / r[b.split('.')[0]], .05) for b in BB}
    w = {b: q ** -4.0 for b, q in d.items()}
    w['head'] = w['head'] * smoothstep(v[:, 2], .82, .96)
    t = sum(w.values())
    top = np.sort(np.array(list(w.values())), 0)[-4]
    w = {b: np.where(q >= top, q, 0) for b, q in w.items()}; t = sum(w.values())
    g.w = ('map', {b: q / t for b, q in w.items()}, 0)
    return g


Monster._w0 = Monster._weights
Monster._weights = lambda s, g: g.w[1] if g.w[0] == 'map' else s._w0(g)
add(body_w(body))
lay = lambda g: add(body_w(g))
for q in (1, -1):                                                         # claws: small round golden caps
    for i in range(4):
        x = (i - 1.5) * .053
        for cx, cy in ((q * .195 + x, -.985 + .018 * abs(i - 1.5)), (q * .33 + x * .9, .190 + .016 * abs(i - 1.5))):
            add(ball((.013, .026, .015), 10, 7).move(cx, cy, .030).paint(A2).use('metal'), ('paw' if cy < 0 else 'thigh') + ('.L' if q > 0 else '.R'))


def line_on(pts, dirs, r=.010, col=EDGE, lift=.4, mat='metal'):
    """A cord on the body through points found along rays."""
    P, N = [], []
    for o, d in zip(pts, dirs):
        h, n = on(o, d)
        if h is not None:
            P.append(h); N.append(n)
    P, N = np.array(P), np.array(N)
    for _ in range(3):
        P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25; N[1:-1] = N[1:-1] * .5 + (N[:-2] + N[2:]) * .25
    k = np.linspace(0, 1, len(P))
    lay(cord(P + N * r * lift, N, r * np.minimum(1, .25 + 6 * np.minimum(k, 1 - k)), .8, False, None, col, 8, mat))


for q in (1, -1):                                                         # the spiral of the riddle, inlaid in the haunch
    a = np.linspace(0, 2 * pi * 2.1, 60)
    R = .018 + .125 * (a / a[-1])
    c = A(q * .9, .60, .33)
    P = [c + A(0, R[i] * cos(a[i] + 2.2) * 1.05, R[i] * sin(a[i] + 2.2)) for i in range(60)]
    e = P[-1]
    P += [e + A(0, -.05 * k, -.012 * k * k) for k in range(1, 7)]
    line_on(P, [A(-q, 0, 0)] * len(P), .011)
    # gold bands: wrist and upper foreleg
    for y0, w_ in ((-.70, .030), (-.62, .012)):
        t = np.linspace(0, 2 * pi, 30, endpoint=False)
        P, N = [], []
        for b in t:
            h, n = on(A(q * .197 + .3 * sin(b), y0, .085 + .3 * cos(b)), A(-sin(b), 0, -cos(b)))
            P.append(h); N.append(n)
        P = np.array(P); P[:, 2] = np.maximum(P[:, 2], .012)
        g = cord(P, np.array(N), w_, .42, True, None, A2 if w_ > .02 else EDGE, 8)
        add(g, 'paw' + ('.L' if q > 0 else '.R'))

for y0, w_ in ((.205, .024), (.245, .009), (.165, .009)):                  # a golden girth behind the wings
    t = np.linspace(.0, 2 * pi, 72, endpoint=False)
    P, N = [], []
    for b in t:
        d = A(sin(b), .25 * cos(b), cos(b))
        h, n = on(A(0, y0, .40) + unit(d) * .6, -d)
        P.append(h); N.append(n)
    P, N = np.array(P), np.array(N)
    for _ in range(6):
        P = P * .5 + (np.roll(P, 1, 0) + np.roll(P, -1, 0)) * .25
    ok = P[:, 2] > .12
    i0 = int(np.argmin(ok)); P, N, ok = np.roll(P, -i0, 0), np.roll(N, -i0, 0), np.roll(ok, -i0)
    lay(cord(P[ok], N[ok], w_, .45, False, None, A2 if w_ > .02 else EDGE, 8))
for i in range(8):                                                        # plates down the spine, large to small
    y0 = .12 + .092 * i
    h, n = on(A(0, y0, 1.2), A(0, 0, -1))
    if i in (2, 3):
        n = unit(n + A(0, 0, .5))
    w_ = .112 - .0075 * i
    g = petal(h + n * (.016 - .001 * i) - A(0, .06, 0), unit(A(0, 1, 0) - n * n[1] + n * .10), n, .150 - .005 * i, w_ * 2, 8, bud(9, .35, .75, .50), .016, -.20, 16, 0)
    lay(tone(g, [(0, A0), (.5, A1), (1, A2)], None, EDGE, .16, A3, .07).use('metal'))
for i in range(5):                                                        # rings that clothe the neck
    t = i / 4
    c_ = A(0, -.352 - .030 * t, .815 + .125 * t)
    add(ring(.128 - .010 * t, .0165, 40, 10, sharp=180).scale(1, 1.05, 1).aim(c_, A(0, -.16, 1), FRONT).paint(A2 if i % 2 == 0 else A1).use('metal'), 'neck')

# ---------------------------------------------------------------- the broad collar: gold rings and two rows of drops, laid on the chest
CO, CN = A(0, -.335, .80), unit(A(0, -.52, .86))
CX = A(1, 0, 0); CY = np.cross(CN, CX)                                    # CY points up her back
def ring_at(R, drop, n=64, h0=.5):
    P, N = [], []
    for b in np.linspace(0, 2 * pi, n, endpoint=False):
        d = CX * sin(b) - CY * cos(b)                                     # b = 0 : front
        r_ = R * (1 + .16 * max(cos(b), 0))
        o = CO + d * r_
        h, nn = on(o + CN * h0 + d * .10, -CN - d * .20)
        P.append(h if h is not None else o); N.append(nn if nn is not None else CN)
    P, N = np.array(P), np.array(N)
    for _ in range(4):
        P = P * .5 + (np.roll(P, 1, 0) + np.roll(P, -1, 0)) * .25; N = N * .5 + (np.roll(N, 1, 0) + np.roll(N, -1, 0)) * .25
    return P, N / np.linalg.norm(N, axis=1, keepdims=True)
RR = [ring_at(r, 0) for r in (.150, .195, .245, .300)]
rows = [RR[0][0] - RR[0][1] * .01] + [P + N * h for (P, N), h in zip(RR[:4], (.022, .026, .022, .012))] + [RR[3][0] - RR[3][1] * .012]
g = rings(rows)
g.col[:, :3] = ramp([(0, A1), (1, A0)], np.repeat([0, 0, .3, .6, 1, 1], 64))
lay(g.use('metal'))
for (P, N), r_, h in zip(RR, (.013, .008, .008, .014), (.026, .030, .026, .014)):
    lay(cord(P + N * h, N, r_, .9, True, None, EDGE, 6))
for j, (a, b, n, cc) in enumerate(((0, 1, 20, (T0, T1)), (1, 2, 22, (A1, A3)), (2, 3, 24, (T0, T1)))):
    for i in range(n):
        t = i * 64 / n; k = int(t) % 64
        p0, p1 = RR[a][0][k], RR[b][0][k]
        nn = RR[a][1][k]
        g = petal(p0 + nn * .024 + (p1 - p0) * .06, p1 - p0, nn, np.linalg.norm(p1 - p0) * .90, (.036, .046, .058)[j], -4, bud(5, .12, .7, .6), .014, -.2, 8)
        lay(tone(g, [(0, cc[0]), (1, cc[1])]).use('metal' if j == 1 else 'bone'))
h, n = on(A(0, -1, .665), A(0, 1, -.05))
g = ball((.040, .040, .024), 22, 12).grad(GL1, GL2, 'y')
lay(place(g, h + n * .022, n, UP).use('glow:' + GL))
lay(place(ring(.044, .011, 32, 8, sharp=180), h + n * .018, n, UP).paint(EDGE).use('metal'))

# ---------------------------------------------------------------- the mask
FS = .137
FO, FN = A(0, -.415, 1.075), A(0, -1, 0)


def face_d(x, y):
    ax = np.abs(x)
    d = .98 * np.sqrt(np.maximum(1 - (x / 1.05) ** 2 - ((y + .02) / 1.50) ** 2, .003)) ** .85
    nose = gs(ax, .10 + .07 * smoothstep(y, .05, -.28)) * (.09 + .24 * smoothstep(y, .42, -.27)) * smoothstep(y, -.44, -.32) * smoothstep(y, .75, .35)
    sock = -.10 * gs(ax - .42, .25) * gs(y - .22, .15) + .055 * gs(ax - .43, .20) * gs(y - .185, .085)
    brow = .05 * gs(y - (.47 - .22 * (ax - .42) ** 2), .075) * smoothstep(ax, .95, .75) * smoothstep(ax, .05, .2)
    lips = .055 * gs(ax, .25) * (gs(y + .635, .058) * (1 - .25 * gs(ax, .05)) + 1.1 * gs(y + .765, .062))
    chin = .10 * gs(ax, .27) * gs(y + 1.12, .17)
    cheek = .045 * gs(ax - .60, .22) * gs(y + .18, .22)
    return d + nose + sock + brow + lips + chin + cheek


n = 57; k = 73
s_ = np.linspace(-1, 1, n); s_ = s_ * (.72 + .28 * s_ ** 2)
S, T = np.meshgrid(s_, np.linspace(-1, 1, k))
x, y = S * np.sqrt(1 - T ** 2 / 2), T * np.sqrt(1 - S ** 2 / 2) * 1.40
x = x * (1 - .20 * smoothstep(-y, .25, 1.4))
d = face_d(x, y)
i = np.arange(n * k).reshape(k, n)
F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
g = Geo(np.stack([x, y, d], -1).reshape(-1, 3), F, mat='metal', sharp=180)
c = np.clip(.62 + .22 * y / 1.4 + 1.1 * (d - .98 * np.sqrt(np.maximum(1 - (x / 1.05) ** 2 - ((y + .02) / 1.5) ** 2, .003)) ** .85 - .03), 0, 1)
g.col[:, :3] = ramp([(0, I0), (1, I1)], c.ravel())
g.tint(A0, (np.exp(-((y + .70) / .022) ** 2) * smoothstep(np.abs(x), .30, .22)).ravel() * .8)
add(place(g, FO, FN, UP, FS), 'head')
rim_ = np.concatenate([i[0], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]])       # the mask ends in a rolled edge that stands free of the head
P = np.stack([x, y, d], -1).reshape(-1, 3)[rim_][::2]
g = cord(P * [1, 1, 1] + [0, 0, .0], P * [1, 1, 0] + [0, 0, .3], .050, 1, True, None, A1, 8)
add(place(g, FO, FN, UP, FS), 'head')
add(ball((.128, .135, .17), 24, 16).move(0, -.385, 1.075).paint(T0).use('bone'), 'head')
fp = lambda x, y, h=0.0: FO + (A(1, 0, 0) * x + UP * y + FN * (float(face_d(np.array(float(x)), np.array(float(y)))) + h)) * FS


def fline(pts, r, col, lift=.01, mat='metal', bone='head', flat=.8):
    q = spline(np.array([(a, b, 0) for a, b in pts], float), 6)
    P = np.array([fp(a, b, lift) for a, b, _ in q]); w_ = np.linspace(0, 1, len(P))
    add(cord(P, P - (FO + A(0, .06, 0)), r * FS * np.minimum(1, .2 + 4 * np.minimum(w_, 1 - w_)), flat, False, None, col, 8, mat), bone)


for q, nm in ((1, '.L'), (-1, '.R')):
    ex, ey = .43, .19
    c = fp(q * ex, ey)
    m.bone('eye' + nm, c, c + A(0, 0, .05), 'head')
    t = np.linspace(0, 2 * pi, 28, endpoint=False)
    ox = cos(t) * .225; oy = np.where(sin(t) > 0, .55, .80) * sin(t) * .105 + .10 * ox
    P0 = np.array([fp(q * (ex + a), ey + b) for a, b in zip(ox, oy)]); c0 = P0.mean(0)
    for kk, cc, l in ((1.0, T0, .012), (.80, GL, .040), (.42, '#ffffff', .062)):
        P = np.vstack([c0 + (P0 - c0) * kk, c0 + FN * .03 * FS]) + FN * l * FS
        f = [(i, (i + 1) % 28, 28)[::q] for i in range(28)]
        add(Geo(P, f, sharp=180).paint(cc).use('bone' if kk == 1 else 'glow:' + (GL if kk > .5 else '#ffffff')), 'eye' + nm)
    fline([(q * .20, .12), (q * .30, .27), (q * .44, .315), (q * .60, .27), (q * .74, .19), (q * .92, .20)], .030, T0, .02, 'bone')      # the drawn line of the eye
    fline([(q * .13, .37), (q * .30, .50), (q * .52, .52), (q * .76, .42), (q * .90, .33)], .034, A1, .015)                           # brow
    fline([(q * .30, .02), (q * .46, -.12), (q * .56, -.42), (q * .47, -.78)], .022, T0, .012, 'bone')


# ---------------------------------------------------------------- the striped head cloth
HZ = 1.075
NC, BANDS = 35, 17
edge_rows = lambda n, e=.004: np.concatenate([[(b + e) / n, (b + .33) / n, (b + .67) / n, (b + 1 - e) / n] for b in range(n)])      # rows close to both sides of a stripe: clean borders
q = np.unique(np.concatenate([np.linspace(0, .27, 14), edge_rows(BANDS)[edge_rows(BANDS) > .28], [1.0]]))
NR = len(q)
zz = np.interp(q, (0, .06, .16, .30, .46, .60, .74, .88, 1), (1.318, 1.314, 1.285, 1.225, 1.135, 1.045, .955, .885, .845))
wx = np.interp(q, (0, .06, .16, .30, .46, .60, .74, .88, 1), (.004, .055, .115, .155, .180, .213, .258, .285, .280))
dy = np.interp(q, (0, .06, .16, .30, .46, .60, .74, .88, 1), (.004, .060, .125, .170, .195, .200, .195, .190, .185))
op = np.interp(q, (0, .13, .18, .24, .34, .48, .62, .80, 1), (pi, pi, 2.95, 2.55, 2.20, 2.02, 1.92, 1.86, 1.80))      # how far it comes round to the front
for a in (zz, wx, dy, op):
    b = a.copy()
    for _ in range(3):
        b[1:-1] = (b[:-2] + 2 * b[1:-1] + b[2:]) / 4
    a[:] = b
CY0 = -.375


def resample(p, n):
    """The curve through p, sampled where the stripes begin and end."""
    f = spline(p, 24); d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]); d_ /= d_[-1]
    return np.stack([np.interp(edge_rows(n), d_, f[:, i_]) for i_ in range(3)], 1)



def cloth_pt(i, u, off):
    a = u * op[i]
    rib = .0085 * np.abs(sin(q[i] * BANDS * pi)) ** .7 * smoothstep(q[i], .22, .27)
    r = off + rib * (off >= 0)
    fx_ = np.where(cos(a) < 0, .86, 1.0)
    return np.stack([(wx[i] + r) * sin(a), CY0 + (dy[i] * fx_ + r) * cos(a), np.full_like(a, zz[i])], -1)


u = np.linspace(-1, 1, NC)
R1 = np.array([cloth_pt(i, u, .004) for i in range(NR)]); R2 = np.array([cloth_pt(i, u, -.012) for i in range(NR)])
g = _stitch([np.vstack([a, b[::-1]]) for a, b in zip(R1, R2)], True, 180)
band = np.concatenate([np.repeat(((np.floor(q * BANDS + 1e-6) % 2) * (q > .27) + (np.abs(q - .19) < .016)).astype(int), 2 * NC), [0, 0]])      # a calm golden crown, then stripes
g.col[:, :3] = np.where(band[:, None] > 0, ramp([(0, T0), (1, T1)], np.concatenate([np.repeat(q, 2 * NC), [0, 0]])), ramp([(0, A2), (1, A1)], np.concatenate([np.repeat(q, 2 * NC), [0, 0]])))
add(g.use('bone'), 'head')
add(lathe([(.058, -.012), (.052, .004), (.030, .012), (0, .014)], 28, 3, 180).aim((0, CY0, 1.312), UP, FRONT).paint(A2).use('metal'), 'head')
add(ring(.056, .007, 36, 8, sharp=180).move(0, CY0, 1.306).paint(EDGE).use('metal'), 'head')
for e in (0, -1):                                                         # rolled edges
    P = np.array([cloth_pt(i_, u[[e]], -.002)[0] for i_ in range(9, NR)])
    add(cord(P, np.tile(FRONT, (len(P), 1)), .010, 1, False, None, EDGE, 8), 'head')
P = R1[-1] * .5 + R2[-1] * .5
add(cord(P, np.stack([sin(u * op[-1]), cos(u * op[-1]), 0 * u], 1), .010, 1, False, None, EDGE, 8), 'head')
for s in (1, -1):                                                         # the two tails of the cloth on the chest
    P = resample(np.array([(s * .205, -.355, .93), (s * .205, -.425, .85), (s * .180, -.505, .74), (s * .168, -.560, .62), (s * .166, -.562, .50)]), 11)
    t = edge_rows(11)
    rib = np.abs(sin(t * 11 * pi)) ** .7
    g = sweep(P, A(s * .25, -1, .15), np.interp(t, (0, .3, 1), (.052, .074, .088)), .009 + .004 * rib, -.06, 16, 0, True, .6)
    bd = (np.floor(g.t * 11 + 1e-6) % 2).astype(int)
    g.col[:, :3] = np.where(bd[:, None] > 0, rgb(T1), rgb(A1))
    g.w = ('map', {'head': 1 - smoothstep(g.t, .02, .35), 'neck': smoothstep(g.t, .02, .35) * (1 - smoothstep(g.t, .35, .7)), 'chest': smoothstep(g.t, .35, .7)}, 0)
    add(g.use('bone'))
    g = rod(np.array([P[-1] + A(-s * .088, 0, 0), P[-1], P[-1] + A(s * .088, 0, 0)]), .013, 10, 5).paint(EDGE).use('metal')
    add(g, 'chest')
P = resample(np.array([(0, -.19, .90), (0, -.145, .82), (0, -.10, .74), (0, -.02, .70), (0, .08, .695)]), 7)     # the gathered tail behind
t = edge_rows(7); rib = np.abs(sin(t * 7 * pi)) ** .7
g = sweep(P, A(0, .4, 1), np.interp(t, (0, .2, .8, 1), (.11, .062, .050, .040)), .034 + .010 * rib, 0, 16)
bd = (np.floor(g.t * 7 + 1e-6) % 2).astype(int); g.col[:, :3] = np.where(bd[:, None] > 0, rgb(T1), rgb(A1))
g.w = ('map', {'head': 1 - smoothstep(g.t, .02, .4), 'chest': smoothstep(g.t, .02, .4)}, 0)
add(g.use('bone'))
# brow band and the spiral of the riddle
t = np.linspace(-1, 1, 41)
P = np.array([fp(.90 * a, .98 - .20 * abs(a) ** 2.2, .035) for a in t])
add(cord(P, P - (FO + A(0, .10, 0)), .026, .42, False, None, A2, 12), 'head')
for h in (.175, -.175):
    Q = np.array([fp(.90 * a, .98 - .20 * abs(a) ** 2.2 + h, .040) for a in t])
    add(cord(Q, Q - (FO + A(0, .10, 0)), .006, .9, False, None, EDGE, 6), 'head')
a = np.linspace(0, 2 * pi * 1.55, 44)
R = .010 + .044 * (a / a[-1])
c = fp(0, 1.02, .10) + A(0, -.006, .060)
P = np.array([c + A(R[i] * cos(a[i] + 1.75 - a[-1] + pi * .75), 0, R[i] * sin(a[i] + 1.75 - a[-1] + pi * .75)) for i in range(44)])
P = np.vstack([P, spline(np.array([P[-1], P[-1] + A(.012, -.002, -.025), fp(.02, .98, .10)]), 5)[1:]])
k_ = np.linspace(0, 1, len(P))
add(cord(P, np.tile(FRONT, (len(P), 1)), .0135 * np.minimum(1, .45 + 2 * k_), 1, False, None, A2, 10), 'head')
add(ball((.017, .014, .017), 14, 10).move(*c).paint(GL).use('glow:' + GL), 'head')

# ---------------------------------------------------------------- wings: three rows of broad feathers under a golden shoulder
fcol = [[(0, '#6d4a16'), (.35, '#b98428'), (.70, A2), (.82, '#fff3d2'), (1, '#fffaf0')], [(0, T0), (.55, T1), (.80, '#4f9da6'), (1, '#8fd0d0')], [(0, A0), (.5, A1), (1, A3)]]
wr, rt = A(.325, -.13, 1.10), A(.215, .05, .66)
for j, (n, L0, L1, W0, W1, a0, a1, off) in enumerate(((10, 1.34, .46, .150, .135, 6, 64, 0.0), (8, .74, .34, .150, .130, 2, 58, .026), (7, .42, .24, .145, .125, -6, 54, .050))):
    for i in range(n):
        t = i / (n - 1)
        o = wr + (rt - wr) * t * (.96 - .05 * j) + A(off * .9, .035 + .02 * j, -.01)
        an = math.radians(a0 + (a1 - a0) * t ** .9)
        d = A(-.10 + .16 * t, cos(an), -sin(an))
        nr = unit(A(1, .10, .25 * (1 - t)))
        L, W = L0 + (L1 - L0) * t ** .85, W0 + (W1 - W0) * t
        g = petal(o + nr * (.004 * i), d, nr, L, W, 9 - 5 * j, bud(9, .25, .60, .72), .020, -.16, 10, -6, .010)
        tone(g, fcol[j], H0 if j < 2 else A0, EDGE, .10, A3 if j < 2 else A1, .055)
        g = g.use('metal' if j == 2 else 'bone')
        b = 0 if t < .34 else 1 if t < .67 else 2
        add(g, f'fan{b}.L', mirror=True)
P = np.array([(.20, .10, .60), (.245, .00, .74), (.305, -.10, .92), (.345, -.165, 1.07), (.348, -.145, 1.150), (.335, -.075, 1.190), (.318, .01, 1.185)])      # the arm of the wing
g = tube(P, [(.040, .052), (.052, .070), (.056, .074), (.057, .070), (.049, .056), (.037, .040), (.017, .019)], 20, 6, sharp=180)
add(g.grad(A1, A2, 'z').use('metal'), 'wing.L', mirror=True)
Pf = spline(P, 8); T_, S_, N__ = frame_along(Pf, A(1, 0, 0))
for i in range(9):                                                        # small round feathers along the arm
    k0 = int((.12 + .094 * i) * (len(Pf) - 1))
    w_ = (.13, .14, .15, .155, .155, .15, .14, .13, .115)[i]
    d = unit(A(0, 1, -.25) - T_[k0] * .55)
    g = petal(Pf[k0] + A(.030, -.052, 0) + N__[k0] * .030, d, unit(A(1, -.22, .10)), w_ * 1.05, w_, 24, bud(8, .10, .75, .6), .016, -.24, 12)
    add(tone(g, [(0, A1), (.6, A2), (1, A3)], None, I1, .16).use('metal'), 'wing.L', mirror=True)
# ---------------------------------------------------------------- the tail, with a golden tuft
g = tube(TP, [.062, .050, .042, .037, .033, .030, .026], 18, 7, sharp=180)
g.grad(H1, H2, 'z').use('bone', 180).surface('membrane', 3.2, .3)
add(g, bones=['hips', *TB], power=5)
e, d = TP[-1], unit(TP[-1] - TP[-2])
add(place(lathe([(.028, -.03), (.042, -.02), (.046, 0), (.042, .02), (.028, .03)], 24, 2, 180), e, d, FRONT).paint(A2).use('metal'), TB[-1])
P = spline(np.array([e, e + d * .10, e + d * .20 + A(-.01, .02, .02), e + d * .30 + A(-.05, .05, .03)]), 5)
for g in bundle(P, A(1, 0, .02), .062, ('#8a4c0c', '#e8a62c', '#ffe9a4'), 8, 3, .8, .0, .10, 3):
    add(g, TB[-1])

# ---------------------------------------------------------------- the tablet and its three signs
TC, TN = A(.86, -.66, .92), unit(A(.10, -1, .16))
TU = unit(UP - TN * TN[2]); TX = np.cross(TU, TN)
m.bone('tablet', TC, TC + TU * .3, 'root')


def slab(w, h, th, r=.05, n=8):
    """A stele: straight sides, a round top. Outline in (x, y)."""
    o = [(-w, -h + r), (-w + r * .3, -h + r * .3), (-w + r, -h), (w - r, -h), (w - r * .3, -h + r * .3), (w, -h + r)]
    o += [(w * cos(a), h - w + w * sin(a)) for a in np.linspace(0, pi, 21)]
    return np.array(o)


def pillow(o, t, b=.012, back=True):
    c = o.mean(0); k = len(o)
    lay_ = lambda s, z: np.column_stack([c + (o - c) * s, np.full(k, z)])
    rs = [np.array([[*c, -t]]), lay_(.3, -t), lay_(.6, -t), lay_(.90, -t), lay_(.98, -t * .7), lay_(1, 0), lay_(.98, t * .7), lay_(.92, t), lay_(.75, t + b * .4), lay_(.5, t + b * .75), lay_(.25, t + b * .94), np.array([[*c, t + b]])]
    return _stitch(rs, False, 180)


W_, H_ = .200, .315
g = pillow(slab(W_, H_, 0), .028, .004)
g.col[:, :3] = ramp([(0, H1), (1, H3)], np.clip((g.v[:, 1] + H_) / (2 * H_), 0, 1))
add(place(g, TC, TN, TU).use('bone', 180).surface('membrane', 2.4, .3), 'tablet')
o = slab(W_, H_, 0)
for z_, k_, r, c in ((.0, 1.02, .021, A2), (.030, .82, .008, A1), (-.030, .82, .008, A1)):
    P = np.column_stack([o * k_, np.full(len(o), z_)])
    add(place(cord(P, np.column_stack([o, 0 * o[:, 0]]) + 1e-4, r, 1, True, None, c, 8), TC, TN, TU), 'tablet')


def sign(rays, s=1.0, th=.010, col=(GL2, GL1), mat='glow:' + GL):
    """A sign of the riddle: a ring, a heart, and rays: four, two or three."""
    out = [ring(.050 * s, .0085 * s, 36, 8, sharp=180), ball((.016 * s, .016 * s, .010 * s), 14, 8)]
    for i in range(rays):
        a = {4: pi / 4, 2: pi / 2, 3: pi / 2}[rays] + 2 * pi * i / rays
        d = A(cos(a), sin(a), 0)
        out.append(petal(d * .066 * s, d, (0, 0, 1), .050 * s, .026 * s, 0, bud(7, .35, .35, .5), .014 * s, 0, 8))
    g = many([Geo(q.v, q.f, sharp=180) for q in out])
    r = np.hypot(g.v[:, 0], g.v[:, 1]) / (.115 * s)
    g.col[:, :3] = ramp([(0, col[0]), (1, col[1])], r)
    return g.use(mat)


SG = [(4, A(0, .165, 0)), (2, A(0, -.02, 0)), (3, A(0, -.205, 0))]
for i, (n, c) in enumerate(SG):
    P = TC + TX * c[0] + TU * c[1]
    m.bone(f'sign{i}', P + TN * .03, P + TN * .03 + TU * .05, 'tablet')
    add(place(sign(n, .98), P + TN * .036, TN, TU), f'sign{i}')
    add(place(ring(.075, .009, 32, 6, sharp=180), P - TN * .032, -TN, TU).paint(A1).use('metal'), 'tablet')

# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


END, LOOK = A(0, -6.2, 1.35), unit(A(0, .25, 1))
LUP = unit(FRONT - LOOK * (FRONT @ LOOK))
MIX = (('#ffffff', GL), ('#ffffff', GL), ('#ffffff', GL))
for i, (n, _) in enumerate(SG):                                           # the signs, burning, that fly
    fxb(f'fx_sig{i}', END, LOOK)
    add(place(sign(n, 4.4, col=MIX[i]), END, LOOK, LUP), f'fx_sig{i}')
fxb('fx_seal', END, LOOK)                                                 # where they meet: all nine rays round one spiral
g = [ring(1.02, .035, 80, 8, sharp=180), ring(.74, .018, 72, 8, sharp=180)]
a = np.linspace(0, 2 * pi * 1.8, 70); R = .05 + .46 * (a / a[-1])
g.append(cord(np.column_stack([R * cos(a), R * sin(a), 0 * a]), np.tile(UP, (70, 1)), .036 * np.minimum(1, .4 + 2 * a / a[-1]), 1, False, None, GL, 8))
for i in range(9):
    b = 2 * pi * i / 9
    d = A(cos(b), sin(b), 0)
    g.append(petal(d * 1.10, d, UP, .52 if i % 3 == 0 else .34, .17, 0, bud(9, .5, .5, .45), .05, 0, 10))
    g.append(petal(d * .78, d, UP, .20, .09, 0, bud(7, .4, .4, .5), .03, 0, 8))
g = many([Geo(q.v, q.f, sharp=180) for q in g]); g.col[:, :3] = ramp([(0, '#ffffff'), (.6, GL), (1, GL1)], np.hypot(g.v[:, 0], g.v[:, 1]) / 1.6)
add(place(g, END, LOOK, LUP).use('glow:' + GL), 'fx_seal')
fxb('fx_star', END, LOOK)
m.add(place(star(1.9, 9, .12, '#ffffff', GL), END + LOOK * .06, LOOK, LUP), 'fx_star')
for i in range(2):
    fxb(f'fx_ring{i}', END, LOOK)
    m.add(place(disc_ring(1.5, .18, 72, '#ffffff', GL1, 1, .1), END, LOOK, LUP), f'fx_ring{i}')
SH = []
for i in range(9):                                                        # splinters of light
    a_ = 2 * pi * i / 9 + .2
    d = unit(A(cos(a_), sin(a_) * .8, .5 + .4 * (i % 3))); SH.append(d)
    n = fxb(f'fx_mote{i}', END)
    add(lathe([(0, -.10), (.034, 0), (0, .10)], 10, 1, 180).aim(END, d, UP).paint(GL).use('glow:' + GL), n)
FC = A(0, -.05, .015)
fxb('fx_floor', FC)                                                       # the circle she keeps
m.add(disc_ring(1.42, .10, 80, GL2, GL1, 1, .85).move(*FC), 'fx_floor')
m.add(disc_ring(1.20, .03, 80, GL2, GL2, .9, .9).move(*FC), 'fx_floor')
for i in range(9):
    a_ = 2 * pi * i / 9
    d = A(sin(a_), -cos(a_), 0)
    g = petal(FC + d * 1.22, d, UP, .13, .09, 0, bud(7, .4, .4, .5), .012, 0, 8)
    add(g.paint(GL).use('glow:' + GL), 'fx_floor')
GC = A(0, -1.62, .95)
for i, (n, _) in enumerate(SG):                                           # three signs that stand guard
    b = fxb(f'fx_guard{i}', GC, FRONT)
    add(place(sign(n, 4.0, col=('#ffffff', GL)), GC, unit(A(0, -1, .35)), UP), b)

# ---------------------------------------------------------------- moves
m.stance(both('wing', 3, 13, -15))


def clip(name, L, K, **kw):
    """m.clip(), but what is hidden waits inside the body, so that pictures and sizes stay true."""
    for b, (h, _, _) in m.bones.items():
        if b.startswith('fx'):
            for f in (0, L):
                K.setdefault(f, {}).setdefault(b, dict(scale=HIDDEN, loc=tuple(A(0, 0, .5) - h)))
    m.clip(name, L, K, **kw)


shut = lambda k: {'eye.L': dict(scale=(1, k, 1)), 'eye.R': dict(scale=(1, k, 1))}


def wings(z, x=0.0, y=0.0, fan=(0, 0, 0)):
    """Both wings: z turns them outwards and forward, x lifts them, fan spreads the feathers."""
    k = both('wing', x, y, -z)
    for i, f in enumerate(fan):
        k.update(both(f'fan{i}', f, 0, 0))
    return k


def key(*d):
    k = {}
    for q in d:
        k.update(q)
    return k


TAIL = dict(bones=TB, axis='z', amp=5, cycles=1, lag=.10)
clip('idle', 90, {0: {}, 23: {'tablet': dict(loc=(0, 0, .035), rot=(0, 0, 4))}, 27: shut(1), 30: shut(.08), 34: shut(1),
                    45: key({'chest': (-1.4, 0, 0), 'neck': (1.0, 0, 0), 'head': (1.6, 0, -5)}, wings(3, 1.5, 0, (1.2, .6, 0)), {'tablet': dict(loc=(0, 0, 0), rot=(0, 0, 0))}),
                    68: {'tablet': dict(loc=(0, 0, -.035), rot=(0, 0, -4))}, 90: {}}, wave=[TAIL], loop=True)

ATT, HIT = 68, 38
K = {8: key({'chest': (5, 0, 0), 'neck': (6, 0, 0), 'head': (14, 0, 0), 'tablet': dict(loc=(-.10, .05, -.05))}, wings(-6, -6, 0, (-3, -2, 0)), shut(.5)),
     18: key({'chest': (-9, 0, 0), 'neck': (-3, 0, 0), 'head': (3, 0, 0), 'tablet': dict(loc=(-.86, -.62, .10), rot=(0, 0, -6), scale=1.35)}, wings(58, 24, 0, (16, 4, -8)), shut(1.25)),
     28: key({'chest': (-10, 0, 0), 'neck': (-3, 0, 0), 'head': (4, 0, 0), 'tablet': dict(loc=(-.86, -.58, .14), rot=(-6, 0, -6), scale=1.42)}, wings(66, 28, 0, (20, 5, -10)), shut(1.35)),
     32: key({'chest': (7, 0, 0), 'neck': (4, 0, 0), 'head': (4, 0, 0), 'tablet': dict(loc=(-.86, -.84, .08), rot=(10, 0, -6), scale=1.36)}, wings(84, 10, 0, (10, 2, -6)), shut(1.35)),
     44: key({'chest': (5, 0, 0), 'neck': (3, 0, 0), 'head': (3, 0, 0), 'tablet': dict(loc=(-.86, -.76, .10), rot=(4, 0, -6), scale=1.35)}, wings(76, 14, 0, (12, 3, -6)), shut(1.2)),
     58: key({'chest': (1, 0, 0), 'neck': (0, 0, 0), 'head': (1, 0, 0), 'tablet': dict(loc=(-.12, -.10, .05), rot=(0, 0, 0), scale=1)}, wings(12, 5, 0, (3, 1, 0)), shut(1))}
TA = TC + A(-.86, -.80, .12)
for i, (n, c) in enumerate(SG):
    on_ = 17 + 3 * i
    K.setdefault(on_ - 2, {})[f'sign{i}'] = dict(scale=1); K.setdefault(on_, {})[f'sign{i}'] = dict(scale=1.6)
    K.setdefault(30, {})[f'sign{i}'] = dict(scale=1.35); K.setdefault(32, {})[f'sign{i}'] = dict(scale=.35)
    K.setdefault(46, {})[f'sign{i}'] = dict(scale=.35); K.setdefault(54, {})[f'sign{i}'] = dict(scale=1)
    a_ = 2 * pi * i / 3 + pi / 2
    s0 = TA + A(0, -.10, c[1] * 1.35) - END
    mid = A(1.15 * cos(a_), 3.0, .10 + .75 * sin(a_))
    show(K, f'fx_sig{i}', (29 + i // 2, .22, tuple(s0), (70, 0, 0)), (34, 1.0, tuple(mid), (30, 0, 120)), (HIT, 1.25, (.42 * cos(a_), .30 * sin(a_), .05), (0, 0, 240)), (HIT + 3, .2, (0, 0, 0), (0, 0, 300)))
show(K, 'fx_seal', (HIT - 1, .15, (0, 0, 0), (0, 0, 0)), (HIT + 3, 1.18, (0, 0, 0), (0, 0, 30)), (HIT + 6, 1.05, (0, 0, 0), (0, 0, 45)), (HIT + 13, 1.0, (0, 0, .03), (0, 0, 75)), (HIT + 19, 0, (0, 0, .1), (0, 0, 130)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0))
for i in range(2):
    show(K, f'fx_ring{i}', (HIT + 3 * i, .3), (HIT + 6 + 3 * i, 1.25), (HIT + 11 + 3 * i, 1.6), (HIT + 14 + 3 * i, 0))
for i, d in enumerate(SH):
    s_ = 1.2 + .35 * (i % 3)
    show(K, f'fx_mote{i}', (HIT + 1, .5, (0, 0, 0)), (HIT + 7, 1.3, tuple(d * s_)), (HIT + 14, 1.0, tuple(d * 1.4 * s_)), (HIT + 20, 0, tuple(d * 1.6 * s_)))
clip('attack', ATT, K, wave=[TAIL], hit=HIT)

DEF, GA, GB = 68, 15, 48
BOW = {'chest': (4, 0, 0), 'neck': (10, 0, 0), 'head': (18, 0, 0)}
WRAP = wings(172, 13, -13, (4, 6, 10))
K = {4: key(wings(40, 10, 0, (6, 2, 0)), shut(1)), 9: key(wings(120, 16, 0, (6, 4, 4)), BOW), 13: key(WRAP, shut(.05)), 27: key(WRAP, BOW), 30: key(wings(180, 9, -13, (2, 5, 10)), {'chest': (7, 0, 0), 'neck': (12, 0, 0), 'head': (20, 0, 0)}), 36: key(WRAP, BOW),
     GB: key(WRAP, BOW, shut(.05)), GB + 6: key(wings(120, 16, 0, (6, 4, 4)), shut(1)), GB + 11: wings(44, 8, 0, (6, 2, 0)),
     GA - 1: {'tablet': dict(loc=(-.86, -.80, -.02), rot=(0, 0, -6), scale=1.75)}, GB + 1: {'tablet': dict(loc=(-.86, -.80, -.02), rot=(0, 0, -6), scale=1.75)},
     29: {'tablet': dict(loc=(-.86, -.70, -.02), rot=(-5, 0, -6), scale=1.80)}, 35: {'tablet': dict(loc=(-.86, -.80, -.02), rot=(0, 0, -6), scale=1.75)}}
K[26] = {'tablet': dict(loc=(-.86, -.80, -.02), rot=(0, 0, -6), scale=1.75)}
for i in range(3):
    P_ = lambda t: (.92 * cos(2 * pi * i / 3 + t), 0, .62 * sin(2 * pi * i / 3 + t))
    show(K, f'fx_guard{i}', (GA - 5 + i, .2, P_(-1.2)), (GA + 2 + i, 1.1, P_(0)), (22, 1.0, P_(.35)), (30, 1.25, P_(.9)), (36, 1.0, P_(1.25)), (GB, 1.0, P_(1.9)), (GB + 6, 0, P_(2.6)))
show(K, 'fx_floor', (GA - 5, .2, (0, 0, 0), (0, 0, 0)), (GA + 2, 1.05, (0, 0, 0), (0, 0, 20)), (30, 1.10, (0, 0, 0), (0, 0, 50)), (GB, 1.0, (0, 0, 0), (0, 0, 90)), (GB + 7, 0, (0, 0, 0), (0, 0, 120)))
clip('defend', DEF, K, guard=(GA, GB))

SUM = 60
K = {0: key(WRAP, BOW, shut(.05), {'tablet': dict(loc=(-.10, -.40, -1.75), rot=(0, 0, 8), scale=1)}), 12: key(WRAP, BOW, shut(.05)),
     8: {'tablet': dict(loc=(-.10, -.40, -1.75), rot=(0, 0, 8))}, 16: shut(.05), 20: shut(1.4), 30: shut(1.2),
     21: key(wings(150, 18, 0, (6, 6, 6)), {'chest': (0, 0, 0), 'neck': (4, 0, 0), 'head': (8, 0, 0)}),
     27: key(wings(92, 30, 0, (22, 6, -10)), {'chest': (-11, 0, 0), 'neck': (-4, 0, 0), 'head': (-6, 0, 0), 'tablet': dict(loc=(-.10, -.40, .22), rot=(0, 0, 8), scale=1.1)}),
     38: key(wings(80, 34, 0, (24, 7, -10)), {'chest': (-10, 0, 0), 'neck': (-4, 0, 0), 'head': (-5, 0, 0), 'tablet': dict(loc=(-.10, -.38, .24), rot=(0, 0, 8), scale=1.1)}),
     50: key(wings(14, 4, 0, (3, 1, 0)), {'chest': (1, 0, 0), 'neck': (1, 0, 0), 'head': (2, 0, 0), 'tablet': dict(loc=(-.10, -.06, .06), rot=(0, 0, 0), scale=1)})}
for i in range(3):
    f_ = 28 + 4 * i
    K.setdefault(0, {})[f'sign{i}'] = dict(scale=.02); K.setdefault(f_ - 1, {})[f'sign{i}'] = dict(scale=.02)
    K.setdefault(f_ + 2, {})[f'sign{i}'] = dict(scale=1.7); K.setdefault(f_ + 7, {})[f'sign{i}'] = dict(scale=1)
show(K, 'fx_floor', (10, .15, (0, 0, 0), (0, 0, 0)), (24, 1.0, (0, 0, 0), (0, 0, 40)), (40, 1.08, (0, 0, 0), (0, 0, 80)), (50, 0, (0, 0, 0), (0, 0, 110)))
clip('summon', SUM, K, wave=[TAIL])

if __name__ == '__main__':
    a_ = [x for x in sys.argv[1:] if x[:2] != '--']
    if a_ and a_[0].endswith('.png'):
        U_ = .28; m.U = U_; m._wear, m._forms = [], []
        m._dress = lambda: None; m.H = 1.4
        clip, *fr = a_[1:] or ['']
        v = (('body', 30, 8), ('body', 150, 14), ('body', 90, 5), ((A(0, -.42, 1.06), .62), 18, 3), ((A(0, .1, .7), 2.0), -135, 58))
        Human.preview(m, a_[0], [('body', 32, 14)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 640)
    else:
        m.finish(card=dict(clip='summon', frame=39, yaw=-14, pitch=1, zoom=1.34, shift=(.052, -.01)), ao_tint='#5a3a2a', ao=0 if '--draft' in sys.argv else .5, soft=1)
