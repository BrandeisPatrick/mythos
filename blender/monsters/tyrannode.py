"""Tyrannode, Rex of the Last Gate: a cyber tyrant in a few big shells of black lacquer, with light-blade teeth and hologram fins.

The panel kit (Skin, shell, strip, band) is the one from voltlynx and apix: panels and lines are laid on smooth swept skins.
The fins are see-through, so they hang on fx bones that every clip keeps switched on (see `clip`). The great jaw of the
attack is drawn from the monster's own skull skins, 2.1 times as large.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

REACH = 4.9                                                            # metres of its own: the head and the great jaw go far ahead of the feet
m = Monster('tyrannode', 'Tyrannode, Rex of the Last Gate', deck='Tech', attribute='LIGHT', type='Machine', level=8,
            atk=3000, defense=2000, accent='#4fd8ff', range='melee', reach=REACH,
            lore='The old kings of the earth were not extinct, only offline. It guards the last gate of the network, '
                 'and it has never once asked an intruder for the password.')

V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)

LACK, LACK2 = '#262b34', '#090a0e'  # black lacquer, lit to shaded: the whole Tech deck is black, colour only in its light
GRAPH, GRAPH2 = '#7d8796', '#363d48'
FRAME, FRAME2 = '#272c35', '#535c6a'  # the steel frame between the shells, a tone lighter than they are
CYAN, BLUE, VIOLET, PALE = '#1fe9ff', '#4c86ff', '#a93dff', '#effbff'
GLOW = 'glow:#8fdcff'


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


# This one is large: the same smoothness needs a coarser step.
_shell, _strip = shell, strip
shell = lambda S_, o, *a, **k: _shell(S_, o, *a, **{'step': .062, **k, 'inner': min(k.get('inner', 3), 3)})
strip = lambda S_, o, *a, **k: _strip(S_, o, *a, **{'step': .075, **k})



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


def spectrum(t):
    """0 = cyan, 1 = violet."""
    t = np.clip(np.asarray(t, float), 0, 1)
    return np.where((t < .5)[..., None], mix(CYAN, BLUE, np.minimum(t * 2, 1)), mix(BLUE, VIOLET, np.maximum(t * 2 - 1, 0)))


along_ = lambda y: (np.asarray(y, float) + 2.1) / 5.3  # head to tail


def lit(g, t=None):
    g.use(GLOW)
    g.col[:, :3] = spectrum(along_(g.v[:, 1]) if t is None else np.full(len(g.v), t))
    return g


lacquer = lambda g: tone(g, 'gem', LACK, LACK2, -.1, .95, .8)
graph = lambda g: tone(g, 'metal', GRAPH, GRAPH2, -.6, .7, 1)
gloss = lambda g: tone(g, 'gem', '#262930', '#0b0c0f', -.7, .4, 1)
rubber = lambda g: tone(g, 'skin', FRAME2, FRAME, -.95, .15, 1)
pearl = lambda g: tone(g, 'gem', '#414956', '#171a21', -.2, 1, .9)


def disc(c, axis, R, d, bev=.018, seg=28):
    b = min(d * .55, R * .28)
    rim = [(R - b + b * math.cos(a), d - b + b * math.sin(a)) for a in np.radians((0, 22, 45, 68, 90))]
    g = lathe([(0, 0), (R, 0)] + rim + [(R * .64, d - .004), (R * .56, d - .016), (R * .30, d - .018), (0, d - .018)], 36, sharp=180)
    return g.aim(c, axis)


def halo(c, axis, R0, R1, d, seg=28):
    return lathe([(R0, d), (R1, d), (R1, d + .012), (R0, d + .012)], seg).aim(c, axis)


def pair(bone, *gs, **kw):
    for g in gs:
        m.add(g, bone, mirror=True, **kw)


def one(bone, *gs):
    for g in gs:
        m.add(g, bone)


# ================================================================ skeleton
m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hips', (0, .38, 2.02), (0, .1, 2.06), 'root')
m.bone('spine', (0, .06, 2.10), (0, -.25, 2.2), 'hips')
m.bone('chest', (0, -.28, 2.22), (0, -.75, 2.40), 'spine')
m.bone('neck1', (0, -.80, 2.46), (0, -1.0, 2.70), 'chest')
m.bone('neck2', (0, -1.0, 2.72), (0, -1.16, 2.94), 'neck1')
m.bone('head', (0, -1.20, 3.00), (0, -1.8, 3.02), 'neck2')
m.bone('jaw', (0, -1.42, 2.88), (0, -2.1, 2.78), 'head')
TAIL = [(0, 1.02, 2.05), (0, 1.42, 2.05), (0, 1.80, 2.06), (0, 2.16, 2.12), (0, 2.50, 2.22), (0, 2.82, 2.35), (0, 3.12, 2.50)]
tail = m.chain('tail', TAIL, 'hips')
m.chain('arm', [(.40, -.74, 2.12), (.50, -.58, 1.84), (.47, -.98, 1.76)], 'chest', '.L')
LG = [(.42, .32, 1.98), (.60, -.10, 1.30), (.58, .46, .76), (.58, .24, .22)]
m.chain('leg', LG[:3], 'hips', '.L')
m.bone('foot.L', LG[2], LG[3], 'leg2.L')
m.bone('toes.L', LG[3], (.58, -.10, .08), 'foot.L')
m.mirror_bones()

# ================================================================ torso
TY = [-1.02, -.78, -.42, -.05, .30, .62, .92, 1.16]
torso = Skin(TY, [(0, y, z) for y, z in zip(TY, (2.44, 2.38, 2.26, 2.14, 2.07, 2.05, 2.05, 2.05))],
             [(.27, .28, .30), (.43, .43, .50), (.55, .53, .62), (.50, .50, .54), (.46, .46, .46), (.47, .45, .46), (.36, .36, .38), (.25, .26, .27)], pw=2.3)
m.add(rubber(torso.frame(36, 28)), bones=['hips', 'spine', 'chest'], power=5)
BODY = dict(bones=['hips', 'spine', 'chest'], power=5)
# one white shell from the shoulders over the back to the hips, one breastplate, a calm grey belly
BT = .050
m.add(pearl(plate(torso, [(180, -.96), (143, -.84), (134, -.52), (148, -.24), (180, -.14), (212, -.24), (226, -.52), (217, -.84)], .040, .05, 7, (180, -.55))), **BODY)
m.add(lacquer(plate(torso, [(0, -.99), (62, -.93), (104, -.80), (122, -.50), (112, -.12), (103, .30), (100, .72), (78, 1.06), (0, 1.13), (-78, 1.06), (-100, .72), (-103, .30), (-112, -.12), (-122, -.50), (-104, -.80), (-62, -.93)],
                  BT, .060, 11, (0, .06), .062)), **BODY)
for q in (1, -1):
    m.add(line(torso, [(q * 14, -.24), (q * 48, -.17), (q * 74, -.22)]), **BODY)
    m.add(line(torso, [(q * 86, -.24), (q * 100, -.27), (q * 114, -.36)]), **BODY)
    m.add(line(torso, [(q * 14, .36), (q * 46, .44), (q * 72, .40)]), **BODY)
    m.add(lit(line(torso, [(q * 80, -.80), (q * 81, -.3), (q * 80, .3), (q * 79, .92)], .032, .010)), **BODY)
    for u, v in ((92, -.62), (92, -.54)):
        m.add(bolt(torso, q * u, v), 'chest')

# ================================================================ neck
nk = Skin([0, .3, .65, 1], [(0, -.70, 2.36), (0, -.92, 2.60), (0, -1.10, 2.84), (0, -1.26, 3.04)],
          [(.37, .36), (.335, .32), (.30, .285), (.27, .25)], up=(0, .75, .65), ribs=lambda v: .010 * math.cos(v * 2 * math.pi / .16))
m.add(rubber(nk.frame(30, 30)), bones=['chest', 'neck1', 'neck2', 'head'], power=4)
NECK = dict(bones=['chest', 'neck1', 'neck2', 'head'], power=4)
m.add(lacquer(plate(nk, [(0, -.0), (58, .02), (102, .14), (106, .42), (98, .72), (66, .94), (0, .985), (-66, .94), (-98, .72), (-106, .42), (-102, .14), (-58, .02)], .046, .05, 9, (0, .48), .05)), **NECK)
for q in (1, -1):
    for v in (.36, .66):
        m.add(line(nk, [(q * 16, v), (q * 50, v + .03), (q * 88, v - .02)]), **NECK)

# ================================================================ skull
HK = [0, .15, .38, .62, .92, 1.16, 1.30]
HZ = (3.08, 3.09, 3.09, 3.06, 3.02, 2.985, 2.96)
hd = Skin(HK, [(0, -1.08 - k, z) for k, z in zip(HK, HZ)],
          [(.20, .19, .16), (.34, .27, .20), (.385, .30, .20), (.305, .235, .175), (.250, .200, .165), (.215, .165, .150), (.09, .07, .07)], pw=2.5)
one('head', rubber(hd.frame(36, 28)))
HT = .052
one('head', lacquer(plate(hd, [(0, .02), (56, .05), (92, .16), (99, .36), (97, .62), (99, .95), (94, 1.16), (60, 1.235), (0, 1.25), (-60, 1.235), (-94, 1.16), (-99, .95), (-97, .62), (-99, .36), (-92, .16), (-56, .05)],
                        HT, .045, 12, (0, .60), .045)))
one('head', graph(hd.frame(40, 6, 1.12, 1.30, .012)))                  # brushed metal at the lips
one('head', lit(line(hd, [(0, .48), (0, .8), (0, 1.12)], .040, .012)))
HTOP = TOP[id(hd)]
EYE = [(73, .625), (62, .50), (52, .315), (62, .33), (74, .47)]
pair('head', gloss(plate(hd, [(78, .70), (58, .56), (46, .27), (62, .25), (82, .46)], HT + .034, .030, 5, (66, .46), .012)),
     lit(plate(hd, EYE, HT + .046, .018, 5, (66, .46), .014), 0).tint(PALE, lambda v, n: smoothstep(-np.linalg.norm((v - v[-1]) * (1, .6, 1.6), axis=1), -.075, -.01)))
# one heavy brow that runs from the snout over the eye into the horn
BR = [(66, .80), (54, .62), (42, .40), (36, .18)]
br = Skin([0, .35, .7, 1], [hd.at(u, v, HT + h) for (u, v), h in zip(BR, (.0, .040, .052, .03))], [(.014, .012), (.056, .048), (.082, .062), (.060, .046)], up=(.35, 0, 1), side=(1, 0, -.3))
pair('head', lacquer(br.frame(20, 18)))
nc = hd.at(50, 1.165, float(HTOP(50, 1.165)) - .006)
pair('head', gloss(ball((.040, .017, .016), 18, 10).rot(0, 0, -28).aim(nc, unit(nc - hd.at(50, 1.165, -.1)), (0, 0, 1))))
for k in range(3):                                                    # three round lights that shrink along the snout
    c_, d_ = hd.at(60, .86 + .080 * k, float(HTOP(60, .86 + .080 * k)) - .003), hd.at(60, .86 + .080 * k, HT + .2)
    R = .034 - .006 * k
    pair('head', graph(lathe([(R * .80, .0), (R * .86, .012), (R * 1.05, .015), (R * 1.24, .010), (R * 1.30, 0)], 24, 1, 180).aim(c_, unit(d_ - c_))),
         lit(lathe([(0, .012), (R * .5, .010), (R * .84, .003)], 20, 1, 180).aim(c_, unit(d_ - c_))))
TOP[id(hd)] = HTOP
pair('head', line(hd, [(88, .62), (74, .72), (52, .80), (30, .80), (14, .74)], .012), line(hd, [(93, .26), (78, .20), (50, .13), (20, .11)], .012))
# two swept horns over the brow
def blade(base, tip, w, thick, face, bend=(0, 0, 0), side=(1, 0, 0), top=.35, root=.72):
    p, q, k = V(*base), V(*tip), V(*bend)
    return Skin([0, top, .68, 1], [p, p + (q - p) * top + k * .8, p + (q - p) * .68 + k, q],
                [(w * root, thick), (w, thick), (w * .70, thick * .8), (w * .16, thick * .22)], up=face, side=side)


hn = blade((.25, -1.40, 3.30), (.44, -.82, 3.62), .075, .050, (.4, .2, 1), (.055, .02, -.02), (1, -.3, 0))
pair('head', lacquer(hn.frame(24, 16, 0, .66)), lit(hn.frame(24, 12, .685, 1.0, -.002)), rubber(hn.frame(18, 4, .64, .70, -.010)), graph(ball((.095, .11, .07), 18, 10).move(.25, -1.39, 3.29)))
pair('head', lacquer(blade((.31, -1.24, 2.98), (.43, -.62, 3.10), .070, .040, (1, .2, .2), (.05, 0, -.02), (0, 0, 1)).frame(24, 16)))

# jaw
JK = [0, .25, .60, .90, 1.0]
jw = Skin(JK, [(0, -1.34 - .92 * k, z) for k, z in zip(JK, (2.84, 2.80, 2.76, 2.755, 2.765))],
          [(.27, .06, .15), (.285, .05, .175), (.225, .045, .15), (.180, .045, .125), (.09, .03, .06)], pw=2.6)
one('jaw', rubber(jw.frame(32, 20)), lit(shell(jw, [(-34, .22), (34, .22), (26, .86), (-26, .86)], .010, .05, inner=3), .72))
one('jaw', lacquer(plate(jw, [(180, .03), (232, .01), (276, .06), (284, .50), (278, .93), (236, .975), (180, .985), (124, .975), (82, .93), (76, .50), (84, .06), (128, .01)], .042, .04, 9, (180, .52), .045)))
pair('jaw', line(jw, [(104, .10), (108, .40), (112, .72), (140, .88)], .012))
pair('head', graph(disc((.335, -1.42, 2.90), (1, 0, 0), .105, .075)), lit(halo((.335, -1.42, 2.90), (1, 0, 0), .052, .066, .066), .1))


# teeth: blades of light in an even row
def tooth(p, d, L, w, t):
    g = tube(np.array([p - d * .02, p + d * L * .45, p + d * L * .84, p + d * L]), np.array([w * .82, w * .70, w * .36, w * .14]), 8, 2, up=(1, 0, 0), sharp=180)
    g.use(GLOW)
    k = smoothstep(np.linalg.norm(g.v - p, axis=1), 0, L)
    g.col[:, :3] = spectrum(np.array(t)) * (1 - k[:, None]) + rgb(PALE) * k[:, None]
    return g


for i in range(8):
    v = .66 + .068 * i
    L = .125 + .075 * math.sin(math.pi * min(1, (i + 1.4) / 5.2)) if i < 6 else .13
    pair('head', tooth(hd.at(104, v, .012), unit((.10, -.05, -1)), L, .034, .05))
pair('head', tooth(hd.at(118, 1.205, .0), unit((.03, -.12, -1)), .12, .030, .05))
for i in range(7):
    v = .36 + .088 * i
    pair('jaw', tooth(jw.at(74, v, .004), unit((.10, -.05, 1)), .105 + .045 * math.sin(math.pi * (i + 1) / 7), .030, .35))

# ================================================================ arms: small folded cannons
a1 = Skin([0, .5, 1], [(.40, -.74, 2.12), (.475, -.68, 1.99), (.50, -.58, 1.84)], [(.12, .11), (.125, .115), (.09, .085)], up=(1, 0, .3), side=(0, -1, 0))
pair('arm1.L', rubber(a1.frame(20, 10)), lacquer(shell(a1, [(-85, .06), (0, .0), (85, .06), (88, .60), (0, .86), (-88, .60)], .034, .04)))
pair('arm2.L', graph(ball(.095, 24, 14).move(.50, -.58, 1.84)))
cd = unit((-.05, -1, -.12))
ca = lambda g: g.aim((.50, -.60, 1.835), cd)
pair('arm2.L', lacquer(ca(lathe([(0, -.06), (.07, -.05), (.105, .0), (.118, .10), (.118, .24), (.105, .30), (.088, .315), (0, .315)], 28, 2, sharp=180))),
     graph(ca(lathe([(.09, .30), (.082, .33), (.078, .50), (.092, .515), (.092, .56), (.080, .575), (.058, .575), (.054, .54), (0, .52)], 28, 2, sharp=180))),
     lit(ca(lathe([(0, .528), (.052, .545), (.040, .552), (0, .556)], 24)), 0), lit(ca(ring(.119, .012, 36, 8).move(0, 0, .17)), .1))

# ================================================================ legs
HB = LG
th = Skin([0, .30, .66, 1], [(.36, .46, 2.32), (.51, .30, 1.94), (.61, .06, 1.56), (.60, -.10, 1.28)],
          [(.22, .12), (.45, .24), (.35, .22), (.20, .165)], up=(1, 0, .12), side=(0, -1, 0), pw=2.15)
pair('leg1.L', rubber(th.frame(30, 20)),
     lacquer(plate(th, [(-10, -.01), (52, .03), (98, .20), (108, .44), (84, .74), (4, .90), (-74, .84), (-104, .56), (-98, .26), (-58, .05)], .056, .06, 10, (2, .42), .055)),
     lit(line(th, [(-32, .14), (-46, .30), (-38, .48), (4, .62), (52, .57)], .034, .010), .55),
     line(th, [(-88, .60), (-50, .74), (4, .80), (62, .72)]))
c_, d_ = th.at(24, .30, float(TOP[id(th)](24, .30))), unit(th.at(24, .30, .2) - th.at(24, .30, .1))    # a round lens set deep in the thigh
pair('leg1.L', graph(lathe([(.074, -.02), (.076, .006), (.086, .020), (.102, .024), (.118, .016), (.124, -.02)], 36, 1, 180).aim(c_, d_)),
     gloss(lathe([(0, -.006), (.050, -.004), (.076, .006)], 32, 1, 180).aim(c_, d_)), lit(lathe([(.040, -.002), (.050, .007), (.058, -.001)], 32, 1, 180).aim(c_, d_), .5),
     lit(lathe([(0, .008), (.014, .006), (.020, -.004)], 20, 1, 180).aim(c_, d_), .5))
sh = Skin([0, .3, .7, 1], [(.60, -.12, 1.32), (.60, .05, 1.14), (.585, .31, .90), (.58, .46, .75)],
          [(.155, .18), (.195, .230), (.145, .155), (.115, .120)], up=(0, -.6, -.8), side=(1, 0, 0), pw=2.15)
pair('leg2.L', rubber(sh.frame(26, 18)),
     lacquer(plate(sh, [(0, .02), (66, .05), (124, .20), (134, .46), (112, .74), (0, .86), (-112, .74), (-134, .46), (-124, .20), (-66, .05)], .046, .045, 8, (0, .44), .03)),
     line(sh, [(-86, .62), (-40, .70), (0, .72), (40, .70), (86, .62)], .012),
     lit(line(sh, [(0, .16), (0, .38), (0, .58)], .032, .010), .6),
     graph(disc((.815, -.115, 1.31), (1, 0, 0), .165, .095)), lit(halo((.815, -.115, 1.31), (1, 0, 0), .083, .102, .086), .55))
mt = Skin([0, .5, 1], [(.58, .48, .80), (.58, .38, .50), (.58, .25, .22)], [(.120, .125), (.118, .120), (.145, .145)], up=(0, -1, -.3), side=(1, 0, 0), pw=2.2)
pair('foot.L', rubber(mt.frame(22, 10)), lacquer(plate(mt, [(0, .04), (84, .10), (118, .34), (104, .70), (0, .90), (-104, .70), (-118, .34), (-84, .10)], .038, .035, 6, (0, .46), .02)),
     graph(disc((.67, .46, .76), (1, 0, 0), .12, .07)))
hl = blade((.58, .30, .24), (.58, .68, .07), .075, .065, (0, .3, 1), (0, 0, .03))
pair('foot.L', lacquer(hl.frame(20, 14)))
pair('toes.L', graph(ball((.17, .19, .11), 24, 12).move(.58, .20, .14)))
for a, L in ((-26, 1.24), (0, 1.36), (26, 1.24)):
    d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
    b = V(.58, .20, .145)
    T = Skin([0, .35, .75, 1], [b, b + d * .17 * L + V(0, 0, .015), b + d * .33 * L - V(0, 0, .02), b + d * .42 * L - V(0, 0, .045)],
             [(.100, .100), (.115, .105), (.095, .082), (.062, .054)], up=(0, 0, 1), side=(-d[1], d[0], 0), pw=2.3)
    c = b + d * .41 * L - V(0, 0, .045)
    pair('toes.L', rubber(T.frame(16, 8)), lacquer(plate(T, [(0, .06), (76, .16), (98, .46), (84, .84), (0, .97), (-84, .84), (-98, .46), (-76, .16)], .026, .025, 4, (0, .52), bulge=.016, step=.058)),
         line(T, [(-62, .60), (0, .66), (62, .60)], .010),
         lit(tube([c - d * .02, c + d * .08 + V(0, 0, .002), c + d * .19 - V(0, 0, .036), c + d * .245 - V(0, 0, .060)], [(.050, .048), (.046, .046), (.026, .026), (.010, .010)], 16, 4, sharp=180), .75))

# ================================================================ tail: even bands, white above, indigo below
nT = len(TAIL)
tl = Skin(np.arange(float(nT)), TAIL, [(r, r) for r in (.285, .235, .192, .155, .122, .092, .060)], up=(0, -.1, 1))
m.add(rubber(tl.frame(24, 40, 0, nT - 1)), bones=['hips'] + tail, power=6)
for i in range(6):
    v0, v1 = i + .02, i + 1.07 if i < 5 else i + .98
    k = 1 - .10 * i
    g = band(tl, v0, v1, .020 * k, .046 * k, 32, 8, .020 * k)
    n = g.normals()
    lacquer(g).tint(GRAPH, smoothstep(-n[:, 2], .15, .60))
    one(tail[i], g)
    pair(tail[i], lit(strip(tl, [(76, v0 + .12), (76, v1 - .14)], .032 * (.5 + .5 * k), .056 * k + .006, base=.02, taper=(.35, .35))))
e = V(*TAIL[-1])
ed = unit(e - V(*TAIL[-2]))
sp = Skin([0, .22, .6, 1], [e - ed * .04, e + ed * .10, e + ed * .32, e + ed * .62], [(.07, .06), (.135, .055), (.10, .040), (.018, .010)], up=(0, -.4, 1))
one(tail[-1], lacquer(sp.frame(28, 14, 0, .42)), lit(sp.frame(28, 14, .45, 1.0, -.002), 1), rubber(sp.frame(20, 4, .40, .48, -.010)))

# ================================================================ effects kit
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


SP = lambda t: tuple(spectrum(np.array(float(t))))


def bricks(P, ts, us, col, al, gap=.10, fill=1.0):
    """Glowing bricks on a sheet P(u, t): ts = heights of the rows, us(row) -> edges along the row. Bright frame, clear heart."""
    v, f, c, a = [], [], [], []
    for r in range(len(ts) - 1):
        e = us(r)
        for j in range(len(e) - 1):
            u0, u1, t0, t1 = e[j], e[j + 1], ts[r], ts[r + 1]
            um, tm = (u0 + u1) / 2, (t0 + t1) / 2
            s = len(v)
            for q, cc, aa in ((1 - gap, 0, .95), (1 - gap * 2.6, 1, 1.0), (1 - gap * 3.4, 0, min(.45 * fill, .85)), (.02, 0, min(.16 * fill, .8))):
                for su, st in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    # the frame keeps an even width whatever the shape of the brick
                    w, h = np.linalg.norm(P(u1, tm) - P(u0, tm)), np.linalg.norm(P(um, t1) - P(um, t0))
                    k = min(w, h) * (1 - q) / 2
                    uu = um + su * max((u1 - u0) / 2 * (1 - 2 * k / max(w, 1e-6)), 0) if q > .1 else um
                    tt = tm + st * max((t1 - t0) / 2 * (1 - 2 * k / max(h, 1e-6)), 0) if q > .1 else tm
                    v.append(P(uu, tt))
                    cl = col(um, tm)
                    c.append(tuple(rgb(PALE) * .75 + np.array(cl) * .25) if cc else cl), a.append(aa * al)
            for i in range(3):
                for k in range(4):
                    f.append((s + i * 4 + k, s + i * 4 + (k + 1) % 4, s + (i + 1) * 4 + (k + 1) % 4, s + (i + 1) * 4 + k))
    return fxgeo(np.array(v), f, c, a)


# ================================================================ hologram fins: open pairs, from the head to the tail
FINS = []


def fin(bone, S_, v, L, H, lean=26):
    """A pair of swept fins that stand like an open book. L: length at the root, H: height."""
    i = len(FINS)
    a, b = S_.at(0, v, .02), S_.at(0, v + L / S_.kv, .02)
    ax = unit(b - a)
    up = unit(np.cross(V(1, 0, 0), ax))
    up = up if up[2] > 0 else -up
    n = f'fx_fin{i}'
    m.bone(n, (a + b) / 2, (a + b) / 2 + up * .2, bone)
    # solid root: a dark socket with a light seam
    c0 = (a + b) / 2
    so = Skin([0, .5, 1], [a - ax * .02, c0, b + ax * .02], [(.035, .035), (.058, .062), (.030, .030)], up=up, side=(1, 0, 0), pw=2.4)
    one(bone, gloss(so.frame(14, 7)))
    t0 = float(along_(c0[1]))
    for s in (1, -1):
        d = up * math.cos(math.radians(lean)) + V(s, 0, 0) * math.sin(math.radians(lean))
        o = V(s * .022, 0, 0) + up * .03

        def P(u, t, o=o, d=d):
            mid = L * (.50 + .22 * t + .34 * t * t)       # a leaf that sweeps back, round at its tip
            half = L * .50 * (1 - .30 * t) * math.sqrt(max(1 - t ** 3.4, 0))
            return a + o + ax * (mid + half * (2 * u - 1)) + d * H * t + V(s * .10 * H * math.sin(math.pi * u) * (1 - .5 * t), 0, 0)
        tt, uu = 1 - (1 - np.linspace(0, 1, 11)) ** 1.6, np.linspace(0, 1, 7)
        rows = [np.array([P(u, t) for u in uu]) for t in tt]
        m.add(grid(rows, [SP(t0 * .75 + .30 * t) for t in tt], [(.20 + .34 * abs(2 * uu - 1) ** 2.5) * (.75 + .25 * t) for t in tt]), n)
        for q_, w_ in ((.36, .010), (.66, .008)):                      # two fine bars of light across the leaf
            m.add(grid([np.array([P(u, q_ + e + .05 * math.sin(math.pi * u)) + V(s * .003, 0, 0) for u in np.linspace(.04, .96, 9)]) for e in (-w_ / H, 0, w_ / H)], [SP(t0), PALE, SP(t0)], [0, .9, 0]), n)
        q = np.array([P(0, t) for t in tt] + [P(1, t) for t in tt[-2::-1]])     # a crisp soft rim
        c = q.mean(0)
        w = lambda k: q + (c - q) / np.linalg.norm(c - q, axis=1, keepdims=True) * k
        m.add(grid([w(-.004), w(.008), w(.024)], [PALE, PALE, SP(t0)], [.95, 1, .0]), n)
    FINS.append((n, t0, bone))


fin('head', hd, .10, .32, .34)
fin('neck1', nk, .30, .30, .50)
fin('neck2', nk, .62, .28, .44)
fin('chest', torso, -.88, .34, .66)
fin('chest', torso, -.52, .37, .80)
fin('spine', torso, -.14, .37, .86)
fin('hips', torso, .24, .35, .80)
fin('hips', torso, .60, .31, .70)
fin('hips', torso, .90, .24, .58)
for i, (v, L, H) in enumerate(((.35, .25, .50), (1.10, .24, .43), (1.90, .22, .36), (2.70, .19, .29), (3.50, .16, .22), (4.30, .12, .16))):
    fin(tail[int(v)], tl, v, L, H)


def panel(w, h, col, al=1.0):
    """One square data tile in the XZ plane that faces -Y."""
    return bricks(lambda u, t: V((u - .5) * w, 0, (t - .5) * h), [0, 1], lambda r: np.array([0, 1.]), lambda u, t: col, al, .18, 3)


def star(R, r, n=4, turn=0, col=CYAN):
    v, al = [(0, 0, 0)], [1.0]
    for i in range(2 * n):
        t = math.radians(turn + 180 * i / n)
        q = R if i % 2 == 0 else r
        v.append((q * math.cos(t), 0, q * math.sin(t)))
        al.append(.15 if i % 2 == 0 else .85)
    f = [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)]
    return fxgeo(v, f, [PALE] + [col] * (2 * n), al)


def hoop(R, w, col, al=1.0, sides=48, sq=0.0):
    """A flat ring in the XZ plane; sq > 0 pulls it towards a rounded square."""
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    p = 2 / (2 + sq)
    d = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** p, 0 * a, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** p], 1)
    return grid([d * (R - w), d * (R - w * .4), d * R], [col, PALE, col], [0, al, al * .8], True)


# flat effects lie back so far that both battle cameras, front and rear, see their face
place = lambda g, p: g.aim(p, unit((0, .87, .50)), (0, -.50, .87))

# roar: two rings of data tiles
MOUTH = V(0, -2.35, 3.30)
for k, (N, R, s) in enumerate(((12, .95, .27), (16, 1.45, .27))):
    n = f'fx_roar{k}'
    m.bone(n, MOUTH - V(0, .25 * k, 0), MOUTH + V(0, -.25 * k, .2), 'root')
    for i in range(N):
        a = 360 * i / N
        g = panel(s * 1.5, s, SP(.5 + .5 * math.sin(math.radians(a)) if k else i / N)).move(0, 0, R).rot(0, a, 0)
        m.add(place(g, MOUTH - V(0, .25 * k, 0)), n)
    m.add(place(hoop(R * .76, .09, SP(.15 + .6 * k)), MOUTH - V(0, .25 * k, 0)), n)
    m.add(place(hoop(R * 1.24, .08, SP(.35 + .6 * k), .9), MOUTH - V(0, .25 * k, 0)), n)

# steps: a square of light under each footfall
STEPS = [(-.58, -.17), (.58, -1.22), (-.58, -.65)]
for k, (x, y) in enumerate(STEPS):
    n = f'fx_step{k}'
    m.bone(n, (x, y, .02), (x, y, .12), 'root')
    for R, w, t in ((.62, .12, .1), (.40, .06, .5)):
        m.add(hoop(R, w, SP(t + .15 * k), 1, 48, 3).rot(90, 0, 0).move(x, y, .025), n)

# the great jaw: the monster's own skull and jaw in light, 2.1 times as large
BIG, TGT = 2.05, V(0, -3.85, 1.35)
HNG = TGT + V(0, 1.55, .10)
rest = V(0, -1.42, 2.88)
grow = lambda p: (np.asarray(p, float) - rest) * BIG + HNG
for n in ('fx_jawU', 'fx_jawL'):
    m.bone(n, HNG, HNG + V(0, 0, .3), 'root')


def ghost(S_, us, vs, bone, t0, t1):
    """A skin as a net of light bricks with a clear pane behind."""
    P = lambda u, t: grow(S_.at(us[0] + (us[1] - us[0]) * np.asarray(u, float), vs[0] + (vs[1] - vs[0]) * np.asarray(t, float)))
    u, t = np.linspace(0, 1, 29), np.linspace(0, 1, 15)
    al = lambda q: .30 + .35 * np.maximum(np.abs(2 * u - 1), abs(2 * q - 1)) ** 4
    m.add(grid([P(u, np.full(29, q)) for q in t], [SP(t0 + (t1 - t0) * q) for q in t], [al(q) for q in t]), bone)
    for q in (.012, .34, .67, .988):
        m.add(grid([P(u, np.full(29, q + e)) for e in (-.012, 0, .012)], [SP(t0 + (t1 - t0) * q), PALE, SP(t0 + (t1 - t0) * q)], [.2, 1, .2]), bone)
    for q in (.008, .26, .74, .992):
        m.add(grid([P(np.full(15, q + e), t) for e in (-.008, 0, .008)], [SP((t0 + t1) / 2), PALE, SP((t0 + t1) / 2)], [.2, 1, .2]), bone)


def holo(g):
    """Light has no shadow and no ink line: teeth and eyes of the great jaw belong to the effects."""
    g.use('fx')
    g.col[:, 3] = .93
    return g


ghost(hd, (-112, 112), (.10, 1.24), 'fx_jawU', .95, .10)
ghost(jw, (72, 288), (.02, .97), 'fx_jawL', .95, .35)
for s in (1, -1):
    f3 = V(s, 1, 1)
    for i in range(8):
        v = .60 + .078 * i
        L = .20 + .10 * math.sin(math.pi * (i + 1) / 8)
        g = tooth(hd.at(108, v) * f3, unit((.06 * s, -.03, -1)), L, .046, .1)
        g.v = grow(g.v)
        m.add(holo(g), 'fx_jawU')
    for i in range(7):
        g = tooth(jw.at(76, .34 + .093 * i) * f3, unit((.06 * s, -.03, 1)), .16 + .07 * math.sin(math.pi * (i + 1) / 7), .042, .4)
        g.v = grow(g.v)
        m.add(holo(g), 'fx_jawL')
    g = lit(shell(hd, EYE, .030, [.012, .04, .012, .04, .04], inner=3, edge=.010), 0).tint(PALE, lambda v, n: np.full(len(v), .4))
    g.v = grow(g.v)
    m.add(holo(g if s > 0 else g.mirrored()), 'fx_jawU')

# the blow
m.bone('fx_hit', TGT, TGT + V(0, 0, .2), 'root')
for g in (star(1.75, .20, 4, 45, VIOLET), star(1.25, .20, 4, 0), star(.8, .22, 8, 22, BLUE), hoop(1.15, .16, CYAN, 1, 48, 3)):
    m.add(place(g, TGT), 'fx_hit')
m.bone('fx_wave', TGT, TGT + V(0, 0, .2), 'root')
m.add(place(hoop(1.45, .18, VIOLET, 1, 56, 3), TGT), 'fx_wave')
m.add(place(hoop(1.12, .08, CYAN, .9, 56, 3), TGT), 'fx_wave')
bits = []
for k in range(8):
    a = math.radians(45 * k + 20)
    n = f'fx_bit{k}'
    m.bone(n, TGT, TGT + V(0, 0, .1), 'root')
    m.add(place(panel(.34, .22, SP(k / 7)), TGT), n)
    bits.append((n, V(math.cos(a) * 1.9, -.2 + .5 * math.sin(a), 1.25 * math.sin(a) + .25)))

# the firewall: nine columns of bricks on a curve, cyan at the foot and violet at the top
WR_, WC, NR, BH = 3.8, V(0, .25, .16), 6, .43
SPAN = 104


def wall(u, t, h=0.0):
    """u: 0..9 along the wall, t: row; it leans back a little so that the camera sees its face."""
    a = math.radians((u / 9 - .5) * SPAN)
    r = WR_ + h - .16 * t * BH
    return WC + V(math.sin(a) * r, -math.cos(a) * r, t * BH)


cols = []
for c in range(9):
    for part, (r0, r1) in enumerate(((0, 3), (3, NR))):
        n = f'fx_wall{c}{"ab"[part]}'
        P0 = wall(c + .5, r0)
        m.bone(n, P0, P0 + V(0, 0, .2), 'root')
        gs = []
        for r in range(r0, r1):
            sft = .25 if r % 2 else -.25
            top = r == NR - 1
            if top and c in (0, 8):
                continue
            g = bricks(lambda u, t, r=r, sft=sft: wall(c + .5 + sft + (u - .5) * 1.0, r + t), [0, 1], lambda q: np.array([0, 1.]),
                       lambda u, t, r=r: SP(r / (NR - 1)), .95, .15, 2.4)
            m.add(g, n)
        cols.append((n, c, part))
m.bone('fx_ripple', wall(4.5, 3, .1), wall(4.5, 3.4, .1), 'root')
a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
for r, w in ((1.0, .13), (1.35, .06)):
    pts = lambda q: np.array([wall(4.5 + (r + q) * math.cos(x) / (WR_ * math.radians(SPAN) / 9), 3 + (r + q) * math.sin(x) / BH, .08) for x in a])
    m.add(grid([pts(-w), pts(0), pts(w)], [CYAN, PALE, VIOLET], [0, 1, 0], True), 'fx_ripple')
PLANT = (-23.5, -24, -20, -12, -4, 0)


def tip(hip, loc, turns):
    """Where the tail's point is, for turns about X only."""
    R = lambda d: np.array([[1, 0, 0], [0, math.cos(math.radians(d)), -math.sin(math.radians(d))], [0, math.sin(math.radians(d)), math.cos(math.radians(d))]])
    names = ['hips'] + tail
    p, tot = m.bones['hips'][0] + V(*loc), 0
    for n, q, nx in zip(names, [hip] + list(turns), tail + [None]):
        tot += q
        p = p + R(tot) @ ((m.bones[nx][0] if nx else e + ed * .55) - m.bones[n][0])
    return p


