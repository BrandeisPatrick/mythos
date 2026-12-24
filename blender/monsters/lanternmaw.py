"""Lanternmaw, Trench Warden: a floating deep-sea anglerfish in riveted diver's armour.

The flesh (trunk, jaw, cheeks and the inside of the mouth) is one signed distance field, meshed once, so that the skin runs
unbroken over the hinge of the jaw. Everything that sits on it (armour, teeth, warts, barnacles) is placed by ray casting on
the same field, and rides on the skin weights of the spot where it stands.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *


class Fish(Monster):
    """Monster with one more kind of skinning: ('custom', names, matrix of vertices x names)."""

    def _weights(s, g):
        if g.w[0] == 'custom':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)


m = Fish('lanternmaw', 'Lanternmaw, Trench Warden', deck='Fish', attribute='WATER', type='Fish', level=5, atk=2200,
         defense=1800, accent='#ffcf5a', range='ranged',
         lore='It ate the ship, then the divers who came looking for the ship, and wears what it could not chew. '
              'Down where the charts stop, a lamp still swings, and something patient is holding it up for you.')

WINE, CHAR, VIOLET, ROSE = '#84304a', '#2c1c38', '#4a2b5c', '#b84a5e'
PALE, PALE_D = '#e3c4b0', '#a86a74'
LIP, GUM, MAW = '#a03a4e', '#d0586a', '#3d0d22'
BRASS, BRASS_L, BRASS_D, VERD = '#c98f3a', '#ffdf8a', '#6e4420', '#3f9c8c'
IRON, IRON_D, RUST, RUST_L = '#6a5a62', '#352b36', '#a4481e', '#e07a34'
GOLD, CORE, CYAN, CYAN_L = '#ffb52e', '#fff3c4', '#1fd6cf', '#c8fff4'
IVORY = '#fff2d6'
rs = np.random.RandomState(11)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
A = lambda *q: np.array(q, float)


def mix(a, b, t):
    """Like the kit's mix, but either colour may also be an array with one colour per vertex."""
    t = np.asarray(t, float)
    t = t[..., None] if t.ndim else t
    return rgb_(a) * (1 - t) + rgb_(b) * t


rgb_ = lambda c: rgb(c) if isinstance(c, str) else np.asarray(c, float)

# ---------------------------------------------------------------- the flesh as a distance field
_LAT = np.random.RandomState(3).rand(32, 32, 32) * 2 - 1


def vn(p, s=1.0, seed=0):
    """Smooth value noise, -1..1, for an array of points."""
    q = np.asarray(p, float) * s + seed * 13.37
    i = np.floor(q).astype(int)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * _LAT[(i[:, 0] + dx) & 31, (i[:, 1] + dy) & 31, (i[:, 2] + dz) & 31]
    return out


def ell(p, c, r):
    q = p - np.asarray(c, float)
    k0 = np.linalg.norm(q / r, axis=1)
    return k0 * (k0 - 1) / (np.linalg.norm(q / np.square(r), axis=1) + 1e-9)


def pipe(p, pts, rad):
    """Distance to a polyline with a radius at every point."""
    pts = np.asarray(pts, float)
    rad = np.full(len(pts), rad) if np.isscalar(rad) else np.asarray(rad, float)
    best = np.full(len(p), 9.0)
    for a, b, ra, rb in zip(pts, pts[1:], rad, rad[1:]):
        ab = b - a
        t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t))
    return best


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


smax = lambda a, b, k: -smin(-a, -b, k)


def poly2(q, pg):
    """Signed distance to a closed 2D polygon."""
    d, inside = np.full(len(q), 9.0), np.zeros(len(q), bool)
    for a, b in zip(pg, np.roll(pg, -1, 0)):
        ab, aq = b - a, q - a
        t = np.clip((aq @ ab) / (ab @ ab), 0, 1)
        d = np.minimum(d, np.linalg.norm(aq - t[:, None] * ab, axis=1))
        c = (a[1] > q[:, 1]) != (b[1] > q[:, 1])
        inside ^= c & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / ((b[1] - a[1]) or 1e-9) + a[0])
    return np.where(inside, -d, d)


