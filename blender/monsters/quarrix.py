"""Quarrix, Geode Hatchling: a young stone drake, low and heavy. Wine-red slate lies on it in overlapping plates, mended with veins of gold; its back is
broken open like a geode: agate bands round the edge, inside a crown of violet crystals lit from below. The jaw is an anvil.
Attack: it rears and strikes the ground; crystals run to the enemy in a row, close round it and burst. Defend: it rolls in, eight shells of stone
come up round it and close to a whole geode.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch


class Drake(Monster):
    def add(s, geo, *a, **kw):
        k = getattr(geo, 'keep', False)
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .72                                        # glow keeps its colour in the arena
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        out = super().add(geo, *a, **kw)
        out.keep = k
        return out

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Drake('quarrix', 'Quarrix, Geode Hatchling', deck='Dragon', attribute='EARTH', type='Dragon', level=3, atk=1400, defense=1900, accent='#b46cff', range='melee', reach=3.4,
          lore='The miners took it for a stone and carried it home, where it slept through two kings and a flood. It has since woken once, and the hill it disliked is now a valley.')
m.budget = 120000
R0, R1, R2, R3 = '#42101a', '#8f1f2b', '#c93a38', '#ee7f70'            # wine-red slate, dark to light
H0, H1 = '#3a0f1b', '#74202c'                                           # the hide between the plates
G0, G1, G2 = '#9a641c', '#e9b244', '#ffe9a6'                            # gold veins
V0, V1, V2, V3 = '#2c0c74', '#6a22dc', '#a968ff', '#ecd2ff'             # violet crystal
AG = ('#f6e6ee', '#d9b4e6', '#a878d8', '#5a2ab0')                       # agate bands
OB0, OB1 = '#2a1320', '#6a3a4c'                                         # claws
VG = 'glow:#a45cff'
SIDES = ((1, '.L'), (-1, '.R'))
gs = lambda q, s: np.exp(-(q / s) ** 2)
ux = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
slate = lambda t: ramp([(0, R0), (.38, R1), (.75, R2), (1, R3)], np.clip(t, 0, 1))
kp = lambda g: (setattr(g, 'keep', True), g)[1]


def grid(P, N, mat='bone', col=None):
    """An open sheet through P (rows x columns x 3), its front towards N."""
    r, c = P.shape[:2]
    i = np.arange(r * c).reshape(r, c)
    g = Geo(P.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), mat=mat, sharp=180)
    if (g.normals() * np.broadcast_to(N, P.shape).reshape(-1, 3)).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g if col is None else g.paint(col)


def line(P, N, w, h=.006, col=G1, mat='metal', taper=.25):
    """A flat raised line, open at its back: veins and engraving. w = full width in metres."""
    P, N = np.asarray(P, float), np.broadcast_to(np.asarray(N, float), np.shape(P))
    T = ux(np.gradient(P, axis=0)); N = ux(N - T * (N * T).sum(1, keepdims=True)); Sd = np.cross(T, N)
    n = len(P); k = np.linspace(0, 1, n)
    f = np.minimum(1, taper + 5 * np.minimum(k, 1 - k))
    rows = np.array([P + Sd * (x * w * .5 * f)[:, None] + N * (z * h * f)[:, None] for x, z in ((-1, -.7), (-.55, .8), (.55, .8), (1, -.7))])
    return grid(rows, np.broadcast_to(N, rows.shape), mat, col)


# ================================================================ skeleton
BODY = ['hips', 'spine', 'chest']
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .36, .60), (0, .06, .64), 'root')
m.bone('spine', (0, .06, .64), (0, -.20, .65), 'hips')
m.bone('chest', (0, -.20, .65), (0, -.50, .64), 'spine')
m.bone('neck', (0, -.50, .64), (0, -.70, .66), 'chest')
m.bone('head', (0, -.70, .66), (0, -1.10, .62), 'neck')
m.bone('jaw', (0, -.72, .56), (0, -1.14, .46), 'head')
TAIL = [(0, .62, .56), (0, .84, .47), (.02, 1.04, .39), (.06, 1.22, .35), (.13, 1.38, .36), (.21, 1.50, .42)]
TB = [m.bone(f'tail{i}', TAIL[i], TAIL[i + 1], f'tail{i - 1}' if i else 'hips') for i in range(5)]
LEG = dict(arm=[(.36, -.36, .62), (.56, -.26, .37), (.545, -.44, .13), (.56, -.60, .05)], leg=[(.33, .40, .58), (.53, .24, .38), (.485, .46, .13), (.51, .28, .05)])
for k, up in (('arm', 'chest'), ('leg', 'hips')):
    J = [np.array(p) for p in LEG[k]]
    m.bone(k + '1.L', J[0], J[1], up); m.bone(k + '2.L', J[1], J[2], k + '1.L'); m.bone(k + '3.L', J[2], J[3], k + '2.L')
m.mirror_bones()
m.bone('crown', (0, -.02, .86), (0, -.02, 1.2), 'spine')

# ================================================================ the body: one smooth hide, thick legs, a short strong tail
_u = [-.66, -.56, -.42, -.24, -.02, .20, .40, .56, .68]                  # along y
_w = [.24, .31, .385, .425, .425, .41, .375, .30, .21]                   # half width
_h = [.20, .25, .305, .335, .345, .335, .305, .245, .18]                 # half height
_c = [.60, .60, .60, .605, .61, .605, .59, .575, .56]
prof = lambda t, y: pchip(_u, t, np.asarray(y, float))
W_, H_, C_ = (lambda y: prof(_w, y)), (lambda y: prof(_h, y)), (lambda y: prof(_c, y))


def srf(y, a, h=0.0):
    """Point of the trunk at y, a round it (0 = top, + his left), h metres out."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float))
    ca, sa = np.cos(a), np.sin(a)
    p = .84
    x, z = np.sign(sa) * np.abs(sa) ** p, np.sign(ca) * np.abs(ca) ** p
    return np.stack([x * (W_(y) + h), y, C_(y) + z * (H_(y) + h)], -1)


def nsrf(y, a):
    e = .01
    n = ux(np.cross(srf(y, a + e) - srf(y, a - e), srf(y + e, a) - srf(y - e, a)))
    P = srf(y, a)
    o = P - np.stack([0 * P[..., 0], P[..., 1], C_(P[..., 1])], -1)
    return n * np.sign((n * o).sum(-1, keepdims=True))


GY, GRX, GRY = -.015, .285, .455                                         # the opening on its back
an = np.linspace(0, 2 * pi, 28, endpoint=False)
parts = [rings([srf(np.full(28, y), an) for y in np.linspace(-.655, .675, 16)], True)]
parts.append(tube([(0, -.52, .60), (0, -.66, .62), (0, -.80, .63)], [(.26, .22), (.20, .185), (.16, .15)], 22, 4))
parts.append(tube([(0, .50, .57), *TAIL[:1], *TAIL[1:]], [(.25, .21), (.22, .19), (.165, .15), (.13, .12), (.105, .10), (.085, .08), (.06, .06)], 20, 4))
for q in (1, -1):
    f = A(q, 1, 1)
    a_, l_ = LEG['arm'], LEG['leg']
    parts.append(tube([A(.22, -.36, .66) * f, A(*a_[0]) * f, A(.50, -.30, .48) * f, A(*a_[1]) * f, A(.565, -.35, .24) * f, A(*a_[2]) * f, A(.55, -.47, .07) * f], [.16, .19, .165, .135, .125, .13, .13], 18, 4))
    parts.append(tube([A(.20, .42, .60) * f, A(*l_[0]) * f, A(.47, .31, .47) * f, A(*l_[1]) * f, A(.52, .36, .25) * f, A(*l_[2]) * f, A(.49, .43, .07) * f], [.17, .20, .18, .145, .115, .118, .12], 18, 4))
    for y0, x0 in ((-.50, .555), (.39, .495)):                              # broad paws
        parts.append(ball((.150, .175, .085), 18, 10).move(q * x0, y0, .080))
body = fuse(parts, .030, 9, 9500)
body.v[:, 2] = np.maximum(body.v[:, 2], .004)
N = body.normals()
body.col[:, :3] = ramp([(0, H0), (1, H1)], .30 + .55 * smoothstep(body.v[:, 2], .1, .9) + .25 * N[:, 2])
LB = [k + str(i) + s for k in ('arm', 'leg') for i in (1, 2, 3) for s in ('.L', '.R')]
_r = np.hypot(body.v[:, 0] / GRX, (body.v[:, 1] - GY) / GRY)
body.v[:, 2] -= .24 * smoothstep(_r, 1.02, .80) * (body.v[:, 2] > .70)
m.add(body.use('skin').surface('smooth'), bones=[*BODY, 'neck', 'head', *TB, *LB], power=6)
# the belly: broad smooth bands of pale stone
for i in range(8):
    y0 = -.57 + .137 * i
    y, a = np.meshgrid(np.linspace(0, 1, 5), np.linspace(-1, 1, 11), indexing='ij')
    aa = pi + a * (.80 - .10 * abs(i - 3.5) / 3.5)
    yy = y0 + .150 * y - .020 * (1 - a ** 2)
    P = srf(yy, aa) + nsrf(yy, aa) * (.004 + .022 * np.sin(np.clip(y * 1.1, 0, 1) * pi * .62) * (1 - .55 * np.abs(a) ** 4))[..., None]
    g = grid(P, nsrf(yy, aa), 'skin')
    g.col[:, :3] = ramp([(0, '#7d4a4a'), (1, '#e2bfae')], np.clip(1.1 - 1.0 * np.abs(a.ravel()) ** 2 * .7 - .25 * (1 - y.ravel()), 0, 1))
    m.add(g, bones=BODY, power=4)


