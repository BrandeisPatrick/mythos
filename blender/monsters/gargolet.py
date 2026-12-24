"""Gargolet, Cathedral Imp: a smooth limestone imp, crouched like a cat, with stained-glass wings.

Each wing is one half of a rose window: five glass petals of 36 degrees about one hub. Petals of different scale make a
bat's wing; at the same scale the two halves close into a perfect round window, which is how it defends itself.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

m = Monster('gargolet', 'Gargolet, Cathedral Imp', deck='Myth', attribute='EARTH', type='Rock', level=4,
            atk=1500, defense=1900, accent='#ffb52e', range='melee', reach=3.1,
            lore='The masons carved it to frighten the rain away from the great west window. '
                 'When the cathedral fell it took the window with it, and it has not stopped guarding the glass.')

V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)

LIME, LIME2, DUSK = '#e0a030', '#b87014', '#8c4a26'   # honey marble
LEAD, LEAD2 = '#2b1716', '#5c3226'
GOLD, GOLD2 = '#a8602a', '#5a2a12'                  # bronze trim and horns
GLASS = dict(ruby=('#780012', '#c20c1f'), cobalt=('#051a78', '#0c46cc'), amber=('#8c3000', '#cc5c04'),
             honey=('#a86400', '#e8a414'))   # deep: the light behind it is strong


# ================================================================ kit: smooth skins and what is laid on them

def cubic(x, y):
    """Natural cubic spline through the points (curvature never jumps, so reflections flow)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    y = y[:, None] if y.ndim == 1 else y
    n, h = len(x), np.diff(x)
    A, b = np.eye(n), np.zeros_like(y)
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, b)

    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1])
        i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, n - 2)
        a, c, hh = (x[i + 1] - q)[..., None], (q - x[i])[..., None], h[i][..., None]
        return (M[i] * a ** 3 + M[i + 1] * c ** 3) / (6 * hh) + (y[i] / hh - M[i] * hh / 6) * a \
            + (y[i + 1] / hh - M[i + 1] * hh / 6) * c
    return f


class Skin:
    """key: value of v at each point; path: centre points; r: (side, top, bottom) or (side, top) radii.
    up: where u = 0 points; u = 90 is `side`. pw: 2 = ellipse, more = squarer."""

    def __init__(s, key, path, r, up=(0, 0, 1), side=(1, 0, 0), pw=2.0, ribs=None):
        r = [(q, q, q) if np.isscalar(q) else (q[0], q[1], q[-1]) for q in r]
        s.key, s.c, s.r = np.asarray(key, float), cubic(key, path), cubic(key, r)
        s.up, s.sd, s.pw, s.ribs = unit(up), unit(side), pw, ribs
        q = np.linspace(s.key[0], s.key[-1], 60)
        s.kv = np.linalg.norm(np.diff(s.c(q), axis=0), axis=1).sum() / (q[-1] - q[0])
        s.ku = math.radians(1) * float(s.r(q).mean())

    def raw(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        e = (s.key[-1] - s.key[0]) * 1e-3
        t = s.c(v + e) - s.c(v - e)
        t /= np.linalg.norm(t, axis=-1, keepdims=True) + 1e-12
        U = s.up - t * (t @ s.up)[..., None]
        U /= np.linalg.norm(U, axis=-1, keepdims=True)
        S = np.cross(U, t)
        S *= np.where((S @ s.sd) < 0, -1, 1)[..., None]
        a, R = np.radians(u), np.maximum(s.r(v), 1e-4)
        c, k = np.cos(a), np.sin(a)
        c, k = np.sign(c) * np.abs(c) ** (2 / s.pw), np.sign(k) * np.abs(k) ** (2 / s.pw)
        up = c * np.where(c > 0, R[..., 1], R[..., 2])
        return s.c(v) + U * up[..., None] + S * (k * R[..., 0])[..., None]

    def at(s, u, v, h=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        a, b = .5, (s.key[-1] - s.key[0]) * 4e-3
        P = s.raw(u, v)
        n = np.cross(s.raw(u + a, v) - s.raw(u - a, v), s.raw(u, v + b) - s.raw(u, v - b))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        n *= np.where(((P - s.c(v)) * n).sum(-1) < 0, -1, 1)[..., None]
        return P + n * np.asarray(h, float)[..., None]

    def frame(s, seg=40, n=40, lo=None, hi=None, h=0.0):
        """The skin itself as a closed part."""
        a = np.linspace(0, 360, seg, endpoint=False)
        vs = np.linspace(s.key[0] if lo is None else lo, s.key[-1] if hi is None else hi, n)
        rings = [s.at(a, np.full(seg, v), np.full(seg, h + (s.ribs(v) if s.ribs else 0))) for v in vs]
        return _close(rings)


def _close(rings, caps=True):
    k, n = len(rings[0]), len(rings)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    v = np.vstack(rings)
    if caps:
        v = np.vstack([v, rings[0].mean(0), rings[-1].mean(0)])
        f += [((j + 1) % k, j, n * k) for j in range(k)] + [((n - 1) * k + j, (n - 1) * k + (j + 1) % k, n * k + 1) for j in range(k)]
    return outward(Geo(v, f, sharp=180))


def outward(g):
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[j]], g.v[q[j + 1]])) for q in g.f for j in range(1, len(q) - 1))
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def rounded(pts, r, step=.02):
    """A closed outline (metres) with rounded corners, evenly sampled. r: one radius or one for each corner."""
    p = np.asarray(pts, float)
    n, out = len(p), []
    rs = np.full(n, float(r)) if np.isscalar(r) else np.asarray(r, float)
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        q = min(rs[i], la * .48, lc * .48)
        s, e = b + (a - b) / la * q, b + (c - b) / lc * q
        for t in np.linspace(0, 1, 5):
            out.append((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
    out = np.array(out)
    full = []
    for i in range(len(out)):
        a, b = out[i], out[(i + 1) % len(out)]
        d = np.linalg.norm(b - a)
        full += [a + (b - a) * t for t in np.linspace(0, 1, max(1, int(math.ceil(d / step))), endpoint=False)]
    full = np.array(full)
    return full[np.linalg.norm(full - np.roll(full, 1, 0), axis=1) > 1e-6]


def shell(S, outline, t=.024, r=.035, base=-.012, crown=0.0, centre=None, inner=4, step=.030, edge=.012):
    """A smooth panel with a rolled edge. outline: [(u, v), ...], star-shaped about its centre."""
    k = np.array([S.ku, S.kv])
    o = rounded(np.asarray(outline, float) * k, r, step)
    c = o.mean(0) if centre is None else np.asarray(centre, float) * k
    d = np.linalg.norm(o - c, axis=1, keepdims=True)
    rows, n = [], len(o)
    for ins, h in ((0, base), (0, t * .45), (edge * .28, t * .8), (edge, t)):
        q = c + (o - c) * np.maximum(1 - ins / d, .1)
        rows.append(S.at(q[:, 0] / k[0], q[:, 1] / k[1], np.full(n, h)))
    for w in np.linspace(1, 0, inner + 1)[1:-1]:
        q = c + (o - c) * np.maximum(1 - edge / d, .1) * w
        rows.append(S.at(q[:, 0] / k[0], q[:, 1] / k[1], np.full(n, t + crown * (1 - w * w))))
    mid = S.at(c[0] / k[0], c[1] / k[1], t + crown)
    v = np.vstack(rows + [mid[None]])
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)]
    f += [((len(rows) - 1) * n + j, (len(rows) - 1) * n + (j + 1) % n, len(v) - 1) for j in range(n)]
    g = Geo(v, f, sharp=180)
    nr = np.cross(v[f[-1][1]] - v[f[-1][0]], mid - v[f[-1][0]])
    if nr @ (mid - S.at(c[0] / k[0], c[1] / k[1], -.05)) < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def strip(S, path, w=.045, h=.014, base=-.004, step=.03, taper=(1, 1)):
    """A raised rounded line along [(u, v), ...] on a skin."""
    k = np.array([S.ku, S.kv])
    p = np.asarray(path, float) * k
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = max(3, int(d[-1] / step))
    q = np.linspace(0, d[-1], n)
    c = np.stack([np.interp(q, d, p[:, j]) for j in (0, 1)], 1)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    nn = np.stack([-t[:, 1], t[:, 0]], 1)
    prof = [(-.5, base), (-.5, h * .4), (-.34, h * .92), (0, h * 1.1), (.34, h * .92), (.5, h * .4), (.5, base)]
    rings = []
    for i in range(n):
        ww = w * np.interp(i / (n - 1), [0, .12, .88, 1], [taper[0], 1, 1, taper[1]])
        # u is converted with the local radius, so that the line keeps its width
        z = c[i] + nn[i] * np.array([a for a, _ in prof])[:, None] * ww
        loc = np.linalg.norm(S.raw(c[i, 0] / k[0] + 1, c[i, 1] / k[1]) - S.raw(c[i, 0] / k[0] - 1, c[i, 1] / k[1])) / 2
        uu = c[i, 0] / k[0] + (z[:, 0] - c[i, 0]) / max(loc, 1e-4)
        rings.append(S.at(uu, z[:, 1] / k[1], np.array([b for _, b in prof])))
    g = _close(rings)
    g.sharp = 60
    return g


