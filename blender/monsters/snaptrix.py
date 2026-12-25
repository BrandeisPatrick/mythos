"""Snaptrix, Countess of the Flytraps: a grand old flytrap in a painted pot, the medium ranged monster of the Garden deck.

Three snapping heads share one recipe (`trap`). The pot is a turned profile, and its painting is laid on that profile, so
that every line follows the curve of the porcelain. `Stage` walks the root legs and lets stems and leaves trail.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy  # noqa: F401  (first: it provides mathutils)
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from forge import *
from forge import _stitch


V = lambda *a: np.array(a, float)
SIDE = {1: '.L', -1: '.R'}


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


# ================================================================ flesh as a distance field: round forms that melt together

def ell(P, c, r):
    q, r = P - np.asarray(c, float), np.asarray(r, float)
    k = np.linalg.norm(q / r, axis=1)
    return k * (k - 1) / (np.linalg.norm(q / r ** 2, axis=1) + 1e-9)


def pipe(P, pts, rad, res=5):
    """Distance to a smooth curve with a radius at every point."""
    pts = np.asarray(pts, float)
    rad = np.full(len(pts), rad) if np.isscalar(rad) else np.asarray(rad, float)
    q = spline(np.column_stack([pts, rad]), res if len(pts) > 2 else 1)
    best = np.full(len(P), 99.0)
    for a, b in zip(q, q[1:]):
        ab = b[:3] - a[:3]
        t = np.clip(((P - a[:3]) @ ab) / (ab @ ab + 1e-12), 0, 1)
        best = np.minimum(best, np.linalg.norm(P - a[:3] - t[:, None] * ab, axis=1) - (a[3] + (b[3] - a[3]) * t))
    return best


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


smax = lambda a, b, k: -smin(-a, -b, k)


def slope(f, p, e=.003):
    return unit(np.stack([f(p + e * k) - f(p - e * k) for k in np.eye(3)], 1))


def onto(f, p, h=0.0, n=4):
    """Slide points along the field until they lie h above its surface."""
    p = np.atleast_2d(np.asarray(p, float)).copy()
    for _ in range(n):
        p += slope(f, p) * np.clip(h - f(p), -.12, .12)[:, None]
    return p


def melt(f, lo, hi, h, relax=4):
    """The zero level of f as an even quad mesh (surface nets), relaxed and pulled back onto the true surface."""
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
    n = [len(a) for a in ax]
    cx = [np.linspace(a[0], a[-1], len(a) // 3 + 2) for a in ax]
    W = f(np.stack(np.meshgrid(*cx, indexing='ij'), -1).reshape(-1, 3)).reshape([len(c) for c in cx])
    for i in range(3):
        W = np.apply_along_axis(lambda q: np.interp(ax[i], cx[i], q), i, W)
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    k = np.abs(W) < 5 * h
    W[k] = f(G[k])
    I = W < 0
    sl = lambda a, d: a[d[0]:n[0] - 1 + d[0], d[1]:n[1] - 1 + d[1], d[2]:n[2] - 1 + d[2]]
    pos, cnt = np.zeros([q - 1 for q in n] + [3]), np.zeros([q - 1 for q in n])
    for a in [(i, j, q) for i in (0, 1) for j in (0, 1) for q in (0, 1)]:
        for x_ in range(3):
            if a[x_]:
                continue
            b = tuple(1 if t == x_ else a[t] for t in range(3))
            va, vb = sl(W, a), sl(W, b)
            x = sl(I, a) != sl(I, b)
            t = np.where(x, va / np.where(x, va - vb, 1), 0)
            pos += (np.array(a, float) + t[..., None] * (np.array(b) - np.array(a))) * x[..., None]
            cnt += x
    act = cnt > 0
    idx = np.full(act.shape, -1)
    idx[act] = np.arange(act.sum())
    v = (np.argwhere(act) + pos[act] / cnt[act][:, None]) * h + np.asarray(lo, float)
    fs = []
    for x_ in range(3):
        u, w = [(1, 2), (2, 0), (0, 1)][x_]
        s0 = [slice(1, n[t] - 1) for t in range(3)]
        s0[x_] = slice(0, n[x_] - 1)
        s1 = list(s0)
        s1[x_] = slice(1, n[x_])
        a, b = I[tuple(s0)], I[tuple(s1)]
        off = np.array([1, 1, 1])
        off[x_] = 0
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
    q = np.vstack(fs)
    e = np.vstack([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]])
    for _ in range(relax):
        s, c = np.zeros_like(v), np.zeros(len(v))
        for a, b in ((0, 1), (1, 0)):
            np.add.at(s, e[:, a], v[e[:, b]])
            np.add.at(c, e[:, a], 1)
        v = v * .5 + s / c[:, None] * .5
        v -= slope(f, v) * np.clip(f(v), -.02, .02)[:, None]
    return tidy(Geo(v, q, sharp=180))


def tidy(g):
    return g.surface('smooth')


class Garden(Monster):
    """The kit's monster, plus weights that are worked out here: g.w = ('table', names, array)."""

    def _weights(s, g):
        if g.w[0] != 'table':
            return super()._weights(g)
        return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}

    def _make_object(s, name, parts):
        """Solid effects (petals, vines) keep their own materials: only the body gets the baked maps."""
        ob = super()._make_object(name, parts)
        if name.endswith('_fx'):
            for i, q in enumerate(ob.data.materials):
                if q.name.split(':')[0] != 'fx':
                    c = q.copy()
                    c.name = q.name.split('|')[0] + ('_fx' if ':' in q.name else ':fx')
                    nt = c.node_tree
                    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
                    nt.links.new(next(n for n in nt.nodes if n.type == 'VERTEX_COLOR').outputs['Alpha'], b.inputs['Alpha'])
                    ob.data.materials[i] = c
        return ob

    def flesh(s, g, groups, k=.024, power=3.5):
        """groups: (distance of every vertex to a limb, its bones). Limbs blend only where their forms meet."""
        d = np.stack([q[0] for q in groups], 1)
        a = np.exp(-(d - d.min(1, keepdims=True)) / k)
        a = np.where(a < .02, 0, a)
        a /= a.sum(1, keepdims=True)
        names, cols = [], []
        for i, (_, bones) in enumerate(groups):
            e = []
            for b in bones:
                h, t, _p = s.bones[b]
                ab = t - h
                q = np.clip(((g.v - h) @ ab) / (ab @ ab), 0, 1)
                e.append(np.linalg.norm(g.v - h - q[:, None] * ab, axis=1) + 1e-3)
            e = np.stack(e, 1)
            w = (e.min(1, keepdims=True) / e) ** power
            w /= w.sum(1, keepdims=True)
            names += list(bones)
            cols.append(w * a[:, i:i + 1])
        w = np.hstack(cols)
        cut = np.sort(w, 1)[:, -4:-3] if w.shape[1] > 4 else 0
        w = np.where((w >= cut) & (w > .015), w, 0)
        w /= w.sum(1, keepdims=True)
        g = g.copy()
        g.w = ('table', names, w)
        g.fx = False
        s.parts.append(g)
        return g

    def count(s):
        n = {}
        for g in s.parts:
            b = g.w[1][0].split('.')[0].rstrip('0123456789')
            n[b] = n.get(b, 0) + sum(len(f) - 2 for f in g.f)
        print('tris', sum(n.values()), sorted(n.items(), key=lambda q: -q[1])[:24])


def zone(g, fn, c, soft=.5, amount=1.0):
    """Paint c where fn(v) > 0. Vertices beside the border slide onto it, so that the line is clean. soft: in cells."""
    e = 1e-4
    ed = np.array([(q[i], q[i - 1]) for q in g.f[::7] for i in range(len(q))])
    cell = np.median(np.linalg.norm(g.v[ed[:, 0]] - g.v[ed[:, 1]], axis=1))
    f = fn(g.v)
    gr = np.stack([(fn(g.v + d) - fn(g.v - d)) / (2 * e) for d in np.eye(3) * e], 1)
    n = g.normals()
    gr -= n * (gr * n).sum(1)[:, None]
    L2 = np.maximum((gr ** 2).sum(1), 1e-3)
    st = gr * (f / L2)[:, None]
    d = np.linalg.norm(st, axis=1)
    near = d < cell * .45
    g.v[near] -= st[near]
    s = np.where(near, 0, np.sign(f) * d)
    return g.tint(c, smoothstep(s, -soft * cell, soft * cell + 1e-6) * amount)


# ================================================================ leaves and petals

def ramp(t, *stops):
    c = np.array([rgb(q[1]) for q in stops])
    t = np.asarray(t, float)
    return np.stack([np.interp(t, [q[0] for q in stops], c[:, i]) for i in range(3)], -1)


LEAF = [(0, .28), (.10, .62), (.25, .92), (.42, 1), (.60, .88), (.78, .56), (.92, .20), (1, 0)]            # pointed
PETAL = [(0, .30), (.15, .52), (.35, .80), (.52, .97), (.64, 1), (.76, .95), (.87, .77), (.94, .54), (.985, .27), (1, 0)]   # round
HEART = [(0, .26), (.12, .60), (.28, .92), (.42, 1), (.58, .90), (.75, .62), (.90, .26), (1, 0)]