TP = tip(7, (0, .22, -.34), PLANT)
print('tail tip', TP.round(2))
TP[2] = .03
m.bone('fx_plant', TP, TP + V(0, 0, .1), 'root')
for R, w, t in ((.70, .13, .75), (.44, .07, .95)):
    m.add(hoop(R, w, SP(t), 1, 48, 3).rot(90, 0, 0).move(*TP), 'fx_plant')


# ================================================================ stance and clips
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
    w = lambda x: (x + 180) % 360 - 180
    r1 = w(k2 - ang(K - P) - pitch)
    r2 = w(ang(d - up) - ang(E - K) - r1 - pitch)
    return {names[0]: (r1, 0, 0), names[1]: (r2, 0, 0), names[2]: (-(r1 + r2 + pitch), 0, 0)}


leg = lambda q: (f'leg1.{q}', f'leg2.{q}', f'foot.{q}')
low, hc = (0, -.10), tuple(m.bones['hips'][0][1:])
# it carries its head high: the chest is lifted, the neck stands up, the tail sweeps up behind
LIFT = {'hips': -17, 'spine': -4, 'chest': -5, 'neck1': -5, 'neck2': 3, 'head': 25, **dict(zip(tail, (24, 10, 11, 12, 13, 10)))}
low = (0, -.03)
m.stance({'hips': dict(loc=(0, 0, -.03), rot=(2 + LIFT['hips'], 0, 0)), 'spine': (LIFT['spine'], 0, 0), 'chest': (LIFT['chest'], 0, 0), 'neck1': (6 + LIFT['neck1'], 0, 0), 'neck2': (6 + LIFT['neck2'], 0, 0),
          'head': (-6 + LIFT['head'], 0, 0), 'jaw': (13, 0, 0), **{b: (LIFT[b], 0, 0) for b in tail},
          **limb(leg('L'), -.32, 0, low, 2 + LIFT['hips'], hc), **limb(leg('R'), .26, 0, low, 2 + LIFT['hips'], hc), **both('arm1', 4, 0, 0)})