class On:
    """Lay outlines on any mesh, seen along a direction: u to the side and v upwards, both in centimetres."""
    ku = kv = .01
    key = (0, 25)

    def __init__(s, g, c, n, up=(0, 0, 1), far=.6):
        s.t = BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)
        s.c, s.n, s.far = V(*c), unit(n), far
        s.y = unit(V(*up) - s.n * (V(*up) @ s.n))
        s.x = np.cross(s.y, s.n)
        if abs(s.x[0]) > .3 and s.x[0] < 0:
            s.x = -s.x

    def raw(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        P = s.c + (u[..., None] * s.x + v[..., None] * s.y) * .01
        out = np.empty_like(P)
        for i in np.ndindex(u.shape):
            h = s.t.ray_cast(Vector(P[i] + s.n * s.far), Vector(-s.n), s.far * 1.6)[0]
            out[i] = h if h is not None else s.t.find_nearest(Vector(P[i]))[0]
        return out

    def at(s, u, v, h=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        a, P = .8, s.raw(u, v)
        n = np.cross(s.raw(u + a, v) - s.raw(u - a, v), s.raw(u, v + a) - s.raw(u, v - a))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        n *= np.where((n @ s.n) < 0, -1, 1)[..., None]
        return P + n * np.asarray(h, float)[..., None]


# ---- finishes
def lime(g, base=LIME, lo=LIME2, size=1, relief=.15):
    """Polished limestone: warm on top, cool violet where the light does not reach."""
    n = g.normals()
    g.use('stone', 180).surface('smooth', size, relief)
    return g.paint(base).tint(lo, smoothstep(-g.v[:, 2], -.95, -.1) * .8).tint(DUSK, smoothstep(-n[:, 2], -.1, .95) * .7)


def lead(g):
    n = g.normals()
    return g.use('stone', 60).surface('smooth', 1, .1).paint(LEAD).tint(LEAD2, smoothstep(n[:, 2], .1, 1) * .6)


def gold(g):
    n = g.normals()
    return g.use('metal', 60).surface('smooth', 1, .1).paint(GOLD).tint(GOLD2, smoothstep(-n[:, 2], -.3, .8))


def glass(g, name, axis=None, k=1.0):
    """Glass with the light behind it: deep at the rim, bright in the middle."""
    a, b = GLASS[name]
    c = g.v.mean(0)
    d = np.linalg.norm(g.v - c, axis=1)
    return g.use('glow:' + b).paint(a).tint(b, smoothstep(-d / d.max(), -.95, -.15) * k)


def pair(bone, *gs, **kw):
    for g in gs:
        m.add(g, bone, mirror=True, **kw)


def one(bone, *gs):
    for g in gs:
        m.add(g, bone)


def circ(u, v, r, n=20, a0=0):
    a = np.radians(a0) + np.linspace(0, 2 * np.pi, n, endpoint=False)
    return [(u + r * math.cos(t), v + r * math.sin(t)) for t in a]


def button(S, u, v, r, name, h=.012):
    """A round window: gold ring, glass lens. r in centimetres."""
    ku, kv = .01 / S.ku, .01 / S.kv
    ell = lambda q: [(u + (a - u) * ku, v + (b - v) * kv) for a, b in circ(u, v, q, 20)]
    return [gold(shell(S, ell(r), h, .001, base=-.01, inner=1, edge=.008)),
            glass(shell(S, ell(r * .72), h + .004, .001, crown=.010, inner=2, edge=.004, step=.012), name)]


# ================================================================ skeleton (the crouch is modelled as it stands)
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .34, .36), (0, .16, .50), 'root')
m.bone('spine', (0, .16, .50), (0, .0, .62), 'hips')
m.bone('chest', (0, .0, .62), (0, -.20, .80), 'spine')
m.bone('neck', (0, -.20, .80), (0, -.28, .94), 'chest')
m.bone('head', (0, -.28, .94), (0, -.42, 1.25), 'neck')
m.bone('ear.L', (.24, -.36, 1.10), (.62, -.24, 1.42), 'head')
SH, EL, WR = (.20, -.10, .72), (.295, -.07, .43), (.215, -.33, .12)
m.chain('arm', [SH, EL, WR], 'chest', '.L')
m.bone('hand.L', WR, (.215, -.48, .04), 'arm2.L')
HP, KN, AN = (.16, .27, .38), (.42, -.04, .50), (.37, .22, .11)
m.chain('leg', [HP, KN, AN], 'hips', '.L')
m.bone('foot.L', AN, (.39, -.02, .05), 'leg2.L')
TAIL = [(0, .47, .28), (.05, .66, .17), (.20, .80, .13), (.38, .84, .22), (.48, .78, .40), (.45, .70, .58), (.36, .66, .68)]
tail = m.chain('tail', TAIL, 'hips')
W0, W1, HUB = V(.13, .06, .78), V(.24, .40, .86), V(.34, .16, 1.06)
m.chain('strut', [W0, W1, HUB], 'chest', '.L')
m.bone('grip.L', HUB, HUB + (.05, .0, .06), 'strut2.L')
WN = unit((-.46, -.33, .82))       # the way the left wing's face looks
WU = unit(V(0, 1, 0) - WN * WN[1])  # in the wing's plane, straight back
WO = np.cross(WU, WN)               # in the wing's plane, outwards
m.bone('pan.L', HUB, HUB + WN * .15, 'chest')
FAN = [18 + 36 * i - 8 for i in range(5)]  # degrees from straight back, turning outwards and to the front
SIZE = [1.02, 1.42, 1.24, .96, .70]
for i, a in enumerate(FAN):
    d = WU * math.cos(math.radians(a)) + WO * math.sin(math.radians(a))
    m.bone(f'petal{i}.L', HUB, HUB + d * .72, 'pan.L')
m.mirror_bones()

# ================================================================ body: one smooth stone
torso = Skin([0, .16, .36, .58, .78, .92, 1.05],
             [(0, .52, .29), (0, .42, .35), (0, .22, .46), (0, .0, .60), (0, -.15, .76), (0, -.24, .88), (0, -.30, 1.0)],
             [(.07, .07, .07), (.19, .17, .17), (.235, .19, .22), (.25, .19, .235), (.20, .15, .17), (.13, .12, .11), (.11, .11, .10)],
             up=(0, .5, .8))
limbs = []
for q in (1, -1):
    s = lambda p: (p[0] * q, p[1], p[2])
    limbs += [tube([s((.10, -.06, .76)), s(SH), s((.265, -.085, .57)), s(EL)], [.10, .115, .088, .068], 20),
              tube([s(EL), s((.265, -.18, .29)), s(WR)], [.068, .076, .054], 20),
              tube([s((.10, .32, .36)), s((.24, .17, .42)), s((.36, .03, .49)), s(KN)], [.15, .185, .145, .095], 20),
              tube([s(KN), s((.42, .08, .32)), s(AN)], [.092, .088, .062], 20)]
body = fuse([torso.frame(40, 50), *limbs], voxel=.014, smooth=8, tris=9500)
BB = ['hips', 'spine', 'chest', 'neck'] + [f'{b}.{q}' for b in ('arm1', 'arm2', 'leg1', 'leg2') for q in 'LR']
m.add(lime(body), bones=BB, power=6)

# hands and feet: a smooth mitt, three round fingers, dark claws
def paw(bone, c, r, n, spread, ln, turn=0):
    c = V(*c)
    ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    f = lambda x, y, z: c + (x * ca - y * sa, x * sa + y * ca, z)
    parts = [Skin([0, .4, 1], [f(0, r * 1.1, r * .55), f(0, 0, r * .25), f(0, -r * .9, 0)], [(r * .62, r * .62), (r * .95, r * .62), (r * .9, r * .42)], pw=2.3).frame(28, 14)]
    claws = []
    for i in range(n):
        d = (i - (n - 1) / 2)
        a, b = f(d * spread, -r * .7, r * .05), f(d * spread * 1.35, -r * .7 - ln, -r * .02)
        parts.append(tube([a, (a + b) / 2 + (0, 0, .012), b], [.036, .037, .031], 16, 4))
        e = unit(b - a)
        claws.append(tube([b + e * .012 + (0, 0, .008), b + e * .045 + (0, 0, .004), b + e * .078 + (0, 0, -.022)], [(.019, .02), (.016, .018), (0, 0)], 10, 4))
    g = fuse(parts, voxel=.0095, smooth=4, tris=1300)
    pair(bone, lime(g), *[lead(x) for x in claws])