def blade(path, w, up=(0, 0, 1), prof=LEAF, cup=.5, thick=.02, n=14, cols=('#3f9a35', '#9bd84f'), rib=None, edge=None, vein=None,
          veins=4, slant=.55, back=None, backrib=None, fine=True, cling=None, wave=0, wavy=0, ribh=.5, mat='skin', tip=1.5, flatten=0.0, sheet=False):
    """A leaf or petal along `path`, half as wide as w, its upper side towards `up`. cup (radians) bends the sides up.
    cols: root and tip; rib, edge, vein: colours of the lines on it (all follow the mesh, so they are crisp).
    cling=(field, fn(u, v) -> height) lays it on a body. back: colours (root, tip) of the under side."""
    path = np.asarray(path, float)
    C = spline(path, 24)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    d /= d[-1]
    T = unit(np.gradient(C, axis=0))
    up = np.asarray(up, float)
    U = np.empty_like(T)                                    # carried along the curve, so that it never flips
    u0 = up
    for i, t in enumerate(T):
        q = u0 - t * (u0 @ t)
        u0 = U[i] = unit(q if np.linalg.norm(q) > 1e-3 else np.cross(t, (0, 1, .3)))
    pu, pw = np.array([q[0] for q in prof], float), np.array([q[1] for q in prof], float)
    wid = lambda u: w / 2 * np.maximum(pchip_(pu, pw, u), 0)
    at = lambda A, u: np.stack([np.interp(u, d, A[:, k]) for k in range(3)], -1)
    s = np.linspace(0, 1, n + 1)
    row = np.zeros(n + 1)
    if vein:                                                # rows in threes: a thin line of the vein's colour
        s, row = [0], [0]
        for i in range(veins):
            c = .12 + .74 * i / max(veins - 1, 1)
            s += [c - .028, c, c + .028] + ([c + .37 / max(veins - 1, 1)] if n > veins * 3.5 else [])
            row += [0, 1, 0] + ([0] if n > veins * 3.5 else [])
        s += [.95, 1]
        row += [0, 0]
        keep = [i for i, q in enumerate(s) if q < .93 or i >= len(s) - 2]          # nothing beyond the tip
        s, row = np.array(s)[keep], np.array(row)[keep]
    s = 1 - (1 - s) ** tip
    if rib:
        vs = [0, .05, .11, .34, .62, .86, 1] if fine else [0, .07, .16, .58, 1]
    else:
        vs = [0, .26, .52, .78, .93, 1] if fine else [0, .40, .78, 1]
    if edge:
        vs = (vs[:-2] if fine else vs[:-1]) + ([.80, .88, 1] if fine else [.80, .88, 1])
    if sheet:
        vs = [0, .60, 1]
    vs = np.array([-q for q in vs[:0:-1]] + vs)
    m_ = len(vs)
    rings, cl, uv = [], [], []
    for si, ri in zip(s, row):
        a = np.abs(vs)
        u = si + (slant * a * si * (1 - si) * (1 if vein else 0))
        c, t, n_ = at(C, u), unit(at(T, u)), unit(at(U, u))
        sd = np.cross(t, n_)
        ww = wid(u)
        ang = cup * vs if abs(cup) > 1e-3 else vs * 1e-3
        cc = cup if abs(cup) > 1e-3 else 1e-3
        if flatten:                                         # the bend opens towards the tip
            cc = np.maximum(cup * (1 - flatten * smoothstep(u, .55, .95)), 1e-3)
            ang = cc * vs
        x, y = ww * np.sin(ang) / cc, ww * (1 - np.cos(ang)) / cc
        if wave:
            y = y + wavy * ww * np.sin(2 * np.pi * wave * u) * a ** 2
        p = c + sd * x[:, None] + n_ * y[:, None]
        nn = n_ * np.cos(ang)[:, None] - sd * np.sin(ang)[:, None]
        if cling:
            p = onto(cling[0], p, cling[1](u, vs))
            nn = slope(cling[0], p)
        th = np.minimum(thick, ww * .9 + .1 * thick) / 2
        e = np.sqrt(np.maximum(1 - a ** 4, 0)) * .85 + .0
        top = th * e
        if rib or ribh:
            top = top + thick * ribh * np.exp(-(vs / .12) ** 2) * np.minimum(ww / (w * .2 + 1e-9), 1)
        P1 = p + nn * top[:, None]
        P0 = p - nn * (th * e + (thick * ribh * np.exp(-(vs / .12) ** 2) * np.minimum(ww / (w * .2 + 1e-9), 1) if rib else 0))[:, None]
        rings.append(P1 if sheet else np.vstack([P1, P0[-2:0:-1]]))
        base = ramp(u, (0, cols[0]), (1, cols[1]))
        if vein:
            base = base * (1 - ri) + rgb(vein) * ri
        if edge:
            k = smoothstep(a, .805, .875)[:, None]
            base = base * (1 - k) + rgb(edge) * k
        if rib:
            k = smoothstep(a, .105, .052)[:, None] * smoothstep(-u, -.97, -.8)[:, None]
            base = base * (1 - k) + rgb(rib) * k
        bk = ramp(u, (0, back[0]), (1, back[1])) if back else ramp(u, (0, cols[0]), (1, cols[1]))
        if rib:
            k = smoothstep(a, .105, .052)[:, None] * smoothstep(-u, -.97, -.8)[:, None] * .8
            bk = bk * (1 - k) + rgb(backrib or rib) * k
        cl.append(base if sheet else np.vstack([base, bk[-2:0:-1]]))
        uv.append(u if sheet else np.concatenate([u, u[-2:0:-1]]))
    k = len(rings[0])
    if sheet:                                               # one skin only, whose rim dips into what it lies on
        g = Geo(np.vstack(rings), [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(len(rings) - 1) for j in range(k - 1)],
                np.column_stack([np.vstack(cl), np.ones(k * len(rings))]), mat, 180)
        if g.normals()[len(g.v) // 2] @ (slope(cling[0], g.v[len(g.v) // 2][None])[0] if cling else U[len(U) // 2]) < 0:
            g.f = [q[::-1] for q in g.f]
        return tidy(g)
    last = at(C, np.array([1.0]))
    if cling:
        last = onto(cling[0], last, cling[1](np.array([1.0]), np.array([0.0])))
    rings[-1], cl[-1], uv[-1] = last, cl[-1][m_ // 2][None], V(1)
    g = _stitch([np.asarray(r) for r in rings], False, 180)
    cols_ = np.vstack(cl)
    # close the root
    c0 = len(g.v)
    g.v = np.vstack([g.v, rings[0].mean(0)])
    flip = np.dot(np.cross(g.v[g.f[m_ // 2][1]] - g.v[g.f[m_ // 2][0]], g.v[g.f[m_ // 2][2]] - g.v[g.f[m_ // 2][0]]), U[0]) < 0
    g.f += [((j + 1) % k, j, c0) for j in range(k)]
    if flip:
        g.f = [q[::-1] for q in g.f]
    g.col = np.ones((c0 + 1, 4))
    g.col[:c0, :3] = cols_
    g.col[c0, :3] = cols_[0]
    g.u = np.concatenate([np.concatenate(uv), [0]])
    g.p0 = g.v.copy()
    g.mat = mat
    return tidy(g)


def pchip_(x, y, q):
    """Smooth monotone interpolation; y may have several columns, q may be an array."""
    x, y, q = np.asarray(x, float), np.asarray(y, float), np.asarray(q, float)
    if len(x) == 1:
        return np.broadcast_to(y[0], q.shape + y.shape[1:]).copy()
    Y = y.reshape(len(x), -1)
    h = np.diff(x)[:, None]
    dl = np.diff(Y, axis=0) / h
    g = np.zeros_like(Y)
    if len(x) > 2:
        a, b = dl[:-1], dl[1:]
        w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
        with np.errstate(divide='ignore', invalid='ignore'):
            g[1:-1] = np.where(a * b > 0, (w1 + w2) / (w1 / a + w2 / b), 0)
    qq = np.clip(q.reshape(-1), x[0], x[-1])
    i = np.clip(np.searchsorted(x, qq, 'right') - 1, 0, len(x) - 2)
    t = ((qq - x[i]) / h[i, 0])[:, None]
    r = (Y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + Y[i + 1] * t * t * (3 - 2 * t) + g[i + 1] * h[i] * t * t * (t - 1))
    return r.reshape(q.shape + y.shape[1:])


def walk(f, p, d, L, h0=0.0, h1=None, k=5):
    """Points of a line that starts at p and follows the surface of f along d; its height goes from h0 to h1."""
    h1 = h0 if h1 is None else h1
    p, d, out = onto(f, p, h0)[0], unit(d), []
    for i in range(k + 1):
        out.append(p)
        n = slope(f, p[None])[0]
        d = unit(d - n * (d @ n))
        p = onto(f, p + d * L / k, h0 + (h1 - h0) * ((i + 1) / k) ** 1.5)[0]
    return np.array(out)


def horn(path, r, c0, c1, sides=14, res=6, mat='bone', mid=None):
    """A smooth thorn or claw, sharp at its end."""
    r = np.asarray(r, float)
    g = tube(path, r, sides=sides, res=res, sharp=180)
    C = spline(path, res)
    u = np.linalg.norm(g.v[:, None] - C[None], axis=2).argmin(1) / (len(C) - 1)
    g.col[:, :3] = ramp(u, (0, c0), (.5, mid), (1, c1)) if mid else ramp(u, (0, c0), (1, c1))
    return tidy(g.use(mat, 180))


def round_tube(path, r, c0, c1=None, sides=12, res=6, mat='skin'):
    g = tube(path, r, sides=sides, res=res, sharp=180)
    C = spline(path, res)
    u = np.linalg.norm(g.v[:, None] - C[None], axis=2).argmin(1) / (len(C) - 1)
    g.col[:, :3] = ramp(u, (0, c0), (1, c1 or c0))
    return tidy(g.use(mat, 180))


def drop(r, col='#d8fbff', deep='#7fd8f0', mat='gem'):
    """A dew drop, sitting on z = 0."""
    g = ball((r, r, r * .8), 16, 10).grad(deep, col).move(0, 0, r * .35)
    return tidy(g.use(mat, 180))


def eyeball(r, iris, pupil='#1c1022', white='#fffdf6', size=1.0, rim=None, seg=32, flat=.72, oval=1.0, slit=1.0, shine=True, half=False):
    """A clean round eye that looks along -Y: white, iris with a light lower half, pupil and two highlights."""
    a_i, a_p = .98 * size, .50 * size
    A = [0, .22 * size, a_p - .03, a_p + .03, a_i * .72, a_i - .07, a_i - .02, a_i + .04, 1.2 * max(size, 1), 1.55, 2.1, 2.7]
    A = sorted({round(min(q, 3.0), 3) for q in A if not half or q < 1.8}) + [math.pi]
    prof = [(math.sin(q) if 0 < q < math.pi else 0, math.cos(q) if q < math.pi or not half else math.cos(A[-2]) - .02) for q in A]
    g = lathe(prof, seg, sharp=180)
    ang = np.arccos(np.clip(g.v[:, 2] / (np.linalg.norm(g.v, axis=1) + 1e-9), -1, 1))
    lo = smoothstep(-np.where(True, g.v[:, 1], 0), -.5, .6)          # after the turn below, y becomes height
    c = mix(iris[1], iris[0], lo)
    rimc = rgb(rim or iris[0]) * .45
    c = np.where((ang > a_i - .05)[:, None], rimc, c)
    c = np.where((ang > a_i + .03)[:, None], rgb(white), c)
    c = np.where((ang < a_p)[:, None], rgb(pupil), c)
    g.col[:, :3] = c
    g.rot(90, 0, 0)                                                   # +Z -> -Y
    g.v = g.v * V(r * oval, r * flat, r)
    out = [tidy(g.use('gem', 180))]
    if shine:
        for (x, z, q) in ((-.30, .34, .20), (.26, -.30, .10)):
            x, z = x * size, z * size
            y = -math.sqrt(max(1 - x * x - z * z, .01))
            n = unit(V(x, y / flat, z))
            b = ball((q * r, q * r, q * r * .30), 14, 6).paint('#ffffff').use('glow:#ffffff', 180)
            out.append(b.aim(V(x * r * oval, y * r * flat, z * r) * .985, n))
    return out


def cap(r0, r1, ang, seg=28, k=7):
    """A piece of a hollow ball round +Z out to the angle `ang`: an eyelid, a shell, a lid. Its rim is round."""
    A = np.linspace(0, math.radians(ang), k + 1)
    m_, t = (r0 + r1) / 2, (r1 - r0) / 2
    outer = [(r1 * math.sin(a) if i else 0, r1 * math.cos(a)) for i, a in enumerate(A)]
    e = A[-1]
    rim = [(m_ * math.sin(e) + t * (math.sin(e) * math.cos(b) + math.cos(e) * math.sin(b)), m_ * math.cos(e) + t * (math.cos(e) * math.cos(b) - math.sin(e) * math.sin(b)))
           for b in np.radians((35, 90, 145))]
    inner = [(r0 * math.sin(a) if i else 0, r0 * math.cos(a)) for i, a in enumerate(A)][::-1]
    return tidy(lathe(outer + rim + inner, seg, sharp=180))


# ================================================================ posing

Mq = lambda M: Matrix([list(r) for r in M]).to_quaternion()
quat = lambda r: Euler([math.radians(float(a)) for a in r], 'XYZ').to_quaternion()
_e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))


def frame3(a, b):
    a, b = unit(a), np.asarray(b, float)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


def lr(name, x=0, y=0, z=0):
    """The same turn on both sides of the body."""
    return {name + '.L': (x, y, z), name + '.R': (x, -y, -z)}


def lrp(name, x, y, z, *r):
    """The same place (and turn: yaw, pitch, roll) on both sides, for goals."""
    r = list(r) + [0] * (3 - len(r))
    return {name + '.L': (x, y, z, *r), name + '.R': (-x, y, z, -r[0], r[1], -r[2])}


class Stage:
    """Turns goals into bone poses, frame by frame: smooth tracks, limbs that reach their goals, parts that trail on springs.

    Controls: 'bone' = turn against its parent, 'bone@' = shift, 'bone#' = scale, '>limb' = goal (x, y, z, yaw, pitch, roll)
    of a limb's end, '|limb' = where its knee or elbow points."""

    def __init__(s, m, base, limbs, springs, home=(0, 0, .5)):
        s.m, s.base, s.limbs, s.springs, s.HOME = m, base, limbs, springs, V(*home)
        s.H = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
        s.T = {b: Vector(t) for b, (h, t, p) in m.bones.items()}
        s.P = {b: p for b, (h, t, p) in m.bones.items()}
        s.main = [b for b in m.bones if not b.startswith('fx')]
        s.spr = [(b, next(v for k, v in springs.items() if b.startswith(k))) for b in s.main if any(b.startswith(k) for k in springs)]
        s.st, s.over = None, 0

    def put(s, B, b, R, loc=(0, 0, 0)):
        p = s.P[b]
        Rp, Xp = (B['R'][p], B['X'][p]) if p else (Quaternion(), Vector((0, 0, 0)))
        B['R'][b], B['q'][b], B['l'][b] = R, Rp.inverted() @ R, Vector(loc)
        B['X'][b] = Xp + Rp @ (s.H[b] - (s.H[p] if p else Vector((0, 0, 0))) + B['l'][b])

    def at(s, B, b, p):
        return np.array(B['X'][b] + B['R'][b] @ (Vector(p) - s.H[b]))

    def solve(s, c):
        B = dict(R={}, X={}, q={}, l={}, s={})
        zero = (0, 0, 0)
        done = {}
        for b in s.main:
            p = s.P[b]
            if b in done:
                continue
            Rp = B['R'][p] if p else Quaternion()
            if b + '#' in c:
                v = c[b + '#']
                B['s'][b] = float(v[0]) if len(v) == 1 else tuple(v)
            lim = next((n for n, l in s.limbs.items() if l[0] == b and '>' + n in c), None)
            if lim is None:
                s.put(B, b, Rp @ quat(c.get(b, zero)), c.get(b + '@', zero))
                continue
            a, k, e, space, rest = s.limbs[lim]
            g = np.asarray(c['>' + lim], float)
            T, pole, Re = g[:3], np.asarray(c['|' + lim], float), quat((g[4], g[5], g[3]))
            if space:
                T, pole, Re = s.at(B, space, T), np.array(B['R'][space] @ Vector(pole)), B['R'][space] @ Re
            P0 = np.array(B['X'][p] + Rp @ (s.H[a] - s.H[p]))
            la, lb = (s.H[k] - s.H[a]).length, (s.H[e] - s.H[k]).length
            d = T - P0
            D = np.linalg.norm(d)
            s.over = max(s.over, D - la - lb)
            u = d / D
            D = min(max(D, abs(la - lb) + .02), (la + lb) * .997)
            pole = unit(pole - u * (pole @ u))
            x = (la * la + D * D - lb * lb) / (2 * D)
            K = P0 + u * x + pole * math.sqrt(max(la * la - x * x, 0))
            E = P0 + u * D
            axn = np.cross(u, pole)
            for n, d_, r_ in ((a, K - P0, s.H[k] - s.H[a]), (k, E - K, s.H[e] - s.H[k])):
                r_ = np.array(r_)
                s.put(B, n, Mq(frame3(d_, axn) @ frame3(r_, np.cross(unit(r_), rest)).T))
            s.put(B, e, Re)
            done[k] = done[e] = 1
        return B

    def tracks(s, keys, L):
        names = set(s.base) | {n for k in keys.values() for n in k}
        out = {}
        for n in names:
            b = s.base.get(n)
            if b is None:
                b = (1.0,) if n.endswith('#') and np.isscalar(next(k[n] for k in keys.values() if n in k)) else (1, 1, 1) if n.endswith('#') else (0, 0, 0)
            t = {0: b, L: b}
            for f, k in keys.items():
                if n in k:
                    t[f] = k[n]
            fr = sorted(t)
            out[n] = (fr, np.array([np.atleast_1d(np.asarray(t[f], float)) for f in fr]))
        return out

    def clip(s, name, L, keys, extra=None, loop=False, fx=None, **ev):
        tr = s.tracks(keys, L)
        s.over = 0
        bodies, worst = [], (0, 0)
        for f in range(L + 1):
            c = {n: pchip_(a, b, float(f)) for n, (a, b) in tr.items()}
            if extra:
                extra(f, c)
            if s.st is None and f == 0:                # every later clip starts and ends in the first pose of idle
                first = c
            s.over = 0
            bodies.append(s.solve(c))
            worst = max(worst, (s.over, f))
        if worst[0] > .025:
            print(f'  {name}: a limb is {worst[0]:.2f} m too short at frame {worst[1]}')
        s.swing(bodies, L, loop)
        if s.st is None:
            s.st, s.base = bodies[0], first
            s.m.stance({b: dict(rot=_e(s.st['q'][b]), loc=tuple(s.st['l'][b]), scale=s.st['s'].get(b, 1)) for b in s.main})
        S = s.st
        if not loop:                               # hand over to the idle clip without a jump
            for f in range(L + 1):
                w = max(1 - f / 4, 1 - (L - f) / 8, 0)
                if w > 0:
                    for b, _ in s.spr:
                        bodies[f]['q'][b] = bodies[f]['q'][b].slerp(S['q'][b], float(smoothstep(w)))
        out = {}
        for f in range(0, L + 1, 2 if loop else 1):
            B = bodies[f]
            out[f] = {b: dict(rot=_e(B['q'][b] @ S['q'][b].inverted()), loc=tuple(B['l'][b] - S['l'][b]), scale=B['s'].get(b, 1)) for b in s.main}
        for b, a0, a1, g in (fx(bodies) if fx else ()):
            H = np.array(s.H[b])
            for f in range(max(a0, 0 if name == 'summon' else 1), min(a1, L - 1) + 1):          # an entrance may open on an effect
                if loop and f % 2:
                    continue
                p, r, z = g(f, (f - a0) / max(a1 - a0, 1))
                q = r if isinstance(r, Quaternion) else quat(r)
                z = max(float(z), HIDDEN) if np.isscalar(z) else tuple(max(float(x), HIDDEN) for x in z)
                out[f][b] = dict(rot=_e(q), loc=tuple(np.asarray(p, float) - H), scale=z)
            for f in (a0 - 1, a1 + 1):
                if f in out:
                    out[f].setdefault(b, dict(rot=(0, 0, 0), scale=HIDDEN))
        s.m.clip(name, L, out, loop=loop, **ev)
        return bodies

    def swing(s, bodies, L, loop):
        """A trailing bone's own pose is where its spring pulls it to."""
        q0 = [{b: B['q'][b].copy() for b, _ in s.spr} for B in bodies]
        st = {}
        for f in (list(range(L)) * 3 if loop else [0] * 25 + list(range(L + 1))):
            B = bodies[f]
            e = 1.0 if loop else float(smoothstep(f, L, L - 14))
            for b in s.main:                       # parents first, so that children of trailing bones follow too
                p = s.P[b]
                sp = next((v for n, v in s.spr if n == b), None) if p else None
                if sp is None:
                    if p:
                        s.put(B, b, B['R'][p] @ B['q'][b], B['l'][b])
                    continue
                k, damp, lim = sp
                base = B['R'][p] @ q0[f][b]
                h = B['X'][p] + B['R'][p] @ (s.H[b] - s.H[p] + B['l'][b])
                r = base @ (s.T[b] - s.H[b])
                ln = r.length
                tgt = h + r
                x, v = st.get(b, (tgt, Vector((0, 0, 0))))
                for _ in range(2):
                    v = (v + (tgt - x) * k) * damp
                    x = x + v
                d, u_ = (x - h).normalized(), r / ln
                if d.dot(u_) < lim:
                    sd = (d - u_ * d.dot(u_)).normalized()
                    d = u_ * lim + sd * math.sqrt(1 - lim * lim)
                x = h + d * ln
                st[b] = (x, v)
                if not loop and e < 1:
                    d = (d * e + u_ * (1 - e)).normalized()
                s.put(B, b, u_.rotation_difference(d) @ base, B['l'][b])
        if loop:
            bodies[L] = bodies[0]


# ================================================================ effects

FXH = V(0, 0, .5)                                  # effects are modelled round this point and shrink into it


def fxb(m, *names, home=None):
    h = FXH if home is None else np.asarray(home, float)
    for n in names:
        m.bone(n, tuple(h), tuple(h + (0, 0, .3)), 'root')


def ribbon(path, w, side, cols, a=(0, .95, 0), res=5, fade=(.0, 1, .0), curl=0.0, prof=None):
    """A flat band of light along a path. w: width; side: the direction of its width, or one for every point.
    cols: colours along it; a: alpha along it; fade: alpha across it."""
    C = spline(path, res)
    n = len(C)
    u = np.linspace(0, 1, n)
    S = np.broadcast_to(np.asarray(side, float), (len(path), 3))
    S = unit(np.stack([np.interp(u, np.linspace(0, 1, len(S)), S[:, k]) for k in range(3)], 1))
    p = np.interp(u, np.linspace(0, 1, len(prof)), prof) if prof is not None else np.sin(np.pi * np.clip(u * .92 + .04, 0, 1)) ** .6
    vs = np.linspace(-1, 1, 7)
    fa = np.interp(vs, np.linspace(-1, 1, len(fade)), fade)
    N = unit(np.cross(unit(np.gradient(C, axis=0)), S))
    pts = np.stack([C + S * (w / 2 * p * v)[:, None] + N * (curl * w * v * v * p)[:, None] for v in vs], 1)
    f = [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(n - 1) for j in range(6)]
    col = np.ones((n, 7, 4))
    col[:, :, :3] = ramp(u, *zip(np.linspace(0, 1, len(cols)), cols))[:, None]
    col[:, :, 3] = np.interp(u, np.linspace(0, 1, len(a)), a)[:, None] * fa
    return Geo(pts.reshape(-1, 3), f, col.reshape(-1, 4), mat='fx', sharp=180)


def halo(R, r, col, alpha=.95, seg=48, sides=7, flat=1.0):
    """A glowing ring round +Z."""
    return ring(R, r, seg, sides, sharp=180).scale(1, 1, flat).paint(col, alpha=alpha).use('fx')


def orb(r, col, alpha=.9, hot=None, seg=18):
    g = ball(r, seg, seg * 3 // 5).paint(col, alpha=alpha).use('fx', 180)
    if hot:
        g.tint(hot, lambda v, n: smoothstep(n[:, 2] - n[:, 1] * .6, .2, 1.0))
    return g


pop = lambda t, a=.25, b=.7: float(smoothstep(t, 0, a) * (1 - smoothstep(t, b, 1)))      # grow, hold, vanish
lerp = lambda f, x, y: np.array([np.interp(f, x, q) for q in np.array(y, float).T]) if np.ndim(y[0]) else float(np.interp(f, x, y))


def join(parts):
    out = parts[0].copy()
    for g in parts[1:]:
        out = out + g
    return out


LIME, LIME2, LIME3 = '#5fb52b', '#a8e04a', '#2f8f35'
PINK, PINK2, PINK3 = '#ff2f8a', '#ff86bd', '#c3105f'
CREAM, CREAM2 = '#fff6cf', '#f4ffb0'
WHITE, WHITE2 = '#ffffff', '#dfeaf8'
PAINT, PAINT2, PAINT3 = '#e6f4d6', '#ffffff', '#cbe6b0'
GLAZE, GLAZE2, GLAZE3 = '#3f9a38', '#6cc452', '#1f6b2e'      # green glaze, painted in white
PET, PET2 = ('#c3e37c', '#fffef2'), ('#a4d45c', '#f2fbd2')     # her cream petals
ROOT, ROOT2 = '#8ccf5a', '#e9f3b0'
GOLD = '#ffc94a'
LEAFC = ('#1f8f3c', '#7fd046')
RIB = '#dcf7a0'

m = Garden('snaptrix', 'Snaptrix, Countess of the Flytraps', deck='Garden', role='medium', attribute='EARTH', type='Plant', level=5,
           atk=2000, defense=2300, accent='#ff4f9e', range='ranged',
           lore='At court she is known for her manners, her collar and her appetite. '
                'Invitations to her table are written in nectar, and it is considered rude to have plans for the following day.')

# ================================================================ skeleton

PZ = .40                                             # underside of the pot
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('go', (0, 0, .001), (0, 0, .15), 'root')
m.bone('pot', (0, 0, PZ), (0, 0, 1.0), 'go')
LEGA = [30, 92, 150]                                 # degrees from straight ahead
LEGP = []
for i, a in enumerate(LEGA):
    r = math.radians(a)
    d = V(math.sin(r), -math.cos(r), 0)
    P = [d * .20 + V(0, 0, .46), d * .56 + V(0, 0, .52), d * .80 + V(0, 0, .075), d * 1.02 + V(0, 0, .055)]
    LEGP.append((d, P))
    m.bone(f'legA{i}.L', P[0], P[1], 'pot')
    m.bone(f'legB{i}.L', P[1], P[2], f'legA{i}.L')
    m.bone(f'legC{i}.L', P[2], P[3], f'legB{i}.L')
STEM = [V(0, .06, 1.02), V(0, .15, 1.26), V(0, .19, 1.48), V(0, .13, 1.68), V(0, .02, 1.84)]
STEMS = m.chain('stem', STEM, 'pot')
HD = V(0, .02, 1.98)                                 # the hinge line of the big trap lies behind this point
m.bone('head', STEM[-1], HD + V(0, 0, .3), STEMS[-1])
HINGE = V(0, .46, 0)
m.bone('jawU', HD + HINGE, HD + V(0, -.5, .1), 'head')
m.bone('jawL', HD + HINGE, HD + V(0, -.5, -.1), 'head')
EYE, EYEN = V(.235, -.30, .335), unit(V(.24, -1, .72))
m.bone('lid.L', HD + EYE, HD + EYE + V(.1, 0, 0), 'jawU')
ARM = [V(.30, -.05, 1.10), V(.58, -.12, 1.24), V(.82, -.22, 1.28), V(1.00, -.34, 1.40), V(1.06, -.44, 1.58)]
m.chain('arm', ARM, 'pot', '.L')
AH = V(1.06, -.46, 1.66)
m.bone('hand.L', ARM[-1], AH + V(0, 0, .12), 'arm4.L')
AHINGE = V(0, .195, 0)
m.bone('hjU.L', AH + AHINGE, AH + V(0, -.2, .05), 'hand.L')
m.bone('hjL.L', AH + AHINGE, AH + V(0, -.2, -.05), 'hand.L')
m.bone('curl1.L', HD + V(.20, .24, .36), HD + V(.34, .34, .60), 'jawU')
m.mirror_bones()
m.bone('bun', HD + V(0, .30, .36), HD + V(0, .42, .62), 'jawU')
LV = []
for i, a in enumerate((20, 62, 104, 146)):
    for s in (1, -1):
        r = math.radians(a * s)
        d = V(math.sin(r), -math.cos(r), 0)
        LV.append((d, m.bone(f'leaf{i}' + SIDE[s], d * .46 + V(0, 0, 1.18), d * .85 + V(0, 0, 1.10), 'pot')))
LIDC = V(0, .70, 1.05)                               # the pot's lid, worn on the back
m.bone('lidpot', LIDC, LIDC + V(0, .2, .06), 'pot')
fxb(m, 'fx_ball0', 'fx_ball1', 'fx_ball2', 'fx_trail0', 'fx_trail1', 'fx_trail2', 'fx_pet0', 'fx_pet1', 'fx_pet2', 'fx_ring0', 'fx_ring1', 'fx_ring2',
    'fx_wind0', 'fx_wind1', 'fx_wind2', 'fx_glow', 'fx_flash', 'fx_shield', 'fx_star', 'fx_clash', 'fx_dust', home=(0, 0, .85))
FXH = V(0, 0, .85)

# ================================================================ the pot

PROF = [(.30, .40), (.40, .405), (.43, .43), (.425, .465), (.424, .478), (.50, .55), (.62, .68), (.685, .82), (.675, .95), (.60, 1.07), (.545, 1.135), (.56, 1.17), (.625, 1.19),
        (.645, 1.225), (.625, 1.26), (.57, 1.265), (.525, 1.235), (.50, 1.17), (.47, 1.12), (0, 1.10)]
PR = spline(PROF, 2)
pot = lathe([tuple(np.maximum(q, 0)) for q in PR], 46, sharp=180)
r_ = np.hypot(pot.v[:, 0], pot.v[:, 1])
z_ = pot.v[:, 2]
pot.paint(GLAZE).grad(GLAZE3, GLAZE2, 'z', .45, 1.15)
pot.tint(PAINT, lambda v, n: (r_ > .52) * smoothstep(z_, 1.165, 1.18))                    # the lip
pot.tint(PAINT, lambda v, n: smoothstep(z_, .478, .466) * (r_ > .29))                                       # the foot
pot.tint(LEAFC[0], lambda v, n: (r_ < .50) * (z_ > 1.05))
m.add(tidy(pot.use('gem', 180)), 'pot')
_out = PR[(PR[:, 1] < 1.18)][:-1]
_out = _out[np.argsort(_out[:, 1])]
_out = _out[_out[:, 0] > .39]


def wall(z):
    return np.interp(z, _out[:, 1], _out[:, 0])


def on_pot(a, z, h=.006):
    """The point at angle a (from the front) and height z, h above the glaze."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    dz = (wall(z + .01) - wall(z - .01)) / .02
    k = 1 / np.sqrt(1 + dz ** 2)
    r = wall(z) + h * k
    return np.stack([r * np.sin(a), -r * np.cos(a), z - h * k * dz], -1)


def glaze(P):                                        # distance to the wall, good enough to lay leaves on
    z = np.clip(P[:, 2], .46, 1.14)
    dz = (wall(z + .01) - wall(z - .01)) / .02
    return (np.hypot(P[:, 0], P[:, 1]) - wall(z)) / np.sqrt(1 + dz ** 2)


def stroke(pts, w, cols, prof=PETAL, n=8, **kw):
    """One brush stroke on the pot: pts = (angle, height)."""
    P = on_pot(np.array([q[0] for q in pts]), np.array([q[1] for q in pts]), .007)
    c = P[len(P) // 2] * (1, 1, 0)
    return blade(P, w, c, prof, 0, .012, n, cols, ribh=0, fine=False, cling=(glaze, lambda u, v: .012 - .013 * np.maximum(np.abs(v) ** 6, np.maximum(np.asarray(u) - .93, 0) / .07)), sheet=True, **kw).use('gem', 180)


def line(pts, r, col):
    P = on_pot(np.array([q[0] for q in pts]), np.array([q[1] for q in pts]), .003)
    return round_tube(P, r, col, sides=6, res=2, mat='gem')


for z, r in ((1.085, .010), (.565, .010)):
    m.add(tidy(ring(float(wall(z)) + .002, r, 60, 6, sharp=180).move(0, 0, z).paint(PAINT).use('gem', 180)), 'pot')
for i in range(20):                                  # a lotus border at the foot, small arches at the neck
    a = 2 * math.pi * i / 20
    m.add(stroke([(a, .575), (a, .625), (a, .690)], .125, (PAINT, PAINT2), HEART), 'pot')
for i in range(24):
    a = 2 * math.pi * (i + .5) / 24
    m.add(stroke([(a, 1.075), (a, 1.045), (a, 1.010)], .075, (PAINT, PAINT2), HEART, 8), 'pot')
MED = [2 * math.pi * k / 4 + math.pi / 4 for k in range(4)]
for a in MED:                                        # four peonies with scrolls between them
    k = float(1 / wall(.84))
    for j, (R, w, q, cs) in enumerate(((.125, .092, 8, (PAINT3, PAINT2)), (.075, .060, 6, (GLAZE, '#a8e07c')))):
        for i in range(q):
            b = 2 * math.pi * (i + .5 * j) / q
            m.add(stroke([(a + math.cos(b) * R * t * k, .845 + math.sin(b) * R * t) for t in (.18, .6, 1)], w, cs, n=8), 'pot')
    m.add(tidy(ball((.026, .026, .012), 10, 5).paint(GOLD).use('gem', 180)).aim(on_pot(a, .845, .012), on_pot(a, .845, 1) - on_pot(a, .845, 0)), 'pot')
    for s in (1, -1):
        c = a + s * math.pi / 4
        pts = [(a + s * .24, .845), (a + s * .36, .915), (a + s * .54, .925), (c - s * .06, .86)]
        t = np.linspace(0, 1, 9)
        sp = [(c - s * (.06 + .115 * (1 - q) * math.cos(q * 5.2) - .115 * 1) * 1.0, .86 - .070 * math.sin(q * 5.2) * (1 - .55 * q)) for q in t[1:]]
        m.add(line(pts + sp[1:], .0085, PAINT), 'pot')
        m.add(stroke([(a + s * .38, .905), (a + s * .43, .865), (a + s * .47, .815)], .060, (PAINT, PAINT2), LEAF, 8), 'pot')
        m.add(stroke([(a + s * .40, .92), (a + s * .45, .955), (a + s * .53, .975)], .050, (PAINT, PAINT2), LEAF, 8), 'pot')

# The lid: a shallow painted dish with a bud for a knob. Its face looks along the bone.
LR = .640
L_ = [(0, .175), (.10, .170), (.30, .140), (.48, .085), (.60, .030), (.645, .005), (.655, -.020), (.630, -.040), (.55, -.030), (.52, -.055), (.49, -.050), (.44, .030), (.25, .085), (0, .115)]
lid = lathe([tuple(np.maximum(q, (0, -9))) for q in spline(L_, 2)], 42, sharp=180).grad(GLAZE2, GLAZE, 'z')
rr = np.hypot(lid.v[:, 0], lid.v[:, 1])
lid.tint(PAINT, lambda v, n: smoothstep(rr, .585, .600))
LIDF = lambda r: np.interp(r, [q[0] for q in L_[:6]], [q[1] for q in L_[:6]])
_lp = spline(L_[:6], 6)
LIDF = lambda r: np.interp(r, _lp[:, 0], _lp[:, 1])


def lidf(P):
    r = np.hypot(P[:, 0], P[:, 1])
    dz = (LIDF(np.minimum(r + .01, .62)) - LIDF(np.maximum(r - .01, 0))) / .02
    return (P[:, 2] - LIDF(r)) / np.sqrt(1 + dz ** 2)


parts = [lid.use('gem', 180)]


def lstroke(pts, w, cols, prof=PETAL, n=9, up=0.0, **kw):
    P = np.array([(r * math.cos(a), r * math.sin(a), float(LIDF(r)) + .007) for r, a in pts])
    return blade(P, w, (0, 0, 1), prof, 0, .012, n, cols, ribh=0, fine=False, cling=(lidf, lambda u, v, up=up: up + .009 - .013 * np.maximum(np.abs(v) ** 6, np.maximum(np.asarray(u) - .93, 0) / .07)), sheet=True, **kw).use('gem', 180)


for i in range(16):
    a = 2 * math.pi * i / 16
    parts.append(lstroke([(.565, a), (.52, a), (.455, a)], .150, (PAINT, PAINT2), HEART, 9))
for i in range(8):
    a = 2 * math.pi * i / 8
    parts.append(lstroke([(.15, a), (.27, a), (.39, a)], .195, (PAINT3, PAINT2), PETAL))
    parts.append(lstroke([(.20, a), (.27, a), (.345, a)], .085, (GLAZE, '#a8e07c'), PETAL, 8, up=.009))
parts.append(tidy(ring(.425, .009, 60, 8, sharp=180).move(0, 0, float(LIDF(.425)) + .002).paint(PAINT).use('gem', 180)))
parts.append(tidy(lathe([tuple(q) for q in np.maximum(spline([(.115, .16), (.105, .185), (.060, .200), (.055, .225), (.095, .265), (.100, .310), (.060, .360), (0, .385)], 2), 0)], 18, sharp=180).grad('#e79a18', '#ffe08a').use('gem', 180)))
for g in parts:
    m.add(g.aim(LIDC, (0, 1, .32), (1, 0, 0)), 'lidpot')

# Soft ground inside the rim, and broad leaves over it
for i, (d, b) in enumerate(LV):
    k = 1 - .10 * (i // 2 % 2)
    P = [d * .30 + V(0, 0, 1.12), d * .52 * k + V(0, 0, 1.30), d * .78 * k + V(0, 0, 1.28), d * .98 * k + V(0, 0, 1.06)]
    m.add(blade(P, .40, d * .5 + V(0, 0, 1), HEART, .45, .030, 11, LEAFC, rib=RIB, edge='#b7ea6c', vein='#8fdb5a', veins=4), b)

# ================================================================ roots to walk on

for i, (d, P) in enumerate(LEGP):
    tip = P[3]
    side = np.cross(d, (0, 0, 1))
    Q = [P[0], (P[0] + P[1]) / 2 + V(0, 0, .055), P[1], (P[1] + P[2]) / 2 + d * .035, P[2], tip, tip + d * .10 + V(0, 0, .035), tip + d * .13 + V(0, 0, .10), tip + d * .085 + V(0, 0, .135)]
    for path, rad in ((Q, [.125, .125, .115, .095, .082, .060, .042, .030, .020]),
                      ([P[2] - d * .02, P[2] + d * .08 + side * .07 - V(0, 0, .010), P[2] + d * .18 + side * .19 - V(0, 0, .008), P[2] + d * .22 + side * .25 + V(0, 0, .05)], [.070, .052, .036, .020])):
        g = tube(path, rad, sides=10, res=3, sharp=180)
        g.col[:, :3] = ramp(smoothstep(g.v @ d, .35, 1.12), (0, LIME3), (.45, LIME), (1, ROOT2))
        m.add(tidy(g), bones=[f'legA{i}.L', f'legB{i}.L', f'legC{i}.L'], power=5, mirror=True)
    for t, r in ((.40, .124), (.62, .112)):          # two soft rings round every thigh
        c = pchip_([0, .5, 1], np.array([P[0], (P[0] + P[1]) / 2 + V(0, 0, .055), P[1]]), t)
        c2 = pchip_([0, .5, 1], np.array([P[0], (P[0] + P[1]) / 2 + V(0, 0, .055), P[1]]), t + .05)
        m.add(tidy(ring(r, .016, 20, 6, sharp=180).paint(LIME2)).aim(c, c2 - c), f'legA{i}.L', mirror=True)

# ================================================================ stem, necklace and ruff

stem = round_tube([V(0, .0, 1.02), *STEM[1:3], V(0, .155, 1.565)], [.17, .145, .125, .115], LIME3, LIME2, 18, 4)
m.add(stem, bones=['pot'] + STEMS + ['head'], power=4)
for i in range(2):                                   # sepals climb the stem
    for s in (1, -1):
        a = STEM[1] * (1 - i % 2 * .5) + STEM[2] * (i % 2 * .5) if i < 2 else STEM[2] * (1 - i % 2 * .5) + STEM[3] * (i % 2 * .5)
        d = unit(V(s, .15 * (-1) ** i, 0))
        if (i + (s > 0)) % 2:
            continue
        m.add(blade([a + d * .09, a + d * .20 + V(0, 0, .09), a + d * .34 + V(0, 0, .06)], .17, (0, 0, 1), LEAF, .6, .022, 11, LEAFC, rib=RIB, fine=False), STEMS[1 if i < 2 else 2])
NK = V(0, .115, 1.625)
NA = unit(STEM[4] - STEM[3])
for i in range(12):                                  # ruff of pink petals under the head
    a = 2 * math.pi * i / 12
    u = unit(np.cross(NA, (1, 0, 0)))
    w = np.cross(NA, u)
    d = u * math.cos(a) + w * math.sin(a)
    o = NK - NA * .085
    m.add(blade([o + d * .08, o + d * .21 + NA * .035, o + d * .33 + NA * .01, o + d * .41 - NA * .06], .215, NA, PETAL, .45, .024, 11, PET2 if i % 2 else PET, ribh=.25, fine=False), 'jawL')
# Dew pearls: two strands, the large ones in front.
for j, (k, R, drop_, r0, r1) in enumerate(((12, .185, .075, .028, .048), (14, .245, .175, .028, .060))):
    c = NK - NA * (.045 + .02 * j)
    for i in range(k):
        a = 2 * math.pi * i / k
        f = (1 + math.cos(a)) / 2
        d = V(math.sin(a), -math.cos(a), 0)
        r = r0 + (r1 - r0) * f ** 2
        p = c + d * (R - .02) + V(0, -.02 * f, -.02 - drop_ * f ** 1.5)
        b = ball(r, 10, 7).grad('#8fdcf2', '#f4ffff').move(*p)
        m.add(tidy(b.use('gem', 180)), 'stem4')
p = NK - NA * .065 + V(0, -.255, -.275)
g = lathe([tuple(q) for q in np.maximum(spline([(0, -.095), (.045, -.080), (.066, -.040), (.050, .010), (.022, .050), (0, .085)], 4), (0, -1))], 22, sharp=180).grad('#e79a18', '#ffe08a').use('gem', 180)
m.add(tidy(g.move(*p)), 'stem4')

# ================================================================ the traps


def lobe(rx, ry, rz, th, seg, eyes=False):
    """Half a trap, turned like a bowl: a hollow dome with a thick rolled lip, open at z = 0. Every ring is an even row."""
    c, k = V(rx - th * .55, th * .50), th * .60                         # the lip is a round roll
    pr, tag = [], []
    for a in np.radians(np.linspace(0, 72, 9)):
        pr.append((rx * math.sin(a), rz * math.cos(a)))
        tag.append(0)
    for a in np.radians((62, 40, 10, -30, -75, -120, -160, -195)):
        pr.append((c[0] + k * math.cos(a), c[1] + k * math.sin(a)))
        tag.append(1)
    for a in np.radians(np.linspace(76, 0, 8)):
        pr.append(((rx - th * 1.05) * math.sin(a), (rz - th * .8) * math.cos(a)))
        tag.append(2)
    pr = [(max(r, 0) if r > 1e-6 else 0, z) for r, z in pr]
    g = lathe(pr, seg, sharp=180)
    tg = np.concatenate([[t] * (1 if r < 1e-5 else seg) for (r, z), t in zip(pr, tag)])
    zt = np.concatenate([[z] * (1 if r < 1e-5 else seg) for (r, z) in pr])
    g.scale(1, ry / rx, 1)
    if eyes:                                                            # two soft mounds carry the eyes
        def f(P):
            A = np.column_stack([np.abs(P[:, 0]), P[:, 1:]])
            d = smin(ell(A, (0, 0, 0), (rx, ry, rz)), ell(A, EYE + V(-.01, .09, -.045), (.175, .190, .155)), .08)
            return smax(d, -(np.linalg.norm(A - EYE - EYEN * .05, axis=1) - .150), .03)
        on = np.nonzero((tg == 0) & (zt > rz * .33))[0]
        w = smoothstep(zt[on], rz * .33, rz * .5)[:, None]
        g.v[on] = g.v[on] * (1 - w) + onto(f, g.v[on], 0, 8) * w
    g.col[:, :3] = np.where((tg == 0)[:, None], mix(LIME, LIME2, smoothstep(zt, 0, rz)), np.where((tg == 1)[:, None], rgb('#c6ec66'), mix(PINK3, PINK, smoothstep(-zt, -rz * .8, -rz * .2))))
    return tidy(g)


def trap(rx, ry, rz, rz2, th, seg, lash, n, at, bU, bL, eyes=False, mirror=False):
    for q, bone, zr in ((1, bU, rz), (-1, bL, rz2)):
        parts = [lobe(rx, ry, zr, th, seg, eyes and q > 0)]
        for i in range(n if q > 0 else n - 1):       # lashes: long soft teeth, longest in front
            a = (i - (n - 1) / 2 if q > 0 else i - (n - 2) / 2) * math.radians(212) / (n - 1)
            f = math.cos(a / 2) ** .6
            d = V(math.sin(a) * rx, -math.cos(a) * ry, 0) * (1 - th * .45 / min(rx, ry))
            o = unit(V(math.sin(a) / rx, -math.cos(a) / ry, 0))
            L = lash * (.62 + .38 * f)
            p = d + V(0, 0, th * .50)
            r = L * .115
            P = [p, p + o * L * .34 - V(0, 0, L * .02), p + o * L * .62 - V(0, 0, L * .26), p + o * L * .70 - V(0, 0, L * .62), p + o * L * .60 - V(0, 0, L * .92)]
            parts.append(round_tube(P, [r, r * .95, r * .78, r * .55, r * .30], LIME2, CREAM, 8, 2))
            parts[-1].col[:, :3] = ramp(np.clip(np.linalg.norm(parts[-1].v - p, axis=1) / (L * .95), 0, 1), (0, '#c6ec66'), (.28, CREAM), (1, '#ffffff'))
        for p in parts:
            if q < 0:
                p.scale(1, 1, -1)
            m.add(p.move(*at), bone, mirror=mirror)


trap(.56, .60, .44, .33, .085, 44, .34, 11, HD, 'jawU', 'jawL', True)
trap(.235, .255, .175, .135, .042, 30, .175, 7, AH, 'hjU.L', 'hjL.L', False, True)

# Eyes on top of the big head: heavy pink lids and long lashes
for g in eyeball(.142, ('#0f8a4a', '#8ff07a'), size=.86, flat=.86, half=True, seg=28):
    m.add(g.aim(HD + EYE + EYEN * .02, (0, 0, 1), EYEN), 'jawU', mirror=True)
E0 = HD + EYE + EYEN * .012
eyelid = cap(.150, .176, 54, 28, 6)
la = unit(V(-.10, .02, 1))
eyelid = eyelid.aim(E0, la, EYEN)
eyelid.col[:, :3] = mix('#1f7d3c', '#58c24a', smoothstep((eyelid.v - E0) @ la, .06, .17))
m.add(eyelid, 'lid.L', mirror=True)
rt = unit(np.cross(la, EYEN))
fw = np.cross(rt, la)
fw = fw if fw @ EYEN > 0 else -fw
for i in range(5):                                   # lashes on the rim of the lid
    a = math.radians(-48 + 27 * i) * (1 if rt[0] > 0 else -1)
    d = fw * math.cos(a) + rt * math.sin(a)
    p = E0 + (d * math.sin(math.radians(54)) + la * math.cos(math.radians(54))) * .166
    L = .135 + .012 * i
    m.add(round_tube([p, p + d * L * .5 + la * L * .08, p + d * L * .85 + la * L * .45], [.0135, .0115, .0075], '#123d24', sides=8, res=3), 'lid.L', mirror=True)

# Tongue: a soft pad with a groove, and dew on the lips
tg = melt(lambda P: smax(smin(ell(P, (0, -.08, 0), (.235, .36, .075)), ell(P, (0, -.30, .015), (.20, .17, .065)), .05), -(np.hypot(P[:, 0], P[:, 2] - .10) - .042), .04), (-.30, -.55, -.12), (.30, .34, .14), .034)
m.add(tg.grad(PINK3, '#ff6aa9', 'y', .2, -.4).move(*(HD + V(0, .02, -.175))), 'jawL')

# Hair: a bud for a bun, with two fern curls
bun = []
for j, (k, R, L, op) in enumerate(((5, .055, .25, .02), (6, .085, .24, .07), (7, .105, .20, .15))):
    for i in range(k):
        a = 2 * math.pi * (i + .5 * (j % 2)) / k
        d = V(math.cos(a), math.sin(a), 0)
        bun.append(blade([d * R * .3, d * (R + .045) + V(0, 0, L * .35), d * (R + .03 + op * .4) + V(0, 0, L * .75), d * (R * .5 + op) + V(0, 0, L * 1.05)], .16 + .02 * j, -d, PETAL, 1.0, .018, 7, PET2 if j % 2 else PET, ribh=0, fine=False, back=('#9ccb58', '#e6f3bd')))
for i in range(6):
    a = 2 * math.pi * (i + .25) / 6
    d = V(math.cos(a), math.sin(a), 0)
    bun.append(blade([d * .03, d * .15 + V(0, 0, .02), d * .29 + V(0, 0, .035), d * .37 - V(0, 0, .02)], .15, (0, 0, 1), LEAF, .5, .020, 8, LEAFC, rib=RIB, fine=False))
bun = join(bun)
m.add(bun.aim(HD + V(0, .20, .395), (0, .45, 1), (0, -1, 0)), 'bun')
c0 = HD + V(.20, .22, .385)
t = np.linspace(0, 1, 15)
U_, W_ = unit(V(.80, .25, .35)), unit(V(-.10, .15, 1))
ctr = c0 + W_ * .30 + U_ * .13
P = [c0, c0 + W_ * .13 - U_ * .015] + [ctr + (U_ * -math.cos(q * 8.6) + W_ * math.sin(q * 8.6)) * .150 * (1 - .74 * q) for q in t]
m.add(round_tube(P, [.050, .047] + list(np.linspace(.044, .026, 14)) + [.030], LIME3, LIME2, 10, 3), 'curl1.L', mirror=True)
m.add(tidy(ball(.040, 16, 10).paint(GOLD).use('gem', 180)).move(*P[-1]), 'curl1.L', mirror=True)

# ================================================================ arms

g = round_tube([ARM[0] - V(.12, 0, .02), *ARM[:4], ARM[4] - unit(ARM[4] - ARM[3]) * .20], [.075, .072, .064, .058, .054, .052], LIME3, LIME2, 14, 4)
m.add(g, bones=[f'arm{i}.L' for i in range(1, 5)] + ['hand.L'], power=5, mirror=True)
ax = unit(ARM[4] - ARM[3])
u = unit(np.cross(ax, (0, 1, 0)))
w = np.cross(ax, u)
for i in range(7):                                   # cuffs of petals and a bracelet of dew
    a = 2 * math.pi * i / 7
    d = u * math.cos(a) + w * math.sin(a)
    o = ARM[4] - ax * .10
    m.add(blade([o + d * .04, o + d * .105 + ax * .02, o + d * .175 - ax * .025], .115, ax, PETAL, .4, .016, 7, PET, ribh=.2, fine=False), 'hjL.L', mirror=True)
for i in range(8):
    a = 2 * math.pi * i / 8
    d = u * math.cos(a) + w * math.sin(a)
    m.add(tidy(ball(.023, 10, 6).grad('#8fdcf2', '#f4ffff').use('gem', 180)).move(*(ARM[4] - ax * .125 + d * .066)), 'arm4.L', mirror=True)
for j, (i, s) in enumerate(((1, 1),)):
    a, b = ARM[i], ARM[i + 1]
    d = unit(V(0, s * .5, 1))
    c = a * .4 + b * .6
    m.add(blade([c + d * .04, c + d * .13 + unit(b - a) * .05, c + d * .19 + unit(b - a) * .16], .12, -unit(b - a) + V(0, 0, .8), LEAF, .5, .018, 10, LEAFC, rib=RIB, fine=False), f'arm{i + 1}.L', mirror=True)
# ================================================================ effects

HOT, WARM, COOL = '#ffe3f0', '#ff63ab', '#e3127a'
SKY, SKY2 = '#f1ffe0', '#4fb83f'


def fx_(g, bone, solid=False):
    g.v = g.v + FXH
    m.add(g, bone, fx=True)


for k in range(3):
    # Nectar: a glossy drop in a veil of light, with a tail that is stretched by its speed (it flies towards -Y)
    b = ball(.17, 18, 11)
    b.col[:, :3] = ramp(smoothstep(b.v @ unit(V(-.3, -.4, 1)), -.16, .16), (0, COOL), (.5, '#ff5a9e'), (1, '#ffd36b'))
    fx_(b.use('gem', 180), f'fx_ball{k}')
    fx_(ball(.055, 14, 8).scale(1, 1, .5).aim((-.05, -.06, .145), (-.35, -.4, 1)).paint('#ffffff').use('fx'), f'fx_ball{k}')
    fx_(orb(.235, WARM, .28, seg=24), f'fx_ball{k}')
    for i in range(2):
        a = 2 * math.pi * (i + .25) / 2
        d = V(math.cos(a), 0, math.sin(a))
        fx_(blade([d * .15 + V(0, .02, 0), d * .24 + V(0, .14, 0), d * .17 + V(0, .34, 0)], .15, d, PETAL, -.7, .014, 10, (PINK, '#ffb4d6'), ribh=0, fine=False), f'fx_ball{k}')
    t = tube([(0, q, 0) for q in np.linspace(0, 1, 7)], [.15, .15, .125, .10, .07, .035, 0], sides=10, res=2, cap='none', sharp=180).use('fx')
    t.col[:, :3] = ramp(t.v[:, 1], (0, WARM), (1, COOL))
    t.col[:, 3] = .55 * (1 - t.v[:, 1]) ** 1.2
    fx_(t, f'fx_trail{k}')
    for r, w, a0 in ((.18, .06, 0), (.18, .06, math.pi)):          # two streams wind round it
        q = np.linspace(0, 1, 13)
        P = [V(math.cos(a0 + 7 * u) * r * (1 - .8 * u), u * 1.05, math.sin(a0 + 7 * u) * r * (1 - .8 * u)) for u in q]
        fx_(ribbon(P, w, [V(-p[2], 0, p[0]) + 1e-4 for p in P], (HOT, WARM, COOL), (1, .8, 0), 2, (.5, 1, .5)), f'fx_trail{k}')
    # The burst: a flower that snaps open on the target and clings to it, and a crown of drops
    for j, (n, R, h_, w, c) in enumerate(((7, .78, .10, .44, (PINK, '#ffb9d8')), (5, .50, .28, .36, (PINK3, PINK2)))):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * j) / n
            d = V(math.cos(a), math.sin(a), 0)
            fx_(blade([d * .05, d * R * .5 + V(0, 0, h_ * .1), d * R * .85 + V(0, 0, h_ + .12), d * R * .92 + V(0, 0, h_ + .34)], w, (0, 0, 1), PETAL, .7, .022, 7, c, ribh=.2, fine=False, back=(PINK3, PINK)), f'fx_pet{k}')
    fx_(orb(.17, '#ffd36b', .95, '#ffffff'), f'fx_pet{k}')
    for i in range(6):
        a = 2 * math.pi * i / 6 + .2
        d = V(math.cos(a), math.sin(a), .55 + .25 * (i % 2))
        g = lathe([(0, -.05), (.042, -.035), (.055, 0), (.036, .05), (.012, .105), (0, .13)], 9, 1, sharp=180)
        g.v[:, 2] *= -1
        g.f = [q[::-1] for q in g.f]
        g.grad('#ffd36b', '#ff5a9e')
        fx_(g.aim(d * .62, d).use('gem', 180), f'fx_ring{k}')
    fx_(halo(.62, .030, HOT, .95, 44, 5), f'fx_ring{k}')
    fx_(halo(.70, .018, WARM, .8, 44, 4), f'fx_ring{k}')
    # The breath she takes: spirals of air with petals, that run into her mouth
    for a0 in (0, math.pi):
        q = np.linspace(0, 1, 13)
        a = a0 + k * .7
        P = [V(math.cos(a + 3.0 * u) * (.22 + .78 * u), -.75 * u, math.sin(a + 3.0 * u) * (.22 + .78 * u)) for u in q]
        fx_(ribbon(P, .10, [V(p[0], 0, p[2]) for p in P], ('#ffffff', '#d8ff9a', '#9be35a'), (.9, .75, 0), 2, (.15, 1, .15)), f'fx_wind{k}')
        p = P[6] * 1.08
        d = unit(P[5] - P[7])
        fx_(blade([p - d * .09, p + V(0, -.02, 0), p + d * .10], .11, unit(p), PETAL, .6, .012, 8, (PINK, '#ffb9d8'), ribh=0, fine=False), f'fx_wind{k}')
fx_(orb(.24, WARM, .55, HOT), 'fx_glow')
fx_(orb(.15, '#fff1c4', .95), 'fx_glow')
for name, n, R, w, c in (('fx_star', 10, .70, .17, ('#ffffff', SKY2)), ('fx_flash', 9, .62, .16, (HOT, WARM))):
    for i in range(n):
        a = 2 * math.pi * i / n
        d = V(math.cos(a), 0, math.sin(a))
        L = R * (1 if i % 2 else .66)
        fx_(blade([d * .03, d * L * .5, d * L], w, (0, -1, 0), LEAF, .15, .05, 6, c, ribh=0, fine=False).use('fx', 180), name)
    fx_(orb(.10, '#ffffff', .95), name)
# The guard: a lotus of blue light round the pot, painted like the pot itself
for j, (n, R, h_, w, al) in enumerate(((8, 1.18, 1.35, .92, .50), (8, 1.30, .85, .82, .62))):
    for i in range(n):
        a = 2 * math.pi * (i + .5 * j) / n
        d = V(math.cos(a), math.sin(a), 0)
        P = [d * (R - .28) + V(0, 0, -.82), d * R + V(0, 0, -.62), d * (R + .10) + V(0, 0, -.82 + h_ * .6), d * (R + .02 + .14 * j) + V(0, 0, -.82 + h_)]
        g = blade(P, w, -d, PETAL, .55, .010, 8, (SKY2, '#c2f29a'), fine=False, edge='#ffffff', ribh=0, back=(SKY2, '#c2f29a')).use('fx', 180)
        e = smoothstep(g.col[:, 0], .75, .95)
        g.col[:, 3] = al * (.50 + .5 * e) + (1 - al) * e * .8
        fx_(g, 'fx_shield')
g = halo(1.30, .030, '#ffffff', .95, 60, 6)
fx_(g.move(0, 0, -.80), 'fx_shield')
fx_(halo(1.0, .030, SKY, .95, 56, 6), 'fx_clash')
fx_(halo(1.10, .018, SKY2, .85, 56, 5), 'fx_clash')
for i in range(6):                                   # leaves thrown up when the pot sits down
    a = 2 * math.pi * i / 6
    d = V(math.cos(a), math.sin(a), 0)
    fx_(blade([d * .55, d * .74 + V(0, 0, .12), d * .95 + V(0, 0, .08)], .17, (0, 0, 1), LEAF, .5, .018, 7, LEAFC, rib=RIB, fine=False), 'fx_dust')

# ================================================================ the moves

LIMB, BASE = {}, {}
for i, (d, P) in enumerate(LEGP):
    for s, q in SIDE.items():
        n, f = f'leg{i}{q}', V(s, 1, 1)
        pole = (d * .8 + V(0, 0, 1)) * f
        LIMB[n] = (f'legA{i}{q}', f'legB{i}{q}', f'legC{i}{q}', 'go', pole)
        g = P[2] * f
        BASE['>' + n], BASE['|' + n] = (*g, 0, 0, 0), tuple(pole)
G0 = {k: np.array(v) for k, v in BASE.items()}
BASE |= {'pot@': (0, 0, 0), 'pot': (2, 0, -5), 'stem1': (-3, 0, 0), 'stem2': (3, 0, -2), 'stem3': (4, 0, 2), 'stem4': (0, 0, 2), 'head': (-24, 0, 6), 'jawU': (-15, 0, 0), 'jawL': (15, 0, 0),
         'bun#': (1,), 'stem1#': (1,), 'arm1.L#': (1,), 'arm1.R#': (1,), 'lidpot': (0, 0, 0), 'lidpot@': (0, 0, 0), 'stem1@': (0, 0, 0), 'arm1.L@': (0, 0, 0), 'arm1.R@': (0, 0, 0),
         'arm1.L': (0, 0, 0), 'arm2.L': (0, -8, 0), 'arm3.L': (0, -6, 0), 'hand.L': (-14, 0, -8), 'hjU.L': (-25, 0, 0), 'hjL.L': (15, 0, 0),
         'arm1.R': (0, 14, 0), 'arm2.R': (0, 14, 0), 'arm3.R': (0, 6, 0), 'hand.R': (-20, 0, 8), 'hjU.R': (-16, 0, 0), 'hjL.R': (14, 0, 0), 'lid.L': (0, 0, 0), 'lid.R': (0, 0, 0)}
for _, b in LV:
    BASE[b], BASE[b + '#'] = (0, 0, 0), (1,)
S = Stage(m, BASE, LIMB, {'leaf': (.45, .58, .82), 'curl': (.42, .62, .85), 'bun': (.55, .55, .92)}, home=tuple(FXH))
IDLE = 84


def feet(dx=0.0, dy=0.0, k=1.0):
    return {n: (v[0] * k + dx, v[1] * k + dy, *v[2:]) for n, v in G0.items() if n[0] == '>'}


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['pot@'] = c['pot@'] + V(.012 * s, 0, -.022 * u)
    c['pot'] = c['pot'] + V(0, 1.4 * s, 2 * s)
    for i in range(1, 5):
        c[f'stem{i}'] = c[f'stem{i}'] + V(1.6 * math.sin(2 * w - .5 * i), 2.6 * math.sin(w - .5 * i), 1.5 * math.sin(w - .3 * i))
    c['head'] = c['head'] + V(3 * math.sin(2 * w + .4), -3 * math.sin(w - 1.6), 6 * math.sin(w + .5))
    c['jawU'] = c['jawU'] + V(-5 * u, 0, 0)
    c['jawL'] = c['jawL'] + V(5 * u, 0, 0)
    for q, g, ph in (('.L', 1, 0), ('.R', -1, 2.2)):
        for i in range(1, 5):
            c[f'arm{i}{q}'] = c.get(f'arm{i}{q}', V(0, 0, 0)) + V(3 * math.sin(w - .5 * i + ph), 4 * g * math.sin(2 * w - .6 * i + ph), 0)
        at = 22 if g > 0 else 62                     # each small head snaps once
        k = math.exp(-((f - at) / 2.0) ** 2) - .7 * math.exp(-((f - at + 7) / 3.0) ** 2)
        c['hjU' + q] = c['hjU' + q] + V(16 * k, 0, 0)
        c['hjL' + q] = c['hjL' + q] + V(-14 * k, 0, 0)
        b = math.exp(-((f - 40) / 2.2) ** 2)
        c['lid' + q] = V(46 * b, 0, 0)


S.clip('idle', IDLE, {}, breathe, loop=True)

HIT = 43
SHOT = [(25, 33, '.L', V(-.62, -6.15, 1.15), 1.0), (30, 38, '.R', V(.62, -6.3, 1.05), 1.0), (35, HIT, '', V(0, -6.5, 1.40), 1.7)]


def thrust(q, back):
    """An arm draws back, or strikes forward."""
    g = 1 if q == '.L' else -1
    return {'arm1' + q: (0, 0, 30 * g), 'arm2' + q: (0, -16 * g, 24 * g), 'arm3' + q: (0, -10 * g, 16 * g), 'hand' + q: (-26, 0, -60 * g)} if back else \
           {'arm1' + q: (0, 6 * g, -34 * g), 'arm2' + q: (0, 6 * g, -34 * g), 'arm3' + q: (10, 10 * g, -26 * g), 'hand' + q: (4, 0, 62 * g)}


ATT = {
    6: {'pot@': (0, .03, -.10), 'pot': (5, 0, 0), 'stem1': (8, 0, 0), 'stem2': (8, 0, 0), 'stem3': (6, 0, 0), 'head': (-22, 0, 0), 'jawU': (-4, 0, 0), 'jawL': (4, 0, 0), 'lid.L': (20, 0, 0), 'lid.R': (20, 0, 0)},
    15: {'pot@': (0, .10, .05), 'pot': (-6, 0, 0), 'stem1': (-14, 0, 0), 'stem2': (-13, 0, 0), 'stem3': (-10, 0, 0), 'stem4': (4, 0, 0), 'head': (12, 0, 0), 'jawU': (-60, 0, 0), 'jawL': (16, 0, 0), 'lid.L': (-8, 0, 0), 'lid.R': (-8, 0, 0),
         **thrust('.L', True), **thrust('.R', True), 'hjU.L': (-55, 0, 0), 'hjL.L': (15, 0, 0), 'hjU.R': (-55, 0, 0), 'hjL.R': (15, 0, 0)},
    21: {'pot@': (0, .12, .07), 'pot': (-8, 0, 0), 'stem1': (-16, 0, 0), 'stem2': (-15, 0, 0), 'jawU': (-68, 0, 0), 'jawL': (16, 0, 0), **thrust('.L', True), **thrust('.R', True), 'hjU.L': (-61, 0, 0), 'hjL.L': (15, 0, 0), 'hjU.R': (-61, 0, 0), 'hjL.R': (15, 0, 0)},
    23: {**thrust('.L', True), 'hjU.L': (-8, 0, 0), 'hjL.L': (6, 0, 0)},
    26: {'pot': (-6, 0, -14), **thrust('.L', False), 'hjU.L': (-69, 0, 0), 'hjL.L': (15, 0, 0), 'jawU': (-38, 0, 0), 'jawL': (16, 0, 0)},
    28: {**thrust('.R', True), 'hjU.R': (-8, 0, 0), 'hjL.R': (6, 0, 0)},
    31: {'pot': (-6, 0, 12), **thrust('.R', False), 'hjU.R': (-69, 0, 0), 'hjL.R': (15, 0, 0), 'stem1': (-18, 0, 0), 'stem2': (-18, 0, 0), 'stem3': (-12, 0, 0), 'head': (16, 0, 0), 'jawU': (-10, 0, 0), 'jawL': (8, 0, 0), 'pot@': (0, .15, .08)},
    33: {'stem1': (-19, 0, 0), 'stem2': (-19, 0, 0), 'pot@': (0, .16, .06), 'jawU': (-6, 0, 0), 'jawL': (6, 0, 0)},
    36: {'pot@': (0, -.16, -.05), 'pot': (12, 0, 0), 'stem1': (13, 0, 0), 'stem2': (10, 0, 0), 'stem3': (6, 0, 0), 'stem4': (0, 0, 0), 'head': (-24, 0, 0), 'jawU': (-58, 0, 0), 'jawL': (15, 0, 0), 'lid.L': (4, 0, 0), 'lid.R': (4, 0, 0),
         **thrust('.L', True), **thrust('.R', True), 'hjU.L': (-20, 0, 0), 'hjL.L': (12, 0, 0), 'hjU.R': (-20, 0, 0), 'hjL.R': (12, 0, 0)},
    39: {'pot@': (0, -.20, -.08), 'pot': (14, 0, 0), 'stem1': (15, 0, 0), 'stem2': (12, 0, 0), 'head': (-26, 0, 0), 'jawU': (-52, 0, 0), 'jawL': (15, 0, 0)},
    48: {'pot@': (0, -.12, -.05), 'pot': (9, 0, 0), 'stem1': (9, 0, 0), 'stem2': (8, 0, 0), 'stem3': (6, 0, 0), 'head': (-26, 0, 0), 'jawU': (-22, 0, 0), 'jawL': (13, 0, 0)},
    57: {'pot@': (0, .03, -.03), 'pot': (0, 0, -4), 'stem1': (-6, 0, 0), 'stem2': (0, 0, 0), 'stem3': (2, 0, 0), 'head': (-18, 0, 4), 'jawU': (-2, 0, 0), 'jawL': (2, 0, 0), 'lid.L': (30, 0, 0), 'lid.R': (30, 0, 0)},
    64: {'jawU': (-22, 0, 0), 'jawL': (16, 0, 0), 'lid.L': (0, 0, 0), 'lid.R': (0, 0, 0)},
}


def attack_fx(B):
    big = lambda f: S.at(B[f], 'head', HD + V(0, -.36, 0))
    small = lambda f, q: S.at(B[f], 'hand' + q, AH * V(SIDE_[q], 1, 1) + V(0, -.26, 0))
    out = []
    for k in range(3):
        f0 = 8 + 4 * k
        out.append((f'fx_wind{k}', f0, f0 + 13, lambda f, t, k=k: (big(f) + (0, -.18 - .75 * (1 - t), -.10 * (1 - t)), (0, 60 * k + 200 * t, 0), (1.25 - 1.05 * t ** 1.3) * float(smoothstep(t, 0, .25)))))
        a, b, q, T, z = SHOT[k]
        o = big(a) + (0, -.25, 0) if not q else small(a, q)
        way = lambda f, o=o, T=T, a=a, b=b: o + (T - o) * ((f - a) / (b - a)) + V(0, 0, .55) * 4 * ((f - a) / (b - a)) * (1 - (f - a) / (b - a)) * (.6 if b == HIT else 1)
        turn = lambda f, way=way: Vector((0, -1, 0)).rotation_difference(Vector(unit(way(f + .5) - way(f - .5))))
        out.append((f'fx_ball{k}', a, b, lambda f, t, z=z, way=way, turn=turn: (way(f), turn(f) @ Quaternion((0, 1, 0), f * .5), z * (.55 + .45 * min(t * 3, 1)))))
        out.append((f'fx_trail{k}', a + 1, b, lambda f, t, z=z, way=way, turn=turn, o=o: (way(f), turn(f) @ Quaternion((0, 1, 0), f * .7), (z, min(1.9, .1 + np.linalg.norm(way(f) - o) * .7), z))))
        out.append((f'fx_pet{k}', b, 66 + 2 * k, lambda f, t, z=z, T=T, b=b, k=k: (T + (0, .05, -.30 * float(smoothstep(t, .5, 1))), quat((-24, 0, 30 * k + 14 * t)), .92 * z ** .75 * lerp(f - b, (0, 1, 3, 5), (.35, .9, 1.18, 1.0)) * (1 - float(smoothstep(t, .78, 1))) * V(1, 1, 1.0))))
        out.append((f'fx_ring{k}', b, b + 9, lambda f, t, z=z, T=T: (T + (0, .05, .10), quat((-24, 0, 60 * t)), z ** .75 * (.45 + .95 * t ** .55) * (1 - float(smoothstep(t, .72, 1))))))
    out.append(('fx_glow', 14, 34, lambda f, t: (big(f) + (0, .20, 0), (0, 0, 0), (.3 + .9 * t) * (1 + .08 * math.sin(f * 1.7)))))
    out.append(('fx_flash', 35, 40, lambda f, t: (big(35) + (0, -.30, 0), (0, 30 * t, 0), (.8, 1.35, 1.2, .8, .45, .1)[f - 35])))
    out.append(('fx_flash', HIT, HIT + 5, lambda f, t: (SHOT[2][3] + (0, .15, .1), (-30, 25 * t, 0), (1.0, 1.9, 1.7, 1.1, .6, .1)[f - HIT])))
    return out


SIDE_ = {'.L': 1, '.R': -1}
S.clip('attack', 78, ATT, fx=attack_fx, hit=HIT)

in_ = {'bun#': (.6,), 'stem1#': (.36,), 'stem1@': (0, -.06, -.27), 'arm1.L#': (.26,), 'arm1.R#': (.26,), 'arm1.L@': (-.14, .05, -.22), 'arm1.R@': (.14, .05, -.22), 'stem1': (6, 0, 0), 'stem2': (6, 0, 0), 'stem3': (4, 0, 0), 'head': (0, 0, 0),
       'jawU': (0, 0, 0), 'jawL': (0, 0, 0), 'lid.L': (46, 0, 0), 'lid.R': (46, 0, 0), 'hjU.L': (0, 0, 0), 'hjL.L': (0, 0, 0), 'hjU.R': (0, 0, 0), 'hjL.R': (0, 0, 0)}
for _, b in LV:
    in_[b + '#'] = (.30,)
TOP = V(0, 0, 1.30) - LIDC
shut = {'lidpot': (72.3, 0, 0), 'lidpot@': tuple(TOP)}
low = {**feet(k=.92), 'pot@': (0, 0, -.345), 'pot': (0, 0, 0)}
DEF = {
    4: {'pot@': (0, .02, .07), 'pot': (-3, 0, 0), 'stem1': (-6, 0, 0), 'head': (-28, 0, 0), 'jawU': (-28, 0, 0), 'jawL': (16, 0, 0), 'lid.L': (-8, 0, 0), 'lid.R': (-8, 0, 0), 'lidpot': (0, 0, 0), 'lidpot@': (0, .06, .10), 'stem1#': (1,), 'arm1.L#': (1,), 'arm1.R#': (1,)},
    8: {'lidpot': (26, 0, 0), 'lidpot@': (0, .30, .95), 'stem1#': (.80,)},
    11: {**in_, 'lidpot': (66, 0, 0), 'lidpot@': (0, -.45, 1.10)},
    14: {**in_, **shut, **low},
    16: {**in_, **shut, **low, 'lidpot@': tuple(TOP + (0, 0, .035))},
    18: {**in_, **shut, **low},
    27: {**in_, **shut, **low},
    29: {**in_, **shut, **low, 'pot': (-9, 0, 4), 'pot@': (0, .10, -.325), 'lidpot@': tuple(TOP + (0, 0, .11)), 'lidpot': (69, 0, 0)},
    32: {**in_, **shut, **low, 'pot': (4, 0, -2), 'pot@': (0, .02, -.340)},
    35: {**in_, **shut, **low, 'pot': (-1.5, 0, 0)},
    43: {**in_, **shut, **low},
    47: {**in_, 'lidpot': (60, 0, 0), 'lidpot@': (0, -.30, 1.05), 'pot@': (0, 0, -.20), 'stem1#': (.55,)},
    51: {'bun#': (1,), 'lidpot': (20, 0, 0), 'lidpot@': (0, .34, .70), 'pot@': (0, 0, .07), 'stem1#': (1.06,), 'stem1@': (0, 0, .02), 'arm1.L#': (1.06,), 'arm1.R#': (1.06,), 'arm1.L@': (0, 0, 0), 'arm1.R@': (0, 0, 0), 'stem1': (-8, 0, 0), 'stem2': (-4, 0, 0), 'stem3': (0, 0, 0),
         'head': (-30, 0, 0), 'jawU': (-44, 0, 0), 'jawL': (16, 0, 0), 'lid.L': (-6, 0, 0), 'lid.R': (-6, 0, 0), **{b + '#': (1.05,) for _, b in LV}, 'hjU.L': (-47, 0, 0), 'hjL.L': (15, 0, 0), 'hjU.R': (-47, 0, 0), 'hjL.R': (15, 0, 0)},
    56: {'lidpot': (0, 0, 0), 'lidpot@': (0, 0, 0), 'pot@': (0, 0, -.03), 'stem1#': (1,), 'arm1.L#': (1,), 'arm1.R#': (1,), 'stem1@': (0, 0, 0), 'jawU': (-10, 0, 0), 'jawL': (10, 0, 0), **{b + '#': (1,) for _, b in LV}},
}


def defend_fx(B):
    size = lambda f: float(smoothstep(f, 12, 18) * (1 - smoothstep(f, 41, 48)))
    jolt = lambda f: 1 + .07 * math.exp(-((f - 29) / 1.6) ** 2)
    return [('fx_shield', 12, 48, lambda f, t: ((0, 0, .85 * size(f)), (0, 0, 10 * math.sin(f * .09)), size(f) * jolt(f))),
            ('fx_star', 28, 34, lambda f, t: ((0, -1.30, .85), (0, 25 * t, 0), (.7, 1.4, 1.5, 1.2, .8, .4, .1)[f - 28])),
            ('fx_clash', 28, 38, lambda f, t: ((0, 0, .95), (0, 0, 0), (1.05 + .75 * t ** .6) * (1 - float(smoothstep(t, .7, 1))))),
            ('fx_dust', 13, 25, lambda f, t: ((0, 0, .12 + .45 * t - .25 * t * t), (0, 0, 70 * t), (.8 + .7 * t ** .5) * (1 - float(smoothstep(t, .6, 1)))))]


# The entrance: a sealed pot rattles, rises on its roots, and she bursts out with all three mouths wide open.
closed = {**in_, **shut, **low}
SUM = {
    0: {**closed}, 6: {**closed},
    8: {**closed, 'pot': (0, 3, 3)}, 10: {**closed, 'pot': (2, -4, -3), 'lidpot@': tuple(TOP + (0, 0, .05))}, 12: {**closed, 'pot': (-2, 4, 4)}, 14: {**closed, 'pot': (0, -3, -2), 'lidpot@': tuple(TOP + (0, 0, .04))},
    19: {**in_, **shut, **feet(), 'pot@': (0, 0, .02), 'pot': (0, 0, 0)},
    22: {**in_, **shut, 'pot@': (0, 0, -.07), 'pot': (3, 0, 0)},
    24: {**in_, 'lidpot': (68, 0, 0), 'lidpot@': (0, -.45, .95)},
    26: {**in_, 'lidpot': (52, 0, 0), 'lidpot@': (0, .55, 1.45), 'pot@': (0, 0, .04), 'stem1#': (.60,)},
    31: {'bun#': (1,), 'lidpot': (20, 0, 0), 'lidpot@': (0, .72, .95), 'pot@': (0, .04, .08), 'pot': (-5, 0, 0), 'stem1#': (1.07,), 'arm1.L#': (1.07,), 'arm1.R#': (1.07,), 'stem1@': (0, 0, .02), 'arm1.L@': (0, 0, 0), 'arm1.R@': (0, 0, 0),
         'stem1': (-10, 0, 0), 'stem2': (-8, 0, 0), 'stem3': (-4, 0, 0), 'head': (-12, 0, 0), 'jawU': (-58, 0, 0), 'jawL': (16, 0, 0), 'lid.L': (-8, 0, 0), 'lid.R': (-8, 0, 0), **{b + '#': (1.06,) for _, b in LV}, **thrust('.L', True), **thrust('.R', True),
         'hjU.L': (-60, 0, 0), 'hjL.L': (15, 0, 0), 'hjU.R': (-60, 0, 0), 'hjL.R': (15, 0, 0)},
    37: {'lidpot': (0, 0, 0), 'lidpot@': (0, 0, 0), 'pot@': (0, -.05, -.02), 'pot': (5, 0, 0), 'stem1#': (1,), 'arm1.L#': (1,), 'arm1.R#': (1,), 'stem1@': (0, 0, 0), 'stem1': (6, 0, 0), 'stem2': (6, 0, 0), 'stem3': (5, 0, 0), 'head': (-24, 0, -8), 'jawU': (-60, 0, 0), 'jawL': (16, 0, 0),
         **{b + '#': (1,) for _, b in LV}, **thrust('.L', True), **thrust('.R', True), 'hjU.L': (-56, 0, 0), 'hjL.L': (15, 0, 0), 'hjU.R': (-56, 0, 0), 'hjL.R': (15, 0, 0)},
    45: {'pot@': (0, -.05, -.03), 'stem1': (7, 0, 0), 'stem2': (6, 0, 0), 'stem3': (5, 0, 0), 'head': (-26, 0, 10), 'jawU': (-54, 0, 0), 'jawL': (15, 0, 0)},
    50: {'pot@': (0, 0, -.05), 'jawU': (-2, 0, 0), 'jawL': (2, 0, 0), 'hjU.L': (-3, 0, 0), 'hjL.L': (3, 0, 0), 'hjU.R': (-3, 0, 0), 'hjL.R': (3, 0, 0), 'lid.L': (14, 0, 0), 'lid.R': (14, 0, 0), 'head': (-22, 0, 6)},
    54: {'jawU': (-9, 0, 0), 'jawL': (9, 0, 0), 'lid.L': (6, 0, 0), 'lid.R': (6, 0, 0)},
}


def summon_fx(B):
    return [('fx_dust', 16, 28, lambda f, t: ((0, 0, .12 + .5 * t - .3 * t * t), (0, 0, 70 * t), (.8 + .7 * t ** .5) * (1 - float(smoothstep(t, .6, 1))))),
            ('fx_clash', 28, 40, lambda f, t: ((0, 0, 1.2), (0, 0, 0), (.6 + 1.1 * t ** .6) * (1 - float(smoothstep(t, .7, 1)))))]


S.clip('summon', 62, SUM, fx=summon_fx)
S.clip('defend', 68, DEF, fx=defend_fx, guard=(15, 44))

if __name__ == '__main__':
    m.count()
    m.finish(ao=.35, card=dict(clip='attack', frame=37, yaw=26, pitch=9, zoom=.95, shift=(-.07, 0)))
