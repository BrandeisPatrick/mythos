"""Apix, Hive Courier: a round robot hornet with one big lens eye, hologram fan wings and a launcher for a stinger.

The panel kit (Skin, shell, strip) is the one from voltlynx: a smooth swept surface that panels and lines are laid on.
The wings are see-through, so they hang on fx bones that every clip keeps switched on (see `clip`).
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

m = Monster('apix', 'Apix, Hive Courier', deck='Tech', attribute='WIND', type='Machine', level=3,
            atk=1700, defense=1400, accent='#4dffc3', range='ranged',
            lore='It has carried nine thousand messages between the towers and has opened none of them. '
                 'Those who tried to read one over its shoulder received three replies, all of them sharp.')

V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)

SATIN, SATIN2 = '#24272e', '#0f1115'  # the Tech deck has no hue: a black machine, colour only in its light
GRAPH, GRAPH2 = '#5d636e', '#22252b'
FRAME, FRAME2 = '#23262d', '#474d58'
IVORY, ASH = '#f2f4f7', '#aab0ba'
MINT, HOT = '#35ffbe', '#e6fff6'
GLOW = 'glow:#35ffbe'


_plain_bake = forge._bake_material


def _clean_bake(*a):
    """The bake's own crease shading streaks on wide, gently curved shells; the shading per vertex is enough here."""
    out = _plain_bake(*a)
    for n in out[0].node_tree.nodes:
        if n.type == 'AMBIENT_OCCLUSION':
            n.inputs['Distance'].default_value = .001
    return out


forge._bake_material = _clean_bake


# ================================================================ kit: skins and what is laid on them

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
        return rubber(_close(rings))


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


def round_hex(turn=0, r=.28, n=36):
    """A hexagon of radius 1 with round corners, as n points (cos, sin)."""
    a = np.radians(60 * np.arange(6) + turn)
    p = rounded(np.stack([np.cos(a), np.sin(a)], 1), r, .05)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1))])
    q = np.linspace(0, d[-1], n, endpoint=False)
    return np.stack([np.interp(q, d, np.append(p[:, j], p[0, j])) for j in (0, 1)], 1)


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


def band(S, v0, v1, t0, t1, seg=48, n=8, roll=.014):
    """A closed ring of armour round a skin, with rolled lips; t0, t1: how far it stands off in front and behind."""
    a = np.linspace(0, 360, seg, endpoint=False)
    rows = [(v0, -.01), (v0, t0 * .5), (v0 + (v1 - v0) * .03, t0)]
    rows += [(v0 + (v1 - v0) * q, t0 + (t1 - t0) * q + .012 * math.sin(math.pi * q)) for q in np.linspace(.12, .9, n)]
    rows += [(v1 - (v1 - v0) * .03, t1), (v1, t1 - roll * .6), (v1, t1 - roll * 1.8), (v1 - (v1 - v0) * .08, -.01)]
    return _close([S.at(a, np.full(seg, v), np.full(seg, h)) for v, h in rows], caps=False)


def plate(S, ctl, t=.045, edge=.05, inner=8, centre=None, bulge=0.0, step=.055, base=-.02):
    """A big shell with a flowing outline (closed curve through ctl) and a full quarter-round rim."""
    k = np.array([S.ku, S.kv])
    q = np.asarray(ctl, float) * k
    n = len(q)
    o = []
    for i in range(n):
        a, b, c, d = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
        for w in np.linspace(0, 1, 12, endpoint=False):
            o.append(.5 * (2 * b + (c - a) * w + (2 * a - 5 * b + 4 * c - d) * w * w + (3 * b - a - 3 * c + d) * w ** 3))
    o = np.array(o)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([o, o[:1]]), axis=0), axis=1))])
    n = max(24, int(L[-1] / step))
    x = np.linspace(0, L[-1], n, endpoint=False)
    o = np.stack([np.interp(x, L, np.append(o[:, j], o[0, j])) for j in (0, 1)], 1)
    c = o.mean(0) if centre is None else np.asarray(centre, float) * k
    d = np.linalg.norm(o - c, axis=1, keepdims=True)
    rows = [(0, base)] + [(edge * (1 - math.cos(a)), t * (.12 + .88 * math.sin(a))) for a in np.radians((0, 22, 45, 68, 90))]
    P = []
    for ins, h in rows:
        z = c + (o - c) * np.maximum(1 - ins / d, .1)
        P.append(S.at(z[:, 0] / k[0], z[:, 1] / k[1], np.full(n, h)))
    for w in np.linspace(1, 0, inner + 1)[1:-1]:
        z = c + (o - c) * np.maximum(1 - edge / d, .1) * w
        P.append(S.at(z[:, 0] / k[0], z[:, 1] / k[1], np.full(n, t + bulge * (1 - w * w))))
    mid = S.at(c[0] / k[0], c[1] / k[1], t + bulge)
    v = np.vstack(P + [mid[None]])
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
    f += [((len(P) - 1) * n + j, (len(P) - 1) * n + (j + 1) % n, len(v) - 1) for j in range(n)]
    g = Geo(v, f, sharp=180)
    if np.cross(v[f[-1][1]] - v[f[-1][0]], mid - v[f[-1][0]]) @ (mid - S.at(c[0] / k[0], c[1] / k[1], -.05)) < 0:
        g.f = [z[::-1] for z in g.f]
    th = np.unwrap(np.arctan2(*(o - c).T[::-1]))
    th, rd = (th, d[:, 0]) if th[-1] > th[0] else (th[::-1], d[::-1, 0])
    th, rd = np.concatenate([th - 2 * math.pi, th, th + 2 * math.pi]), np.tile(rd, 3)

    def top(u, v):
        """How high the plate stands over its skin at (u, v)."""
        z = np.stack(np.broadcast_arrays(np.asarray(u, float) * k[0], np.asarray(v, float) * k[1]), -1) - c
        w = np.linalg.norm(z, axis=-1) / (np.interp(np.arctan2(z[..., 1], z[..., 0]), th, rd) - edge)
        return t + bulge * (1 - np.minimum(w, 1) ** 2)
    TOP[id(S)] = top
    return g


TOP = {}                                                               # the last plate laid on each skin