# ================================================================ slate plates
def tile(y0, y1, a0, a1, lo_, hi_, tone_=0.0, n=(9, 9), bones=BODY, veins=(), rim=True, swell=.016, point=.25, place=None, wt=None):
    """One plate on the trunk: from y0 (front, tucked under its neighbour) to y1 (back, standing off), a0..a1 round it.
    r, s run -1..1 across and 0..1 along; the back edge is rounded. veins = lists of (r, s)."""
    ym, am = (a0 + a1) / 2, (a1 - a0) / 2

    def pt(r, s, h=0.0, flat_=False):
        r, s = np.asarray(r, float), np.asarray(s, float)
        w = 1 - .10 * (1 - s) ** 2 - .34 * np.maximum(s - .55, 0) ** 2 / .2
        a = ym + r * am * w
        y = y0 + (y1 - y0) * s * (1 - point * np.abs(r) ** 2.4 * .55)
        o = lo_ + (hi_ - lo_) * s ** 1.2 + swell * (1 - r ** 2) * np.sin(pi * np.clip(s * .85 + .12, 0, 1))
        P, N = (place or (lambda y, a: (srf(y, a), nsrf(y, a))))(y, a)
        return P + N * (o * (0 if flat_ else 1) + h)[..., None], N
    r = np.concatenate([[-1], np.linspace(-1, 1, n[0]) * .985, [1]]); s = np.concatenate([[0], np.linspace(.0, .975, n[1]), [1.0, 1.0]])
    S_, R_ = np.meshgrid(s, r, indexing='ij')
    P, N = pt(R_, S_)
    e = np.zeros(R_.shape); e[:, 0] = e[:, -1] = 1; e[-1] = 1; e[0] = 1       # the rim goes down to the hide
    e[-2] = np.where(e[-2] > 0, e[-2], .35)
    P0, _ = pt(R_, S_, -.012, True)
    P = P * (1 - e[..., None]) + P0 * e[..., None]
    g = grid(P, N)
    t = .34 + .38 * S_ + .20 * (1 - np.abs(R_) ** 2) + tone_ + .10 * N[..., 2]
    g.col[:, :3] = slate(t.ravel())
    g.tint(R0, (e.ravel() >= 1) * .85)
    W = lambda g_: m.add(g_, **(dict(bones=bones, power=4) if wt is None else dict(bones=wt, power=6))) if not isinstance(bones, str) else m.add(g_, bones)
    W(g)
    if rim:                                                             # a fine gold edge where the plate stands off
        x = np.linspace(-.93, .93, 15)
        P, N = pt(x, .955 - .02 * np.abs(x) ** 4, .002)
        W(line(P, N, .013, .006, G1, taper=.15))
    for v in veins:
        c = spline(np.array([(a, b, 0) for a, b in v], float), 4) if len(v) > 2 else np.linspace((*v[0], 0), (*v[1], 0), 6)
        P, N = pt(c[:, 0], c[:, 1], .0015)
        W(line(P, N, .0135, .0065, G1))
    return pt


VEIN = [[[(-.55, .25), (-.20, .42), (-.05, .62), (.35, .72)], [(-.05, .62), (-.22, .82)]],
        [[(.60, .30), (.25, .45), (.18, .70), (-.25, .85)], [(.25, .45), (-.10, .36), (-.42, .48)]],
        [[(-.20, .22), (.02, .48), (.32, .56), (.50, .80)], [(.02, .48), (-.22, .70)]], []]
k = 0
for q in (1, -1):
    rows_ = ((.86, 1.40, 6, -.56, .62, .012, .060), (1.32, 1.86, 6, -.50, .60, .008, .046), (1.78, 2.28, 5, -.40, .52, .004, .034))
    for j, (a0, a1, n, ya, yb, lo_, hi_) in enumerate(rows_[::-1]):        # low rows first, the upper ones lie over them
        d = (yb - ya) / n
        for i in range(n):
            k += 1
            sh = .5 * d * (j % 2)
            tile(ya + d * i - .045 + sh, ya + d * (i + 1) + .050 + sh, q * a0, q * a1, lo_, hi_, .05 * np.sin(k * 2.4), veins=VEIN[(i * 2 + j + (q > 0)) % 4])

for y0, y1, hw, lo_, hi_ in ((.63, .775, .85, .0, .04), (.50, .69, 1.02, .012, .055)):      # the rump, and the withers in front of the geode
    tile(y0 - .06, y1 - .06, -hw, hw, lo_, hi_, .06, (13, 9), veins=VEIN[0])
for y0, y1, hw, lo_, hi_ in ((-.66, -.52, .95, .02, .055), (-.58, -.43, 1.05, .004, .040)):
    tile(y0, y1, -hw, hw, lo_, hi_, .04, (13, 9))

# ================================================================ the geode: a broken lip, agate bands, a lit bowl
jag = lambda p: 1 + .050 * np.sin(3 * p + .6) + .055 * np.sin(5 * p + 1.9) + .034 * np.sin(8 * p + .4)


def top(x, y):
    """Height of the trunk above x, y."""
    t = np.clip(np.abs(x) / W_(y), 0, .995) ** (1 / .84)
    return C_(y) + H_(y) * np.sqrt(1 - t ** 2) ** .84


def geode(p, rho, dz):
    j = 1 + (jag(p) - 1) * smoothstep(rho, .1, .9)
    x, y = GRX * rho * j * np.sin(p), GY - GRY * rho * j * np.cos(p)
    base_ = top(GRX * np.minimum(rho, 1.0) * j * np.sin(p), GY - GRY * np.minimum(rho, 1.0) * j * np.cos(p)) if rho <= 1.0 else top(x, y)
    return np.stack([x, y, base_ + dz * (1 + .28 * np.sin(4 * p + 1) * (rho > .9))], -1)


np_ = 104
p_ = np.linspace(0, 2 * pi, np_, endpoint=False)
LIP = [(1.36, -.030, R0), (1.33, .026, R1), (1.27, .056, R2), (1.262, .046, R0), (1.245, .046, R0), (1.235, .066, R2), (1.17, .090, R2), (1.162, .080, R0), (1.148, .082, R0), (1.138, .100, R3), (1.08, .108, R2), (1.045, .098, R1), (1.035, .094, G0), (1.02, .090, G2), (.995, .076, G1), (.985, .068, G0),
       (.980, .064, AG[0]), (.94, .040, AG[0]), (.930, .034, AG[1]), (.89, .008, AG[1]), (.88, .002, AG[0]), (.86, -.012, AG[0]), (.85, -.018, AG[2]), (.79, -.048, AG[2]), (.78, -.052, AG[3]), (.70, -.085, V0)]
pr = [geode(p_, r, z) for r, z, _ in LIP]
g = rings(pr, False)
g.f = [f for f in g.f]
if g.normals()[np_ * 6: np_ * 7, 2].mean() < 0:
    g.f = [f[::-1] for f in g.f]
g.col[:, :3] = np.repeat(np.array([rgb(c) for *_, c in LIP]), np_, 0)
g.tint(R0, np.repeat([.0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 1] + [0] * (len(LIP) - 11), np_) * (.30 * (.5 + .5 * np.sin(7 * np.tile(p_, len(LIP))))))
m.add(kp(g.use('bone')), bones=BODY, power=4)
g = rings([geode(p_[::2], r, z) for r, z in ((.72, -.080), (.55, -.115), (.30, -.135))] + [geode(np.zeros(1), 0., -.140)], False)
if g.normals()[:52, 2].mean() < 0:
    g.f = [f[::-1] for f in g.f]
g.col[:, :3] = ramp([(0, '#f0c8ff'), (.5, '#b46cff'), (1, '#6a24e0')], np.concatenate([np.repeat([1, .55, .15], 52), [0]]))
m.add(kp(g.use(VG)), bones=BODY, power=4)
for i, (p0, ln) in enumerate(((.35, .16), (1.25, .20), (2.1, .15), (2.9, .19), (3.75, .17), (4.7, .20), (5.6, .15))):   # cracks of gold run out over the lip
    t = np.linspace(0, 1, 8)
    P = np.array([geode(np.array(p0 + .07 * np.sin(x * 5 + i)), 1.05 + (ln + .10) * x, .106 - .050 * x ** 2) for x in t])
    m.add(line(P, UP + ux(P * [1, 1, 0]) * .6, .017, .008, G1), bones=BODY, power=4)