def level(q, k=1.0, only=None):
    """A pose with the proud lift taken back by k: 1 = the back is level, as in a charge, a bite or behind the wall."""
    q = dict(q)
    for b, a in LIFT.items():
        if only and b not in only:
            continue
        v = q.get(b, (0, 0, 0))
        if isinstance(v, dict):
            t = v.get('rot', (0, 0, 0)); q[b] = {**v, 'rot': (t[0] - a * k, t[1], t[2])}
        else:
            q[b] = (v[0] - a * k, v[1], v[2])
    return q
for q in 'LR':
    m.ik('foot.' + q, leg(q))


def clip(name, length, keys, inside, fx=(), glow=None, **kw):
    """m.clip with the fins kept on, and free effects parked inside the body while they are off."""
    keys = {f: dict(q) for f, q in keys.items()}
    for n, t, _ in FINS:
        for f in (0, length):
            keys.setdefault(f, {}).setdefault(n, dict(scale=1))
    for n, (h, _, parent) in m.bones.items():
        if n.startswith('fx') and parent == 'root':
            fr = {0, length}
            for e in fx:
                if e['bone'] == n:
                    fr |= {max(e['start'] - 1, 0), min(e['end'] + 1, length)}
            for f in fr:
                if n not in keys.setdefault(f, {}):
                    keys[f][n] = dict(loc=tuple(V(*inside(f)) - h))
    m.clip(name, length, keys, fx=fx, **kw)