paw('hand.L', (.215, -.375, .058), .085, 3, .056, .055, 4)
paw('foot.L', (.385, .06, .062), .098, 3, .064, .075, 8)

# cuffs: turned column bases at wrists and ankles
def cuff(bone, a, b, r, w):
    a, b = V(*a), V(*b)
    prof = [(r * .8, -w), (r * 1.0, -w), (r * 1.16, -w * .82), (r * 1.16, -w * .5), (r * 1.02, -w * .34), (r * 1.02, w * .30), (r * 1.10, w * .42), (r * 1.10, w * .72), (r * 1.0, w * .9), (r * .8, w)]
    g = lathe([(0, prof[0][1])] + prof + [(0, prof[-1][1])], 32, sharp=50)
    pair(bone, gold(g.aim(a, b - a)))


cuff('arm2.L', V(*WR) + (.004, .035, .045), V(*WR) + (.01, .07, .09), .066, .032)
cuff('leg2.L', V(*AN) + (.005, -.012, .035), V(*AN) + (.02, -.05, .11), .074, .032)

# ================================================================ head
skull = [ball((.285, .255, .235), 40, 28).move(0, -.42, 1.08)]
for q in (1, -1):
    skull += [ball((.135, .13, .115), 28, 18).move(q * .145, -.535, .975),
              ball((.095, .10, .085), 24, 16).move(q * .235, -.36, 1.13),
              tube([(q * .035, -.665, 1.085), (q * .12, -.645, 1.165), (q * .22, -.555, 1.215), (q * .29, -.42, 1.205)], [.026, .034, .036, .02], 14),
              tube([(q * .02, -.70, .955), (q * .10, -.665, .965), (q * .17, -.60, .985)], [.062, .066, .04], 16)]
skull += [ball((.105, .08, .055), 26, 16).move(0, -.625, .885), tube([(0, -.61, 1.10), (0, -.70, 1.035), (0, -.745, 1.0)], [.05, .040, .036], 16)]
skull = fuse(skull, voxel=.0115, smooth=7, tris=8000)
one('head', lime(skull, lo=LIME))
F = On(skull, (0, -.45, 1.0), (0, -1, 0))


def eye():
    S = On(skull, (.138, -.45, 1.062), (.42, -1, .10))
    o = [(-7.6, -3.6), (-5.2, 1.6), (.2, 5.4), (6.6, 5.8), (6.4, -1.2), (1.4, -5.4), (-4.2, -5.6)]
    rr = [.012, .04, .04, .010, .04, .04, .03]
    ir = shell(S, o, .014, rr, crown=.022, inner=6, edge=.006, step=.012)
    top = On(ir, (.138, -.45, 1.062), (.42, -1, .10))
    ir.use('glow:#ffc93a').paint('#d85e00').tint('#ffc83c', lambda v, n: smoothstep(-np.linalg.norm(v - v[-1], axis=1), -.066, -.008))
    pup = shell(top, [(.1, -4.0), (1.5, .1), (.5, 4.2), (-1.1, .1)], .004, [.003, .03, .003, .03], base=-.004, inner=3, edge=.002, step=.006)
    shine = shell(top, circ(-2.4, 2.0, .95, 14), .006, .001, base=-.004, inner=2, edge=.002)
    lid = strip(S, [(-9.6, -3.6), (-6.6, 2.2), (.0, 6.8), (8.0, 7.2)], .030, .036, step=.012, taper=(.4, .3))
    pair('head', lead(shell(S, [(u * 1.17, v * 1.18) for u, v in o], .010, rr, inner=2, edge=.006, step=.014)), ir, lead(pup),
         shine.use('glow:#ffffff').paint('#fffdf0'), lime(lid, lo=LIME))


eye()
# nose, a broad grin and two small fangs
nose = On(skull, (0, -.6, 1.005), (0, -1, .25))
one('head', lead(shell(nose, [(-3.6, 1.4), (3.6, 1.4), (2.0, -1.4), (0, -2.4), (-2.0, -1.4)], .016, .012, inner=2, edge=.007, step=.01)))
one('head', lead(strip(F, [(-15.5, -.6), (-12, -5.6), (-6.5, -7.6), (0, -6.4), (6.5, -7.6), (12, -5.6), (15.5, -.6)], .017, .006, step=.012, taper=(.3, .3))))
for u in (6.6,):
    p = F.at(np.array(u), np.array(-7.4), .0)
    pair('head', lime(tube([p + (0, .01, .016), p + (.002, -.012, -.012), p + (-.004, -.014, -.052)], [(.018, .014), (.016, .013), (0, 0)], 12, 4), lo=LIME, relief=0))
# forehead: a small round window in a gold quatrefoil
fo = On(skull, (0, -.45, 1.225), (0, -1, .85))
quad = [(q * math.cos(a), q * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 40, endpoint=False) for q in [4.5 + .7 * math.cos(4 * a)]]
one('head', gold(shell(fo, quad, .020, .001, inner=2, edge=.007, step=.02)))
one('head', *button(fo, 0, 0, 3.0, 'ruby', .024))

# ears: tall bat ears with a violet hollow and two carved folds
ea, eb = V(.215, -.385, 1.10), V(.68, -.23, 1.44)
en = unit(V(.25, -1, .35))
ear = Skin([0, .22, .55, .8, 1], [ea, ea + (eb - ea) * .22 + (0, 0, .015), ea + (eb - ea) * .55 + (0, 0, .03), ea + (eb - ea) * .8 + (0, 0, .02), eb],
           [(.085, .05), (.135, .046), (.115, .034), (.062, .022), (.003, .003)], up=en, side=(-.5, 0, 1))
pair('ear.L', lime(ear.frame(28, 22), lo=LIME))
inner = shell(ear, [(-52, .10), (-56, .36), (-46, .66), (0, .90), (46, .66), (56, .36), (52, .10)], .004, .02, inner=4, base=-.02, edge=.006)
pair('ear.L', inner.use('stone', 180).surface('smooth', 1, .1).paint('#7e3c1c').tint('#c8743a', lambda v, n: smoothstep((v - ea) @ unit(eb - ea), .1, .5)))
for u in (-24, 20):
    pair('ear.L', lime(strip(ear, [(u, .12), (u * .9, .4), (u * .5, .70)], .020, .014, taper=(1, .2)), lo=LIME))
rim = [ear.at(np.array(90.), np.array(t), .0) for t in np.linspace(.1, .96, 9)]

# horns: one clean curl behind each ear, gilded, with three rings
def horn():
    c, pts, rad = V(.235, -.235, 1.225), [], []
    ax = unit((1, .25, .25))
    e1 = unit(V(0, -1, .35) - ax * (V(0, -1, .35) @ ax))
    e2 = np.cross(ax, e1)
    e2 = e2 if e2[2] > 0 else -e2
    for i, t in enumerate(np.linspace(0, 1, 15)):
        a, R = math.radians(14 + 440 * t), .165 * (1 - t) ** .75 + .036
        pts.append(c + ax * (-.10 + .30 * t) + (e1 * math.cos(a) + e2 * math.sin(a)) * R)
        rad.append(.052 * (1 - t) ** .7)
    g = tube(pts, rad, 20, 4)
    return gold(g), pts, rad


hg, hp, hr = horn()
hg.surface('smooth', 1, .1)
pair('head', hg)
for i in (2, 4, 6):
    d = unit(hp[i + 1] - hp[i - 1])
    pair('head', lead(ring(hr[i] * 1.02, .012, 28, 10).aim(hp[i], d)))

# ================================================================ carving on the body
# a mantle of smooth stone with a gold hem and one row of lancet lights
MT = Skin([0, .5, 1, 1.12], [(0, -.262, .935), (0, -.190, .835), (0, -.120, .755), (0, -.112, .742)],
          [(.128, .118, .118), (.200, .170, .175), (.300, .230, .236), (.304, .234, .240)], up=(0, .6, .8))
one('chest', lime(MT.frame(48, 10, 0, 1.0), lo=LIME))
one('chest', gold(strip(MT, [(a, .97) for a in np.linspace(0, 360, 61)], .030, .012, step=.02)))
one('chest', gold(strip(MT, [(a, .10) for a in np.linspace(0, 360, 49)], .028, .012, step=.02)))
for i in range(14):
    a, w = (i + .5) * 360 / 14, 8.6
    one('chest', lead(shell(MT, [(a - w, .86), (a - w, .52), (a, .26), (a + w, .52), (a + w, .86)], .008, [.008, .03, .004, .03, .008], centre=(a, .62), inner=2, edge=.004)))
    w = 6.4
    one('chest', glass(shell(MT, [(a - w, .81), (a - w, .54), (a, .34), (a + w, .54), (a + w, .81)], .013, [.006, .03, .004, .03, .006], centre=(a, .62), crown=.004, inner=2, edge=.004), ('honey', 'ruby')[i % 2]))