def crystal(o, d, L, r, turn_=0.0, tone_=0.0, tip=.30, mat='gem'):
    """A six-sided crystal with soft edges, dark violet at the root, nearly white at the tip. -> its parts: the stone and the light in it."""
    d = unit(d); x = unit(np.cross(d, A(.3, 1, .1))); y = np.cross(d, x)
    a6 = np.arange(6) * pi / 3 + turn_
    c = np.stack([np.cos(a6), np.sin(a6)], 1) * (1 + .10 * np.sin(np.arange(6) * 2.1 + turn_ * 5))[:, None]
    sec = np.concatenate([[c[i] * .86 + c[i - 1] * .14, c[i] * .86 + c[(i + 1) % 6] * .14] for i in range(6)])
    off = A(.16 * np.cos(turn_ * 3), .16 * np.sin(turn_ * 3))
    rows = [((sec * k + off * j)[:, :1] * x + (sec * k + off * j)[:, 1:] * y) * r + o + d * L * h for k, h, j in ((.80, -.04, 0), (.94, .25, 0), (1.0, 1 - tip, 0), (.52, 1 - tip * .42, .6), (.10, .995, 1.0))]
    g = rings(rows, True, 34)
    t = np.clip((g.v - o) @ d / L, 0, 1)
    f = np.concatenate([np.tile(np.repeat([.10, -.08, .04, -.10, .12, -.02], 2), 5), [0, 0]])
    g.col[:, :3] = ramp([(0, V0), (.30, V1), (.70, V2), (1, V3)], np.clip(t * .88 + .04 + f + tone_, 0, 1))
    out = [kp(g.use(mat))]
    for i in (0, 2, 4):                                                 # light stands in three of its faces
        s_ = (c[i] + c[(i + 1) % 6]) / 2 * .985
        P = np.array([o + (s_[0] * x + s_[1] * y) * r * k + d * L * h for k, h in ((.92, .16), (.965, .40), (.992, 1 - tip - .10))])
        out.append(kp(line(spline(P, 2), s_[0] * x + s_[1] * y, r * .34, .003, '#d9b4ff', VG, .1)))
    return out


# the crown: tall ones along the ridge, leaning ones round them, small ones on the wall of the bowl
rnd = np.random.default_rng(11)
CR = [(0, -.215, .66, .078, -.02, -.30), (.055, -.06, .74, .088, .12, -.05), (-.070, .035, .62, .076, -.20, .06), (.050, .165, .50, .066, .16, .32), (-.030, .270, .38, .056, -.12, .55), (-.075, -.125, .54, .064, -.34, -.22), (.035, -.325, .40, .054, .10, -.62)]
for i, (x, y, L, r, lx, ly) in enumerate(CR):
    for g in crystal(A(x, y, top(0, y) - .15), A(lx, ly, 1), L, r, i * .7, .0):
        m.add(g, 'crown')
for i in range(15):
    a = 2 * pi * (i + .5) / 15
    k = .60 + .06 * np.sin(i * 2.3)
    o = geode(np.array(a), k, -.10)
    L, r = .27 + .10 * abs(np.sin(i * 1.7)), .036 + .012 * abs(np.cos(i * 2.9))
    for g in crystal(o, A(.85 * np.sin(a), -.75 * np.cos(a), .95), L, r, i * .9, .05):
        m.add(g, 'crown')
for i in range(34):
    a = 2 * pi * (i + .5) / 34 + rnd.uniform(-.05, .05)
    o = geode(np.array(a), .775 + .05 * (i % 2), -.052)
    g = crystal(o, A(-.25 * np.sin(a), .25 * np.cos(a), 1), rnd.uniform(.055, .095), rnd.uniform(.016, .024), i * .5, .22, .45)[0]
    m.add(g, bones=BODY, power=4)

# ================================================================ legs: great shells over shoulder and haunch, bands down to the paws, thick claws
from mathutils.bvhtree import BVHTree
SKIN = BVHTree.FromPolygons([tuple(v) for v in body.v], body.f)


def shell(o, n, up, w, l, cols=.0, th=.045, bone=None, veins=(), dome=.36, rim=True, over=.020):
    """A rounded shield plate, w and l its half width and half length, its outer side towards n; up = towards its tucked end."""
    n = unit(n); up = unit(np.asarray(up, float) - n * np.dot(n, up)); x = np.cross(up, n)
    nr, na = 9, 40
    a = np.linspace(0, 2 * pi, na, endpoint=False)
    ox, oz = np.sin(a), np.cos(a)
    shp = lambda v, p: np.sign(v) * np.abs(v) ** p
    ox, oz = shp(ox, .80) * w * (1 + .10 * (oz > 0) * oz), shp(oz, .86) * l
    oz = np.where(oz < 0, oz * (1 + .10 * np.exp(-(ox / (w * .35)) ** 2)), oz)

    def pt(r, i=None, h=0.0):
        X, Z = (ox * r, oz * r) if i is None else i
        rr = np.clip(np.hypot(X / w, Z / l), 0, 1.15)
        P = o + np.multiply.outer(X, x) + np.multiply.outer(Z, up) + np.multiply.outer(dome * min(w, l) * (1 - rr ** 2) + h, n)
        if bone[:3] in ('arm', 'leg') and h > -.004:                       # it lies over the limb wherever the limb bulges
            Q = P.reshape(-1, 3)
            for k_, v in enumerate(Q):
                hit = SKIN.ray_cast(Vector(v + n * .22), Vector(-n), .25)[0]
                if hit is not None:
                    Q[k_] = v + n * max(0., float((np.array(hit) - v) @ n) + over * (1 - .30 * float(np.clip(rr.reshape(-1)[k_], 0, 1)) ** 2) + h)
            P = Q.reshape(P.shape)
        return P
    rows = [pt(.96, None, -th), pt(1.0, None, -th * .55), pt(1.0, None, -th * .10), pt(.965)] + [pt(r) for r in (.86, .70, .50, .28)] + [pt(0.)[:1]]
    g = _stitch(rows, False, 180)
    if (g.normals()[na * 5: na * 6] @ n).mean() < 0:
        g.f = [f[::-1] for f in g.f]
    t = np.concatenate([np.repeat([0, .05, .30, .50, .56, .64, .72, .78], na), [.80]]) + cols
    t += np.concatenate([np.tile(-.14 * oz / l, 8), [0]])
    g.col[:, :3] = slate(t)
    m.add(g.use('bone'), bone)
    if rim:
        i = np.arange(na // 2 - 13, na // 2 + 14)
        P = pt(.93)[i]
        m.add(line(P, n, .0145, .007, G1, taper=.15), bone)
    for v in veins:
        c = spline(np.array([(a, b, 0) for a, b in v], float), 4)
        P = np.array([pt(0, (np.array(p[0] * w), np.array(-p[1] * l)), .001) for p in c])
        m.add(line(P, n, .015, .007, G1), bone)
    return pt


BV = [[(-.62, -.35), (-.28, -.10), (-.08, .22), (.10, .62)], [(-.28, -.10), (.12, -.22), (.50, -.05), (.72, .18)], [(-.08, .22), (-.42, .45)]]
for q, s_ in SIDES:
    f = A(q, 1, 1)
    mir = lambda v: [[(q * a, b) for a, b in l] for l in v]
    shell(A(.535, -.345, .600) * f, A(q * 1, -.18, .34), A(0, .22, 1), .185, .225, .06, .055, 'arm1' + s_, mir(BV), .40, True, .062)
    shell(A(.610, -.285, .405) * f, A(q * 1, -.10, .10), A(0, -.1, 1), .130, .130, -.04, .040, 'arm1' + s_, (), .36, True, .036)
    shell(A(.510, .435, .570) * f, A(q * 1, .26, .30), A(0, -.35, 1), .215, .240, .04, .095, 'leg1' + s_, mir([BV[1], BV[2]]), .38, True, .066)
    shell(A(.600, .235, .385) * f, A(q * 1, -.45, .15), A(0, .1, 1), .105, .105, -.05, .035, 'leg1' + s_, (), .40, True, .036)
    shell(A(.405, .625, .495) * f, A(q * .55, 1, .15), A(0, -.2, 1), .135, .175, -.02, .060, 'leg1' + s_, mir([BV[1]]), .34, True, .040)
    shell(A(.545, .455, .300) * f, A(q * .55, 1, .10), A(0, .1, 1), .092, .130, -.06, .035, 'leg2' + s_, (), .40)
    shell(A(.575, -.255, .280) * f, A(q * .65, 1, .10), A(0, .1, 1), .095, .125, -.06, .035, 'arm2' + s_, (), .40)
    for bone, J, y0, face in (('arm2', LEG['arm'], -.40, A(q * .35, -1, .25)), ('leg2', LEG['leg'], .36, A(q * .55, -.9, .2))):      # three bands down the shin
        j1, j2 = A(*J[1]) * f, A(*J[2]) * f
        for i in range(3):
            t = .22 + .29 * i
            c = j1 + (j2 - j1) * t
            shell(c + unit(face) * (.108 - .004 * i if bone == 'arm2' else .098), face, UP, .105 - .006 * i, .066, -.05 + .05 * i, .030, bone + s_, (), .55, True, .040 - .013 * i)
    for bone, x0, yb in (('arm3', .56, -.50), ('leg3', .50, .39)):
        shell(A(x0 * q, yb - .005, .150), A(q * .10, -.55, 1), A(0, 1, .55), .118, .110, .05, .03, bone + s_, (), .34)
        for i in range(3):                                              # knuckles and claws
            a = (i - 1) * .50 + q * .10
            d = A(np.sin(a), -np.cos(a), 0)
            o = A(x0 * q, yb, .085) + d * .135
            m.add(ball((.050, .056, .048), 14, 9).move(*o).paint(R1).tint(R2, lambda v, n: np.clip(n[:, 2], 0, 1)).use('bone'), bone + s_)
            P = [o + d * .015 + UP * .012, o + d * .075 + UP * .018, o + d * .135 - UP * .022, o + d * .165 - UP * .068]
            g = tube(P, [(.040, .038), (.038, .036), (.024, .025), (.006, .007)], 12, 4, sharp=180)
            t = np.clip((g.v - o) @ d / .17, 0, 1)
            g.col[:, :3] = ramp([(0, OB0), (.55, OB1), (1, '#d8b6c0')], t)
            m.add(g.use('bone'), bone + s_)
            m.add(ring(.041, .008, 18, 6, sharp=180).aim(o + d * .022 + UP * .013, d + UP * .1, UP).paint(G1).use('metal'), bone + s_)

# tail: rings of slate, a gold band between them, at its end a second small geode
tp = spline(np.array(TAIL), 8); tr = np.interp(np.linspace(0, 1, len(tp)), (0, .2, .4, .6, .8, 1), (.205, .160, .130, .108, .092, .078))
tl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(tp, axis=0), axis=1))]); tl /= tl[-1]
at_t = lambda t: np.stack([np.interp(t, tl, tp[:, i]) for i in range(3)], -1)
td = lambda t: ux(at_t(np.minimum(np.asarray(t, float) + .02, 1)) - at_t(np.maximum(np.asarray(t, float) - .02, 0)))