def line(S, path, w=.014, h=.0022, col='#9aa1ac'):
    """A fine seam along [(u, v), ...] on the plate last laid on this skin: engraved grey, or with h a raised line."""
    p = spline(path, 8)
    k = np.array([S.ku, S.kv]); q = p * k
    T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
    n = len(q); ww = w * np.minimum(1, .15 + 6 * np.minimum(np.linspace(0, 1, n), np.linspace(1, 0, n)))[:, None]
    rows = []
    for a, hh in ((-.5, -.005), (-.36, h * .75), (0, h), (.36, h * .75), (.5, -.005)):
        z = q + N * ww * a
        u, v = z[:, 0] / k[0], z[:, 1] / k[1]
        rows.append(S.at(u, v, TOP[id(S)](u, v) + hh))
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(4) for j in range(n - 1)]
    g = Geo(np.vstack(rows), f, sharp=180)
    a, b, c = g.v[n], g.v[n + 1], g.v[2 * n]
    if np.cross(b - a, c - a) @ (S.at(p[0][0], p[0][1], .1) - S.at(p[0][0], p[0][1])) < 0:
        g.f = [z[::-1] for z in g.f]
    return g.use('skin').paint(col)


def bolt(S, u, v, R=.020):
    """A small round bolt that sits in a plate."""
    t = float(TOP[id(S)](u, v))
    a, b = S.at(u, v, t - .006), S.at(u, v, t + .05)
    return lathe([(0, .012), (R * .55, .0115), (R * .88, .008), (R, 0)], 18, 2, 180).aim(a, unit(b - a)).use('metal').paint('#a9b0ba')


# ---- finishes
def tone(g, mat, hi, lo, a=-.25, b=.9, k=.85):
    g.use(mat).surface('smooth', 1, .15)
    n = g.normals()
    return g.paint(hi).tint(lo, smoothstep(-n[:, 2], a, b) * k)


satin = lambda g: tone(g, 'gem', SATIN, SATIN2, -.45, .75, 1)
white = lambda g: tone(g, 'gem', IVORY, ASH, -.2, .9, .8)
steel = lambda g: tone(g, 'metal', '#a4aab5', '#4d535e', -.5, .8, 1)
graph = lambda g: tone(g, 'metal', GRAPH, GRAPH2, -.6, .7, 1)
gloss = lambda g: tone(g, 'gem', '#1a1c22', '#08090b', -.7, .4, 1)
rubber = lambda g: tone(g, 'skin', FRAME2, FRAME, -.9, .2, 1)
lit = lambda g: g.paint(MINT).use(GLOW)


def disc(c, axis, R, d, bev=.012, seg=32):
    b = min(d * .55, R * .28)
    rim = [(R - b + b * math.cos(a), d - b + b * math.sin(a)) for a in np.radians((0, 22, 45, 68, 90))]
    g = lathe([(0, 0), (R, 0)] + rim + [(R * .62, d - .003), (R * .54, d - .010), (0, d - .011)], seg, sharp=180)
    return g.aim(c, axis)


def pair(bone, *gs, **kw):
    for g in gs:
        m.add(g, bone, mirror=True, **kw)


def one(bone, *gs):
    for g in gs:
        m.add(g, bone)


def blade(base, tip, w, thick, face, bend=(0, 0, 0), side=(1, 0, 0), top=.35, root=.72):
    p, q, k = V(*base), V(*tip), V(*bend)
    return Skin([0, top, .68, 1], [p, p + (q - p) * top + k * .8, p + (q - p) * .68 + k, q],
                [(w * root, thick), (w, thick), (w * .74, thick * .8), (w * .16, thick * .3)], up=face, side=side)


hexa = lambda S, u, v, R, sq=0: [(u + R * math.cos(math.radians(60 * i + sq)) / S.ku, v + R * math.sin(math.radians(60 * i + sq)) / S.kv) for i in range(6)]

# ================================================================ skeleton (it hovers: no feet to plant)
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, 0, 1.12), (0, -.2, 1.12), 'root')
m.bone('head', (0, -.24, 1.13), (0, -.6, 1.15), 'body')
m.bone('lid', (0, -.62, 1.15), (0, -.8, 1.15), 'head')
m.bone('ant1.L', (.09, -.46, 1.37), (.20, -.62, 1.58), 'head')
m.bone('ant2.L', (.20, -.62, 1.58), (.32, -.84, 1.66), 'ant1.L')
AB = [(0, .24, 1.10), (0, .42, 1.09), (0, .62, 1.02), (0, .80, .89), (0, .93, .72), (0, .99, .56)]
abd = m.chain('abd', AB[:-1], 'body')
SD = unit((0, .22, -1))
m.bone('sting', AB[-1], V(*AB[-1]) + SD * .3, abd[-1])
WR = {'wing1': V(.17, -.06, 1.33), 'wing2': V(.17, .12, 1.32)}
WD = {'wing1': unit((1, .05, .42)), 'wing2': unit((.8, .75, .22))}
for n in WR:
    m.bone(n + '.L', WR[n], WR[n] + WD[n] * .3, 'body')
LEGS = []
for i, y in enumerate((-.15, .01, .16)):
    a, b, c = V(.13, y, .93), V(.335, y - .05 + .06 * i, .84), V(.235, y - .02 + .11 * i, .56)
    LEGS.append((a, b, c))
    m.bone(f'leg{i + 1}a.L', a, b, 'body')
    m.bone(f'leg{i + 1}b.L', b, c, f'leg{i + 1}a.L')
m.mirror_bones()

# ================================================================ thorax
TY = [-.30, -.20, -.06, .10, .22, .30]
tx = Skin(TY, [(0, y, z) for y, z in zip(TY, (1.13, 1.13, 1.12, 1.11, 1.10, 1.10))],
          [(.11, .11, .11), (.215, .205, .20), (.285, .265, .245), (.265, .25, .23), (.17, .165, .16), (.07, .07, .07)], pw=2.15)
one('body', rubber(tx.frame(44, 30)))
one('body', graph(plate(tx, [(180, -.18), (136, -.16), (128, -.02), (138, .12), (180, .15), (222, .12), (232, -.02), (224, -.16)], .024, .025, 5, (180, -.01), step=.028)))
one('body', satin(plate(tx, [(0, -.215), (60, -.21), (106, -.15), (118, -.02), (108, .12), (62, .19), (0, .215), (-62, .19), (-108, .12), (-118, -.02), (-106, -.15), (-60, -.21)], .036, .035, 10, (0, 0), .014, step=.030)))
for q in (1, -1):                                                      # one fine white border, one engraved line, a pair of bolts
    one('body', white(line(tx, [(q * 30, .172), (q * 62, .158), (q * 98, .098)], .012, .007)),
        line(tx, [(q * 44, -.17), (q * 56, -.03), (q * 48, .11)], .008, col='#4a505b'), bolt(tx, q * 84, -.05, .010), bolt(tx, q * 84, .0, .010))