# Lips, left half, from the middle of the front to the corner of the mouth. The mouth is modelled open.
LU = spline([(0, -1.18, 2.17), (.32, -1.14, 2.15), (.62, -.99, 2.05), (.82, -.73, 1.84), (.90, -.46, 1.58), (.87, -.28, 1.38)], 4)
LD = spline([(0, -1.72, 1.52), (.36, -1.66, 1.46), (.70, -1.43, 1.32), (.92, -1.05, 1.20), (.99, -.66, 1.18), (.94, -.40, 1.26), (.87, -.28, 1.38)], 4)
HINGE = A(0, -.16, 1.36)
EYE = A(.50, -1.035, 2.435)
EYE_N = unit((.55, -.82, .16))
GILL = [np.array([(.17 + .135 * i + .10 * math.sin(math.pi * t) + .03 * i * t, 2.00 - .02 * i - (.70 - .05 * i) * t) for t in np.linspace(0, 1, 7)])
        for i in range(4)]                       # side view (y, z)
_open = np.vstack([LU[:, 1:], LD[-2::-1, 1:]])
WARTS = []


def solid(P):
    trunk = ell(P, (0, .02, 1.68), (.86, 1.02, .97))
    hump = ell(P, (0, .17, 2.20), (.60, .80, .70))
    fore = ell(P, (0, -.55, 2.38), (.70, .64, .40))
    tail = pipe(P * (1.45, 1, 1), [(0, .45, 1.72), (0, .92, 1.76), (0, 1.26, 1.84), (0, 1.48, 1.88)], [.62, .40, .21, .14])
    cheek = ell(P, (.66, -.16, 1.48), (.38, .46, .50))
    d = smin(smin(trunk, hump, .25), fore, .16)
    d = smin(smin(d, tail, .22), cheek, .12)
    bowl = smax(ell(P, (0, -.90, 1.08), (.99, .88, .45)), P[:, 2] - 1.24 + .30 * (P[:, 1] + .9), .05)
    chin = ell(P, (0, -1.43, 1.12), (.52, .35, .40))
    return smin(d, smin(bowl, chin, .15), .12)


def cut(P):
    c = smin(ell(P, (0, -.76, 1.72), (.76, .74, .40)), ell(P, (0, -.95, 1.28), (.85, .63, .34)), .10)
    c = smin(c, pipe(P, [(0, -.5, 1.55), (0, -.1, 1.52), (0, .30, 1.50)], [.52, .36, .20]), .12)
    return np.minimum(c, poly2(P[:, 1:], _open))