def tail_at(t, a, h=0.0):
    c, d = at_t(t), td(t)
    s_ = ux(np.cross(d, np.broadcast_to(UP, d.shape))); u_ = np.cross(s_, d)
    r = np.interp(t, tl, tr) + h
    n = s_ * np.sin(a)[..., None] + u_ * np.cos(a)[..., None]
    return c + n * r[..., None], n


for i in range(8):
    t0, t1 = .01 + .108 * i, .01 + .108 * (i + 1) + .035
    s, a = np.meshgrid(np.concatenate([[0], np.linspace(0, .96, 6), [1, 1.0]]), np.linspace(-1, 1, 23), indexing='ij')
    aa = a * 2.05
    tt = t0 + (t1 - t0) * s * (1 - .22 * np.abs(a) ** 2 + .10 * np.exp(-(a / .16) ** 2))
    o = .008 + .036 * (1 - .06 * i) * s ** 1.3 + .010 * np.sin(pi * s)
    o[0] = -.01; o[-1] = -.006; o[-2] *= .72; o[:, 0] = o[:, -1] = -.004
    P, N = tail_at(np.minimum(tt, 1), aa, o)
    g = grid(P, N)
    g.col[:, :3] = slate((.30 + .42 * s + .20 * np.cos(aa) * .6 + .05 * (i % 2)).ravel())
    g.tint(R0, ((s >= 1).ravel()) * .8)
    m.add(g, bones=['hips', *TB], power=6)
    x = np.linspace(-.9, .9, 19)
    P, N = tail_at(np.minimum(t0 + (t1 - t0) * .95 * (1 - .22 * x ** 2 + .10 * np.exp(-(x / .16) ** 2)), 1), x * 2.05, .008 + .036 * (1 - .06 * i) + .003)
    m.add(line(P, N, .012, .006, G1, taper=.2), bones=['hips', *TB], power=6)
    if 0 < i < 7:                                                       # small stones along the ridge
        P, N = tail_at(np.array(t0 + .06), np.array(0.), .02)
        m.add(crystal(P, N + td(t0) * .55, .115 - .008 * i, .024 - .0012 * i, i * .8, .10, .42)[0], TB[min(4, int((t0 + .06) * 5))])
EN, ED = at_t(1.0), td(1.0)
ex, ey = unit(np.cross(ED, UP)), None
ey = np.cross(ex, ED)
rows = []
prof_ = [(.055, -.075), (.115, -.045), (.146, .000), (.141, .008), (.143, .018), (.158, .045), (.153, .054), (.156, .066), (.146, .098), (.132, .108), (.124, .106), (.112, .092), (.104, .078), (.090, .052), (.060, .036)]
cols_ = [R0, R1, R1, R0, R1, R2, R0, R2, R2, G1, G2, AG[0], AG[1], AG[2], V1]
b = np.linspace(0, 2 * pi, 44, endpoint=False)
for r, z in prof_:
    w = 1 + .06 * np.sin(3 * b + 1) + .05 * np.sin(5 * b)
    rows.append(EN + (np.outer(np.cos(b) * r * w, ex) + np.outer(np.sin(b) * r * w, ey)) + np.outer(z + .012 * np.sin(4 * b) * (r > .10), ED))
g = _stitch(rows, True, 180)
g.col[:, :3] = np.concatenate([np.repeat(np.array([rgb(c) for c in cols_]), 44, 0), [rgb(R0), rgb('#c99bff')]])
m.add(kp(g.use('bone')), 'tail4')
for i in range(9):
    a = 2 * pi * i / 8 if i < 8 else 0
    k = .055 if i < 8 else 0
    d = ED + (ex * np.cos(a) + ey * np.sin(a)) * (.62 if i < 8 else 0)
    for g in crystal(EN + ED * .035 + (ex * np.cos(a) + ey * np.sin(a)) * k, d, .15 + .05 * (i % 2) if i < 8 else .27, .028 if i < 8 else .042, i * .8, .05)[: (4 if i == 8 else 1)]:
        m.add(g, 'tail4')

# ================================================================ neck: three collars of slate that slide into one another
for i in range(3):
    y0 = -.545 - .070 * i
    s, a = np.meshgrid(np.concatenate([[0], np.linspace(0, .96, 6), [1, 1.0]]), np.linspace(-1, 1, 25), indexing='ij')
    aa = a * 2.0
    r = .275 - .030 * i
    o = .010 + .034 * s ** 1.2 + .010 * np.sin(pi * s)
    o[0] = -.02; o[-1] = -.012; o[-2] *= .7; o[:, 0] = o[:, -1] = -.01
    yy = y0 - .030 + .125 * s * (1 - .25 * np.abs(a) ** 2)
    N = np.stack([np.sin(aa), 0 * aa, np.cos(aa)], -1)
    P = np.stack([np.sin(aa) * (r * 1.02 + o), yy, .625 + np.cos(aa) * (r * .86 + o)], -1)
    g = grid(P, N)
    g.col[:, :3] = slate((.32 + .40 * s + .16 * np.cos(aa)).ravel()); g.tint(R0, (s >= 1).ravel() * .8)
    m.add(g, bones=['chest', 'neck'], power=5)
    x = np.linspace(-.92, .92, 21)
    P = np.stack([np.sin(x * 2) * (r * 1.02 + .046), y0 - .030 + .119 * (1 - .25 * x ** 2), .625 + np.cos(x * 2) * (r * .86 + .046)], -1)
    m.add(line(P, np.stack([np.sin(x * 2), 0 * x, np.cos(x * 2)], -1), .013, .006, G1, taper=.2), bones=['chest', 'neck'], power=5)

# ================================================================ the head: a wedge of stone over a jaw like an anvil
HO = A(0, -.72, .64)                                                    # where neck and head meet; the head runs to -y


def loft_(st, n=36, p=.72, close=True):
    """Boxy rings along the head: st = rows of (y, half width, top, bottom, squareness)."""
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rows = []
    s_ = spline(np.array(st, float), 3)
    for y, w, t, b_, e in s_:
        ca, sa = np.cos(a), np.sin(a)
        X = np.sign(sa) * np.abs(sa) ** e * w
        Z = np.where(ca > 0, np.abs(ca) ** e * t, -np.abs(ca) ** e * b_)
        rows.append(np.stack([X, np.full(n, -y), Z], 1) + HO)
    return rings(rows, close, 180), s_