def lens(S, u, v, R):
    """A round light set deep in a brushed ring, on the plate last laid on this skin."""
    t = float(TOP[id(S)](u, v))
    a, d = S.at(u, v, t), unit(S.at(u, v, t + .1) - S.at(u, v, t))
    return (steel(lathe([(R * .72, -.012), (R * .74, .004), (R * .82, .012), (R * .92, .012), (R, .005), (R * 1.03, -.012)], 40, 1, 180).aim(a, d)),
            gloss(lathe([(0, .004), (R * .40, .002), (R * .72, .001)], 36, 1, 180).aim(a, d)), lit(lathe([(R * .46, -.001), (R * .53, .008), (R * .60, -.001)], 36, 1, 180).aim(a, d)),
            lit(lathe([(0, .012), (R * .14, .010), (R * .24, -.001)], 20, 1, 180).aim(a, d)))


one('body', *lens(tx, 0, -.02, .115))
# the collar: one full, softly scalloped ring of white
a, b = np.linspace(0, 2 * np.pi, 96, endpoint=False), np.linspace(0, 2 * np.pi, 18, endpoint=False)
rows = []
for q in b:
    R = .205 + (.062 + .012 * np.abs(np.cos(a * 5.5 + np.pi / 2)) ** .7) * math.cos(q)
    rows.append(np.stack([np.sin(a) * R, np.full(96, -.245 + .070 * math.sin(q) + .22 * (.062 * math.cos(q))), 1.13 + np.cos(a) * R], 1))
f = [(i * 96 + j, i * 96 + (j + 1) % 96, ((i + 1) % 18) * 96 + (j + 1) % 96, ((i + 1) % 18) * 96 + j) for i in range(18) for j in range(96)]
one('body', white(outward(Geo(np.vstack(rows), f, sharp=180))))

# ================================================================ head: one great lens
HY = [-.24, -.34, -.48, -.60, -.70, -.76]
HC = 1.15
hd = Skin([0, .1, .24, .36, .46, .52], [(0, y, HC) for y in HY],
          [(.10, .10, .10), (.205, .20, .19), (.272, .262, .25), (.282, .270, .262), (.255, .245, .24), (.225, .218, .215)], pw=2.1)
one('head', rubber(hd.frame(48, 30)))
one('head', graph(plate(hd, [(180, .09), (138, .10), (122, .24), (124, .39), (140, .46), (180, .46), (220, .46), (236, .39), (238, .24), (222, .10)], .026, .025, 6, (180, .27), step=.030)))
one('head', satin(plate(hd, [(0, .035), (54, .045), (98, .10), (116, .24), (112, .37), (84, .44), (42, .452), (0, .452), (-42, .452), (-84, .44), (-112, .37), (-116, .24), (-98, .10), (-54, .045)], .034, .032, 11, (0, .25), .014, step=.030)))
one('head', lit(line(hd, [(0, .10), (0, .2), (0, .3), (0, .40)], .024, .005)))
for q in (1, -1):
    one('head', white(line(hd, [(q * 26, .108), (q * 56, .112), (q * 94, .170)], .012, .007)), line(hd, [(q * 22, .40), (q * 60, .39), (q * 98, .33)], .008, col='#4a505b'))
E0 = V(0, -.755, HC)
one('head', graph(ring(.232, .034, 64, 16).rot(90, 0, 0).move(*E0)), gloss(ring(.196, .020, 64, 12).rot(90, 0, 0).move(*(E0 - V(0, .024, 0)))))
dome = lambda R, d, y=0: Skin([0, .35, .62, .82, .95, 1], [E0 + V(0, y - d * math.sin(q), 0) for q in np.radians([0, 32, 54, 71, 84, 90])],
                              [(R * math.cos(q) + 1e-4,) * 2 for q in np.radians([0, 32, 54, 71, 84, 90])], up=(0, 0, 1))
L1 = dome(.192, .105, -.012)
one('head', tone(L1.frame(48, 26), 'gem', '#134b57', '#061c2a', -.8, .5, 1))


def annulus(S, v0, v1, h=.006, seg=48, n=5):
    a = np.linspace(0, 360, seg, endpoint=False)
    return _close([S.at(a, np.full(seg, v), np.full(seg, q)) for v, q in [(v0, -.004)] + [(v, h) for v in np.linspace(v0, v1, n)] + [(v1, -.004)]], caps=False)


one('head', lit(annulus(L1, .40, .50)), lit(ball((.074, .014, .074), 40, 24).move(0, E0[1] - .1105, HC)).tint(HOT, lambda v, n: smoothstep(-np.hypot(v[:, 0], v[:, 2] - HC), -.062, -.015)))
one('head', ball((.026, .010, .020), 14, 8).move(-.068, E0[1] - .098, HC + .080).paint('#ffffff').use('glow:#ffffff'))
L2 = dome(.214, .128, -.012)
one('lid', satin(shell(L2, [(-80, .06), (-84, .30), (-40, .44), (0, .50), (40, .44), (84, .30), (80, .06), (40, .02), (0, .01), (-40, .02)], .016, .03, centre=(0, .24), inner=5, step=.016)))
one('lid', gloss(strip(L2, [(a_, .515 - .205 * (abs(a_) / 80) ** 1.7) for a_ in range(-80, 81, 5)], .020, .022, step=.010)))
# mandibles and antennae
pair('head', graph(tube([(.075, -.70, .915), (.115, -.79, .865), (.090, -.875, .850), (.040, -.915, .862)], [.036, .034, .026, .010], 14, 6)))
pair('ant1.L', gloss(tube([(.085, -.45, 1.35), (.125, -.50, 1.47), (.20, -.62, 1.58)], [.026, .019, .017], 12, 6)),
     graph(ball(.028, 16, 10).move(.20, -.62, 1.58)))
pair('ant2.L', steel(blade((.20, -.62, 1.58), (.345, -.93, 1.655), .040, .017, (0, .1, 1), (.01, 0, .035)).frame(18, 16)))
one('ant2.L', lit(ball((.034, .042, .032), 18, 12).move(.343, -.925, 1.660)))
one('ant2.R', lit(ball((.034, .042, .032), 18, 12).move(-.343, -.925, 1.660)))