# back: a round window between the shoulders, then three pointed lights down the spine
bc = torso.at(np.array(0.), np.array(.47), .004)
bn = unit(torso.at(np.array(0.), np.array(.47), .1) - bc + (0, .03, 0))
bu = (0, -1, .6)
one('spine', gold(lathe([(0, -.06), (.118, -.06), (.124, .006), (.120, .018), (.108, .022), (.100, .014), (0, .014)], 48, sharp=50).aim(bc, bn)),
    lead(lathe([(0, 0), (.102, 0), (.102, .016), (0, .017)], 40, sharp=50).aim(bc, bn)))
for i in range(8):
    pt = [(.030, 0), (.052, .020), (.074, .0255), (.092, 0), (.074, -.0255), (.052, -.020)]
    g = plate(pt, .016, .008, 3, res=2).rot(0, 45 * i + 22.5, 0).rot(-90, 0, 0).move(0, 0, .017)
    one('spine', glass(g.aim(bc, bn, bu), ('honey', 'ruby')[i % 2]))
one('spine', glass(ball((.026, .026, .014), 20, 10).move(0, 0, .017).aim(bc, bn), 'amber'))


for (y, z), k_, nm in (((.300, .62), 1.0, 'cobalt'), ((.395, .54), .84, 'ruby'), ((.468, .45), .66, 'cobalt')):
    S = On(body, (0, y, z), unit((0, .62 + (y - .3) * 2.2, .8)), up=(0, -.8, .62))
    o = np.array([(-3.9, 4.6), (0, 6.0), (3.9, 4.6), (3.7, -.4), (0, -5.6), (-3.7, -.4)]) * k_
    rr = [.012, .03, .012, .03, .003, .03]
    one('hips', gold(shell(S, o, .020, rr, inner=2, edge=.008, step=.014)), glass(shell(S, o * .68, .026, [.008, .02, .008, .02, .003, .02], crown=.007, inner=2, edge=.004, step=.012), nm))
# knees and shoulders: round windows
pair('leg1.L', *button(On(body, V(*KN) + (0, 0, 0), (.55, -.55, .75)), 0, 0, 4.6, 'cobalt', .016))
pair('arm1.L', *button(On(body, V(*SH) + (.03, 0, .03), (.8, -.25, .55)), 0, 0, 4.8, 'ruby', .016))
# haunches: two calm inlaid lines that follow the thigh
for k_, w in ((0, .016), (3.4, .012)):
    S = On(body, (.30, .20, .40), (.75, .45, .55), up=(-.4, -.55, .75))
    pair('leg1.L', gold(strip(S, [(-9 + k_, -6), (-8.5 + k_, 2), (-4 + k_, 8 - k_), (4, 10.5 - k_), (10, 8 - k_)], w, .008, step=.014, taper=(.3, .3))))
# belly: four broad segments, one on the other
BL = Skin([0, .5, 1], [(0, -.22, .74), (0, -.11, .56), (0, .06, .42)], [(.13, .12), (.16, .14), (.15, .13)], up=(0, -1, -.6))
for i in range(4):
    S = On(body, (0, -.05, .55), (0, -1, -.35), far=.7)
    z, w = 14 - 8.2 * i, (9.5, 11, 11, 9)[i]
    one('chest' if i < 2 else 'spine', lime(shell(S, [(-w, z), (w, z), (w * .82, z - 6), (0, z - 9.4), (-w * .82, z - 6)], .020 - .002 * i, .02, crown=.006, inner=4), base='#f6d488', lo='#d9a040'))

# ================================================================ tail
tl = Skin(np.arange(7.), TAIL, [(r, r) for r in (.085, .062, .050, .044, .039, .034, .028)], up=(0, 0, 1))
m.add(lime(tl.frame(18, 44)), bones=['hips'] + tail, power=6)
for i in (1.5, 3.0, 4.5):
    c = tl.c(np.array(i))
    m.add(gold(ring(float(tl.r(np.array(i))[0]) * 1.0, .011, 26, 10).aim(c, tl.c(np.array(i + .1)) - c)), tail[int(i)])
tip = V(*TAIL[-1])
td = unit(tl.c(np.array(6.)) - tl.c(np.array(5.6)))
one(tail[-1], gold(ball(.040, 22, 14).move(*(tip - td * .005))))
fl = [(-.3, 0), (.3, 0), (.42, .35), (1.05, .30), (1.32, .80), (1.02, 1.22), (.52, .98), (.36, 1.35), (0, 2.25), (-.36, 1.35), (-.52, .98), (-1.02, 1.22), (-1.32, .80), (-1.05, .30), (-.42, .35)]
tf = V(.75, .3, .6)
one(tail[-1], gold(extrude([(x * .078, z * .10) for x, z in fl], .034, .009, res=3, sharp=60).aim(tip + td * .01, td, tf)))
for sg in (1, -1):
    one(tail[-1], glass(plate([(0, .06), (.028, .105), (0, .185), (-.028, .105)], .02, .010, 3, res=3).move(0, -.012, 0).aim(tip + td * .01, td, tf * sg), 'ruby'))

# ================================================================ wings: a rose window in ten petals
R, HALF = .72, math.radians(18)
TN = math.tan(HALF)


def came(o, ins):
    """Pull a convex outline in by the width of the lead."""
    o = np.asarray(o, float)
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    n = len(o)
    e = np.roll(o, -1, 0) - o
    nn = np.stack([-e[:, 1], e[:, 0]], 1) / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-12)
    out = []
    for i in range(n):
        n0, n1 = nn[i - 1], nn[i]
        b = n0 + n1
        out.append(o[i] + b * ins / max(b @ n1, .8))
    return np.array(out)


def pane(o, name, ins=.0075, th=.024):
    """One piece of glass, domed on both sides so that the wing looks the same from below."""
    o = rounded(came(o, ins), .007, .06)[::2]
    c, n = o.mean(0), len(o)
    rows = [(1.0, 0), (.93, .012), (.55, .012 + th * .3)]
    v = [np.column_stack([c[0] + (o[:, 0] - c[0]) * q, np.full(n, -h), c[1] + (o[:, 1] - c[1]) * q]) for q, h in rows]
    k = len(rows)
    v += [np.array([[c[0], -.012 - th * .36, c[1]]])]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
    f += [((k - 1) * n + j, (k - 1) * n + (j + 1) % n, k * n) for j in range(n)]
    a = Geo(np.vstack(v), f, sharp=180)
    b = a.copy()
    b.v[:, 1] *= -1
    b.f = [q[::-1] for q in b.f]
    g = a + b
    lo, hi = GLASS[name]
    d = np.linalg.norm((g.v - V(c[0], 0, c[1])) * (1.6, 0, 1), axis=1)
    return g.use('glow:' + hi).paint(lo).tint(hi, smoothstep(-d / d.max(), -.9, -.1))


SPRING = .56 * R                       # where the pointed arch springs
wide = lambda z: z * TN
_k = ((R - SPRING) ** 2 - wide(SPRING) ** 2) / (2 * wide(SPRING))
ARCH = [(math.cos(t) * (wide(SPRING) + _k) - _k, SPRING + math.sin(t) * (wide(SPRING) + _k))
        for t in np.linspace(0, math.acos(_k / (wide(SPRING) + _k)), 9)]   # right half, from the spring to the point
Z0, Z1, Z2 = .115, .225, .345


def lights(i):
    """The panes of petal i: (outline, colour), x across and z out from the hub."""
    big, small = (('amber', 'honey') if i % 2 == 0 else ('honey', 'amber'))   # warm panes lead
    spark = 'ruby' if i % 2 == 0 else 'cobalt'                              # one jewel in each petal
    w, out = wide, []
    out.append(([(-w(Z0), Z0), (w(Z0), Z0), (w(Z1), Z1), (0, Z1 + .03), (-w(Z1), Z1)], big))
    for s in (1, -1):
        out.append(([(0, Z1 + .03), (s * w(Z1), Z1), (s * w(Z2), Z2), (0, Z2 + .035)], small))
    td = [(0, Z2 + .055), (.030, Z2 + .13), (.036, Z2 + .20), (.022, R - .115), (0, R - .052)]  # a flame of amber in the lancet
    for s in (1, -1):
        side_ = [(s * x, z) for x, z in ARCH if z < R - .09]
        out.append(([(0, Z2 + .035), (s * w(Z2), Z2)] + side_ + [(s * .012, R - .05)] + [(s * x, z) for x, z in td[::-1][1:-1]], big))
    out.append((td + [(-x, z) for x, z in td[1:-1][::-1]], spark))
    return out