curl = lambda *a: {b: (x, 0, 0) for b, x in zip(tail, a)}
sway = lambda amp, cyc=1: [dict(bones=tail, axis='z', amp=amp, cycles=cyc, lag=.12)]


def flare(keys, start, gain, step=1.0, hold=4, back=6):
    """A pulse of size that runs along the fins from the head to the tail."""
    for i, (n, _, _) in enumerate(FINS):
        f = start + int(round(i * step))
        for q, s in ((f, 1), (f + 3, gain), (f + 3 + hold, gain), (f + 3 + hold + back, 1)):
            keys.setdefault(q, {})[n] = dict(scale=s)


keys = {22: {'hips': dict(loc=(0, 0, -.035)), 'chest': (1.5, 0, 0), 'neck1': (2, 0, 3), 'head': (-2, 0, 6), 'jaw': (4, 0, 0), **both('arm1', 5, 0, 0)},
        45: {'hips': dict(loc=(.02, 0, 0)), 'neck1': (-2, 0, 0), 'head': (3, 0, 0), 'jaw': (-3, 0, 0)},
        66: {'hips': dict(loc=(0, 0, -.035)), 'chest': (1.5, 0, 0), 'neck1': (1, 0, -4), 'head': (-1, 0, -7), 'jaw': (3, 0, 0), **both('arm1', 5, 0, 0)}}