# ================================================================ abdomen: overlapping black bands, satin and gloss in turn, each with a pale lip
ab = Skin([0, .5, 1, 2, 3, 4, 5], [(0, .24, 1.10), (0, .32, 1.10), (0, .42, 1.09), (0, .62, 1.02), (0, .80, .89), (0, .93, .72), (0, .99, .56)],
          [(.07, .07), (.105, .105), (.20, .20), (.262, .258), (.238, .232), (.165, .16), (.085, .085)], up=(0, .25, 1),
          ribs=lambda v: .008 * math.cos(v * 2 * math.pi / .16) * float(v < .7))
m.add(rubber(ab.frame(36, 60)), bones=['body'] + abd, power=5)
BD = [.72, 1.80, 2.86, 3.90, 4.95]
AB_ = dict(bones=['body'] + abd, power=5)
for i in range(4):                                                     # four long bands that bend with the body, each with one white border
    v0, v1 = BD[i], BD[i + 1] + (.12 if i < 3 else 0)
    m.add(satin(band(ab, v0, v1, .010, .042 - .004 * i, n=9)), **AB_)
    if i < 3:
        m.add(white(band(ab, v1 - .20, v1 - .10, .040 - .004 * i, .050 - .004 * i, n=2, roll=.008)), **AB_)
    c_ = (v0 + v1) / 2 - .04
    h_ = .040 - .003 * i
    a_, d_ = ab.at(0, c_, h_), unit(ab.at(0, c_, .2) - ab.at(0, c_, .1))
    R = .056 - .008 * i
    one(abd[min(3, int(c_))], steel(lathe([(R * .70, -.01), (R * .74, .008), (R * .84, .016), (R * .98, .008), (R * 1.04, -.012)], 32, 1, 180).aim(a_, d_)),
        lit(lathe([(0, .012), (R * .40, .009), (R * .72, .0)], 28, 1, 180).aim(a_, d_)))

# stinger: a launcher with three barrels round a spike of light
sp = V(*AB[-1]) - SD * .06
put_ = lambda g: g.aim(sp, SD)
one('sting', graph(put_(lathe([(0, 0), (.098, 0), (.112, .02), (.112, .06), (.100, .075), (.100, .10), (.106, .11), (.098, .17), (.078, .20), (.05, .205), (0, .205)], 40, sharp=40))),
    steel(put_(lathe([(.108, .025), (.122, .03), (.122, .052), (.108, .058)], 40))))
for k in range(3):
    a = 2 * math.pi * k / 3 + math.pi / 2
    c = V(math.cos(a) * .064, math.sin(a) * .064, 0)
    one('sting', gloss(put_(lathe([(.020, .10), (.036, .10), (.036, .262), (.032, .270), (.024, .270), (.022, .262), (.022, .215), (0, .215)], 20, sharp=45).move(*c))),
        lit(put_(lathe([(0, .222), (.020, .222), (.020, .232), (0, .232)], 16).move(*c))))
one('sting', white(put_(tube([(0, 0, .19), (0, 0, .27), (0, 0, .34)], [.034, .028, .018], 16, 4))),
    lit(put_(tube([(0, 0, .335), (0, 0, .37), (0, 0, .47)], [(.018, .018), (.016, .016), (0, 0)], 14, 4))))

# ================================================================ legs, folded under the body
for i, (a, b, c) in enumerate(LEGS):
    A, Bn = f'leg{i + 1}a.L', f'leg{i + 1}b.L'
    s = 1 - .05 * abs(i - 1)
    fem = Skin([0, .5, 1], [a, (a + b) / 2 + V(0, 0, .03), b], [(.040, .040), (.048 * s, .048), (.032, .032)], up=(.3, 0, 1), side=(0, 1, 0))
    tib = Skin([0, .35, 1], [b, b + (c - b) * .35 + V(.015, 0, 0), c], [(.030, .030), (.038 * s, .040), (.020, .020)], up=(1, 0, .2), side=(0, 1, 0))
    pair(A, graph(ball(.052, 18, 12).move(*a)), satin(fem.frame(20, 14)))
    pair(Bn, graph(ball(.040, 18, 12).move(*b)), satin(tib.frame(20, 14)),
         white(tube([c + V(0, 0, .02), c + V(-.012, -.018, -.045), c + V(-.045, -.045, -.085)], [(.022, .022), (.018, .018), (.006, .006)], 14, 4, sharp=180)))

# ================================================================ effects kit
TILT = unit((0, .87, .50)), (0, -.50, .87)  # flat effects lie back so far that both battle cameras, front and rear, see their face
YEL, PALE, AMB = MINT, '#eafff8', '#a8ffe4'


def fxgeo(v, f, col, al):
    c = np.ones((len(v), 4))
    c[:, :3], c[:, 3] = np.array([rgb(q) for q in col]) if not isinstance(col, str) else rgb(col), al
    return Geo(v, f, c, mat='fx')


def grid(rows, cols, als, closed=False):
    """Rows of points -> a see-through sheet with a colour and an alpha for each row (or point)."""
    k, n = len(rows[0]), len(rows)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    c = [q for q in cols for _ in range(k)]
    a = np.concatenate([np.full(k, q) if np.isscalar(q) else np.asarray(q, float) for q in als])
    return fxgeo(np.vstack(rows), f, c, a)


def star(R, r, n=4, turn=0, col=MINT):
    v, al = [(0, 0, 0)], [1.0]
    for i in range(2 * n):
        t = math.radians(turn + 180 * i / n)
        q = R if i % 2 == 0 else r
        v.append((q * math.cos(t), 0, q * math.sin(t)))
        al.append(.15 if i % 2 == 0 else .8)
    f = [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)]
    return fxgeo(v, f, [PALE] + [col] * (2 * n), al)


def hexframe(R, w, al=1.0, fill=0.0, col=MINT, turn=30):
    """A hexagon in the XZ plane that faces -Y: crisp bright rim, clear pane."""
    c = round_hex(turn)
    d = np.stack([c[:, 0], 0 * c[:, 0], c[:, 1]], 1)
    rows, cols, als = [d * R, d * (R - w * .35), d * (R - w)], [col, PALE, col], [al * .9, al, al * .9]
    if fill:
        rows += [d * (R - w), d * 1e-4]
        cols += [col, col]
        als += [fill, fill * .35]
    return grid(rows, cols, als, True)