def petal(i):
    """Local frame: x across, z along the petal from the hub, y through the glass."""
    w = wide
    arch, back = ARCH, [(-x, z) for x, z in ARCH[::-1]][1:]
    parts = [lead(extrude([(w(.06), .06)] + arch + back + [(-w(.06), .06)], .016, 0))]
    for o, c in lights(i):
        parts.append(pane(o, c, .004 if c in ('ruby', 'cobalt') else .0075))
    # stone tracery round the edge, and slim ribs along the rays
    tr = [(x, 0, z) for x, z in arch + back]
    parts.append(gold(tube(tr, [(.018, .021)] * len(tr), 8, 2, up=(0, 1, 0))))
    for s in (1, -1):
        parts.append(gold(tube([(s * w(Z0) * .97, 0, Z0), (s * w(SPRING) * .985, 0, SPRING)], [(.010, .017), (.017, .021)], 8, 3)))
    cap = lathe([(0, 0), (.026, .004), (.031, .022), (.018, .042), (.012, .052), (.017, .066), (.010, .088), (0, .125)], 14, 2, sharp=60).move(0, 0, R - .026)
    parts.append(gold(cap))
    return parts


for i, a in enumerate(FAN):
    d = WU * math.cos(math.radians(a)) + WO * math.sin(math.radians(a))
    for g in petal(i):
        # colours were made in the flat; now set the petal in its place in the wing
        g.aim(HUB, d, WN)
        pair(f'petal{i}.L', g)
# hub: a half boss of gold with an amber light
pair('pan.L', gold(lathe([(0, -.034), (.085, -.034), (.100, -.022), (.100, .022), (.085, .034), (.066, .040), (0, .040)], 40, sharp=50).aim(HUB, WN)),
     glass(ball((.058, .058, .030), 28, 14).move(0, 0, .036).aim(HUB, WN), 'amber'))
# the arm that carries the wing
st1 = Skin([0, .5, 1], [W0 - (.02, .04, .03), (W0 + W1) / 2 + (.01, 0, -.012), W1], [(.062, .062), (.050, .050), (.044, .044)], up=(0, 0, 1))
st2 = Skin([0, .5, 1], [W1, (W1 + HUB) / 2 + (.012, .01, 0), HUB], [(.044, .044), (.036, .036), (.034, .034)], up=(0, 1, 0))
pair('strut1.L', lime(st1.frame(22, 14)))
pair('strut2.L', lime(st2.frame(22, 14)), gold(ball(.054, 24, 16).move(*W1)))

# ================================================================ stance
PETALS = [f'petal{i}.{q}' for i in range(5) for q in 'LR']
st = {f'petal{i}.{q}': dict(scale=SIZE[i]) for i in range(5) for q in 'LR'}
m.stance({'head': (3, 6, -6), 'neck': (0, 0, 0), 'hips': dict(loc=(0, 0, 0)), **st})
LEGS = {'hand.L': ('arm1.L', 'arm2.L', 'hand.L'), 'hand.R': ('arm1.R', 'arm2.R', 'hand.R'),
        'foot.L': ('leg1.L', 'leg2.L', 'foot.L'), 'foot.R': ('leg1.R', 'leg2.R', 'foot.R')}
for k_, b in LEGS.items():
    m.ik(k_, b)
for q, sg in (('L', 1), ('R', -1)):
    m.ik('wing.' + q, (f'strut1.{q}', f'strut2.{q}', f'grip.{q}'), follow=f'pan.{q}', at=tuple(HUB * (sg, 1, 1)))


def mat3(rot):
    return np.array(Euler([math.radians(a) for a in rot], 'XYZ').to_matrix())


def eul(R_):
    return tuple(math.degrees(a) for a in Matrix(R_).to_euler('XYZ'))


def world(pose, b):
    """Where a bone's rest space goes in a pose: (rotation, shift), so that x -> rotation @ x + shift."""
    h, _, par = m.bones[b]
    k = pose.get(b, {})
    k = k if isinstance(k, dict) else {'rot': k}
    st_ = m._stance.get(b, {})
    A = mat3(k.get('rot', (0, 0, 0))) @ mat3(st_.get('rot', (0, 0, 0)))
    t = h + V(*k.get('loc', (0, 0, 0))) + V(*st_.get('loc', (0, 0, 0))) - A @ h
    if par is None:
        return A, t
    P, q = world(pose, par)
    return P @ A, P @ t + q


FRAME = np.stack([np.cross(unit(WU * math.cos(math.radians(-8)) + WO * math.sin(math.radians(-8))), WN), WN,
                  unit(WU * math.cos(math.radians(-8)) + WO * math.sin(math.radians(-8)))], 1)


def wing(pose, hub, out, up, scale=None, sides='LR'):
    """Key the left wing (and its twin) so that the hub is at `hub`, the straight edge points along `up`, the fan opens
    towards `out`. All in the world, whatever the body does."""
    keys = {}
    up = unit(up)
    out = unit(V(*out) - up * (V(*out) @ up))
    for q in sides:
        f = V(1, 1, 1) if q == 'L' else V(-1, 1, 1)
        A = np.stack([out, np.cross(out, up), up], 1) @ FRAME.T
        if q == 'R':
            A = np.diag(f) @ A @ np.diag(f)
        h = HUB * f
        P, t = world(pose, 'chest')
        L_ = P.T @ A
        keys['pan.' + q] = dict(rot=eul(L_), loc=tuple(P.T @ (V(*hub) * f - t) - h))
        if scale is not None:
            for i in range(5):
                keys[f'petal{i}.{q}'] = dict(scale=scale[i] if not np.isscalar(scale) else scale)
    return {**pose, **keys}


def fold(k, sc=.9):
    """Close the fan: every petal turns towards the middle one, each on its own level."""
    keys = {}
    for q, sg in (('L', 1), ('R', -1)):
        ax = Vector(WN * (sg, 1, 1))
        for i in range(5):
            keys[f'petal{i}.{q}'] = dict(rot=eul(np.array(Quaternion(ax, math.radians(36 * (i - 2) * k * sg)).to_matrix())),
                                         loc=tuple(WN * (sg, 1, 1) * (i - 2) * .03 * k), scale=SIZE[i] * (1 - k) + sc * k)
    return keys


OPEN = {f'petal{i}.{q}': dict(rot=(0, 0, 0), loc=(0, 0, 0), scale=SIZE[i]) for i in range(5) for q in 'LR'}

# ================================================================ effects
PALE = '#fff6d8'
TINT = dict(ruby='#e40a20', cobalt='#0c46ee', amber='#e86400', honey='#fbb010')
LIT = {TINT['ruby']: '#ff5c4c', TINT['cobalt']: '#4aa2ff', TINT['amber']: '#ffb84e', TINT['honey']: '#ffe894'}


def fxgeo(v, f, col, al):
    c = np.ones((len(v), 4))
    c[:, :3] = rgb(col) if isinstance(col, str) else np.array([rgb(q) for q in col])
    c[:, 3] = al
    return Geo(v, f, c, mat='fx')


def light_pane(o, col, a0, a1, ins=.007):
    """A flat pane of coloured light in the XZ plane, brighter at the rim."""
    o = came(o, ins)
    n, c = len(o), o.mean(0)
    k = V(c[0], 0, c[1])
    P = np.column_stack([o[:, 0], 0 * o[:, 0], o[:, 1]])
    v = np.vstack([P, k + (P - k) * .86, k + (P - k) * .3])
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in (0, 1) for i in range(n)] + [tuple(2 * n + i for i in range(n))]
    return fxgeo(v, f, [col] * n + [col] * n + [LIT[col]] * n if a1 > .78 else col, [a0] * n + [a0] * n + [a1] * n)


def rose(scale, a0=.95, a1=.75, only=None, ins=.007):
    """A whole rose window of light in the XZ plane."""
    out = None
    for i in range(10):
        for j, (o, c) in enumerate(lights(i)):
            if only and j not in only:
                continue
            g = light_pane(o, TINT[c], a0, a1, ins).rot(0, 18 + 36 * i, 0)
            out = g if out is None else out + g
    return out.scale(scale, 1, scale)


def hoop(r0, r1, col, al, n=60, edge=True):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    d = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    v = np.vstack([d * r0, d * (r0 * .5 + r1 * .5), d * r1])
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in (0, 1) for i in range(n)]
    return fxgeo(v, f, [col] * n + [LIT[col]] * n + [col] * n, [al] * 3 * n)