flare(keys, 20, 1.16, 1.5, 2, 8)
clip('idle', 90, keys, lambda f: (0, .1, 2.1), wave=sway(6), loop=True)

D = -.95
roar = {'hips': dict(loc=(0, .10, -.06), rot=(-9, 0, 0)), 'spine': (-4, 0, 0), 'chest': (-7, 0, 0), 'neck1': (-10, 0, 0), 'neck2': (-4, 0, 0), 'head': (12, 0, 0),
        'jaw': (32, 0, 0), **both('arm1', -30, 0, -14), **curl(-10, -4, 0, 4, 6, 8)}
keys = {7: {'hips': dict(loc=(0, .16, -.20), rot=(9, 0, 0)), 'chest': (6, 0, 0), 'neck1': (14, 0, 0), 'neck2': (8, 0, 0), 'head': (-14, 0, 0), 'jaw': (-10, 0, 0),
            **both('arm1', 16, 0, 0), **curl(8, 6, 4, 2, 0, 0)},
        13: {**roar, 'head': (6, 0, 0)}, 17: {**roar, 'head': (10, 0, 5)}, 21: {**roar, 'head': (10, 0, -5)}, 24: roar,
        28: {'hips': dict(loc=(0, -.20, -.20), rot=(10, 0, -5)), 'spine': (2, 0, 2), 'chest': (4, 0, 4), 'neck1': (12, 0, 0), 'neck2': (6, 0, 0), 'head': (-16, 0, 0),
             'jaw': (6, 0, 0), **both('arm1', 10, 0, 0), **curl(4, 2, 0, 0, 0, 0)},
        33: {'hips': dict(loc=(0, -.38, -.12), rot=(10, 0, 5)), 'spine': (2, 0, -2), 'chest': (4, 0, -4), 'neck1': (10, 0, 0), 'neck2': (6, 0, 0), 'head': (-15, 0, 0),
             'jaw': (12, 0, 0), **curl(2, 2, 0, 0, 0, 0)},
        38: {'hips': dict(loc=(0, -.72, -.10), rot=(-4, 0, 0)), 'spine': (-3, 0, 0), 'chest': (-6, 0, 0), 'neck1': (-14, 0, 0), 'neck2': (-6, 0, 0), 'head': (4, 0, 0),
             'jaw': (38, 0, 0), **both('arm1', -20, 0, -10), **curl(-8, -4, -2, 0, 0, 0)},
        43: {'hips': dict(loc=(0, -1.22, -.36), rot=(17, 0, 0)), 'spine': (6, 0, 0), 'chest': (8, 0, 0), 'neck1': (22, 0, 0), 'neck2': (6, 0, 0), 'head': (-26, 0, 0),
             'jaw': (-9, 0, 0), **both('arm1', 24, 0, 0), **curl(14, 8, 4, 2, 0, 0)},
        52: {'hips': dict(loc=(0, -1.16, -.34), rot=(16, 0, 0)), 'spine': (6, 0, 0), 'chest': (8, 0, 0), 'neck1': (20, 0, 0), 'neck2': (6, 0, 0), 'head': (-24, 0, 0),
             'jaw': (-8, 0, 0), **both('arm1', 20, 0, 0), **curl(10, 6, 4, 2, 0, 0)},
        47: {'neck1': (21, 0, 7), 'head': (-24, 0, 9)},
        62: {'hips': dict(loc=(0, -.68, -.10), rot=(-3, 0, 4)), 'spine': (-1, 0, 0), 'chest': (-2, 0, 0), 'neck1': (2, 0, 0), 'neck2': (0, 0, 0), 'head': (-2, 0, 0), 'jaw': (4, 0, 0),
             **both('arm1', 0, 0, 0), **curl(-3, 0, 0, 0, 0, 0)},
        70: {'hips': dict(loc=(0, -.27, -.09), rot=(-3, 0, -3)), 'neck1': (2, 0, 0), 'head': (-2, 0, 0)}}