# ================================================================ wings: solid spar, hologram fan
def fan(name, n, a0, a1, L0, L1_, w, spar):
    """A fan of n clear blades round the wing root. Angles: from +X towards +Y; the plane tilts up with the wing's own direction."""
    root, d = WR[name], WD[name]
    up = unit(V(-d[2], 0, d[0]) + V(0, -.10, 0))
    ex = unit(d - up * d.dot(up))
    ey = np.cross(up, ex)
    ey = ey if ey[1] > 0 else -ey
    q = lambda r, a, h=0: root + ex * r * math.cos(math.radians(a)) + ey * r * math.sin(math.radians(a)) + up * (h + .10 * (r ** 2))
    bone = f'fx_{name}.L'
    for s, bn in ((1, bone), (-1, bone[:-1] + 'R')):
        f = V(s, 1, 1)
        m.bone(bn, root * f, (root + d * .2) * f, f'{name}.{"L" if s > 0 else "R"}')
    for i in range(n):
        t = i / (n - 1)
        A, L = a0 + (a1 - a0) * t, L0 + (L1_ - L0) * t
        z = .006 * i
        u = 1 - (1 - np.linspace(0, 1, 26)) ** 1.7
        prof = np.where(u < .7, .16 + .84 * np.sin(np.pi / 2 * u / .7) ** 1.1, np.sqrt(np.maximum(1 - ((u - .7) / .3) ** 2, 0)))
        half = np.degrees(np.arctan2(w * L * prof, np.maximum(u * L, .10)))
        r = .12 + u * (L - .12)
        half = np.degrees(w * L * prof / np.maximum(r, .16))
        line = lambda k, h=0: np.array([q(rr, A + hh * k, z + h) for rr, hh in zip(r, half)])
        edge = 1 - .013 / np.maximum(w * L * prof, .013)
        side_ = lambda s_: np.array([q(rr, A + s_ * hh * e, z) for rr, hh, e in zip(r, half, edge)])
        fade = .10 + .30 * smoothstep(u, 0, .9)
        m.add(grid([side_(-1), line(-.5), line(0), line(.5), side_(1)], [MINT, '#7dffe0', '#c9fff0', '#7dffe0', MINT], [fade * 1.25, fade * .8, fade * .55, fade * .8, fade * 1.25]), bone, mirror=True)
        for s_ in (-1, 1):  # crisp rim
            m.add(grid([line(s_, .002), side_(s_) + up * .002], [PALE, MINT], [.98, .85]), bone, mirror=True)
        vein = [np.array([q(rr, A + hh * k * .055, z + .003) for rr, hh in zip(r[:14], half[:14])]) for k in (-1, 1)]
        m.add(grid(vein, [PALE, PALE], [.7 * np.maximum(.8 - u[:14], 0) / .8] * 2), bone, mirror=True)
    # solid parts
    lead = [q(r_, a0 + b_, .012) for r_, b_ in ((.0, 0), (spar * .4, -5), (spar * .75, -5), (spar, 0))]
    sk = Skin([0, .35, .7, 1], lead, [(.040, .026), (.046, .026), (.032, .020), (.003, .003)], up=up, side=ey)
    pair(name + '.L', graph(ball(.062, 20, 12).move(*root)), steel(sk.frame(20, 18)),
         gloss(disc(root + up * .035, up, .060, .034)), lit(disc(root + up * .062, up, .026, .012, .004, 20)))


fan('wing1', 5, -16, 34, 1.02, .80, .125, .62)
fan('wing2', 4, 4, 46, .74, .56, .135, .40)
WINGS = ['fx_wing1.L', 'fx_wing1.R', 'fx_wing2.L', 'fx_wing2.R']


# ================================================================ poses
def muzzle(body, loc, curls, sting):
    """Where the stinger's tip and its aim are, for turns about X only."""
    R = lambda d: np.array([[1, 0, 0], [0, math.cos(math.radians(d)), -math.sin(math.radians(d))], [0, math.sin(math.radians(d)), math.cos(math.radians(d))]])
    names = ['body'] + abd + ['sting']
    p, tot = m.bones['body'][0] + V(*loc), 0
    for n, q, nx in zip(names, [body] + list(curls) + [sting], names[1:] + [None]):
        tot += q
        tip = m.bones[nx][0] if nx else sp + SD * .47
        p = p + R(tot) @ (tip - m.bones[n][0])
    return p, R(tot) @ SD


AIM = dict(body=-46, loc=(0, .10, .20), curls=(-14, -15, -15, -12), sting=-2)
MZ, MD = muzzle(**AIM)
print('muzzle', MZ.round(2), 'aim', MD.round(2))
TG = V(0, -6.2, 1.25)
FD = unit(TG - MZ)

# darts: a spike of light with fins and a long tail
for i in range(3):
    m.bone(f'fx_dart{i}', MZ, MZ + FD * .2, 'root')
    d = []
    core = tube([(0, 0, -.16), (0, 0, .02), (0, 0, .36)], [(.030, .030), (.048, .048), (0, 0)], 12, 4)
    core.use('glow:#eafff8').paint(HOT)
    m.add(core.aim(MZ, FD), f'fx_dart{i}')
    for k in range(3):
        a = 120 * k + 90
        fin = Geo([(0, 0, .06), (.150, 0, -.16), (.120, 0, -.25), (0, 0, -.12)], [(0, 1, 2, 3)], mat='fx').rot(0, 0, a).paint(MINT, .95)
        m.add(fin.aim(MZ, FD), f'fx_dart{i}')
    for rot, w, L, c, al in ((0, .080, 1.7, MINT, .85), (90, .080, 1.7, MINT, .85), (45, .032, 2.1, PALE, 1)):
        t = np.linspace(0, 1, 10)
        ww = w * (1 - t) ** .7
        rows = [np.stack([k_ * ww, 0 * t, -.10 - L * t], 1) for k_ in (-1, 0, 1)]
        g = grid(rows, [c, PALE, c], [al * .25 * (1 - t), al * (1 - t), al * .25 * (1 - t)]).rot(0, 0, rot)
        m.add(g.aim(MZ, FD), f'fx_dart{i}')

# the sight: hexagons in a row from the stinger to the target
SI = 5
for i in range(SI):
    c = MZ + (TG - MZ) * ((i + .75) / (SI + 1.1))
    n = f'fx_sight{i}'
    m.bone(n, c, c + V(0, 0, .1), 'root')
    R = .20 + .055 * i
    m.add(hexframe(R, .075, 1, .24).aim(c, *TILT), n)
    m.add(hexframe(R * .48, .045, .95, 0, turn=0).aim(c, *TILT), n)
