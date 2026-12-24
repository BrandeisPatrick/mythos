"""Voltlynx, Grid Runner: a robotic lynx in a few big, smooth white shells over a calm grey frame.

Every body part is a `Skin`: a smooth surface swept along a curve, with u (degrees round it) and v (along it). The grey
frame is the skin itself; the shell panels, the light line and the trim are laid on the same skin, so they follow it exactly.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

m = Monster('voltlynx', 'Voltlynx, Grid Runner', deck='Tech', attribute='LIGHT', type='Machine', level=4,
            atk=1700, defense=1300, accent='#efff2e', range='melee',
            lore='It was built to carry a single spark from one end of the dark city to the other. '
                 'The city has long been lit, and still no one has found the word that tells it to stop.')

V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)

WHITE, SHADE = '#fbfcff', '#c2c6cf'
GRAPH, GRAPH2 = '#7b828e', '#4a505b'
FRAME, FRAME2 = '#666d79', '#949ba6'  # what lies between the shells is a calm middle grey, never a black gap
NEON, HOT = '#f3ff1c', '#feffc8'
GLOW = 'glow:#efff1c'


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
def white(g, lo=None, hi=None):
    g.use('gem').surface('smooth', 1, .1)
    n = g.normals()
    g.paint(WHITE).tint(SHADE, smoothstep(-n[:, 2], -.25, .9) * .75)
    return g


def graph(g):
    g.use('metal').surface('smooth', 1, .2)
    n = g.normals()
    return g.paint(GRAPH).tint(GRAPH2, smoothstep(-n[:, 2], -.6, .7))


def rubber(g):
    g.use('skin').surface('smooth', 1, .2)
    n = g.normals()
    return g.paint(FRAME).tint(FRAME2, smoothstep(n[:, 2], .1, 1) * .7)


def visor(g):
    g.use('gem').surface('smooth', 1, .1)
    return g.paint('#0b0c10').tint('#2c3038', lambda v, n: smoothstep(n[:, 2], 0, 1) * .8)


def lit(g):
    return g.paint(NEON).use(GLOW)


def disc(c, axis, R, d, bev=.012, seg=32):
    """A turned joint cap on an axis."""
    g = lathe([(0, 0), (R * .96, 0), (R, d * .3), (R, d - bev), (R - bev * .35, d - bev * .3), (R - bev, d), (R * .66, d), (R * .56, d - .004),
               (R * .48, d - .010), (R * .24, d - .010), (0, d - .009)], seg, sharp=180)
    return g.aim(c, axis)


def pair(bone, *gs, **kw):
    for g in gs:
        m.add(g, bone, mirror=True, **kw)


def one(bone, *gs):
    for g in gs:
        m.add(g, bone)


# ================================================================ skeleton
B = -.08  # the whole hindquarters, moved forward for a compact cat
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .62 + B, 1.17), (0, .40 + B, 1.18), 'root')
m.bone('sp1', (0, .34, 1.18), (0, .19, 1.18), 'hips')
m.bone('sp2', (0, .19, 1.18), (0, .02, 1.17), 'sp1')
m.bone('chest', (0, .02, 1.17), (0, -.55, 1.2), 'sp2')
m.bone('neck1', (0, -.56, 1.32), (0, -.67, 1.46), 'chest')
m.bone('neck2', (0, -.67, 1.46), (0, -.80, 1.60), 'neck1')
m.bone('head', (0, -.84, 1.68), (0, -1.3, 1.68), 'neck2')
m.bone('jaw', (0, -1.0, 1.57), (0, -1.38, 1.55), 'head')
m.bone('ear.L', (.16, -.93, 1.87), (.27, -.86, 2.35), 'head')
m.chain('arm', [(.27, -.48, 1.16), (.31, -.335, .74), (.30, -.47, .20)], 'chest', '.L')
m.bone('paw.L', (.30, -.47, .20), (.30, -.62, .05), 'arm2.L')
m.chain('leg', [(.22, .62 + B, 1.13), (.30, .38 + B, .70), (.29, .80 + B, .40)], 'hips', '.L')
m.bone('foot.L', (.29, .80 + B, .40), (.29, .72 + B, .08), 'leg2.L')
TAIL = [(0, .88, 1.20), (0, 1.06, 1.23), (0, 1.22, 1.34), (0, 1.35, 1.49), (0, 1.50, 1.62), (0, 1.69, 1.69), (0, 1.88, 1.70)]
tail = m.chain('tail', TAIL, 'hips')
m.bone('plug', TAIL[-1], (0, 2.3, 1.68), tail[-1])
m.mirror_bones()

# ================================================================ torso
bell = lambda v: .008 * math.cos((v - .02) * 2 * math.pi / .10) * float(smoothstep(v, -.04, .02) * smoothstep(-v, -.38, -.33))
TY = [-.80, -.70, -.52, -.32, -.02, .18, .38, .58, .78, .92]
torso = Skin(TY, [(0, y, z) for y, z in zip(TY, (1.18, 1.17, 1.15, 1.14, 1.17, 1.20, 1.19, 1.17, 1.17, 1.19))],
             [(.07, .09, .10), (.19, .21, .22), (.265, .30, .31), (.285, .34, .32), (.24, .28, .235), (.195, .23, .185),
              (.215, .25, .21), (.24, .265, .25), (.18, .185, .20), (.07, .075, .08)], pw=2.25, ribs=bell)
m.add(torso.frame(38, 52), bones=['hips', 'sp1', 'sp2', 'chest'], power=5)
BODY = dict(bones=['hips', 'sp1', 'sp2', 'chest'], power=5)
# one shell from the shoulders over the whole back to the hips; it bends with the spine
m.add(white(plate(torso, [(0, -.60), (52, -.57), (88, -.42), (96, -.18), (84, .06), (76, .22), (82, .42), (92, .62), (76, .84), (0, .885), (-76, .84), (-92, .62), (-82, .42), (-76, .22), (-84, .06), (-96, -.18), (-88, -.42), (-52, -.57)],
                  .034, .035, 11, (0, .13), .020, step=.036)), **BODY)
for q in (1, -1):
    for v in (-.02, .30):
        m.add(line(torso, [(q * 14, v), (q * 44, v + .035), (q * 72, v - .005)], .010), **BODY)
    for v in (-.40, -.35):
        m.add(bolt(torso, q * 70, v, .013), 'chest')
# breastplate: two smooth halves and a dark hexagon where they meet
br = Skin([0, .45, 1], [(0, -.57, 1.42), (0, -.59, 1.15), (0, -.47, .88)], [(.18, .15), (.215, .210), (.10, .10)], up=(0, -1, 0), pw=2.2)
one('chest', white(plate(br, [(0, .04), (44, .09), (74, .26), (70, .54), (34, .90), (0, .98), (-34, .90), (-70, .54), (-74, .26), (-44, .09)], .034, .035, 8, (0, .48), .020, step=.036)))
for q in (1, -1):
    one('chest', line(br, [(q * 60, .24), (q * 40, .56), (q * 14, .84)], .010))
hexa = lambda S, u, v, R, sq=0: [(u + R * math.cos(math.radians(60 * i + sq)) / S.ku, v + R * math.sin(math.radians(60 * i + sq)) / S.kv) for i in range(6)]


def lens(S, u, v, R):
    """A round light set deep in a brushed ring, on the plate last laid on this skin."""
    t = float(TOP[id(S)](u, v))
    a, d = S.at(u, v, t), unit(S.at(u, v, t + .1) - S.at(u, v, t))
    return (graph(lathe([(R * .62, -.012), (R * .64, .004), (R * .74, .013), (R * .88, .014), (R, .007), (R * 1.04, -.012)], 32, 1, 180).aim(a, d)),
            visor(lathe([(0, -.004), (R * .42, -.003), (R * .64, .003)], 28, 1, 180).aim(a, d)), lit(lathe([(0, .010), (R * .22, .008), (R * .42, -.002)], 24, 1, 180).aim(a, d)))


one('chest', *lens(br, 0, .47, .074))

# ================================================================ neck: dark bellows, collar plates in a row
nk = Skin([0, .35, .7, 1], [(0, -.46, 1.26), (0, -.60, 1.39), (0, -.73, 1.53), (0, -.86, 1.67)],
          [(.20, .20), (.185, .175), (.165, .155), (.15, .14)], up=(0, .7, .7),
          ribs=lambda v: .006 * math.cos(v * 2 * math.pi / .15))
m.add(nk.frame(30, 28), bones=['chest', 'neck1', 'neck2', 'head'], power=4)
NECK = dict(bones=['chest', 'neck1', 'neck2', 'head'], power=4)
m.add(white(plate(nk, [(0, .03), (56, .05), (100, .16), (112, .42), (96, .70), (54, .82), (0, .85), (-54, .82), (-96, .70), (-112, .42), (-100, .16), (-56, .05)], .032, .03, 8, (0, .44), .014, step=.036)), **NECK)
for q in (1, -1):
    m.add(line(nk, [(q * 18, .46), (q * 54, .47), (q * 92, .38)], .010), **NECK)


# ================================================================ head
def blade(base, tip, w, thick, face, bend=(0, 0, 0), side=(1, 0, 0), top=.3):
    """A smooth pointed blade with a lens section; `face` is the way its flat side looks."""
    p, q, k = V(*base), V(*tip), V(*bend)
    return Skin([0, top, .66, 1], [p, p + (q - p) * top + k * .8, p + (q - p) * .66 + k, q],
                [(w * .72, thick), (w, thick), (w * .70, thick * .85), (w * .13, thick * .32)], up=face, side=side)


HY = [0, .10, .24, .36, .46, .54, .585]
head = Skin(HY, [(0, -.80 - y, z) for y, z in zip(HY, (1.72, 1.73, 1.725, 1.705, 1.675, 1.655, 1.65))],
            [(.12, .11, .10), (.22, .17, .15), (.275, .205, .18), (.248, .175, .165), (.158, .110, .125), (.112, .076, .090), (.045, .032, .036)],
            pw=2.25)
one('head', visor(head.frame(44, 44)))
# one smooth skull with a brow that sweeps down to a point between the eyes, one muzzle, a black glass face
one('head', white(plate(head, [(0, .005), (62, .012), (92, .07), (84, .165), (52, .200), (36, .285), (20, .395), (0, .450), (-20, .395), (-36, .285), (-52, .200), (-84, .165), (-92, .07), (-62, .012)], .036, .024, 9, (0, .17), .012, step=.024)),
    lit(line(head, [(0, .03), (0, .20), (0, .36), (0, .43)], .040, .007)))
one('head', white(plate(head, [(0, .468), (44, .448), (84, .436), (124, .428), (134, .500), (118, .552), (66, .572), (0, .574), (-66, .572), (-118, .552), (-134, .500), (-124, .428), (-84, .436), (-44, .448)], .022, .016, 7, (0, .520), .004, step=.022)))
pair('head', line(head, [(34, .505), (66, .490), (104, .470)], .007), line(head, [(6, .566), (40, .552), (84, .520), (118, .474)], .006),
     white(tube([head.at(116, .520, .010), head.at(116, .520, .012) + V(0, -.006, -.040), head.at(116, .520, .010) + V(0, .004, -.078)], [(.014, .012), (.011, .010), (.003, .003)], 12, 4, sharp=180)),
     graph(plate(head, [(104, .06), (98, .20), (99, .37), (122, .43), (140, .28), (134, .09)], .024, .020, 5, (118, .24), step=.03)))
eye = [(66, .432), (52, .370), (47, .225), (66, .315)]
eyeg = lit(shell(head, eye, .018, [.022, .06, .022, .06], inner=3, edge=.007))
pair('head', eyeg.tint(HOT, lambda v, n: smoothstep(-np.linalg.norm((v - v[-1]) * (1, .5, 1.6), axis=1), -.055, -.01)))
one('head', visor(plate(head, [(0, .528), (34, .533), (42, .552), (20, .580), (0, .583), (-20, .580), (-42, .552), (-34, .533)], .030, .009, 4, (0, .556), step=.014)))  # nose
one('jaw', graph(shell(head, [(180 - 34, .12), (180 - 40, .42), (180 - 48, .53), (180 + 48, .53), (180 + 40, .42), (180 + 34, .12)], .02, .03)))
# cheek ruff: two broad blades that sweep down and back, the smaller behind
pair('head',
     white(blade((.225, -1.00, 1.70), (.450, -.80, 1.41), .125, .026, (.8, -.35, .6), (.045, -.02, .02), (0, -1, 0)).frame(28, 22)),
     graph(blade((.225, -.88, 1.73), (.430, -.60, 1.55), .108, .024, (.7, -.25, .8), (.04, .0, .02), (0, -1, 0)).frame(26, 20)))

# ears: tall blades, dark inside, the top third is light
ep, eq, ek = V(.165, -.925, 1.82), V(.345, -.80, 2.56), V(.020, -.018, 0)
ear = Skin([0, .3, .66, .93, 1], [ep, ep + (eq - ep) * .3 + ek, ep + (eq - ep) * .66 + ek, ep + (eq - ep) * .93 + ek * .3, eq],
           [(.128, .038), (.114, .040), (.066, .032), (.026, .020), (.004, .004)], up=(.25, -1, .15), side=(1, 0, 0))
pair('ear.L', white(ear.frame(28, 20, .0, .655)), lit(ear.frame(28, 12, .675, 1.0, -.001)), rubber(ear.frame(20, 4, .64, .69, -.008)),
     rubber(plate(ear, [(0, .05), (46, .13), (44, .36), (28, .53), (0, .60), (-28, .53), (-44, .36), (-46, .13)], .006, .012, 5, (0, .32), step=.03)))

# ================================================================ legs
def joint(bone, c, ax, R, d):
    pair(bone, graph(disc(V(*c), ax, R, d)))


up1 = Skin([0, .34, .70, 1], [(.225, -.46, 1.42), (.285, -.47, 1.15), (.31, -.39, .90), (.312, -.335, .74)],
           [(.085, .06), (.178, .105), (.130, .088), (.08, .07)], up=(1, 0, .15), side=(0, -1, 0), pw=2.1)
pair('arm1.L', up1.frame(32, 26),
     white(plate(up1, [(-16, -.005), (58, .03), (98, .20), (104, .44), (70, .68), (0, .84), (-72, .72), (-100, .46), (-94, .20), (-56, .04)], .036, .036, 8, (2, .40), .020, step=.034)),
     line(up1, [(-78, .58), (-40, .69), (4, .73), (60, .62)], .010))
pair('arm1.L', *lens(up1, 18, .29, .062))
fore = Skin([0, .3, .65, 1], [(.311, -.335, .74), (.312, -.375, .58), (.305, -.43, .38), (.30, -.47, .19)],
            [(.070, .078), (.084, .098), (.067, .072), (.056, .060)], up=(0, -1, -.2), side=(1, 0, 0), pw=2.15)
pair('arm2.L', fore.frame(26, 30),
     white(plate(fore, [(0, .0), (66, .07), (120, .24), (112, .52), (98, .80), (0, .93), (-98, .80), (-112, .52), (-120, .24), (-66, .07)], .028, .026, 8, (0, .46), .010, step=.032)),
     line(fore, [(-96, .60), (-46, .66), (0, .675), (46, .66), (96, .60)], .010))
joint('arm2.L', (.345, -.335, .74), (1, 0, 0), .068, .055)

th = Skin([0, .34, .68, 1], [(.19, .70 + B, 1.36), (.255, .62 + B, 1.12), (.285, .50 + B, .87), (.30, .39 + B, .71)],
          [(.10, .06), (.225, .112), (.168, .102), (.085, .075)], up=(1, 0, .15), side=(0, -1, 0), pw=2.1)
pair('leg1.L', th.frame(34, 28),
     white(plate(th, [(-6, -.005), (56, .03), (98, .22), (104, .48), (72, .72), (4, .88), (-72, .78), (-100, .50), (-94, .22), (-52, .04)], .036, .04, 9, (2, .42), .024, step=.036)),
     line(th, [(-80, .62), (-42, .74), (4, .78), (58, .68)], .010), lit(line(th, [(-40, .16), (-52, .32), (-42, .48), (0, .58), (46, .52)], .020, .006)))
sh = Skin([0, .3, .7, 1], [(.30, .38 + B, .71), (.30, .49 + B, .605), (.295, .67 + B, .48), (.29, .80 + B, .40)],
          [(.070, .08), (.082, .098), (.060, .066), (.050, .052)], up=(0, -.6, -.8), side=(1, 0, 0), pw=2.15)
pair('leg2.L', sh.frame(26, 28),
     white(plate(sh, [(0, .03), (66, .07), (122, .22), (122, .50), (100, .76), (0, .88), (-100, .76), (-122, .50), (-122, .22), (-66, .07)], .028, .026, 6, (0, .45), .010, step=.032)))
joint('leg2.L', (.335, .385 + B, .705), (1, 0, 0), .07, .055)
mt = Skin([0, .5, 1], [(.29, .81 + B, .42), (.29, .775 + B, .25), (.29, .73 + B, .09)], [(.052, .056), (.050, .052), (.058, .062)],
          up=(0, 1, 0), side=(1, 0, 0), pw=2.15)
pair('foot.L', mt.frame(24, 16), white(plate(mt, [(0, .04), (84, .10), (112, .40), (98, .74), (0, .88), (-98, .74), (-112, .40), (-84, .10)], .022, .02, 5, (0, .46), step=.03)))
joint('foot.L', (.325, .80 + B, .40), (1, 0, 0), .05, .035)


def paw(bone, x, y, s=1.0):
    """Broad round lynx paw: dark pad, one smooth cover, four toes with light claws."""
    P = Skin([0, .35, .75, 1], [(x, y + .13 * s, .10), (x, y + .04 * s, .098), (x, y - .10 * s, .078), (x, y - .19 * s, .065)],
             [(.05 * s, .05), (.098 * s, .088), (.115 * s, .066), (.08 * s, .035)], up=(0, 0, 1), pw=2.4)
    pair(bone, P.frame(26, 14), white(plate(P, [(0, .02), (70, .10), (96, .36), (84, .68), (0, .82), (-84, .68), (-96, .36), (-70, .10)], .022, .02, 5, (0, .42), step=.034)))
    for i in range(4):
        d = (i - 1.5) * .062 * s
        bk = .02 * abs(i - 1.5) ** 2 * s
        a, b, c = V(x + d * .8, y - .10 * s, .078), V(x + d * 1.08, y - .19 * s + bk, .070), V(x + d * 1.14, y - .245 * s + bk, .040)
        T = Skin([0, .6, 1], [a, b, c], [(.034 * s, .036), (.034 * s, .037), (.022 * s, .024)], up=(0, 0, 1), pw=2.2)
        cl = tube([c + V(0, .012, .004), c + V(0, -.034, -.004), c + V(0, -.066, -.030)], [(.014, .017), (.012, .015), (.004, .005)], 10, 3, sharp=180)
        pair(bone, white(T.frame(14, 8)), lit(cl))


paw('paw.L', .30, -.50, 1.1)
paw('foot.L', .29, .69 + B, 1.05)

# ================================================================ tail and plug blade
nT = len(TAIL)
tl = Skin(np.arange(float(nT)), TAIL, [(r, r) for r in (.088, .080, .074, .069, .065, .062, .060)], up=(0, -.6, .8))
m.add(tl.frame(20, 60, 0, nT - 1, -.004), bones=tail, power=6)


def barrel(S, a, c, h, seg=28):
    """A smooth sleeve on a skin; both ends roll inwards."""
    q = np.array([0, .015, .06, .14, .3, .5, .7, .86, .94, .985, 1])
    r = np.array([-.012, .4, .80, 1, 1.08, 1.12, 1.08, 1, .80, .4, -.012])
    ang = np.linspace(0, 360, seg, endpoint=False)
    return _close([S.at(ang, np.full(seg, a + (c - a) * t), np.full(seg, x if x < 0 else h * x)) for t, x in zip(q, r)])


for i in range(nT - 1):
    b, a, c = tail[i], i + .06, i + .91
    one(b, white(barrel(tl, a, c, .021)))
hv = V(0, 1, -.04)
ho = V(*TAIL[-1])
sec = Skin([0, .25, .7, 1], [ho - hv * .02, ho + hv * .05, ho + hv * .17, ho + hv * .22], [(.06, .055), (.150, .072), (.180, .074), (.14, .05)], up=(0, 0, 1), pw=3)
one('plug', white(sec.frame(36, 20)), graph(shell(sec, [(-40, .28), (40, .28), (40, .78), (-40, .78)], .010, .035, inner=3)),
    lit(strip(sec, [(0, .0), (0, .82)], .040, .024)),
    graph(barrel(Skin([0, 1], [ho + hv * .185, ho + hv * .255], [(.150, .052), (.150, .052)], pw=3), 0, 1, .010, 36)))
pz = np.linspace(0, 1, 26) ** .9 * .74                                    # two blades of light with a soft lens section
px = cubic([0, .10, .21, .33, .45, .58, .70, .74], [(.034, .140), (.034, .172), (.034, .186), (.034, .180), (.034, .154), (.035, .108), (.036, .054), (.037, .039)])(pz)
pa = np.linspace(0, 2 * np.pi, 20, endpoint=False)
for q in (1, -1):
    mid_, hw = px.mean(1), (px[:, 1] - px[:, 0]) / 2
    g = lit(_close([np.stack([q * (c0 + w0 * np.cos(pa)), min(.024, w0 * .5) * np.sin(pa), np.full(20, z)], 1) for c0, w0, z in zip(mid_, hw, pz)]))
    g.tint(HOT, np.append(np.tile(abs(np.sin(pa)) ** 1.5, len(pz)) * np.repeat(1 - .7 * pz / .74, 20), [0, 0]))
    one('plug', g.aim(ho + hv * .24, hv, (0, 0, 1)))

# the light line: one bendy strip each for tail, back and neck, so that it never breaks between the stiff segments
m.add(lit(line(torso, [(0, -.56), (0, -.2), (0, .1), (0, .4), (0, .86)], .044, .008)), bones=['hips', 'sp1', 'sp2', 'chest'], power=6)
m.add(lit(line(nk, [(0, .06), (0, .3), (0, .55), (0, .81)], .042, .008)), bones=['chest', 'neck1', 'neck2', 'head'], power=6)
m.add(lit(strip(tl, [(0, .0), (0, nT - 1.)], .042, .040, step=.02)), bones=tail, power=6)

# ================================================================ effects
YEL, PALE = '#efff16', '#feffd6'
rnd = np.random.RandomState(4)


def fxgeo(v, f, col, al):
    """A see-through part: colour and alpha for each vertex."""
    c = np.ones((len(v), 4))
    c[:, :3], c[:, 3] = np.array([rgb(q) for q in col]) if not isinstance(col, str) else rgb(col), al
    return Geo(v, f, c, mat='fx')


def line_glow(S, a, c, w):
    """A flat ribbon of light over a stretch of the light line: bright in the middle, soft at both sides, no blocky ends."""
    vs = np.linspace(a, c, 9)
    loc = np.array([np.linalg.norm(S.raw(1, v) - S.raw(-1, v)) / 2 for v in vs])
    off, al = np.array([-1.15, -.55, -.42, 0, .42, .55, 1.15]) * w, [0, .55, .95, 1, .95, .55, 0]
    k = len(off)
    v = np.vstack([S.at(off / q, np.full(k, x), .068 - abs(off) * .25) for x, q in zip(vs, loc)])
    f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(8) for j in range(k - 1)]
    return [fxgeo(v, f, [YEL, YEL, PALE, PALE, PALE, YEL, YEL] * 9, al * 9)]


runs = []  # from the plug to the nose
for i in range(nT - 2, -1, -1):
    runs.append((tail[i], tl, i, i + 1, .045))
runs += [('hips', torso, .60, .90, .05), ('hips', torso, .345, .60, .05), ('sp1', torso, .19, .345, .05), ('sp2', torso, .02, .19, .05),
         ('chest', torso, -.29, .02, .05), ('chest', torso, -.59, -.29, .05), ('chest', nk, .06, .30, .05), ('neck1', nk, .30, .55, .05),
         ('neck2', nk, .55, .80, .05), ('head', head, .02, .28, .045), ('head', head, .28, .545, .045)]
for i, (b, S, a, c, w) in enumerate(runs):
    h = S.at(0, (a + c) / 2, .03)
    m.bone(f'fx_run{i}', h, h + V(0, 0, .1), b)
    for g in line_glow(S, a, c, w):
        m.add(g, f'fx_run{i}')


def star(R, r, n=4, thick=.0, turn=0):
    """Flat star with a bright heart, in the XZ plane."""
    v, al = [(0, 0, 0)], [1.0]
    for i in range(2 * n):
        t = math.radians(turn + 180 * i / n)
        q = R if i % 2 == 0 else r
        v.append((q * math.cos(t), 0, q * math.sin(t)))
        al.append(.15 if i % 2 == 0 else .75)
    f = [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)]
    return fxgeo(v, f, [PALE] + [YEL] * (2 * n), al)


def flat(g, up=(0, -.85, .53)):
    """Turn a flat part so that it looks up at the battle camera as well as forward."""
    return g.aim((0, 0, 0), (0, .53, .85), up)


pt = ho + hv * .98
m.bone('fx_spark', pt, pt + V(0, 0, .1), 'plug')
m.add(star(.42, .07, 4).rot(-90, 0, 0).move(*pt), 'fx_spark')
m.add(star(.42, .07, 4).move(*pt), 'fx_spark')


def bolt(pts, w):
    """A clean zigzag of light, pointed at both ends, turned towards the sky."""
    p = np.asarray(pts, float)
    t = np.gradient(p, axis=0)
    s = np.cross(t, (0, -.3, .95))
    s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9
    ww = w * np.sin(np.linspace(0, np.pi, len(p)))[:, None] + .002
    v = np.vstack([p - s * ww, p, p + s * ww])
    n = len(p)
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in (0, 1) for i in range(n - 1)]
    return fxgeo(v, f, [YEL] * n + [PALE] * n + [YEL] * n, [.75] * n + [1] * n + [.75] * n)


bolts = []
for i, (y, q) in enumerate([(.62, 1), (.22, -1), (-.25, 1), (.66, -1), (.10, 1), (-.32, -1)]):
    n = f'fx_bolt{i}'
    h = V(q * .20, y, 1.42)
    m.bone(n, h, h + V(0, 0, .1), 'hips' if y > .3 else 'chest')
    pts = [h, h + V(q * .22, .05, .16), h + V(q * .24, -.11, .02), h + V(q * .52, -.02, .10), h + V(q * .53, -.17, -.12), h + V(q * .84, -.10, -.30)]
    m.add(bolt(pts, .065), n)
    bolts.append(n)


def hexring(R, w, al=.9, sides=6):
    """Hexagon outline lying on the ground."""
    c = round_hex(30)
    d, k = np.column_stack([c, 0 * c[:, 0]]), len(c)
    v = np.vstack([d * (R - w), d * (R - w * .3), d * R])
    f = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in (0, 1) for i in range(k)]
    return fxgeo(v, f, [YEL] * k + [PALE] * k + [YEL] * k, [0] * k + [al] * k + [al] * k)


for n, y in (('fx_pad', .1), ('fx_land', -1.75)):
    m.bone(n, (0, y, .03), (0, y, .13), 'root')
    m.add(hexring(1.25, .22).move(0, y, .03), n)
    m.add(hexring(.85, .12, .6).move(0, y, .034), n)


def crescent(R, w, a0, a1, col, al, n=30, cone=.10):
    """A slash: thin at both ends, brightest at the outer edge, slightly hollow so that no view sees it edge-on."""
    v, f, c, aa = [], [], [], []
    for i, t in enumerate(np.linspace(0, 1, n + 1)):
        a = math.radians(a0 + (a1 - a0) * t)
        k = math.sin(math.pi * t ** 1.35) ** .8
        for j, (q, alp, cc) in enumerate(((0, .0, col), (.55, .55, col), (.86, 1, PALE), (1, .9, col))):
            r = R - w * k * (1 - q)
            v.append((r * math.cos(a), -r * math.sin(a), cone * (1 - q) * k))
            c.append(cc), aa.append(al * alp * min(1, .1 + 1.6 * t))
    for i in range(n):
        for j in range(3):
            q = i * 4 + j
            f.append((q, q + 4, q + 5, q + 1))
    return fxgeo(v, f, c, aa)


SL = V(0, -2.55, 1.05)
slashes = {}
for n, q in (('fx_slash1', 1), ('fx_slash2', -1)):
    m.bone(n, SL, SL + V(0, 0, .2), 'root')
    tilt = Euler((math.radians(14), math.radians(-30 * q), 0), 'XYZ')
    nrm = tilt.to_matrix() @ Vector((0, 0, 1))
    a0, a1 = (8, 168) if q > 0 else (172, 12)
    for R, w, col, al in ((1.42, .66, YEL, 1), (1.10, .24, YEL, .9), (1.66, .20, YEL, .9)):
        sh_ = {1.42: 0, 1.10: 14, 1.66: 20}[R] * (1 if q > 0 else -1)
        g = crescent(R, w, a0 + sh_, a1 - sh_, col, al)
        g.v = g.v @ np.array(tilt.to_matrix()).T + SL
        m.add(g, n)
    turn = lambda d, nrm=nrm: tuple(math.degrees(x) for x in Quaternion(nrm, math.radians(d)).to_euler('XYZ'))
    slashes[n] = (turn(80 * q), turn(0), turn(-14 * q), turn(-30 * q))

# speed: ribbons of light that hang in the air behind the leap
m.bone('fx_trail', (0, -1.5, 1.45), (0, -1.5, 1.6), 'root')
for x, w, z, y0 in ((0, .17, 0, 1.0), (.36, .08, -.12, .6), (-.36, .08, -.12, .6)):
    t = np.linspace(0, 1, 16)
    p = np.stack([x * (1 - .25 * t), y0 + (-1.5 - y0) * t, 1.12 + z + .62 * np.sin(math.pi * .62 * t)], 1)
    ww = w * (t ** .8 * (1 - t ** 5) + .002)[:, None] * V(1, 0, 0)
    f = [(j * 16 + i, j * 16 + i + 1, (j + 1) * 16 + i + 1, (j + 1) * 16 + i) for j in (0, 1) for i in range(15)]
    m.add(fxgeo(np.vstack([p - ww, p, p + ww]), f, [YEL] * 16 + [PALE] * 16 + [YEL] * 16, np.concatenate([.15 * t, .9 * t, .15 * t])), 'fx_trail')

# impact: a star, a ring and shards of the grid
HIT = V(0, -3.75, 1.05)
m.bone('fx_hit', HIT, HIT + V(0, 0, .2), 'root')
for R, r, n, tn in ((.95, .13, 4, 45), (.55, .16, 4, 0)):
    m.add(flat(star(R, r, n, turn=tn)).move(*HIT), 'fx_hit')
shards = []
for i in range(6):
    a = math.radians(60 * i + 12)
    n = f'fx_shard{i}'
    m.bone(n, HIT, HIT + V(0, 0, .1), 'root')
    m.add(hexring(.15, .06, 1).rot(25, 10 * i, 0).move(*HIT), n)
    shards.append((n, V(math.cos(a) * .95, -.25 + .25 * math.sin(a), .75 * math.sin(a) + .1)))

# shield: hexagons on a sphere, unfolding from the shoulder emitters
SC, SR, HX = V(0, -.20, .50), 2.15, .315
el = math.radians(27)
sd, su = V(0, -math.cos(el), math.sin(el)), V(0, math.sin(el), math.cos(el))


def dome(a, b):
    r = np.hypot(a, b)
    t = r / SR
    k = np.where(r > 1e-9, np.sin(t) / np.maximum(r, 1e-9), 1 / SR)
    return SC + SR * (np.cos(t)[..., None] * sd + (a * k)[..., None] * V(1, 0, 0) + (b * k)[..., None] * su)


tiles = []
for i in range(-3, 4):
    for j in range(-3, 4):
        if abs(i + j) > 3:
            continue
        a, b = HX * 1.5 * i, HX * math.sqrt(3) * (j + i / 2)
        P = dome(np.array(a), np.array(b))
        if P[2] < .38:
            continue
        n = f'fx_hex{len(tiles)}'
        m.bone(n, P, P + V(0, 0, .1), 'root')
        hx = round_hex(0, .26, 24)
        # rolled frame, bright line, clear pane
        rows = [(.965, .0, YEL, .75), (.93, .028, PALE, 1), (.85, .028, PALE, 1), (.80, .006, YEL, .75), (.78, .0, YEL, .30), (.40, .0, YEL, .16)]
        v, col, al = [], [], []
        for q, h, cc, aa in rows:
            pp = dome(a + HX * q * hx[:, 0], b + HX * q * hx[:, 1])
            v.append(pp + (pp - SC) / SR * h)
            col += [cc] * 24
            al += [aa] * 24
        v = np.vstack(v + [P[None]])
        k = len(rows)
        f = [(r * 24 + s_, r * 24 + (s_ + 1) % 24, (r + 1) * 24 + (s_ + 1) % 24, (r + 1) * 24 + s_) for r in range(k - 1) for s_ in range(24)]
        f += [((k - 1) * 24 + s_, (k - 1) * 24 + (s_ + 1) % 24, len(v) - 1) for s_ in range(24)]
        m.add(fxgeo(v, f, col + [YEL], al + [.10]), n)
        side = 1 if a > 1e-6 or (abs(a) < 1e-6 and j % 2) else -1
        em = V(side * .43, -.50, 1.22)
        tiles.append((n, P, em, float(np.linalg.norm(P - em)), math.hypot(a, b), side))
for n, x in (('fx_em1', .425), ('fx_em2', -.425)):
    h = V(x, -.50, 1.22)
    m.bone(n, h, h + V(0, 0, .1), 'arm1.L' if x > 0 else 'arm1.R')
    m.add(star(.36, .07, 6).rot(0, 0, 90).move(*(h + V(.03 * np.sign(x), 0, 0))), n)
    m.add(star(.36, .07, 6).rot(-60, 0, 0).move(*(h + V(.03 * np.sign(x), 0, .03))), n)
m.bone('fx_wave', dome(np.array(0.), np.array(0.)), dome(np.array(0.), np.array(0.)) + V(0, 0, .1), 'root')
for r, w in ((.9, .10), (1.15, .05)):
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    rows = [dome((r + k_) * np.cos(a), (r + k_) * np.sin(a)) + sd * .05 for k_ in (-w, 0, w)]
    f = [(j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i) for j in (0, 1) for i in range(48)]
    m.add(fxgeo(np.vstack(rows), f, [YEL] * 48 + [PALE] * 48 + [YEL] * 48, [0] * 48 + [.9] * 48 + [0] * 48), 'fx_wave')


# ================================================================ stance
def limb(names, dy, dz, body=(0, 0), pitch=0.0, about=(0, 0)):
    """Angles that move the end of a leg by (dy, dz) while the body shifts and pitches. All about X, so they add up."""
    P, K, E = (m.bones[n][0][1:] for n in names)
    rot = lambda p, d: np.array([[math.cos(math.radians(d)), -math.sin(math.radians(d))], [math.sin(math.radians(d)), math.cos(math.radians(d))]]) @ p
    P2 = rot(P - np.array(about), pitch) + about + np.array(body)
    T = E + (dy, dz)
    a, b = np.linalg.norm(K - P), np.linalg.norm(E - K)
    d = T - P2
    D = min(np.linalg.norm(d), (a + b) * .9995)
    bend = np.sign(np.cross(np.append(K - P, 0), np.append(E - K, 0))[2])
    ang = lambda q: math.degrees(math.atan2(q[1], q[0]))
    A = math.degrees(math.acos(np.clip((a * a + D * D - b * b) / (2 * a * D), -1, 1)))
    k2 = ang(d) - bend * A
    up = np.array([math.cos(math.radians(k2)), math.sin(math.radians(k2))]) * a
    lo = ang(d - up)
    r1 = k2 - ang(K - P) - pitch
    r2 = lo - ang(E - K) - r1 - pitch
    w = lambda x: (x + 180) % 360 - 180
    r1, r2 = w(r1), w(r2)
    return {names[0]: (r1, 0, 0), names[1]: (r2, 0, 0), names[2]: (-(r1 + r2 + pitch), 0, 0)}


arm, leg = (lambda q: (f'arm1.{q}', f'arm2.{q}', f'paw.{q}')), (lambda q: (f'leg1.{q}', f'leg2.{q}', f'foot.{q}'))
low, hipc = (0, -.13), tuple(m.bones['hips'][0][1:])
m.stance({'hips': dict(loc=(0, 0, -.13), rot=(7, 0, 0)), 'neck1': (13, 0, 0), 'neck2': (8, 0, 0), 'head': (-22, 0, 0),
          **limb(arm('L'), -.28, 0, low, 7, hipc), **limb(arm('R'), .10, 0, low, 7, hipc),
          **limb(leg('L'), .13, 0, low, 7, hipc), **limb(leg('R'), -.13, 0, low, 7, hipc)})
for q in 'LR':
    m.ik('fore.' + q, arm(q))
    m.ik('hind.' + q, leg(q))
FEET = ['fore.L', 'fore.R', 'hind.L', 'hind.R']

# ================================================================ clips
def clip(name, length, keys, inside, fx=(), **kw):
    """m.clip, with every free effect parked inside the body while it is off, so that not even a speck of it shows."""
    keys = {f: dict(q) for f, q in keys.items()}
    for n, (h, _, parent) in m.bones.items():
        if not n.startswith('fx') or parent != 'root':
            continue
        fr = {0, length}
        for e in fx:
            if e['bone'] == n:
                fr |= {max(e['start'] - 1, 0), min(e['end'] + 1, length)}
        for f in fr:
            keys.setdefault(f, {})[n] = dict(loc=tuple(V(*inside(f)) - h))
    m.clip(name, length, keys, fx=fx, **kw)


sway = [dict(bones=tail, axis='z', amp=7, cycles=1, lag=.13)]
clip('idle', 80, {
    20: {'head': (2, 0, 7), 'neck1': (2, 0, 3)},
    40: {'hips': dict(loc=(0, .012, -.030)), 'chest': (2.5, 0, 0), 'neck1': (-3, 0, 0), 'head': (1, 0, 0), **both('ear', 0, 0, 0)},
    46: {**both('ear', -10, 0, 0)}, 50: {**both('ear', 4, 0, 0)}, 54: {**both('ear', 0, 0, 0)},
    60: {'head': (0, 0, -6), 'neck1': (0, 0, -3)},
}, lambda f: (0, 0, 1.12), wave=sway, loop=True)

crouch = {'sp1': (-5, 0, 0), 'sp2': (-3, 0, 0), 'chest': (9, 0, 0), 'neck1': (5, 0, 0), 'neck2': (2, 0, 0), 'head': (-14, 0, 0), **both('ear', -34, 0, 10)}
curl = lambda *a: {b: (x, 0, 0) for b, x in zip(tail + ['plug'], a)}
fly = dict(zip(FEET, [None] * 4))
keys = {
    12: {'hips': dict(loc=(0, .20, -.17), rot=(1, 0, 0)), **crouch, **curl(16, 10, 12, 12, 10, 8, 4)},
    22: {'hips': dict(loc=(0, .28, -.24), rot=(3, 0, 0)), **crouch, **curl(20, 12, 14, 16, 16, 14, 8)},
    # take-off: everything stretches
    27: {'hips': dict(loc=(0, -.70, .28), rot=(-20, 0, 0)), 'sp1': (4, 0, 0), 'sp2': (4, 0, 0), 'chest': (-2, 0, 0), 'neck1': (6, 0, 0),
         'neck2': (4, 0, 0), 'head': (8, 0, 0), **both('ear', -44, 0, 12), **curl(-14, -8, -8, -6, 0, 0, 0),
         **both('arm1', -62, 0, -6), **both('arm2', -18, 0, 0), **both('paw', 26, 0, 0),
         **both('leg1', 46, 0, 0), **both('leg2', -34, 0, 0), **both('foot', 48, 0, 0)},
    # first claw drawn back
    30: {'hips': dict(loc=(0, -1.35, .46), rot=(-10, 0, -12)), 'sp1': (0, 0, 4), 'sp2': (0, 0, 4), 'chest': (-8, 8, -14), 'neck1': (8, 0, 6),
         'neck2': (4, 0, 6), 'head': (6, 0, 12), 'jaw': (14, 0, 0), **both('ear', -40, 0, 12), **curl(-4, -6, -8, -6, 0, 0, 0),
         'arm1.R': (-112, 0, 16), 'arm2.R': (-24, 0, 0), 'paw.R': (-20, 0, 0), 'arm1.L': (-48, 0, -10), 'arm2.L': (-40, 0, 0), 'paw.L': (30, 0, 0),
         **both('leg1', 20, 0, 0), **both('leg2', -6, 0, 0), **both('foot', 40, 0, 0)},
    # first slash lands
    33: {'hips': dict(loc=(0, -1.62, .40), rot=(4, 0, 12)), 'sp1': (3, 0, 5), 'sp2': (3, 0, 5), 'chest': (8, -8, 16), 'neck1': (4, 0, -8),
         'neck2': (0, 0, -8), 'head': (-10, 0, -14), 'jaw': (18, 0, 0), **both('ear', -30, 0, 8), **curl(14, 8, 6, 4, 0, 0, 0),
         'arm1.R': (-46, 0, 34), 'arm2.R': (-22, 0, 0), 'paw.R': (34, 0, 0), 'arm1.L': (-104, 0, -18), 'arm2.L': (-26, 0, 0), 'paw.L': (-20, 0, 0),
         **both('leg1', -14, 0, 0), **both('leg2', 14, 0, 0), **both('foot', 16, 0, 0)},
    # second slash
    37: {'hips': dict(loc=(0, -1.72, .16), rot=(8, 0, -10)), 'sp1': (3, 0, -4), 'sp2': (3, 0, -4), 'chest': (6, 8, -14), 'neck1': (2, 0, 8),
         'neck2': (0, 0, 6), 'head': (-14, 0, 12), 'jaw': (14, 0, 0), **both('ear', -24, 0, 8), **curl(20, 10, 6, 4, 0, 0, 0),
         'arm1.L': (-44, 0, -32), 'arm2.L': (-20, 0, 0), 'paw.L': (34, 0, 0), 'arm1.R': (-20, 0, 6), 'arm2.R': (-10, 0, 0), 'paw.R': (20, 0, 0),
         **both('leg1', -10, 0, 0), **both('leg2', 8, 0, 0), **both('foot', 4, 0, 0)},
    42: {'hips': dict(loc=(0, -1.72, -.12), rot=(4, 0, 0)), 'sp1': (-4, 0, 0), 'sp2': (-2, 0, 0), 'chest': (6, 0, 0), 'neck1': (10, 0, 0),
         'neck2': (2, 0, 0), 'head': (-18, 0, 0), 'jaw': (6, 0, 0), **both('ear', -16, 0, 6), **curl(26, 14, 10, 6, 0, 0, 0), **both('arm1', 0), **both('leg1', 0)},
    49: {'hips': dict(loc=(0, -1.62, -.15), rot=(2, 0, 0)), 'sp1': (-4, 0, 0), 'sp2': (-2, 0, 0), 'chest': (6, 0, 0), 'neck1': (8, 0, 0),
         'neck2': (2, 0, 0), 'head': (-15, 0, 0), 'jaw': (0, 0, 0), **both('ear', -8, 0, 4), **curl(14, 10, 6, 4, 0, 0, 0)},
    56: {'hips': dict(loc=(0, -.80, .20), rot=(8, 0, 0)), 'sp1': (4, 0, 0), 'sp2': (4, 0, 0), 'chest': (2, 0, 0), 'neck1': (0, 0, 0), 'head': (-6, 0, 0),
         **both('ear', -20, 0, 4), **curl(10, 4, 0, 0, 0, 0, 0)},
    63: {'hips': dict(loc=(0, .06, -.06), rot=(-2, 0, 0)), 'sp1': (-2, 0, 0), 'sp2': (-2, 0, 0), 'chest': (4, 0, 0), 'neck1': (6, 0, 0), 'head': (-8, 0, 0),
         **both('ear', -4, 0, 0), **curl(-6, -4, -4, 0, 0, 0, 0)},
}
fx = [dict(bone='fx_spark', start=6, peak=9, hold=11, end=15), dict(bone='fx_pad', start=9, peak=20, hold=25, end=31, scale=1),
      dict(bone='fx_trail', start=26, peak=30, hold=33, end=39), dict(bone='fx_land', start=39, peak=44, hold=45, end=50, scale=.9),
      dict(bone='fx_hit', start=31, peak=33, hold=35, end=40)]
for i in range(len(runs)):  # the charge runs from plug to nose, then the whole line stays lit until the blow
    fx.append(dict(bone=f'fx_run{i}', start=8 + int(i * .75), peak=10 + int(i * .75), hold=34, end=40))
for i, n in enumerate(bolts):
    s0 = 13 + 2 * i
    fx.append(dict(bone=n, start=s0, peak=s0 + 1, hold=s0 + 3, end=s0 + 5))
for i, (n, d) in enumerate(shards):
    keys[33].update({n: dict(loc=(0, 0, 0))})
    for f, k in ((36, .75), (44, 1.0)):
        keys.setdefault(f, {})[n] = dict(loc=tuple(d * k), rot=(40 * k, 0, 60 * k))
    fx.append(dict(bone=n, start=33, peak=36, hold=36, end=44))
for n, s0, h0 in (('fx_slash1', 29, 37), ('fx_slash2', 32, 39)):
    for f, r in zip((s0, s0 + 3, h0, h0 + 5), slashes[n]):
        keys.setdefault(f, {})[n] = dict(rot=r)
    fx.append(dict(bone=n, start=s0, peak=s0 + 3, hold=h0, end=h0 + 5))
step = {}
for k, n in enumerate(FEET):
    hind = n.startswith('hind')
    off = -1.72
    step[n] = {(25 if hind else 23): 1, (28 if hind else 25): 0, 38: 0, 41: 1,
               24: (0, 0, 0), 40: (0, off, 0), 49 + (0 if hind else 1): (0, off, 0), 56: (0, off * .48, .34), (62 if hind else 63): (0, 0, 0)}
clip('attack', 72, keys, lambda f: (0, .2 if f < 27 or f > 58 else -1.5, .95), fx=fx, wave=[dict(bones=tail, axis='z', amp=9, cycles=2, lag=.12)], hit=33, ik=step)

brace = {'hips': dict(loc=(0, .16, -.08), rot=(3, 0, 0)), 'sp1': (-3, 0, 0), 'sp2': (-2, 0, 0), 'chest': (4, 0, 0), 'neck1': (7, 0, 0), 'neck2': (4, 0, 0),
         'head': (-10, 0, 0), **both('ear', -30, 0, 10), **curl(20, 14, 14, 14, 8, 4, 0)}
hitp = {**brace, 'hips': dict(loc=(0, .27, -.11), rot=(4, 0, 0)), 'head': (-10, 0, 0), **both('ear', -40, 0, 12), **curl(26, 16, 16, 14, 8, 4, 0)}
keys, fx = {9: dict(brace), 25: dict(brace), 29: dict(hitp), 38: dict(brace), 48: dict(brace)}, []
for n, P, em, d, r, side in tiles:
    s0 = 5 + int(round(4.5 * (d - .9)))
    s0 = max(4, min(s0, 12))
    e0 = 58 - (s0 - 4)
    for f, k in ((s0, 1.0), (s0 + 4, 0), (e0 - 5, 0), (e0, 1.0)):
        keys.setdefault(f, {})[n] = dict(loc=tuple((em - P) * k), rot=(0, 0, side * 85 * k))
    w0 = 27 + int(round(r * 4))  # a ripple runs outward from the blow
    for f, sc in ((w0, 1), (w0 + 2, .80), (w0 + 5, 1.04), (w0 + 8, 1)):
        keys.setdefault(f, {})[n] = dict(scale=sc)
    fx.append(dict(bone=n, start=s0, peak=s0 + 4, hold=e0 - 5, end=e0))
for n in ('fx_em1', 'fx_em2'):
    fx += [dict(bone=n, start=2, peak=5, hold=11, end=16)]
fx.append(dict(bone='fx_wave', start=26, peak=31, hold=31, end=36, scale=1.15))
clip('defend', 64, keys, lambda f: (0, .15, 1.05), fx=fx, wave=[dict(bones=tail, axis='z', amp=6, cycles=1, lag=.12)], guard=(15, 47),
       ik={'fore.L': {5: (.03, -.05, .08), 9: (.07, -.10, 0), 52: (.07, -.10, 0), 57: (.03, -.05, .06), 61: (0, 0, 0)},
           'fore.R': {5: (0, 0, 0), 8: (-.04, -.02, .08), 12: (-.07, -.05, 0), 54: (-.07, -.05, 0), 58: (-.03, 0, .06), 62: (0, 0, 0)}})

# summon: it lies flat and dark, the charge runs from plug to nose, and it springs awake
def lie(down, back, pitch):
    """Legs folded under a body that lies `down` lower, feet where they always stand (added to the stance)."""
    b, st = (back, low[1] - down), m._stance
    q = {**limb(arm('L'), -.28, 0, b, 7 + pitch, hipc), **limb(arm('R'), .10, 0, b, 7 + pitch, hipc),
         **limb(leg('L'), .13, 0, b, 7 + pitch, hipc), **limb(leg('R'), -.13, 0, b, 7 + pitch, hipc)}
    return {'hips': dict(loc=(0, back, -down), rot=(pitch, 0, 0)), **{n: (r[0] - st[n]['rot'][0], 0, 0) for n, r in q.items()}}


asleep = {'neck1': (22, 0, 0), 'neck2': (12, 0, 0), 'head': (-20, 0, 0), **both('ear', -52, 0, 14), **curl(-34, -20, -10, 4, 10, 12, 8)}
still = {b: (0, 0, 7 * math.sin(-2 * math.pi * .13 * i)) for i, b in enumerate(tail)}  # the tail as idle's first picture has it
stand = {b: (0, 0, 0) for b in ('sp1', 'sp2', 'chest', 'neck1', 'neck2', 'head', 'jaw', 'plug', 'ear.L', 'ear.R')}
keys = {
    0: {**lie(.40, .06, 0), **asleep},
    13: {'hips': dict(loc=(0, .06, -.40)), **asleep},
    20: {'hips': dict(loc=(0, .10, -.43), rot=(2, 0, 0)), 'chest': (4, 0, 0), 'neck1': (14, 0, 0), 'neck2': (8, 0, 0), 'head': (-22, 0, 0),
         **both('ear', -30, 0, 10), **curl(6, 8, 10, 12, 10, 8, 4)},
    # the spring: all four paws leave the ground
    27: {'hips': dict(loc=(0, -.02, .24), rot=(-9, 0, 0)), 'sp1': (-5, 0, 0), 'sp2': (-5, 0, 0), 'chest': (-6, 0, 0), 'neck1': (-8, 0, 0), 'neck2': (-4, 0, 0),
         'head': (10, 0, 0), 'jaw': (4, 0, 0), **both('ear', -12, 0, 4), **curl(-16, -12, -10, -8, 0, 0, 0)},
    # it lands wide and snarls
    33: {'hips': dict(loc=(0, .02, -.20), rot=(1, 0, 0)), 'sp1': (-3, 0, 0), 'sp2': (-3, 0, 0), 'chest': (7, 0, 0), 'neck1': (8, 0, 0), 'neck2': (2, 0, 0),
         'head': (-18, 0, 0), 'jaw': (10, 0, 0), **both('ear', -34, 0, 10), **curl(24, 16, 14, 14, 10, 8, 4)},
    38: {'hips': dict(loc=(0, .03, -.10), rot=(-3, 0, 0)), 'sp1': (-2, 0, 0), 'sp2': (-2, 0, 0), 'chest': (-3, 0, 4), 'neck1': (-7, 0, 5), 'neck2': (-3, 0, 4),
         'head': (4, 0, 8), 'jaw': (20, 0, 0), **both('ear', -24, 0, 8), **curl(20, 14, 12, 12, 10, 8, 4)},
    43: {'hips': dict(loc=(0, .02, -.05), rot=(-1, 0, 0)), 'sp1': (0, 0, 0), 'sp2': (0, 0, 0), 'chest': (0, 0, -2), 'neck1': (-3, 0, -3), 'neck2': (0, 0, -2),
         'head': (2, 0, -6), 'jaw': (12, 0, 0), **both('ear', -8, 0, 2), **curl(8, 6, 4, 4, 2, 2, 0)},
    54: {'hips': dict(loc=(0, 0, 0)), **stand, **still},
}
fx = [dict(bone='fx_spark', start=5, peak=8, hold=10, end=14), dict(bone='fx_pad', start=30, peak=35, hold=39, end=46)]
for i in range(len(runs)):  # the line lights up piece by piece and sinks back once it stands
    fx.append(dict(bone=f'fx_run{i}', start=7 + int(i * .75), peak=9 + int(i * .75), hold=42, end=50))
for i, n in enumerate(bolts):
    s0 = 32 + int(1.5 * i)
    fx.append(dict(bone=n, start=s0, peak=s0 + 1, hold=s0 + 3, end=s0 + 5))
hop = {n: {23 + (n[0] == 'h'): (0, 0, 0), 28: (0, 0, .30 if n[0] == 'f' else .20), 32 + (n[0] == 'h'): (0, 0, 0)} for n in FEET}
clip('summon', 54, keys, lambda f: (0, .05, .72 if f < 24 else 1.0), fx=fx, ik=hop)

if __name__ == '__main__':
    m.finish(soft=1, ao=.28, ao_dist=.3, ao_tint='#4a4a86', card=dict(clip='attack', frame=22, yaw=35, pitch=12, zoom=1.06, shift=(.01, -.05)))