keys = {f: level(q, {7: .4, 28: .75, 33: .85, 38: .55, 43: .8, 47: .8, 52: .8, 62: .4}.get(f, 0), None if f != 47 else ('neck1', 'head')) for f, q in keys.items()}
flare(keys, 10, 1.40, .8, 12, 8)
fx = [dict(bone='fx_roar0', start=11, peak=16, hold=17, end=21, scale=1.15), dict(bone='fx_roar1', start=15, peak=21, hold=22, end=26, scale=1.15)]
for k, f in enumerate((28, 33, 38)):
    fx.append(dict(bone=f'fx_step{k}', start=f, peak=f + 3, hold=f + 4, end=f + 8))
for n, op, sh_ in (('fx_jawU', -32, 3), ('fx_jawL', 30, -3)):
    for f, r in ((32, op * .6), (38, op), (40, op * 1.05), (43, sh_), (48, sh_), (54, sh_ * 2)):
        keys.setdefault(f, {})[n] = dict(rot=(r, 0, 0), scale=1)
    fx.append(dict(bone=n, start=32, peak=38, hold=48, end=54))
fx += [dict(bone='fx_hit', start=42, peak=45, hold=47, end=52), dict(bone='fx_wave', start=43, peak=49, hold=49, end=54, scale=1.25)]
for n, d in bits:
    for f, k in ((43, .1), (49, .8), (55, 1.0)):
        keys.setdefault(f, {})[n] = dict(loc=tuple(d * k), rot=(0, 70 * k, 0))
    fx.append(dict(bone=n, start=43, peak=47, hold=49, end=55))