m.bone('fx_lock', TG, TG + V(0, 0, .1), 'root')
lk = [hexframe(.86, .12, 1, .14)]
for k in range(6):
    a = 60 * k
    lk.append(Geo([(.62, 0, 0), (1.02, 0, -.11), (.95, 0, 0), (1.02, 0, .11)], [(0, 1, 2), (0, 2, 3)], mat='fx').paint(AMB, .95).rot(0, -a, 0))
for g in lk:
    m.add(g.aim(TG, *TILT), 'fx_lock')

# muzzle flash and hits
for i in range(3):
    m.bone(f'fx_flash{i}', MZ, MZ + V(0, 0, .1), 'root')
    for g in (star(.42, .08, 6, 15 * i), star(.30, .07, 3, 20 * i, AMB).move(0, -.01, 0)):
        m.add(g.aim(MZ, *TILT), f'fx_flash{i}')
HITS = [TG + V(-.30, .1, .15), TG + V(.32, 0, .05), TG + V(0, -.1, -.08)]
for i, h in enumerate(HITS):
    m.bone(f'fx_hit{i}', h, h + V(0, 0, .1), 'root')
    s = (.8, .85, 1.25)[i]
    for g in (hexframe(.62 * s, .10 * s, 1, .22), star(1.0 * s, .15 * s, 6, 0), star(.62 * s, .14 * s, 6, 30, AMB).move(0, -.02, 0)):
        m.add(g.aim(h, *TILT), f'fx_hit{i}')
cells = []
for k in range(8):  # little cells fly off the last hit
    a = math.radians(45 * k + 10)
    n = f'fx_cell{k}'
    m.bone(n, HITS[2], HITS[2] + V(0, 0, .1), 'root')
    m.add(hexframe(.12, .045, 1, .35, MINT if k % 2 else AMB).aim(HITS[2], *TILT), n)
    cells.append((n, V(math.cos(a) * 1.15, -.1 + .35 * math.sin(a), .85 * math.sin(a) + .1)))

# twelve drones, each the heart of one cell of the comb: columns of 2, 3, 2, 3, 2
CR, CC = .41, V(0, .55, 1.22)
CYL = 2.25
drones = []


def wall(x, z, h=0.0):
    a = x / CYL
    return V(math.sin(a) * (CYL + h), -math.cos(a) * (CYL + h), z + .0) + V(0, CC[1], CC[2]) + V(0, .22 * z, 0)


for ci, cnt in enumerate((2, 3, 2, 3, 2)):
    for j in range(cnt):
        x, z = (ci - 2) * 1.5 * CR, (j - (cnt - 1) / 2) * math.sqrt(3) * CR
        k = len(drones)
        P = wall(x, z)
        n = f'fx_drone{k}'
        m.bone(n, P, P + V(0, 0, .1), 'root')
        nr = unit(wall(x, z, .1) - P + V(0, 0, .16))
        fr = lambda g, P=P, nr=nr: g.aim(P, np.cross(np.cross(nr, (0, 0, 1)), nr), nr)
        body_ = [steel(lathe([(0, 0), (.075, 0), (.092, .018), (.092, .038), (.075, .058), (0, .062)], 6, sharp=30).rot(90, 0, 0)),
                 gloss(lathe([(0, .05), (.058, .052), (.052, .078), (0, .090)], 18).rot(90, 0, 0)), lit(lathe([(0, .084), (.030, .080), (.024, .096), (0, .102)], 14).rot(90, 0, 0))]
        for g in body_:
            m.add(fr(g), n)  # solid parts stay in the body mesh, so they get their share of the texture
        c = f'fx_comb{k}'
        m.bone(c, P, P + V(0, 0, .1), 'root')
        hx = round_hex(0, .24, 24)
        pt = lambda r, h: np.array([wall(x + r * p_[0], z + r * p_[1], h) for p_ in hx])
        m.add(grid([pt(CR * .985, 0), pt(CR * .95, .045), pt(CR * .87, .045), pt(CR * .82, 0)], [MINT, PALE, PALE, MINT], [.85, 1, 1, .85], True), c)
        m.add(grid([pt(CR * .82, .0), pt(CR * .45, .0), pt(.02, .0)], [MINT, '#7dffe0', MINT], [.40, .16, .10], True), c)
        for q in range(0, 6, 2):  # spokes of light from the drone to its walls
            a = math.radians(60 * q + 30)
            e, p_ = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a)) * .012
            w4 = [e * .10 - p_, e * CR * .70 - p_ * .6, e * CR * .70 + p_ * .6, e * .10 + p_]
            m.add(fxgeo(np.array([wall(x + v[0], z + v[2], .02) for v in w4]), [(0, 1, 2, 3)], MINT, [.95, .5, .5, .95]), c)
        drones.append((n, c, P, x, z))
m.bone('fx_wave', wall(0, 0, .1), wall(0, 0, .1) + V(0, 0, .1), 'root')
a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
for r, w in ((.75, .09), (1.0, .05)):
    m.add(grid([np.array([wall((r + d) * math.cos(q), (r + d) * math.sin(q), .10) for q in a]) for d in (-w, 0, w)], [MINT, PALE, MINT], [0, .95, 0], True), 'fx_wave')


# ================================================================ clips
def clip(name, length, keys, inside, fx=(), beat=3, amp=13, **kw):
    """m.clip with the wings kept on and beating, and free effects parked inside the body while they are off."""
    keys = {f: dict(q) for f, q in keys.items()}
    for n in WINGS:
        for f in (0, length):
            keys.setdefault(f, {}).setdefault(n, dict(scale=1))
    for n, (h, _, parent) in m.bones.items():
        if n.startswith('fx') and parent == 'root':
            fr = {0, length}
            for e in fx:
                if e['bone'] == n:
                    fr |= {max(e['start'] - 1, 0), min(e['end'] + 1, length)}
            for f in fr:
                keys.setdefault(f, {}).setdefault(n, None)
                keys[f][n] = keys[f][n] or dict(loc=tuple(V(*inside(f)) - h))
    wave = kw.pop('wave', [])
    for q, s in (('L', 1), ('R', -1)):
        wave = wave + [dict(bones=['wing1.' + q], axis='y', amp=amp * s, cycles=beat), dict(bones=['wing2.' + q], axis='y', amp=amp * s, cycles=beat, phase=-.18)]
    m.clip(name, length, keys, fx=fx, wave=wave, **kw)