def ray(R0, R1, w, col, al):
    """A pointed beam along +Z that ends in nothing."""
    v = [(-w * .3, 0, R0), (0, 0, R0), (w * .3, 0, R0), (-w, 0, R0 + (R1 - R0) * .45), (0, 0, R0 + (R1 - R0) * .45), (w, 0, R0 + (R1 - R0) * .45), (0, 0, R1)]
    f = [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 6), (4, 5, 6)]
    return fxgeo(v, f, [col, LIT[col], col, col, LIT[col], col, col], [al, al, al, al * .9, al, al * .9, .0])


def crown_(n, R0, R1, w, al, cols=('ruby', 'cobalt'), off=0):
    out = None
    for i in range(n):
        g = ray(R0, R1 * (1 if i % 2 == 0 else .82), w, TINT[cols[i % len(cols)]], al).rot(0, 360 * (i + off) / n, 0)
        out = g if out is None else out + g
    return out


FLAT = lambda g, c, z=0: g.rot(-90, 0, 0).move(c[0], c[1], c[2] + z)     # lay a window on the ground
# --- defend: the window that the two wings make, and the light it throws
T_ = math.radians(2)   # upright: both cameras must see its face
RUP, RN = V(0, math.sin(T_), math.cos(T_)), V(0, -math.cos(T_), math.sin(T_))
RC = V(0, -.72, .86)
FC = RC + RN * .10
for n in ('fx_rose', 'fx_halo', 'fx_flash'):
    m.bone(n, FC, FC + RUP * .3, 'root')
stand = lambda g, d=0.: g.aim(FC + RN * d, RUP, RN)
m.add(stand(rose(1.38, .95, .80, only=(3, 4, 5), ins=.010).rot(0, 18, 0), -.10), 'fx_rose')   # a second row of petals behind the glass
m.add(stand(hoop(.99, 1.05, TINT['amber'], .95), -.19), 'fx_halo')
for i in range(17):                                # rays of light, long and short, all above the ground
    a = -128 + 16 * i
    m.add(stand(ray(1.09, 1.58 if i % 2 == 0 else 1.36, .075, TINT[('amber', 'ruby', 'amber', 'cobalt')[i % 4]], .95).rot(0, a, 0), -.19), 'fx_halo')
m.add(stand(hoop(.66, .74, TINT['amber'], .95), .05), 'fx_flash')
m.add(stand(crown_(10, .14, .92, .055, .95, ('amber',)), .06), 'fx_flash')
GL = V(0, -2.15, .03)
m.bone('fx_glow', GL, GL + V(0, 0, .2), 'root')
m.add(FLAT(rose(1.55, .62, .40, ins=.010), GL), 'fx_glow')

# --- attack: a comet of coloured light, then the window it stamps on the ground
CC = V(0, 0, .62)                      # the middle of the curled imp
m.bone('fx_comet', CC, CC + V(0, 0, .3), 'root')
m.bone('fx_tail', CC, CC + V(0, 0, .3), 'root')


def sail(a, r0, ln, w, col, al, twist=70):
    """A band of light that starts round the stone and trails behind it, towards +Z."""
    n, v, c, aa = 16, [], [], []
    for i, t in enumerate(np.linspace(0, 1, n)):
        q = math.radians(a + twist * t)
        r = r0 * math.sin(math.pi * min(.18 + .62 * t, 1)) ** .8 * (1 - .55 * t) + .03
        z = -.75 + ln * t
        ww = w * math.sin(math.pi * (t * .93 + .05)) ** .7 * (1 - .4 * t)
        d, e = V(math.cos(q), math.sin(q), 0), V(-math.sin(q), math.cos(q), 0)
        for k, x in enumerate((-1, 0, 1)):
            v.append(d * r + e * ww * x + (0, 0, z))
            c.append(LIT[col] if k == 1 and t < .55 else col)
            aa.append(al * (1 if t < .75 else (1 - t) / .25))
    f = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in (0, 1)]
    return fxgeo(v, f, c, aa)


for i in range(9):
    nm = ('amber', 'honey', 'ruby')[i % 3]
    m.add(sail(40 * i, .86, 2.9 if i % 3 != 1 else 2.3, .20, TINT[nm], .92).move(*CC), 'fx_comet')
for i in range(6):
    m.add(sail(60 * i + 25, .62, 3.5, .13, TINT[('honey', 'amber', 'cobalt')[i % 3]], .85, 110).move(*CC), 'fx_tail')

IM = V(0, -2.95, .035)
for n in ('fx_stamp', 'fx_ring', 'fx_burst'):
    m.bone(n, IM, IM + V(0, 0, .3), 'root')
m.add(FLAT(rose(2.45, .95, .70, ins=.011), IM), 'fx_stamp')
m.add(FLAT(hoop(1.80, 1.92, TINT['honey'], .95), IM, .01), 'fx_stamp')
m.add(FLAT(crown_(20, 1.95, 2.55, .11, .95, ('honey', 'amber', 'honey', 'ruby')), IM, .012), 'fx_ring')
for k in range(2):   # tall pointed flames of glass light, standing like a crown round the blow
    for i in range(10):
        a = 36 * i + 18 * k
        g = ray(0, (1.55, 1.05)[k], .17, TINT[('amber', 'ruby', 'amber', 'honey', 'cobalt')[i % 5] if k == 0 else 'honey'], .95).rot((-32, -48)[k], 0, 0).move(0, .0, 0)
        g.v += V(0, (.95, 1.15)[k], .0)
        m.add(g.rot(0, 0, a).move(*IM), 'fx_burst')
shards = []
for i in range(12):
    a = math.radians(30 * i + 11)
    n = f'fx_shard{i}'
    o = IM + V(math.cos(a) * .6, math.sin(a) * .6, .35)
    m.bone(n, o, o + V(0, 0, .1), 'root')
    nm = ('amber', 'honey', 'ruby', 'honey', 'amber', 'cobalt')[i % 6]
    big = 1 + .35 * (i % 2)
    g = light_pane([(-.09, 0), (0, -.15), (.09, 0), (0, .20)], TINT[nm], .95, .8, .004)
    g = g + g.copy().rot(0, 0, 90)
    m.add(g.scale(big).rot(50, 30 * i, 0).move(*o), n)
    shards.append((n, V(math.cos(a) * 1.15, math.sin(a) * 1.15, .95 + .35 * (i % 2)) * (1 + .15 * (i % 3))))


def clip(name, length, keys, inside, fx=(), **kw):
    """m.clip, with every free effect parked inside the body while it is off, so that not even a speck of it shows."""
    keys = {f: dict(q) for f, q in keys.items()}
    for n, (h, _, parent) in m.bones.items():
        if not n.startswith('fx') or parent != 'root':
            continue
        mine = [e for e in fx if e['bone'] == n]
        own = sorted(f for f in keys if n in keys[f] and not isinstance(keys[f][n], tuple))
        for e in mine if own else ():  # on its own beats an effect stays on the path that is keyed for it
            for f in (e['start'], e['peak'], e.get('hold', e['peak']), e['end']):
                if n not in keys.get(f, {}):
                    keys.setdefault(f, {})[n] = {w: tuple(float(np.interp(f, own, [keys[o][n].get(w, (0, 0, 0))[j] for o in own])) for j in range(3)) for w in ('loc', 'rot')}
        fr = {0, length}
        for e in mine:
            fr |= {max(e['start'] - 1, 0), min(e['end'] + 1, length)}
        for f in fr:
            keys.setdefault(f, {})[n] = dict(loc=tuple(V(*inside(f)) - h))
        for f, k in keys.items():   # a key that only moves an effect must not hide it
            if n in k and 'scale' not in k[n] and mine:
                k[n]['scale'] = max(max(float(np.interp(f, [e['start'], e['peak'], e.get('hold', e['peak']) + 1e-3, e['end']], [0, 1, 1, 0])) * e.get('scale', 1) for e in mine), 1e-6)
    m.clip(name, length, keys, fx=fx, **kw)


# ================================================================ idle: a curious cat on a ledge
sway = [dict(bones=tail[1:], axis='z', amp=6, cycles=1, lag=.13)]
flex = lambda z: {'pan.L': dict(rot=eul(np.array(Quaternion(Vector((0, 1, 0)), math.radians(-z)).to_matrix()))),
                  'pan.R': dict(rot=eul(np.array(Quaternion(Vector((0, 1, 0)), math.radians(z)).to_matrix())))}