feet = {'foot.R': {23: (0, 0, 0), 25: (0, D * .22, .34), 28: (0, D * .50, 0), 33: (0, D * .50, 0), 35: (0, D * .76, .36), 38: (0, D, 0), 58: (0, D, 0), 62: (0, D * .5, .30), 66: (0, 0, 0)},
        'foot.L': {28: (0, 0, 0), 30: (0, D * .5, .38), 33: (0, D, 0), 52: (0, D, 0), 55: (0, D * .78, .26), 58: (0, D * .55, 0), 66: (0, D * .55, 0), 70: (0, D * .25, .28), 74: (0, 0, 0)}}
for q, fr in (('R', ((23, 0), (25, 34), (28, 0), (33, 0), (35, 34), (38, 0), (58, 0), (62, 26), (66, 0))), ('L', ((28, 0), (30, 36), (33, 0), (52, 0), (55, 24), (58, 0), (66, 0), (70, 26), (74, 0)))):
    for f, a in fr:
        keys.setdefault(f, {})['toes.' + q] = (a, 0, 0)
clip('attack', 80, keys, lambda f: (0, .1, 2.0) if f < 28 or f > 64 else (0, -.8, 1.8), fx=fx, wave=sway(5, 2), hit=43, ik=feet)

guard = {'hips': dict(loc=(0, .22, -.31), rot=(5, 0, 0)), 'spine': (3, 0, 0), 'chest': (5, 0, 0), 'neck1': (16, 0, 0), 'neck2': (10, 0, 0), 'head': (-24, 0, 0), 'jaw': (-6, 0, 0),
         **both('arm1', -26, 0, -10), **curl(*PLANT)}