legs = [f'leg{i}{q}' for i in (1, 2, 3) for q in 'ab']
m.stance({'body': (-10, 0, 0), 'head': (4, 0, 0), 'abd1': (2, 0, 0), 'abd2': (2, 0, 0), 'lid': (10, 0, 0), **both('wing1', 0, 0, 0)})
dang = [dict(bones=['ant1.L', 'ant2.L'], axis='x', amp=5, cycles=2, lag=.1), dict(bones=['ant1.R', 'ant2.R'], axis='x', amp=5, cycles=2, lag=.1, phase=.1),
        dict(bones=abd, axis='x', amp=2.2, cycles=1, lag=.1)]
for i in (1, 2, 3):
    for q in 'LR':
        dang.append(dict(bones=[f'leg{i}a.{q}', f'leg{i}b.{q}'], axis='x', amp=4, cycles=1, lag=.12, phase=.1 * i))
clip('idle', 80, {
    20: {'body': dict(loc=(0, 0, .055)), 'head': (0, 0, 10)}, 34: {'head': (-3, 8, 12)}, 40: {'body': dict(loc=(0, 0, 0), rot=(-2, 3, 0)), 'lid': (0, 0, 0)},
    43: {'lid': (26, 0, 0)}, 46: {'lid': (0, 0, 0)}, 56: {'head': (0, -5, -12)}, 60: {'body': dict(loc=(0, 0, .055))}, 70: {'head': (0, 0, -4)},
}, lambda f: (0, 0, 1.1), wave=dang, beat=4, loop=True)

aim = lambda k=1.0, dy=0.0, dz=0.0, ex=0.0: {
    'body': dict(rot=((AIM['body'] + 10) * k + ex, 0, 0), loc=(0, AIM['loc'][1] * k + dy, AIM['loc'][2] * k + dz)),
    'abd1': ((AIM['curls'][0] - 2) * k, 0, 0), 'abd2': ((AIM['curls'][1] - 2) * k, 0, 0), 'abd3': (AIM['curls'][2] * k, 0, 0), 'abd4': (AIM['curls'][3] * k, 0, 0),
    'sting': (AIM['sting'] * k, 0, 0), 'head': (38 * k, 0, 0), **both('ant1', -24 * k, 0, 0),
    **both('leg1a', 30 * k, 0, 0), **both('leg2a', 38 * k, 0, 0), **both('leg3a', 46 * k, 0, 0), **both('leg1b', 20 * k, 0, 0), **both('leg2b', 20 * k, 0, 0), **both('leg3b', 20 * k, 0, 0)}
dip = {'body': dict(rot=(16, 0, 0), loc=(0, .10, -.14)), 'head': (-12, 0, 0), 'abd1': (8, 0, 0), 'abd2': (8, 0, 0), 'abd3': (6, 0, 0)}
keys = {7: dip, 15: aim(), 28: {**aim(), 'lid': (0, 0, 0)}, 58: aim(.25, 0, .04), 32: {'lid': (22, 0, 0)}}
fx = []
SHOT = (31, 35, 39)
for i, s0 in enumerate(SHOT):
    keys[s0] = {**keys.get(s0, {}), **aim()}
    keys[s0 + 2] = {**keys.get(s0 + 2, {}), **aim(1, .10 + .03 * i, .04, -7 - 2 * i), 'sting': (AIM['sting'] + 10, 0, 0)}
    e = s0 + 5
    keys.setdefault(s0, {})[f'fx_dart{i}'] = dict(loc=(0, 0, 0))
    keys.setdefault(s0 + 1, {})[f'fx_dart{i}'] = dict(loc=tuple((HITS[i] - MZ) * .12), scale=1)
    keys.setdefault(e, {})[f'fx_dart{i}'] = dict(loc=tuple((HITS[i] - MZ) * .96))
    keys.setdefault(e + 1, {})[f'fx_dart{i}'] = dict(loc=tuple(HITS[i] - MZ))
    fx += [dict(bone=f'fx_dart{i}', start=s0, peak=s0 + 1, hold=e, end=e + 1), dict(bone=f'fx_flash{i}', start=s0 - 1, peak=s0 + 1, hold=s0 + 2, end=s0 + 5),
           dict(bone=f'fx_hit{i}', start=e, peak=e + 2, hold=e + (3 if i < 2 else 6), end=e + (7 if i < 2 else 11))]
keys[SHOT[2] + 9] = aim(1, .06, .02, -3)
for i in range(SI):
    fx.append(dict(bone=f'fx_sight{i}', start=13 + 2 * i, peak=16 + 2 * i, hold=33 + i, end=37 + i))
    for f, r in ((13 + 2 * i, -60), (16 + 2 * i, 0)):
        keys.setdefault(f, {})[f'fx_sight{i}'] = dict(rot=(0, r, 0))
fx.append(dict(bone='fx_lock', start=23, peak=27, hold=37, end=41))
for f, r in ((23, 90), (27, 0), (37, -20)):
    keys.setdefault(f, {})['fx_lock'] = dict(rot=(0, r, 0))
E = SHOT[2] + 5
for n, d in cells:
    for f, k in ((E, 0), (E + 6, .75), (E + 13, 1.0)):
        keys.setdefault(f, {})[n] = dict(loc=tuple(d * k), rot=(0, 90 * k, 0))
    fx.append(dict(bone=n, start=E, peak=E + 6, hold=E + 6, end=E + 13))
clip('attack', 72, keys, lambda f: (0, .15, 1.15), fx=fx, wave=dang, beat=6, amp=16, hit=E)

guard = {'body': dict(rot=(-14, 0, 0), loc=(0, .22, .02)), 'head': (6, 0, 0), 'abd1': (-10, 0, 0), 'abd2': (-12, 0, 0), 'abd3': (-10, 0, 0), 'lid': (8, 0, 0),
         **both('leg1a', 10, 0, 18), **both('leg2a', 10, 0, 10), **both('ant1', -20, 0, 0)}