def F(p, fine=True):
    """The flesh. fine=False leaves out folds and pits, to lay armour on."""
    p = np.asarray(p, float)
    P = p * (1, 1, 1)
    P[:, 0] = np.abs(P[:, 0])
    base = solid(P)
    lips = np.minimum(pipe(P, LU, .078), pipe(P, LD, np.linspace(.105, .085, len(LD)))) - .018 * vn(p, 8) - .012 * vn(p, 17, 2)
    d = smin(smax(base, -cut(P), .05), lips, .06)
    if not fine:
        return d
    x, y, z = P.T
    d = d - .022 * vn(p, 2.6)
    # Second roll of flesh behind each lip
    roll = np.minimum(pipe(P, LU[:-2] * (1.03, .93, 1) + (0, 0, .15), .05), pipe(P, LD[:-3] * (1.02, .97, 1) + (0, .02, -.19), .055))
    d = smin(d, roll, .05)
    # Eyes: a pit, a swollen rim, a heavy brow fold and three bags below
    e = P - EYE
    h = e @ EYE_N
    q = e - h[:, None] * EYE_N
    r = np.linalg.norm(q, axis=1)
    R_ = unit(np.cross((0, 0, 1), EYE_N))
    ang = np.arctan2(q @ np.cross(EYE_N, R_), q @ R_)          # 0 = towards the ear, 90 = up
    near = np.abs(h) < .25
    for rr, w, lo, hi in ((.165, .036, -9, 9), (.235, .030, -3.4, .35), (.300, .028, -3.1, .1), (.365, .024, -2.8, -.3)):
        keep = 1 if lo < -8 else smoothstep(ang, lo, lo + .5) * smoothstep(-ang, -hi, -hi + .5)
        t = np.hypot(r - rr * (1 + .06 * np.sin(3 * ang + rr * 40)), np.minimum(np.abs(d + .0), .2)) - w * keep
        d = np.where(near & (keep > .02 if not np.isscalar(keep) else near), smin(d, t, .03), d)
    d = smax(d, -(np.linalg.norm(e - EYE_N * .045, axis=1) - .125), .03)
    # Gill slits
    for i, g in enumerate(GILL):
        t = pipe(np.column_stack([np.zeros(len(P)), y, z]), np.column_stack([np.zeros(7), g]), .030 * np.sin(np.linspace(.35, 2.8, 7)))
        t = np.where(x > .3, t, 1)
        d = smin(d, np.maximum(np.abs(t - .035) - .02, np.abs(d) - .012), .03)          # puffed rims
        d = smax(d, -np.maximum(t, -base - .10), .025)
    # Pleats under the chin, folds round the trunk
    under = smoothstep(-z, -1.22, -1.0) * smoothstep(-y, -.25, .1)
    d = d + under * .034 * (np.abs(np.sin(np.pi * (x + .02 * vn(p, 5)) / .135)) ** .6 * -1 + .75)
    fold = smoothstep(y, .1, .45) * smoothstep(-z, -2.5, -2.3) * smoothstep(z, .9, 1.4)
    w = np.sin(2 * np.pi * (y + .10 * vn(p, 2.2, 5) + .10 * z) / .19)
    d = d - fold * .016 * w
    for c, r_ in WARTS:
        near = np.abs(p[:, 0] - c[0]) < .15
        if near.any():
            d[near] = smin(d[near], np.linalg.norm(p[near] - c, axis=1) - r_, .035)
    return d


def grad(p, fine=True, e=.006):
    return unit(np.stack([F(p + e * k, fine) - F(p - e * k, fine) for k in np.eye(3)], 1))


def cast(o, d, fine=True, far=3.0):
    """Walk from o along d until the flesh is hit. Many rays at once."""
    o, d = np.broadcast_arrays(np.atleast_2d(np.asarray(o, float)), np.atleast_2d(unit(d)))
    p = o.copy()
    for _ in range(60):
        p = p + d * (F(p, fine) * .7)[:, None]
    return p