clip('idle', 80, {
    18: {'head': (0, -8, 10), 'neck': (0, 0, 4)},
    26: {**both('ear', 0, 0, 0)}, 30: {**both('ear', -4, 10, 10)}, 34: {**both('ear', 0, 0, 0)},
    40: {'hips': dict(loc=(0, .01, -.025)), 'chest': (2.5, 0, 0), 'head': (2, -8, 8), **flex(7)},
    50: {'ear.L': (0, 0, 0)}, 54: {'ear.L': (-4, 14, 12)}, 58: {'ear.L': (0, 0, 0)},
    62: {'head': (-2, 5, -8), 'neck': (0, 0, -4)},
}, lambda f: (0, 0, .6), wave=sway, loop=True)


# ================================================================ attack: leap, fold, fall as a stone
def at(center, rot, **kw):
    """Hips so that the middle of the body stands at `center` (its rest place is CC) after turning by rot."""
    h = m.bones['hips'][0]
    A = mat3(rot)
    return {'hips': dict(rot=rot, loc=tuple(V(*center) - h - A @ (CC - h))), **kw}


curl = {'spine': (10, 0, 0), 'chest': (16, 0, 0), 'neck': (22, 0, 0), 'head': (26, 0, 0), **both('ear', 10, 40, 40),
        **both('arm1', -42, 0, 0), **both('arm2', -52, 0, 0), **both('hand', 40, 0, 0),
        **both('leg1', -28, 0, 0), **both('leg2', 22, 0, 0), **both('foot', 10, 0, 0)}
stretch = {'spine': (-6, 0, 0), 'chest': (-10, 0, 0), 'neck': (0, 0, 0), 'head': (-10, 0, 0), **both('ear', 0, 14, 24),
           **both('arm1', -30, 0, 0), **both('arm2', -10, 0, 0), **both('hand', 30, 0, 0),
           **both('leg1', 62, 0, 0), **both('leg2', -50, 0, 0), **both('foot', 40, 0, 0)}
zero = {b: (0, 0, 0) for b in ('spine', 'chest', 'neck', 'head', 'ear.L', 'ear.R', 'arm1.L', 'arm1.R', 'arm2.L', 'arm2.R', 'hand.L', 'hand.R',
                               'leg1.L', 'leg1.R', 'leg2.L', 'leg2.R', 'foot.L', 'foot.R')}
tl_ = lambda *a: {b: (x, 0, 0) for b, x in zip(tail, a)}
crouch = {**zero, 'spine': (4, 0, 0), 'chest': (8, 0, 0), 'neck': (-6, 0, 0), 'head': (-12, 0, 0), **both('ear', 0, 16, 22)}
FALL = V(0, -2.95, .52)


def rest_wing(pose, lift, back=0.0, hub=(0, 0, 0), sc=None):
    """The wings as they stand, raised (lift > 0) or beaten down, relative to the body."""
    k = {}
    for q, sg in (('L', 1), ('R', -1)):
        A = np.array(Quaternion(Vector((1, 0, 0)), math.radians(back)).to_matrix()) @ np.array(Quaternion(Vector((0, 1, 0)), math.radians(-lift * sg)).to_matrix())
        k['pan.' + q] = dict(rot=eul(A), loc=tuple(V(*hub) * (sg, 1, 1)))
    return {**pose, **OPEN, **k}


wrap = lambda pose: {**rest_wing(pose, -62, 10, (-.10, .02, -.12)), **fold(.62, .95)}
keys = {
    0: {},
    9: rest_wing({**at(CC + (0, .16, -.13), (3, 0, 0)), **crouch, **tl_(10, 6, 4, 0, 0, 0)}, 26, 0),
    13: rest_wing({**at(CC + (0, .18, -.15), (4, 0, 0)), **crouch, **tl_(14, 8, 6, 0, 0, 0)}, 32, 0),
    17: rest_wing({**at(CC + (0, -.45, .95), (-34, 0, 0)), **stretch, **tl_(-20, -10, -6, 0, 0, 0)}, -38, 0),
    22: rest_wing({**at(CC + (0, -1.25, 1.95), (-6, 0, 0)), **curl, **tl_(10, 14, 16, 12, 10, 10)}, 8, 0),
    25: wrap({**at(CC + (0, -1.75, 2.15), (105, 0, 0)), **curl, **tl_(26, 22, 22, 18, 14, 14)}),
    28: wrap({**at(CC + (0, -2.25, 2.0), (215, 0, 0)), **curl, **tl_(30, 24, 22, 18, 14, 14)}),
    31: wrap({**at(CC + (0, -2.70, 1.15), (318, 0, 0)), **curl, **tl_(30, 24, 22, 18, 14, 14)}),
    33: rest_wing({**at(V(0, -2.95, .47), (360, 0, 0)), **crouch, 'chest': (14, 0, 0), 'head': (-10, 0, 0), **tl_(-10, -6, 0, 0, 0, 0)}, -30, 0),
    37: rest_wing({**at(V(0, -2.95, .44), (360, 0, 0)), **crouch, 'chest': (14, 0, 0), 'head': (-16, 0, 0), **tl_(16, 10, 6, 0, 0, 0)}, 24, 0),
    43: rest_wing({**at(V(0, -2.92, .49), (360, 0, 0)), **crouch, 'chest': (10, 0, 0), 'head': (-14, 0, 0), **tl_(8, 4, 0, 0, 0, 0)}, 14, 0),
    47: rest_wing({**at(V(0, -2.80, .48), (362, 0, 0)), **crouch, **tl_(10, 4, 0, 0, 0, 0)}, 34, 0),
    52: rest_wing({**at(CC + (0, -1.65, .95), (374, 0, 0)), **zero, 'head': (-8, 0, 0), **both('arm1', 22, 0, 0), **both('arm2', -30, 0, 0), **both('hand', 20, 0, 0),
                   **both('leg1', -20, 0, 0), **both('leg2', 16, 0, 0), **tl_(12, 6, 4, 0, 0, 0)}, -30, 0),
    58: rest_wing({**at(CC + (0, -.35, .55), (352, 0, 0)), **zero, **both('arm1', -14, 0, 0), **both('arm2', 0, 0, 0), **both('leg1', -14, 0, 0), **both('leg2', 8, 0, 0),
                   **tl_(-10, -4, 0, 0, 0, 0)}, 22, 0),
    63: rest_wing({**at(CC + (0, .04, -.10), (360, 0, 0)), **crouch, **tl_(8, 4, 0, 0, 0, 0)}, -10, 0),
    72: {'hips': dict(rot=(360, 0, 0)), **{b: (0, 0, 0) for b in zero}, **rest_wing({}, 0)},
}
del keys[0]
fly = {}
for k_ in LEGS:
    y = -2.95
    fly[k_] = {13: 1, 16: 0, 31: 0, 33: 1, 46: 1, 49: 0, 60: 0, 63: 1, 14: (0, 0, 0), 32: (0, y, 0), 46.5: (0, y, 0), 61: (0, 0, 0)}
    fly[k_] = {f: v for f, v in fly[k_].items() if f != 46.5} | {47: (0, y, 0), 50: (0, y * .8, .4)}
fx = [dict(bone='fx_comet', start=22, peak=26, hold=32, end=36), dict(bone='fx_tail', start=23, peak=27, hold=33, end=37),
      dict(bone='fx_stamp', start=32, peak=35, hold=44, end=52), dict(bone='fx_ring', start=32, peak=36, hold=37, end=42),
      dict(bone='fx_burst', start=32, peak=35, hold=36, end=42)]
way = [(25, V(0, -1.75, 2.77)), (28, V(0, -2.25, 2.62)), (31, V(0, -2.70, 1.77)), (33, FALL), (36, FALL + (0, 0, -.1))]
lean = {25: 62, 28: 40, 31: 26, 33: 20, 36: 18}
for f, c in way:
    for n, sp in (('fx_comet', 0), ('fx_tail', 0)):
        keys.setdefault(f, {})[n] = dict(loc=tuple(c - CC), rot=(-lean[f], 0, 0))
for f, a in ((32, -40), (36, 0), (52, 30)):
    keys.setdefault(f, {})['fx_stamp'] = dict(rot=(0, 0, a))
for i, (n, d) in enumerate(shards):
    for f, k_ in ((33, 0.), (37, .7), (42, .95), (48, .85)):
        keys.setdefault(f, {})[n] = dict(loc=tuple(d * V(k_ * 1.15, k_ * 1.15, k_ - (.55 if f == 48 else 0))), rot=(120 * k_, 60 * k_, 0))
    fx.append(dict(bone=n, start=32, peak=35, hold=41, end=48))
clip('attack', 72, keys, lambda f: (0, 0, .6) if f < 20 or f > 55 else (0, -2.95, .5) if f > 31 else (0, -1.3, 2.4), fx=fx, hit=33, ik=fly,
     wave=[dict(bones=tail[2:], axis='z', amp=8, cycles=2, lag=.12)])