SK = [(-.05, .150, .130, .10, .85), (.04, .195, .165, .10, .80), (.13, .222, .172, .095, .74), (.21, .205, .140, .085, .72), (.29, .172, .098, .075, .74), (.38, .150, .078, .074, .72), (.46, .134, .062, .072, .74), (.515, .092, .030, .055, .82)]
g, _ = loft_(SK)
lx, ly, lz = (g.v - HO).T
sock = gs(np.abs(lx) - .185, .042) * gs(ly + .215, .065) * gs(lz - .070, .038)      # sockets under the brow, nostrils
g.v[:, 0] -= np.sign(lx) * .034 * sock
nos = gs(np.abs(lx) - .070, .020) * gs(ly + .490, .028) * gs(lz - .020, .022)
g.v[:, 1] += .020 * nos
g.col[:, :3] = slate(np.clip(.36 + 1.5 * lz + .10 * gs(lx, .05), 0, .92))
g.tint('#1c0710', np.clip(.95 * sock + .9 * nos, 0, 1))
g.tint('#2a0710', smoothstep(-g.normals()[:, 2], .6, .85) * smoothstep(np.abs(lx), .15, .13) * smoothstep(-ly, .08, .12))
m.add(kp(g.use('bone')), 'head')
# the lower jaw: broad, blunt, a flat face in front, a spur to either side behind, as on an anvil
JW = [(-.02, .130, .02, .10, .80), (.06, .200, .012, .135, .70), (.15, .232, .010, .150, .64), (.24, .222, .012, .142, .62), (.33, .200, .014, .124, .58), (.41, .190, .018, .112, .54), (.480, .180, .022, .102, .54), (.510, .150, .008, .080, .62)]
g, _ = loft_(JW)
g.v += A(0, 0, -.085)
lx, ly, lz = (g.v - HO).T
g.v[:, 2] += .012 * smoothstep(-ly, .34, .50) * (lz > -.10)               # it closes in front of the snout
flat_ = smoothstep(-ly, .48, .51)
g.col[:, :3] = slate(np.clip(.60 + 1.3 * (lz + .13) + .12 * smoothstep(-ly, .25, .5), .05, .85))
g.tint(R3, flat_ * .5)
g.tint('#2a0710', smoothstep(g.normals()[:, 2], .55, .85) * smoothstep(np.abs(lx), .165, .150) * smoothstep(-ly, .06, .10) * smoothstep(-ly, .47, .45))
m.add(kp(g.use('bone')), 'jaw')
t = np.linspace(0, 1, 8)
g = sweep(HO + np.stack([0 * t, -.08 - .33 * t, -.082 + .022 * np.sin(pi * t)], 1), UP, .088 * np.sqrt(np.clip(1 - t ** 3, .02, 1)), .016, .15, 14)
m.add(g.paint('#8e2f46').tint('#c0566e', .7 * np.exp(-(g.u / .35) ** 2)).use('skin'), 'jaw')
for q in (1, -1):                                                       # upper teeth
    for y, h_, r in ((.455, .050, .017), (.395, .070, .021), (.325, .045, .016), (.26, .038, .014)):
        o = HO + A(q * float(np.interp(y, (.26, .38, .46), (.150, .128, .108))), -y, -.052)
        m.add(tube([o + UP * .02, o - UP * h_ * .5, o - UP * h_], [r, r * .85, r * .22], 10, 3, sharp=180).grad('#fff3e6', '#d9b6ac', 'z').use('bone'), 'head')
J_ = lambda g_: m.add(g_, 'jaw')
for q in (1, -1):
    P = [HO + A(q * .19, -.10, -.150), HO + A(q * .275, -.085, -.135), HO + A(q * .355, -.045, -.095), HO + A(q * .405, .02, -.045)]
    g = tube(P, [(.075, .060), (.066, .052), (.044, .036), (.012, .010)], 16, 5, sharp=180)
    g.col[:, :3] = slate(.45 + 1.5 * (np.abs(g.v[:, 0]) - .15)); g.tint(G1, smoothstep(np.abs(g.v[:, 0]), .372, .385) * 1.0)
    J_(g.use('bone'))
    m_ = np.linspace(0, 1, 14)                                          # gold along the edge of the jaw, two veins below it
    P = HO + np.stack([q * np.interp(m_, (0, .3, .7, 1), (.222, .232, .210, .190)), -.10 - .40 * m_, -.118 + .012 * m_], 1)
    J_(line(P, A(q, 0, .1), .016, .008, G1))
    P = HO + spline(np.array([(q * .226, -.20, -.120), (q * .222, -.24, -.165), (q * .206, -.30, -.182), (q * .196, -.36, -.168)]), 4)
    J_(line(P, A(q, 0, -.35), .013, .007, G1))
    for i, (y, h_, r) in enumerate(((.455, .092, .024), (.36, .060, .018), (.285, .050, .016))):      # blunt lower teeth, the front ones like tusks
        o = HO + A(q * (.150 - .006 * i + .020 * (i > 0)), -y, -.060)
        m.add(tube([o - UP * .02, o + UP * h_ * .5 + A(q * .012, -.004, 0), o + UP * h_ + A(q * .010, .006, 0)], [r, r * .86, r * .25], 12, 4, sharp=180).grad('#c9a7a0', '#fff3e6', 'z').use('bone'), 'jaw')
for v in ([(-.150, -.168), (-.105, -.150), (-.090, -.118), (-.105, -.092)], [(.150, -.100), (.118, -.122), (.122, -.150), (.100, -.176)]):      # veins across the face of the anvil
    c = spline(np.array([(a, b, 0) for a, b in v]), 4) if len(v) > 2 else np.linspace((*v[0], 0), (*v[1], 0), 5)
    J_(line(HO + np.stack([c[:, 0], -.512 + .10 * c[:, 0] ** 2 * 6 * 0, c[:, 1]], 1), FRONT, .013, .008, G1))
# plates over it: brow slabs, the bridge of the snout, cheeks, a comb of three slabs towards the neck
for q, s_ in SIDES:
    P = [HO + A(q * .060, -.345, .100), HO + A(q * .120, -.290, .128), HO + A(q * .195, -.205, .158), HO + A(q * .252, -.085, .200), HO + A(q * .285, .04, .262)]
    c = spline(np.array(P), 6); k = np.linspace(0, 1, len(c))
    w = np.interp(k, (0, .25, .6, .85, 1), (.030, .062, .074, .046, .010)); t = np.interp(k, (0, .3, .7, 1), (.016, .028, .026, .010))
    g = sweep(c, A(q * .35, -.25, 1), w, t, -.18, 18)
    g.col[:, :3] = slate(.40 + .45 * g.t + .15 * (1 - g.u ** 2)); g.tint(R0, (~g.top) * .9); g.tint(G1, smoothstep(g.t, .93, .955))
    m.add(kp(g.use('bone')), 'head')
    T_, S_, N_ = frame_along(c, A(q * .35, -.25, 1))
    m.add(line((c + N_ * (t * .98)[:, None])[3:-4], N_[3:-4], .013, .006, G1), 'head')
    shell(HO + A(q * .205, -.045, .010), A(q * 1, -.10, .20), A(0, .30, 1), .100, .125, -.02, .04, 'head', [[(q * -.5, -.2), (0, .10), (q * .30, .55)]], .42)
    shell(HO + A(q * .138, -.385, .042), A(q * 1, -.25, .80), A(0, 1, .30), .046, .095, .0, .025, 'head', (), .22)
    for i in range(3):
        t_ = np.linspace(0, 1, 7)
        P = HO + np.stack([q * (.214 + .010 * np.sin(pi * t_)), -.150 + .022 * i + .012 * np.sin(pi * t_), .100 - .075 * t_ - .008 * i], 1)
        m.add(line(P, A(q, -.1, .1), .009, .005, R3, 'bone'), 'head')
    # the eye: a narrow slit of gold in the dark socket
    c0, n = HO + A(q * .187, -.222, .073), unit(A(q * 1, -.72, .16))
    m.bone('eye' + s_, c0, c0 + UP * .08, 'head')
    sx = unit(np.cross(UP, n)); su = np.cross(n, sx)
    t = np.linspace(0, 2 * pi, 26, endpoint=False)
    for kk, col, l_, mt in ((1.25, '#1c0710', .004, 'bone'), (1.0, '#ffb42e', .010, 'glow:#ffb42e'), (.62, '#ffe9a0', .013, 'glow:#ffe08a')):
        ex_ = np.cos(t) * .050 * kk; ez_ = np.where(np.sin(t) > 0, .45, 1.0) * np.sin(t) * .021 * kk * (1 + .25 * np.cos(t) * -q) + q * .30 * ex_ * 1.0
        P = c0 + np.outer(ex_, sx) + np.outer(ez_, su) + n * l_
        g = Geo(np.vstack([P, P.mean(0) + n * .008]), [(i, (i + 1) % 26, 26) for i in range(26)], sharp=180)
        if (g.normals() @ n).sum() < 0:
            g.f = [f[::-1] for f in g.f]
        m.add(g.paint(col).use(mt), 'eye' + s_)
    P = c0 + n * .021 + np.outer(np.linspace(-.017, .012, 5), su)
    m.add(line(P, n, .011, .003, '#1a0510', 'bone', .2), 'eye' + s_)
for i, (y, z, w_, l_, tilt) in enumerate(((-.315, .100, .062, .105, .28), (-.165, .168, .078, .095, .35), (-.035, .180, .088, .100, .20), (.085, .172, .092, .095, .05))):
    shell(HO + A(0, y, z), A(0, -tilt, 1), A(0, -1, -.1), w_, l_, .06 + .03 * i, .035, 'head' if i < 3 else 'neck', [BV[1]] if i == 2 else (), .42)
for i, (y, z, L, r) in enumerate(((-.115, .205, .155, .028), (-.010, .210, .125, .024), (-.215, .185, .085, .019))):      # three crystals broke through the brow
    for g in crystal(HO + A(.012 * (-1) ** i, y, z), A(.06 * (-1) ** i, .55 - .2 * i, 1), L, r, i, .05)[:1]:
        m.add(g, 'head')