def nets(f, lo, hi, h):
    """Naive surface nets: the zero level of f as quads."""
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
    n = [len(a) for a in ax]
    cx = [np.linspace(a[0], a[-1], len(a) // 3 + 1) for a in ax]
    V = f(np.stack(np.meshgrid(*cx, indexing='ij'), -1).reshape(-1, 3), False).reshape([len(c) for c in cx])
    for i in range(3):                               # coarse first; the real thing only near the skin
        V = np.apply_along_axis(lambda q: np.interp(ax[i], cx[i], q), i, V)
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    k = np.abs(V) < .13
    V[k] = f(G[k])
    I = V < 0
    sl = lambda a, d: a[d[0]:n[0] - 1 + d[0], d[1]:n[1] - 1 + d[1], d[2]:n[2] - 1 + d[2]]
    C = [(i, j, q) for i in (0, 1) for j in (0, 1) for q in (0, 1)]
    pos, cnt = np.zeros([q - 1 for q in n] + [3]), np.zeros([q - 1 for q in n])
    for a in C:
        for ax_ in range(3):
            if a[ax_]:
                continue
            b = tuple(1 if t == ax_ else a[t] for t in range(3))
            va, vb = sl(V, a), sl(V, b)
            x = sl(I, a) != sl(I, b)
            t = np.where(x, va / np.where(x, va - vb, 1), 0)
            pos += (np.array(a, float) + t[..., None] * (np.array(b) - np.array(a))) * x[..., None]
            cnt += x
    act = cnt > 0
    idx = np.full(act.shape, -1)
    idx[act] = np.arange(act.sum())
    v = (np.argwhere(act) + pos[act] / cnt[act][:, None]) * h + np.asarray(lo, float)
    fs = []
    for ax_ in range(3):
        u, w = [(1, 2), (2, 0), (0, 1)][ax_]
        s0 = [slice(1, n[t] - 1) for t in range(3)]
        s0[ax_] = slice(0, n[ax_] - 1)
        s1 = list(s0)
        s1[ax_] = slice(1, n[ax_])
        a, b = I[tuple(s0)], I[tuple(s1)]
        off = np.array([1, 1, 1])
        off[ax_] = 0
        for want, flip in ((a & ~b, False), (~a & b, True)):
            c = np.argwhere(want) + off
            g = []
            for du, dw in ((1, 1), (0, 1), (0, 0), (1, 0)):
                q = c.copy()
                q[:, u] -= du
                q[:, w] -= dw
                g.append(idx[q[:, 0], q[:, 1], q[:, 2]])
            g = np.stack(g, 1)
            fs.append(g[:, ::-1] if flip else g)
    return v, np.vstack(fs)


# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, .10, 1.65), (0, .10, 2.0), 'root')
m.bone('skull', (0, .15, 1.65), (0, -.9, 2.1), 'body')
m.bone('jaw', HINGE, (0, -1.5, 1.15), 'body')
m.bone('puff', (0, .12, 1.55), (0, .12, 1.95), 'body')
TJ = [(0, .68, 1.74), (0, .92, 1.76), (0, 1.14, 1.80), (0, 1.36, 1.86), (0, 1.60, 1.90)]
m.chain('tail', TJ, 'body')
SKIN = ['body', 'skull', 'jaw', 'puff', 'tail1', 'tail2', 'tail3', 'tail4']


def skin_w(p):
    """Weights of the flesh at the points p, for the bones in SKIN."""
    x, y, z = np.asarray(p, float).reshape(-1, 3).T
    a = np.degrees(np.arctan2(HINGE[2] - z, HINGE[1] - y))       # 0 straight ahead of the hinge, 90 below it
    r = np.hypot(HINGE[2] - z, HINGE[1] - y)
    hi = 10 - 18 * smoothstep(r, .25, .9)
    jaw = smoothstep((a + 28) / (hi + 28)) * (1 - smoothstep(a, 50, 150))
    sk = (1 - jaw) * smoothstep(-y, -.40, .20) * smoothstep(z, 1.05, 1.5)
    k = np.interp(y, [q[1] for q in TJ], range(5)) - .5
    t = np.stack([np.clip(1 - np.abs(k - i), 0, 1) for i in range(4)], 1)
    ty = smoothstep(y, .52, .90)[:, None]
    t = t / (t.sum(1, keepdims=True) + 1e-9) * ty
    rest = np.clip(1 - jaw - sk, 0, 1) * (1 - ty[:, 0])
    pf = rest * .5 * smoothstep(-y, -.95, -.5)
    w = np.column_stack([rest - pf, sk, jaw, pf, t])
    return w / w.sum(1, keepdims=True)


def ride(g, q=None):
    """Skin a part like the flesh: at the point q for all of it (it moves without bending), or at every vertex."""
    w = skin_w(g.v if q is None else np.tile(q, (len(g.v), 1)))
    use = np.nonzero(w.max(0) > .01)[0]
    w = w[:, use]
    g.w = ('custom', [SKIN[i] for i in use], w / w.sum(1, keepdims=True))
    return g


def merge(items, mat=None, sharp=None):
    """Many small parts -> one, keeping custom weights."""
    items = list(items)
    n, v, f, c, p0 = 0, [], [], [], []
    for g in items:
        v.append(g.v)
        f += [tuple(i + n for i in q) for q in g.f]
        c.append(g.col)
        p0.append(g._p0() + (0, 0, .37 * len(p0)))
        n += len(g.v)
    o = Geo(np.vstack(v), f, np.vstack(c), mat or items[0].mat, items[0].sharp if sharp is None else sharp)
    o.p0, o.surf = np.vstack(p0), items[0].surf
    if all(g.w and g.w[0] in ('custom', 'rigid') for g in items):
        names = sorted({b for g in items for b in g.w[1]})
        w = [np.zeros((len(g.v), len(names))) for g in items]
        for g, a in zip(items, w):
            for i, b in enumerate(g.w[1]):
                a[:, names.index(b)] = 1 if g.w[0] == 'rigid' else g.w[2][:, i]
        o.w = ('custom', names, np.vstack(w))
    return o


# ---------------------------------------------------------------- flesh
def on_side(y, z, sd=1, fine=True):
    """The point of the flank seen from the side at (y, z), and its normal."""
    q = cast((2.0, y, z), (-1, 0, 0), fine)[0]
    n = grad(q[None], fine)[0]
    return q * (sd, 1, 1), n * (sd, 1, 1)


def on_dir(d, c=(0, 0, 1.75), fine=True):
    """The point of the skin in direction d from the middle of the body, and its normal."""
    d = unit(d)
    q = cast(A(*c) + d * 2.4, -d, fine)[0]
    return q, grad(q[None], fine)[0]


def flesh():
    v, f = nets(F, (-1.22, -2.00, .48), (1.22, 1.72, 3.02), .027)
    g = Geo(v, f, sharp=180)
    print('flesh quads', len(f))
    g.decimate(26000)
    v, n = g.v, g.normals()
    P = v * (1, 1, 1)
    P[:, 0] = np.abs(P[:, 0])
    x, y, z = P.T
    g.paint(WINE)
    back = smoothstep(z + .25 * n[:, 2], 1.55, 2.35)
    g.tint(VIOLET, back * .75).tint(CHAR, smoothstep(z + .3 * n[:, 2] + .12 * vn(v, 3), 2.05, 2.75) * .85)
    belly = smoothstep(-(z + .25 * n[:, 2]) + .10 * vn(v, 4, 2), -1.30, -.85)
    g.tint(PALE, belly * .92)
    spots = smoothstep(vn(v, 9, 4) + .4 * vn(v, 20, 1), .25, .45)
    g.tint(PALE_D, belly * spots * .8).tint(CHAR, (1 - belly) * smoothstep(vn(v, 6, 8), .15, .4) * .55)
    g.tint(ROSE, (1 - belly) * smoothstep(vn(v, 5, 9), .3, .55) * .35)
    lips = np.minimum(pipe(P, LU, .10), pipe(P, LD, .13))
    lip = smoothstep(-lips, -.05, .0)
    g.tint(LIP, lip * .85)
    c = cut(P)
    inside = smoothstep(-c, -.05, -.01) * smoothstep(lips, .0, .05)
    g.tint(GUM, inside)
    g.tint(MAW, inside * smoothstep(y, -.95, -.35))
    e = np.linalg.norm(P - EYE, axis=1)
    g.tint(CHAR, (1 - smoothstep(e, .12, .30)) * .8).tint('#120a18', (1 - smoothstep(e, .10, .155)))
    m.add(ride(g))


flesh()

# ---------------------------------------------------------------- clips (placeholder)
m.clip('idle', 80, {}, loop=True)
m.clip('attack', 72, {30: {'jaw': (45, 0, 0), 'skull': (-18, 0, 0)}, 40: {'jaw': (-28, 0, 0), 'skull': (0, 0, 0)}}, hit=40)
m.clip('defend', 60, {}, guard=(12, 44))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=32, yaw=35, pitch=6))