guard = level(guard)
hitp = {**guard, 'hips': dict(loc=(0, .36, -.37), rot=(7 - LIFT['hips'], 0, 0)), 'jaw': (14, 0, 0), 'head': (-20 - LIFT['head'], 0, 0)}
keys = {5: {'hips': dict(loc=(0, .05, .02), rot=(-6, 0, 0)), 'neck1': (-6, 0, 0), 'head': (4, 0, 0), 'jaw': (14, 0, 0), **curl(10, 10, 8, 4, 0, 0)},
        11: dict(guard), 28: dict(guard), 31: dict(hitp), 40: dict(guard), 50: dict(guard)}
fx = [dict(bone='fx_plant', start=9, peak=13, hold=15, end=20), dict(bone='fx_ripple', start=28, peak=33, hold=33, end=38, scale=1.3)]
for i, (n, _, _) in enumerate(FINS):  # the fins swing forward one after the other and feed the wall
    f = 5 + i // 2
    for q, r, s in ((f, 0, 1), (f + 5, 34, 1.45), (50, 34, 1.35), (57, 0, 1)):
        keys.setdefault(q, {})[n] = dict(rot=(r, 0, 0), scale=s)
for n, c, part in cols:
    d = abs(c - 4)
    s0 = 8 + d + 3 * part
    e0 = 57 - d - 2 * part
    for f, r in ((s0, -75), (s0 + 4, 0), (e0 - 4, 0), (e0, -40)):
        keys.setdefault(f, {})[n] = dict(rot=(r, 0, 0), **(dict(scale=1) if f in (s0 + 4, e0 - 4) else {}))
    w0 = 29 + int(round(d * 1.3))
    for f, y in ((w0, 0), (w0 + 2, .20), (w0 + 6, -.03), (w0 + 9, 0)):
        keys.setdefault(f, {})[n] = dict(loc=(0, y, 0), scale=1)
    fx.append(dict(bone=n, start=s0, peak=s0 + 4, hold=e0 - 4, end=e0))
clip('defend', 66, keys, lambda f: (0, .3, 1.9), fx=fx, wave=sway(2.5), guard=(17, 48),
     ik={'foot.L': {4: (0, 0, 0), 7: (.05, -.02, .16), 10: (.12, -.06, 0), 54: (.12, -.06, 0), 58: (.05, 0, .12), 62: (0, 0, 0)}})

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


# ---- summon: it lies in standby with every fin dark; the light runs from the skull to the tail, it heaves itself up, stamps and roars
SUM = 64
SLEEP = {'hips': dict(loc=(0, .16, -.69), rot=(10, 0, 0)), 'spine': (5, 0, 0), 'chest': (9, 0, 0), 'neck1': (26, 0, 0), 'neck2': (18, 0, 0), 'head': (-26, 0, 0), 'jaw': (-12, 0, 0),
         **both('arm1', 24, 0, 0), **curl(-6, -4, 2, 4, 4, 2)}
SLEEP = level(SLEEP)
keys = {0: SLEEP, 10: {**SLEEP, 'hips': dict(loc=(0, .16, -.72), rot=(11 - LIFT['hips'], 0, 0))}, 17: {**SLEEP, 'head': (-18 - LIFT['head'], 0, 8), 'neck1': (22 - LIFT['neck1'], 0, 5)},
        28: {'hips': dict(loc=(0, .06, .02), rot=(-6, 0, 0)), 'spine': (-3, 0, 0), 'chest': (-4, 0, 0), 'neck1': (-2, 0, 0), 'neck2': (4, 0, 0), 'head': (-4, 0, 0), 'jaw': (-10, 0, 0), **both('arm1', 6, 0, 0),
             **curl(6, 6, 4, 2, 0, 0)},
        34: {'hips': dict(loc=(0, .02, -.22), rot=(7, 0, 0)), 'chest': (5, 0, 0), 'neck1': (13, 0, 0), 'neck2': (7, 0, 0), 'head': (-15, 0, 0), 'jaw': (-10, 0, 0), **both('arm1', 14, 0, 0), **curl(6, 4, 2, 0, 0, 0)},
        40: {**roar, 'head': (8, 0, 4)}, 45: {**roar, 'head': (9, 0, -6)}, 50: {**roar, 'head': (6, 0, 0), 'jaw': (24, 0, 0)}, SUM: {}}
keys = {f: level(q, {28: .25, 34: .7}.get(f, 0)) for f, q in keys.items()}
for i, (n, _, _) in enumerate(FINS):
    f = 6 + int(round(i * 1.35))
    for q, s in ((0, .03), (f, .03), (f + 5, 1.32), (f + 10, 1.0), (37 + i // 3, 1.0), (41 + i // 3, 1.34), (49 + i // 3, 1.28), (60, 1)):
        keys.setdefault(q, {})[n] = dict(scale=s)
fx = [dict(bone='fx_roar0', start=37, peak=42, hold=44, end=49, scale=1.1), dict(bone='fx_roar1', start=41, peak=47, hold=49, end=54, scale=1.15)]
PF = [m.bones['foot.' + q][0] for q in 'RL']
for k, (f, i) in enumerate(((33, 0), (4, 1), (4, 0))):                  # squares of light: under both feet at the start, again where it stamps
    x, y = STEPS[k]
    q = V(*PF[i]) + V(0, (.26 if i == 0 else -.32) - .45, 0)
    for g_ in (f, f + 22):
        keys.setdefault(g_, {})[f'fx_step{k}'] = dict(loc=(q[0] - x, q[1] - y, 0))
    fx.append(dict(bone=f'fx_step{k}', start=f, peak=f + 5, hold=f + (6 if k == 0 else 16), end=f + (14 if k == 0 else 22), scale=1.5 if k == 0 else 1.0))
for f, a in ((26, 0), (30, 26), (34, 0)):
    keys.setdefault(f, {})['toes.R'] = (a, 0, 0)
clip('summon', SUM, keys, lambda f: (0, .1, 1.9), fx=carry(keys, fx), wave=sway(3), ik={'foot.R': {25: (0, 0, 0), 30: (0, -.04, .34), 34: (0, 0, 0)}})

if __name__ == '__main__':
    m.finish(soft=1, ao=.30, ao_dist=.5, ao_tint='#3a3f48', card=dict(clip='attack', frame=39, yaw=38, pitch=6, zoom=1.17, shift=(-.15, .0)))