m.add(line(HO + spline(np.array([(0, -.515, .034), (.004, -.47, .066), (-.004, -.43, .078), (0, -.38, .090)]), 4), A(0, -.4, 1), .016, .008, G1), 'head')

# ================================================================ effects
FAR = A(0, 9, .5)
FAC = (.02, .55, .28, .80, .12, .66)


def fxb(n, d=UP, L=.4):
    return m.bone(n, FAR, FAR + unit(d) * L, 'root')


def fxnew(n, parts):
    fxb(n)
    for g in parts:
        m.add(g.move(*FAR), n)
    return n


def shard(o, d, L, r, turn_=0.0, al=.93, tip=.34):
    """A crystal of light: every face has its own tone, so that it reads as cut stone without a lamp."""
    d = unit(d); x = unit(np.cross(d, A(.3, 1, .1))); y = np.cross(d, x)
    a = np.arange(7) * pi / 3 + turn_
    ring_ = lambda k, h: o + np.outer(np.cos(a) * r * k, x) + np.outer(np.sin(a) * r * k, y) + d * L * h
    R_ = [ring_(.80, 0), ring_(1.0, 1 - tip)]
    T_ = o + d * L + x * r * .12
    v, f, c = [], [], []
    for i in range(6):
        k = FAC[i]
        lo_, hi_, tp_ = (ramp([(0, '#4a1cb0'), (.4, V1), (1, V2)], np.clip(k * .7 + e, 0, 1)) for e in (.0, .25, .50))
        n = len(v)
        v += [R_[0][i], R_[0][i + 1], R_[1][i + 1], R_[1][i]]; c += [lo_, lo_, hi_, hi_]; f.append((n, n + 1, n + 2, n + 3))
        v += [R_[1][i], R_[1][i + 1], T_]; c += [hi_, hi_, np.array(rgb(V3))]; f.append((n + 4, n + 5, n + 6))
    g = Geo(np.array(v), f, np.concatenate([np.array(c), np.full((len(v), 1), al)], 1), mat='fx', sharp=180)
    if (g.normals() * (g.v - o - np.outer((g.v - o) @ d, d))).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def burst(n, L, W, c, up=0.0, al=(1, .95, .5)):
    o = []
    for i in range(n):
        b = 2 * pi * i / n; d = A(np.cos(b), np.sin(b), up); k = 1 if i % 2 == 0 else .62
        g = petal(d * .14 * L, d, UP, L * k, W, -8, bud(7, .85, .30, .40), .06 * W, 0, 6)
        g.col[:, :3] = ramp([(0, c[0]), (.5, c[1]), (1, c[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), al)
        o.append(g.use('fx'))
    return o


L0_, L1_, L2_, L3_ = '#6a24e0', '#a660ff', '#dcb8ff', '#fffaff'
ROWN = 6
for i in range(ROWN):                                                   # the row that runs to the enemy
    k = .72 + .10 * i
    P = [shard(A(0, .02, -.12), A(.10 * (-1) ** i, -.35, 1), .95 * k, .115 * k, i), shard(A(.16 * k, .05, -.10), A(.55, -.30, 1), .62 * k, .080 * k, i + 1),
         shard(A(-.17 * k, .02, -.10), A(-.60, -.20, 1), .56 * k, .078 * k, i + 2), shard(A(.05, .16, -.08), A(.15, .45, 1), .42 * k, .062 * k, i + 3), shard(A(-.08, -.14, -.08), A(-.25, -.80, 1), .44 * k, .060 * k, i + 4)]
    fxnew(f'fx_row{i}', P)
for i in range(7):                                                      # the great ones that close round it
    fxnew(f'fx_claw{i}', [shard(A(0, 0, -.15), A(0, 0, 1), 1.75 + .22 * (i % 2), .155, i * .7), shard(A(.13, -.05, -.10), A(.45, -.2, 1), .70, .085, i)])
for i in range(12):
    fxnew(f'fx_chip{i}', [shard(A(0, 0, -.11), UP, .30 + .06 * (i % 3), .055, i)])
fxnew('fx_burst', burst(16, 1.55, .30, (L3_, L2_, L1_), .30) + [ball(.30, 16, 10).paint(L3_, alpha=.95).use('fx')])
fxnew('fx_burst2', burst(12, 1.0, .24, ('#fffdf0', '#ffe39a', '#ffb648'), .75))
fxnew('fx_ring', [disc_ring(1.0, .16, 56, L3_, L1_, 1, .1), disc_ring(1.16, .045, 56, L2_, L1_, .95, .6)])
fxnew('fx_flash', burst(10, .85, .20, (L3_, L2_, L1_)) + [disc_ring(.64, .08, 40, L3_, L1_, 1, .3)])
crk = []                                                                # the ground breaks open in front of its paws
for i in range(7):
    a = -pi / 2 + (i - 3) * .42
    q = np.linspace(0, 1, 8)
    P = np.stack([np.cos(a) * q * 1.0 + .07 * np.sin(q * 9 + i) * q, np.sin(a) * q * (1.05 + .3 * (i % 2)), 0 * q + .02], 1)
    for w, c, h in ((.075, L1_, 0), (.030, L3_, .008)):
        g = line(P + UP * h, UP, w * 1.2, .004, c, 'fx', .15); g.col[:, 3] = np.tile(np.interp(q, (0, .7, 1), (.95, .9, .3)), 4); crk.append(g)
fxnew('fx_crack', crk)
t_ = np.linspace(0, 2 * pi, 40, endpoint=False)
fxnew('fx_core', [disc_ring(.55, .40, 40, L1_, L3_, .55, .95), disc_ring(.16, .16, 40, L3_, L3_, .95, .95)])
for i in range(6):                                                      # dust: soft flat rings that roll out low
    b = 2 * pi * i / 6
    fxnew(f'fx_dust{i}', [ball((.20, .17, .10), 12, 7).paint('#e8c4c8', alpha=.22).use('fx'), ball((.12, .12, .07), 10, 6).move(.13, .05, .02).paint('#f6dfe0', alpha=.24).use('fx')])

# eight shells of stone that close round it to one whole geode
CEN, RAD, LAT0, LAT1, NG = A(0, .10, .50), A(1.14, 1.20, 1.10), -math.asin(.50 / 1.10), math.radians(60), 8
LID, AXL = [], []
for i in range(NG):
    f0 = 2 * pi * (i + .5) / NG
    hw = pi / NG * .985
    dr = lambda la, ph: np.stack([np.cos(la) * np.sin(ph), -np.cos(la) * np.cos(ph), np.sin(la)], -1)
    hinge = CEN + dr(np.array(LAT0), np.array(f0)) * RAD
    n = m.bone(f'fx_lid{i}', hinge, hinge + UP * .4, 'root'); LID.append(n); AXL.append(Vector((np.cos(f0), np.sin(f0), 0)))
    la, r = np.meshgrid(np.linspace(LAT0, LAT1, 12), np.linspace(-1, 1, 7), indexing='ij')
    D = dr(la, f0 + r * hw)
    m.add(kp(grid(CEN + D * RAD, D, 'bone', R0)), n)
    pl_ = lambda y, a: (lambda D_: (CEN + D_ * RAD, D_))(dr(-y, a))
    cs = np.linspace(-LAT1, -LAT0 + .03, 5)
    for c_ in range(3, -1, -1):                                         # four courses of slate, joints staggered, each lying over the one below
        y0, y1 = cs[c_] - .02, cs[c_ + 1] + .10
        if (c_ + i) % 2:
            tile(y0, y1, f0 - hw * .97, f0 + hw * .97, .010, .072, .05 * np.sin(i * 2 + c_), (9, 6), n, VEIN[(i + c_) % 3], True, .030, .30, pl_)
        else:
            for s_ in (-1, 1):
                tile(y0, y1, *sorted((f0 + s_ * hw * .02, f0 + s_ * hw * .97)), .006, .064, .06 * np.sin(i * 3 + s_), (7, 6), n, VEIN[(i + s_) % 3] if c_ % 2 else (), True, .024, .30, pl_)
    t = np.linspace(-1, 1, 9)                                           # its upper edge: gold and agate, the crown looks out above it
    D3 = dr(np.full(9, LAT1), f0 + t * hw)
    for h0, h1, c0 in ((.030, .0, R3), (.0, -.025, G1), (-.025, -.060, AG[0]), (-.060, -.095, AG[2])):
        m.add(kp(grid(np.array([CEN + D3 * (RAD + h0) + UP * (.01 + .25 * abs(h0) * 0), CEN + D3 * (RAD + h1) + UP * .01]), np.broadcast_to(UP, (2, 9, 3)), 'bone', c0)), n)
    la2, r2 = np.meshgrid(np.linspace(LAT0, LAT1, 12), np.linspace(-1, 1, 7), indexing='ij')
    D2 = dr(la2, f0 + r2 * hw)
    dp = np.maximum(np.abs(r2), 1 - (la2 - LAT0) / .4)
    g = grid(CEN + D2 * (RAD - .075 - .02 * (1 - r2[..., None] ** 2)), -D2, 'bone')
    g.col[:, :3] = ramp([(0, V0), (.45, AG[3]), (.62, AG[2]), (.80, AG[1]), (1, AG[0])], np.clip(dp, 0, 1).ravel())
    m.add(kp(g), n)
    for s_ in (1, -1):                                                  # its edges: a rim of gold and violet light in the joint
        t = np.linspace(LAT0, LAT1, 16)
        D3 = dr(t, f0 + s_ * hw)
        side_ = A(np.cos(f0), np.sin(f0), 0) * s_
        E0, E1 = CEN + D3 * (RAD - .030), CEN + D3 * (RAD - .085)
        m.add(kp(grid(np.array([E0 + side_ * .001, E1]), np.broadcast_to(side_, (2, 16, 3)), 'bone', G1)), n)
        g = line(CEN + D3 * (RAD + .012), D3, .030, .010, L2_, 'fx', .4); g.col[:, 3] = .95
        m.add(g, n)
    for j in range(5):                                                  # small crystals on the inner side
        a, b = ((-.4, .30), (.35, .38), (0, .52), (-.2, .70), (.25, .16))[j]
        d = dr(np.array(LAT0 + b * (LAT1 - LAT0)), np.array(f0 + a * hw))
        m.add(crystal(CEN + d * (RAD - .07), -d + A(.2 * a, .1, .2), .17 + .05 * (j % 2), .040, j, .1, .4)[0], n)

# ================================================================ moves
m._stance = {}
FEET = {k + s: np.array(m.bones[k + '3' + s][0]) for k in ('arm', 'leg') for s in ('.L', '.R')}
loc = lambda p: tuple(np.asarray(p, float) - FAR)


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def play(name, L, poses, feet=None, keys=None, lids=None, crown=None, loop=False, step=2, first=None, **ev):
    """poses: {frame: {bone: rot or dict}}; feet: {frame: {'arm.L': (dx, dy, dz, pitch)}}, planted where nothing is said;
    lids(f) -> (closed 0..1, size); crown(f) -> size of the crystals on its back."""
    K = {f: dict(p) for f, p in poses.items()}
    for f, p in (keys or {}).items():
        K.setdefault(f, {}).update(p)
    ft = {0: {}, L: {}}; ft.update(feet or {})
    fr = sorted(ft)
    tab = {l: np.array([ft[f].get(l, (0, 0, 0, 0)) for f in fr], float) for l in FEET}

    def live(a, f):
        for l, p0 in FEET.items():
            k, s = l[:3], l[3:]; q = 1 if s == '.L' else -1
            d = np.array([float(pchip(fr, list(tab[l][:, i]), float(f))) for i in range(4)])
            a.reach(k + '1' + s, k + '2' + s, k + '3' + s, p0 + d[:3] * [q, 1, 1], (q, .9, .2) if k == 'arm' else (q, -1.2, .2), quat((d[3], 0, 0)))
        w = 2 * pi * f / L
        c, sc = lids(f) if lids else (0, 0)
        up_ = .54 * float(smoothstep(c, .55, 1.0)) if sc > .5 else 0
        a._set('crown', None, Vector((0, 0, up_)), crown(f) if crown else 1 + .012 * np.sin(w * 2))
        if lids:
            o_ = a.at('root', A(0, .10, 1.36))
            a._set('fx_core', None, o_ - Vector(FAR), (1 + .03 * np.sin(f)) if c > .93 else HIDDEN)
            for n, ax in zip(LID, AXL):
                a._set(n, Quaternion(ax, math.radians(112 * (1 - c))), None, max(sc, HIDDEN))
    soft = [dict(bones=TB, w=.55, gain=.55, amp=2.4 if loop else 1.2, axis=(0, 0, 1), cycles=1, lag=.6, most=22)]
    m.clip(name, L, Act(m, L, K, live, soft, loop, step).done(), loop=loop, **ev)


def blink(K, *fr):
    for f in fr:
        for g, k in ((f - 3, 1), (f, .12), (f + 4, 1)):
            for e in ('eye.L', 'eye.R'):
                K.setdefault(g, {})[e] = dict(scale=(1, k, 1))
    return K


play('idle', 90, {0: {}, 22: dict(hips=dict(loc=(.012, 0, .004), rot=(0, 1, 0)), head=(0, -2, 5)), 45: dict(hips=dict(loc=(0, 0, -.022)), chest=(-2.5, 0, 0), neck=(3, 0, 0), head=(-3, 0, -2), jaw=(4, 0, 0)),
                  68: dict(hips=dict(loc=(-.012, 0, .004), rot=(0, -1, 0)), head=(0, 2, -6), neck=(0, 0, -2))}, keys=blink({}, 33, 74), loop=True, step=3)

ATT, SLAM, HIT = 74, 20, 36
TG = A(0, -3.30, 0)
P = {7: dict(hips=dict(loc=(0, .10, -.09), rot=(4, 0, 0)), chest=(6, 0, 0), neck=(8, 0, 0), head=(6, 0, 0)),
     14: dict(hips=dict(loc=(0, .22, .06), rot=(-30, 0, 0)), spine=(-8, 0, 0), chest=(-10, 0, 0), neck=(6, 0, 0), head=(16, 0, 0), jaw=(14, 0, 0), tail0=(24, 0, 0), tail1=(10, 0, 0)),
     17: dict(hips=dict(loc=(0, .20, .09), rot=(-33, 0, 0)), spine=(-8, 0, 0), chest=(-11, 0, 0), neck=(2, 0, 0), head=(12, 0, 0), jaw=(24, 0, 0), tail0=(26, 0, 0), tail1=(10, 0, 0)),
     SLAM: dict(hips=dict(loc=(0, -.12, -.10), rot=(9, 0, 0)), spine=(4, 0, 0), chest=(6, 0, 0), neck=(12, 0, 0), head=(2, 0, 0), jaw=(2, 0, 0), tail0=(-12, 0, 0)),
     24: dict(hips=dict(loc=(0, -.13, -.15), rot=(8, 0, 0)), spine=(4, 0, 0), chest=(7, 0, 0), neck=(12, 0, 0), head=(-4, 0, 0), jaw=(0, 0, 0)),
     32: dict(hips=dict(loc=(0, -.11, -.12), rot=(6, 0, 0)), spine=(2, 0, 0), chest=(3, 0, 0), neck=(0, 0, 0), head=(-12, 0, 0), jaw=(10, 0, 0)),
     HIT: dict(hips=dict(loc=(0, -.10, -.08), rot=(3, 0, 0)), chest=(-2, 0, 0), neck=(-10, 0, 0), head=(-16, 0, 0), jaw=(30, 0, 0)),
     48: dict(hips=dict(loc=(0, -.08, -.07), rot=(3, 0, 0)), chest=(-2, 0, 0), neck=(-8, 0, 0), head=(-12, 0, 0), jaw=(24, 0, 0)),
     58: dict(hips=dict(loc=(0, -.03, -.03)), neck=(2, 0, 0), head=(2, 0, 0))}
up_ = lambda y, z, p: {l: (-.06, y, z, p) for l in ('arm.L', 'arm.R')}
F_ = {7: {}, 10: {}, 14: up_(-.02, .62, 30), 17: up_(-.10, .78, 20), SLAM: up_(-.20, .0, 0), 48: up_(-.20, 0, 0), 54: up_(-.10, .06, 8), 60: {}}
K = blink({}, 62)
for i in range(ROWN):
    y = -1.22 - .335 * i; t0 = SLAM + 1 + 2 * i; x = .13 * np.sin(i * 2.2)
    p = loc(A(x, y, 0))
    show(K, f'fx_row{i}', (t0, (.5, .15, .5), p), (t0 + 2, (1.12, 1.18, 1.12), p), (t0 + 4, 1.0, p), (HIT + 8 + i, 1.0, p), (HIT + 14 + i, (.6, .05, .6), p))
for i in range(7):                                                      # they rise leaning out, close over the enemy, hold for a breath, and burst
    b = 2 * pi * (i + .5) / 7; d = A(np.cos(b), np.sin(b), 0)
    ax_ = Vector((-np.sin(b), np.cos(b), 0))
    rt = lambda g_: deg(Quaternion(ax_, math.radians(g_)))
    p = loc(TG + d * .82); p1 = loc(TG + d * .74)
    show(K, f'fx_claw{i}', (HIT - 5, (.5, .10, .5), p, rt(14)), (HIT - 2, (1, 1.05, 1), p, rt(8)), (HIT, (1.05, 1.08, 1.05), p1, rt(-24)), (HIT + 5, (1, 1, 1), p1, rt(-27)), (HIT + 7, (1.15, .9, 1.15), p1, rt(-22)), (HIT + 9, (.3, .1, .3), p1, rt(-22)))
c_ = TG + UP * .85
show(K, 'fx_burst2', (HIT - 1, .3, loc(c_)), (HIT + 1, .85, loc(c_), (0, 0, 14)), (HIT + 4, .4, loc(c_), (0, 0, 24)), (HIT + 6, 0, loc(c_), (0, 0, 30)))
show(K, 'fx_burst', (HIT + 6, .4, loc(c_)), (HIT + 8, 1.25, loc(c_), (0, 0, 12)), (HIT + 13, 1.0, loc(c_), (0, 0, 28)), (HIT + 18, 0, loc(c_), (0, 0, 40)))
show(K, 'fx_ring', (SLAM, .3, loc(A(0, -.62, .03))), (SLAM + 4, 1.05, loc(A(0, -.62, .03))), (SLAM + 7, 1.3, loc(A(0, -.62, .03))), (SLAM + 9, 0, loc(A(0, -.62, .03))), (HIT + 6, .4, loc(TG + UP * .03)), (HIT + 11, 1.6, loc(TG + UP * .03)), (HIT + 15, 2.0, loc(TG + UP * .03)), (HIT + 19, 0, loc(TG + UP * .03)))
K[SLAM + 10] = {**K.get(SLAM + 10, {}), 'fx_ring': dict(scale=HIDDEN, loc=loc(TG + UP * .03))}
show(K, 'fx_crack', (SLAM, (.3, .3, 1), loc(A(0, -.62, .005))), (SLAM + 3, 1.0, loc(A(0, -.62, .005))), (44, 1.0, loc(A(0, -.62, .005))), (52, (1, .1, 1), loc(A(0, -.62, .005))), (53, 0, loc(A(0, -.62, .005))))
for i in range(12):
    b = 2 * pi * i / 12 + .2; d = A(np.cos(b), np.sin(b), 0); z = .3 + .28 * (i % 3)
    show(K, f'fx_chip{i}', (HIT + 6, .5, loc(c_), (0, 0, 0)), (HIT + 10, 1.1, loc(c_ + d * (1.0 + .2 * (i % 2)) + UP * z), (70, 40, 60 * (i % 3))), (HIT + 17, .9, loc(c_ + d * (1.5 + .3 * (i % 2)) + UP * (z - .55)), (160, 90, 110 * (i % 3))), (HIT + 23, 0, loc(c_ + d * 1.7 + UP * -.80), (230, 130, 150)))
for i in range(6):
    b = -pi / 2 + (i - 2.5) * .55; d = A(np.cos(b), np.sin(b), 0); o = A(0, -.55, .05)
    show(K, f'fx_dust{i}', (SLAM, .4, loc(o + d * .25)), (SLAM + 5, 1.3, loc(o + d * .70)), (SLAM + 12, 1.0, loc(o + d * 1.0)), (SLAM + 18, 0, loc(o + d * 1.15)))
play('attack', ATT, P, F_, K, None, lambda f: curve(f, {0: 1, 7: .93, 15: 1.10, SLAM: 1.02, 24: .94, HIT: 1.10, 48: 1.03, ATT: 1}), step=1, hit=HIT)

DEF, GA, GB = 66, 13, 45
TUCK = dict(hips=dict(loc=(0, .10, -.14), rot=(2, 0, 0)), chest=(4, 0, 6), neck=(8, 0, 34), head=(6, 0, 42), tail0=(6, 0, 44), tail1=(0, 0, 44), tail2=(0, 0, 44), tail3=(0, 0, 42), tail4=(0, 0, 34))
IN = {**{l: (-.06, .20, 0, 0) for l in ('arm.L', 'arm.R')}, **{l: (-.05, .02, 0, 0) for l in ('leg.L', 'leg.R')}}
P = {5: dict(hips=dict(loc=(0, .02, .03), rot=(-4, 0, 0)), neck=(-6, 0, 0), head=(-6, 0, 0), jaw=(10, 0, 0)), GA - 1: TUCK, 26: dict(TUCK, root=dict(loc=(0, 0, 0))), 28: dict(TUCK, root=dict(loc=(0, .16, 0), rot=(-3, 0, 0))), 33: dict(TUCK, root=dict(loc=(0, .03, 0), rot=(1, 0, 0))),
     38: dict(TUCK, root=dict(loc=(0, 0, 0))), GB: TUCK, GB + 10: dict(hips=dict(loc=(0, 0, .02), rot=(-3, 0, 0)), neck=(-5, 0, 0), head=(-6, 0, 0), jaw=(12, 0, 0))}
K = {}
h_ = loc(A(0, -1.42, .85))
show(K, 'fx_flash', (26, .3, h_, (80, 0, 0)), (28, 1.35, h_, (80, 0, 14)), (33, .8, h_, (80, 0, 30)), (36, 0, h_, (80, 0, 34)))
gr = loc(A(0, .08, .03))
show(K, 'fx_ring', (GA - 5, .6, gr), (GA, 1.45, gr), (GA + 5, 1.7, gr), (GA + 8, 0, gr))
for i in range(12):
    b = -pi / 2 + (i - 5.5) * .26; d = A(np.cos(b), np.sin(b), 0); o = A(0, -.15, .8)
    show(K, f'fx_chip{i}', (27, .3, loc(o + d * 1.15)), (31, .75, loc(o + d * 1.65 + UP * (.25 + .15 * (i % 3))), (60, 50, 40 * i)), (38, .6, loc(o + d * 2.0 + UP * (-.2 + .1 * (i % 3))), (150, 90, 60 * i)), (43, 0, loc(o + d * 2.1 - UP * .6), (200, 120, 70 * i)))
play('defend', DEF, P, {GA - 1: IN, GB + 1: IN, GB + 9: {}}, K, lambda f: (curve(f, {0: 0, 3: 0, GA: 1.0, 26: 1, 28: .985, 31: 1, GB: 1, GB + 9: 0, DEF: 0}), curve(f, {0: 0, 2: 0, 6: 1, GB + 9: 1, GB + 15: 0, DEF: 0})),
     lambda f: curve(f, {0: 1, 4: 1, GA - 2: .86, GB + 1: .86, GB + 9: 1.08, GB + 14: 1, DEF: 1}), step=1, guard=(GA, GB))

SUM = 60
P = {0: TUCK, 17: dict(TUCK, root=dict(rot=(0, 0, 0))), 21: TUCK, 30: dict(hips=dict(loc=(0, .06, .05), rot=(-10, 0, 0)), chest=(-6, 0, 0), neck=(-8, 0, 0), head=(-8, 0, 0), jaw=(10, 0, 0)),
     35: dict(hips=dict(loc=(0, .02, .03), rot=(-9, 0, 0)), chest=(-8, 0, 0), neck=(-9, 0, 0), head=(-9, 0, 0), jaw=(30, 0, 0), tail0=(14, 0, 0)), 43: dict(hips=dict(loc=(0, .02, .02), rot=(-8, 0, 0)), chest=(-7, 0, 0), neck=(-8, 0, 4), head=(-8, 0, 4), jaw=(28, 0, 0), tail0=(12, 0, 0)),
     51: dict(hips=dict(loc=(0, 0, -.03)), neck=(4, 0, 0), head=(3, 0, 0), jaw=(2, 0, 0)), SUM: {}}
for f, r in ((5, 1.5), (8, -2), (11, 2.5), (14, -3), (17, 2)):          # it stirs inside the stone
    P[f] = dict(TUCK, root=dict(rot=(0, r, 0)))
K = {}
show(K, 'fx_ring', (19, .7, gr), (24, 1.7, gr), (29, 2.1, gr), (32, 0, gr))
t_ = loc(A(0, .05, .75))
show(K, 'fx_burst', (17, .3, t_), (20, 1.05, t_, (0, 0, 10)), (25, .8, t_, (0, 0, 22)), (29, 0, t_, (0, 0, 30)))
for i in range(12):
    b = 2 * pi * i / 12; d = A(np.cos(b), np.sin(b), 0); o = A(0, .05, .9)
    show(K, f'fx_chip{i}', (18, .3, loc(o + d * .8)), (23, 1.0, loc(o + d * 1.5 + UP * (.5 + .2 * (i % 3))), (60, 50, 40 * i)), (31, .8, loc(o + d * 2.0 + UP * (-.1 + .15 * (i % 3))), (150, 90, 60 * i)), (37, 0, loc(o + d * 2.2 - UP * .75), (200, 120, 70 * i)))
play('summon', SUM, P, {0: IN, 21: IN, 29: {}}, K, lambda f: (curve(f, {0: 1, 16: 1, 18: .97, 27: 0, SUM: 0}), curve(f, {0: 1, 33: 1, 41: 0, SUM: 0})), lambda f: curve(f, {0: .78, 20: .78, 33: 1.14, 40: 1.04, 50: 1, SUM: 1}), step=1)


def cull(near=.10, rays=16):
    """Leave out faces that lie close under other parts, whatever the pose: the dome under the hat, the suit under the plates. Cloth that swings,
    the ship and the weapon never count as cover."""
    from mathutils.bvhtree import BVHTree
    loose = ('jaw', 'eye', 'arm2', 'arm3', 'leg2', 'leg3', 'tail', 'crown', 'fx')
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


CARD = dict(clip='summon', frame=42, yaw=36, pitch=7, zoom=1.30, shift=(-.06, .02))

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
        m.U, m.H, m._dress, m._forms = .50, 1.6, lambda: None, []
        Human.preview(m, args[0], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if fr else 760)
    else:
        m.finish(card=eval(os.environ['CARD']) if 'CARD' in os.environ else CARD, ao_tint='#4a2418', ao=0 if '--draft' in sys.argv else .45, soft=1)