hitp = {**guard, 'body': dict(rot=(-20, 0, 0), loc=(0, .34, -.02)), 'lid': (30, 0, 0)}
keys, fx = {4: {'body': dict(rot=(-24, 0, 0), loc=(0, .05, .10))}, **{f: dict(guard) for f in (10, 28, 40, 48)}, 32: dict(hitp)}, []
OUT = V(0, .55, 1.05)
for i, (n, c, P, x, z) in enumerate(drones):
    s0 = 3 + (i * 5) % 12 // 3
    q = OUT - P
    sw = V(.55 * (1 if x >= 0 else -1) * (1.2 if abs(x) > .1 else .5), .1, .75 + .15 * (i % 3))  # they swing out over the shoulders
    for f, l, r in ((s0, q, 200), (s0 + 5, q * .45 + sw, 80), (s0 + 9, V(0, 0, 0), 0), (50, V(0, 0, 0), 0), (54, q * .45 + sw * .8, -80), (59, q, -200)):
        keys.setdefault(f, {})[n] = dict(loc=tuple(l), rot=(0, 0, r), **(dict(scale=1) if f not in (s0, 59) else {}))
    fx.append(dict(bone=n, start=s0, peak=s0 + 2, hold=57, end=59))
    keys.setdefault(s0 + 2, {})[n] = dict(loc=tuple(q * .8 + sw * .5), rot=(0, 0, 150))
    keys.setdefault(57, {})[n] = dict(loc=tuple(q * .8 + sw * .4), rot=(0, 0, -150))
    t0 = s0 + 8 + int(abs(x) * 1.5)
    fx.append(dict(bone=c, start=t0, peak=t0 + 3, hold=46, end=50))
    w0 = 29 + int(round(math.hypot(x, z) * 3))
    for f, sc in ((w0, 1), (w0 + 2, .84), (w0 + 5, 1.03), (w0 + 8, 1)):
        keys.setdefault(f, {})[c] = dict(scale=sc)
fx.append(dict(bone='fx_wave', start=28, peak=33, hold=33, end=37, scale=1.2))
clip('defend', 64, keys, lambda f: (0, .15, 1.1), fx=fx, wave=dang, beat=5, guard=(15, 46))

def carry(keys, fx):
    """An effect holds its path also on the frames where it only grows or fades."""
    for e in fx:
        b = e['bone']
        t = {f: k[b] for f, k in keys.items() if k.get(b)}
        x = sorted(t)
        for f in (e['start'], e['peak'], e['hold'], e['end']):
            if x and f not in t:
                keys.setdefault(f, {})[b] = {c: tuple(float(np.interp(f, x, [t[i].get(c, (0, 0, 0))[j] for i in x])) for j in range(3)) for c in ('rot', 'loc')}
    return fx


# ---- summon: a closed black seed sinks from above; the comb lights up behind it, the wings burst open and the sting swings down
SUM = 58
seed = lambda z, k=1.0: {'body': dict(rot=(34 * k, 0, 0), loc=(0, .10, z)), 'head': (52 * k, 0, 0), 'abd1': (-24 * k, 0, 0), 'abd2': (-26 * k, 0, 0), 'abd3': (-26 * k, 0, 0), 'abd4': (-22 * k, 0, 0),
                         'sting': (-10 * k, 0, 0), 'lid': (30 * k, 0, 0), **both('ant1', -40 * k, 0, 0), **both('leg1a', 40 * k, 0, 0), **both('leg2a', 46 * k, 0, 0), **both('leg3a', 52 * k, 0, 0),
                         **both('leg1b', 30 * k, 0, 0), **both('leg2b', 30 * k, 0, 0), **both('leg3b', 30 * k, 0, 0)}
burst = {'body': dict(rot=(-30, 0, 0), loc=(0, .10, .26)), 'head': (10, 0, 0), 'abd1': (12, 0, 0), 'abd2': (12, 0, 0), 'abd3': (10, 0, 0), 'abd4': (8, 0, 0), 'sting': (6, 0, 0), 'lid': (0, 0, 0),
         **both('ant1', 14, 0, 0), **both('leg1a', -14, 0, 22), **both('leg2a', -8, 0, 16), **both('leg3a', -6, 0, 12)}
thrust = {'body': dict(rot=(-24, 0, 0), loc=(0, -.06, -.04)), 'abd1': (-12, 0, 0), 'abd2': (-14, 0, 0), 'abd3': (-14, 0, 0), 'abd4': (-10, 0, 0), 'head': (20, 0, 0), 'lid': (12, 0, 0), **both('leg1a', 12, 0, 8)}
keys = {0: seed(.62), 10: seed(.34, 1.04), 19: {**seed(.06, 1.08)}, 27: burst, 33: burst, 42: thrust, 58: {}}
for i, n in enumerate(WINGS):
    t = 21 + 2 * (i // 2)
    for f, sc in ((0, .04), (t, .04), (t + 5, 1.16), (t + 9, .96), (t + 13, 1)):
        keys.setdefault(f, {})[n] = dict(scale=sc)
fx, BK = [], V(0, .62, 1.28)
for i in range(SI):                                                    # hexagons close in on the seed from far to near
    c = MZ + (TG - MZ) * ((i + .75) / (SI + 1.1))
    n, a = f'fx_sight{i}', math.radians(90 + 72 * i)
    out = BK + V(math.cos(a) * 1.05, 0, math.sin(a) * .85)
    for f, p_, r in ((2 + 2 * i, BK + (out - BK) * 1.5, 120), (10 + 2 * i, out, 0), (24, out, -30), (31, BK + (out - BK) * 1.6, -60)):
        keys.setdefault(f, {})[n] = dict(loc=tuple(p_ - c), rot=(0, r, 0), scale=1 if f != 2 + 2 * i else 0.01)
    fx.append(dict(bone=n, start=2 + 2 * i, peak=9 + 2 * i, hold=25, end=31))
for f, r, z in ((20, 60, 0), (28, 0, 0), (40, -40, 0)):
    keys.setdefault(f, {})['fx_lock'] = dict(loc=tuple(BK - TG), rot=(0, r, 0))
fx.append(dict(bone='fx_lock', start=20, peak=28, hold=31, end=40, scale=1.55))
for f in (22, 34):
    keys.setdefault(f, {})['fx_flash2'] = dict(loc=tuple(V(0, -.05, 1.35) - MZ))
fx.append(dict(bone='fx_flash2', start=22, peak=26, hold=27, end=34, scale=2.0))
for n, d in cells:
    for f, k in ((23, 0), (31, .95), (39, 1.45)):
        keys.setdefault(f, {})[n] = dict(loc=tuple(BK + d * k - HITS[2]), rot=(0, 90 * k, 0))
    fx.append(dict(bone=n, start=23, peak=28, hold=31, end=39))
clip('summon', SUM, keys, lambda f: (0, .15, 1.1), fx=carry(keys, fx), wave=dang, beat=5)

if __name__ == '__main__':
    m.finish(soft=1, ao=.28, ao_dist=.3, ao_tint='#30343c', card=dict(clip='attack', frame=33, yaw=38, pitch=8, zoom=1.12, shift=(.0, -.03)))