# ================================================================ defend: two wings, one window
LOW = {'hips': dict(loc=(0, .16, -.07), rot=(2, 0, 0)), 'spine': (0, 0, 0), 'chest': (2, 0, 0), 'neck': (6, 0, 0), 'head': (10, -6, 6), **both('ear', -4, 26, 30)}
PUSH = {**LOW, 'hips': dict(loc=(0, .25, -.10), rot=(4, 0, 0)), 'head': (14, -6, 6), **both('ear', -4, 38, 36)}
idle_up = unit(WU * math.cos(math.radians(-8)) + WO * math.sin(math.radians(-8)))
half = wing(LOW, (.66, -.18, .98), (1, -.25, .25), (-.25, .35, .9), .95)
shut = wing(LOW, RC, (1, 0, 0), RUP, 1.06)
jolt = wing(PUSH, RC + (0, .10, -.01), (1, 0, 0), RUP, 1.06)
keys = {6: half, 11: shut, 25: shut, 28: jolt, 35: shut, 48: shut, 54: half,
        60: {**{b: (0, 0, 0) for b in ('spine', 'chest', 'neck', 'head', 'ear.L', 'ear.R')}, 'hips': dict(loc=(0, .02, -.02)), **rest_wing({}, 10)}}
keys = {f: dict(v) for f, v in keys.items()}
turn = lambda a: eul(np.array(Quaternion(Vector(RN), math.radians(a)).to_matrix()))
for f, a in ((9, -50), (15, 0), (28, 14), (48, 34), (55, 60)):
    keys.setdefault(f, {})['fx_rose'] = dict(rot=turn(a))
for f, a in ((11, -30), (17, 0), (47, 24), (54, 40)):
    keys.setdefault(f, {})['fx_glow'] = dict(rot=(0, 0, a))
fx = [dict(bone='fx_rose', start=9, peak=15, hold=48, end=55), dict(bone='fx_halo', start=11, peak=16, hold=47, end=53),
      dict(bone='fx_glow', start=11, peak=17, hold=47, end=54), dict(bone='fx_flash', start=25, peak=29, hold=30, end=35, scale=1.15)]
clip('defend', 66, keys, lambda f: (0, .1, .6), fx=fx, guard=(11, 48), wave=[dict(bones=tail[1:], axis='z', amp=6, cycles=1, lag=.13)])

# ================================================================ summon: a sealed window that lights up, bursts open, and the stone beneath it wakes
SUM = 58
SEAL = {'neck': (10, 0, 0), 'head': (24, 0, 0), **both('ear', 4, 40, 40)}       # frame 0 keeps chest and hips at rest: the feet take their places from it
BOW_ = {**SEAL, 'hips': dict(loc=(0, .14, -.08), rot=(3, 0, 0)), 'spine': (3, 0, 0), 'chest': (6, 0, 0)}
COILED = {**BOW_, 'hips': dict(loc=(0, .20, -.13), rot=(5, 0, 0)), 'chest': (9, 0, 0), 'head': (28, 0, 0)}
REAR = {'hips': dict(loc=(0, .10, .12), rot=(-20, 0, 0)), 'spine': (-7, 0, 0), 'chest': (-12, 0, 0), 'neck': (-8, 0, 0), 'head': (-16, 0, 0), **both('ear', 0, 0, 8), **tl_(-14, -8, -4, 0, 0, 0)}
STAMP = {'hips': dict(loc=(0, -.06, -.13), rot=(5, 0, 0)), 'spine': (4, 0, 0), 'chest': (9, 0, 0), 'neck': (-4, 0, 0), 'head': (-14, 0, 0), **both('ear', 0, 14, 22), **tl_(14, 8, 4, 0, 0, 0)}
keys = {0: wing(SEAL, RC, (1, 0, 0), RUP, 1.06), 5: wing(BOW_, RC, (1, 0, 0), RUP, 1.06), 16: wing(BOW_, RC, (1, 0, 0), RUP, 1.06),
        21: wing(COILED, RC + (0, .06, -.02), (1, 0, 0), RUP, 1.06), 25: wing(REAR, (.72, -.10, 1.16), (1, -.10, .35), (-.30, .25, .92), 1.18),
        30: rest_wing(REAR, 46, -6), 34: rest_wing({**REAR, 'head': (-12, 0, 0)}, 40, -4), 40: rest_wing(STAMP, -34, 4), 47: rest_wing({**STAMP, 'hips': dict(loc=(0, -.03, -.07), rot=(3, 0, 0))}, 16, 0),
        SUM: {**{b: (0, 0, 0) for b in zero}, **rest_wing({}, 0)}}
keys = {f: dict(v) for f, v in keys.items()}
keys[SUM].update({b: (0, 0, 6 * math.sin(-2 * math.pi * .13 * i)) for i, b in enumerate(tail[1:])})      # where the tail of idle begins
del keys[SUM]['foot.L'], keys[SUM]['foot.R'], keys[SUM]['hand.L'], keys[SUM]['hand.R']
for f, a in ((5, -70), (13, 0), (22, 26), (27, 60)):
    keys.setdefault(f, {})['fx_rose'] = dict(rot=turn(a))
    keys.setdefault(f, {})['fx_halo'] = dict(rot=(0, 0, 0))
for f, a in ((39, -50), (43, 0), (55, 28)):
    keys.setdefault(f, {})['fx_stamp'] = dict(loc=tuple(-IM + (0, 0, .035)), rot=(0, 0, a))
    keys.setdefault(f, {})['fx_ring'] = dict(loc=tuple(-IM + (0, 0, .035)))
fx = [dict(bone='fx_rose', start=5, peak=14, hold=22, end=27), dict(bone='fx_halo', start=12, peak=20, hold=23, end=28), dict(bone='fx_flash', start=20, peak=24, hold=25, end=30, scale=1.3),
      dict(bone='fx_stamp', start=39, peak=43, hold=48, end=55, scale=.72), dict(bone='fx_ring', start=39, peak=43, hold=44, end=49, scale=.75)]
for i, (n, d) in enumerate(shards):                       # splinters of light where the seal breaks
    a = 2 * math.pi * i / 12
    out_ = V(math.cos(a), 0, math.sin(a))
    for f, k_ in ((23, .35), (28, 1.0), (35, 1.35)):
        keys.setdefault(f, {})[n] = dict(loc=tuple(FC + out_ * k_ * (1 + .15 * (i % 3)) + RN * k_ * .7 - m.bones[n][0]), rot=(100 * k_, 70 * k_, 0))
    fx.append(dict(bone=n, start=23, peak=26, hold=29, end=35))
clip('summon', SUM, keys, lambda f: (0, .1, .6), fx=fx, ik={k_: {27: (0, 0, 0), 31: (0, 0, 0), **({24: (0, 0, 0), 30: (0, -.06, .30), 35: (0, -.06, .26), 40: (0, 0, 0)} if k_.startswith('hand') else {})} for k_ in LEGS})

# ================================================================ a clean unwrap
class _Via:
    """Stands in for a module and replaces a few of its names."""

    def __init__(s, real, **own):
        s.__dict__.update(own, _real=real)

    def __getattr__(s, n):
        return getattr(s._real, n)


def unwrap(**kw):
    """The kit projects the fused body in one go, and an arm in front of the belly lands on the belly's own texture.
    Here every limb is projected by itself, then all the pieces are packed together."""
    import bmesh
    bm = bmesh.from_edit_mesh(bpy.context.edit_object.data)
    c = np.array([f.calc_center_median() for f in bm.faces])
    side = np.where(c[:, 0] > 0, 1, -1)
    q = np.abs(c * V(1, 0, 0)) + c * V(0, 1, 1)

    def near(a, b):
        t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        return np.linalg.norm(q - a - t[:, None] * (b - a), axis=1)
    d = np.stack([near(V(*a), V(*b)) for a, b in ((SH, EL), (EL, WR), (V(.25, .16, .43), KN), (KN, AN))], 1)
    region = np.where(d.min(1) < .125, (d.argmin(1) + 1) * side, 0)
    for r in np.unique(region):
        for f, k in zip(bm.faces, region == r):
            f.select_set(bool(k))
        bmesh.update_edit_mesh(bpy.context.edit_object.data)
        bpy.ops.uv.smart_project(**kw)
        bm = bmesh.from_edit_mesh(bpy.context.edit_object.data)
        bm.faces.ensure_lookup_table()
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method='ADD', margin=1 / 2048)


forge.bpy = _Via(bpy, ops=_Via(bpy.ops, uv=_Via(bpy.ops.uv, smart_project=unwrap)))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=41, yaw=30, pitch=14, zoom=1.12, shift=(0, -.03)))
