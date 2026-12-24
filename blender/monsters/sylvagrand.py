"""Sylvagrand, Heart of the Old Forest: a walking tree giant, the ace of the Garden deck.

Body, head and crown are distance fields meshed as even quads. The flowing lines of the bark are long strands laid on the
body; they take their weights from the skin below them (`ride`), so that they bend with it.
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


BARK, BARK2, BARK3 = '#79bd66', '#c9eda2', '#2c7a40'      # leaf green: main, light, deep
STR, STR2 = '#97d27c', '#dcf6b6'
CR, CR2, CR3 = '#3fae45', '#b4e65a', '#157a4a'            # the crown
WIS, WIS2, WIS3 = '#8b52ee', '#d9c2ff', '#5a2bc2'         # wisteria
BL, BL2 = '#ff9fc6', '#fff0f6'
GOLD, GOLD2 = '#ffb020', '#ffe88a'
LEAFC = ('#1d8f45', '#8ad64c')
RIB = '#e2f8a8'

m = Garden('sylvagrand', 'Sylvagrand, Heart of the Old Forest', deck='Garden', role='ace', attribute='EARTH', type='Plant', level=8,
           atk=2800, defense=2900, accent='#ffc83a', range='ranged',
           lore='The old forest had one heart, and in the year of the axes it stood up and walked. '
                'Where it slept there are villages now, and none of them owns a saw.')

# ================================================================ skeleton

m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('go', (0, 0, .001), (0, 0, .2), 'root')
m.bone('hips', (0, .05, 1.10), (0, .05, 1.42), 'go')
m.bone('spine', (0, .05, 1.42), (0, .03, 1.75), 'hips')
m.bone('chest', (0, .03, 1.75), (0, .05, 2.40), 'spine')
m.bone('neck', (0, -.10, 2.40), (0, -.36, 2.52), 'chest')
HD = V(0, -.62, 2.58)
m.bone('head', (0, -.36, 2.50), HD + (0, -.2, .1), 'neck')
m.bone('jaw', (0, -.45, 2.42), (0, -.85, 2.30), 'head')
AR = [V(.80, .02, 2.32), V(1.20, .14, 1.66), V(1.36, -.12, .98)]
m.bone('clav.L', (.30, .03, 2.30), AR[0], 'chest')
m.bone('arm1.L', AR[0], AR[1], 'clav.L')
m.bone('arm2.L', AR[1], AR[2], 'arm1.L')
FC = AR[2] + V(.02, -.06, -.27)
m.bone('hand.L', AR[2], FC, 'arm2.L')
LG = [V(.33, .05, 1.12), V(.43, -.10, .64), V(.45, .06, .17)]
m.bone('leg1.L', LG[0], LG[1], 'hips')
m.bone('leg2.L', LG[1], LG[2], 'leg1.L')
m.bone('foot.L', LG[2], (.47, -.30, .10), 'leg2.L')
m.bone('puffS.L', (.86, .10, 2.55), (1.10, .16, 2.95), 'clav.L')
m.bone('puffC.L', (.35, .15, 2.85), (.75, .18, 3.15), 'neck')
BEARD = []
for i, (a, L) in enumerate(((0, .30), (26, .36), (50, .33), (74, .25))):
    r = math.radians(a)
    p = HD + V(.245 * math.sin(r), -.245 * math.cos(r) + .02, -.26 + .07 * (a / 72) ** 2)
    q = '.L' if a else ''
    BEARD.append((a, L, p, m.chain(f'beard{i}_', [p, p + V(.10 * math.sin(r), -.10 * math.cos(r), -L * .45), p + V(.11 * math.sin(r), -.10 * math.cos(r), -L)], 'jaw', q)))
m.bone('apron.L', (.24, -.24, 1.12), (.28, -.34, .66), 'hips')
m.mirror_bones()
m.bone('apron', (0, -.28, 1.12), (0, -.38, .60), 'hips')
m.bone('apronB', (0, .38, 1.14), (0, .48, .62), 'hips')
m.bone('puffT', (0, .12, 2.90), (0, .14, 3.40), 'neck')
m.bone('puffB', (0, .45, 2.75), (0, .85, 3.0), 'neck')
HRT = V(0, -.365, 1.765)
m.bone('heart', HRT, HRT + (0, 0, .2), 'chest')
FXH = V(0, 0, 1.75)
fxb(m, *[f'fx_run{i}' for i in range(6)], *[f'fx_bud{i}' for i in range(5)], 'fx_spear', 'fx_bloom', 'fx_bloom2', 'fx_ring', 'fx_ring2', 'fx_star', 'fx_motes', 'fx_glow', 'fx_slam', 'fx_dust',
    *[f'fx_wall{i}' for i in range(5)], 'fx_wring', 'fx_wstar', 'fx_petal0', 'fx_petal1', home=FXH)

# ================================================================ flesh
mir = lambda P: np.column_stack([np.abs(P[:, 0]), P[:, 1:]])


def arm_f(A):
    d = pipe(A, [AR[0], AR[0] * .5 + AR[1] * .5 + V(.03, .02, 0), AR[1], AR[1] * .55 + AR[2] * .45 + V(.05, -.01, .04), AR[2]], [.265, .215, .185, .235, .165])
    return d


def hand_f(A):
    d = ell(A, FC, (.195, .235, .225))
    for i in range(4):                                # knuckles and curled fingers
        y = -.192 + .128 * i
        d = smin(d, pipe(A, [FC + V(.10, y, .13), FC + V(.195, y, -.03), FC + V(.13, y, -.19), FC + V(-.05, y * .95, -.18)], [.070, .080, .077, .062], 3), .008)
    return smin(d, pipe(A, [FC + V(-.05, -.15, .10), FC + V(-.09, -.27, .0), FC + V(.02, -.31, -.09)], [.080, .076, .062], 3), .012)


def leg_f(A):
    d = pipe(A, [LG[0], LG[1], LG[2]], [.265, .195, .205])
    return smin(d, ell(A, (.46, -.06, .10), (.235, .30, .125)), .10)


def core(A):
    d = smin(ell(A, (0, .06, 1.17), (.47, .36, .27)), ell(A, (0, .03, 1.95), (.74, .50, .56)), .32)
    d = smin(d, ell(A, (.62, .05, 2.26), (.40, .36, .30)), .16)
    return smin(d, pipe(A, [(0, .05, 2.30), (0, -.20, 2.46), (0, -.42, 2.52)], [.36, .27, .22]), .12)


def flesh(P):
    A = mir(P)
    d = smin(smin(core(A), arm_f(A), .13), leg_f(A), .13)
    return d


def hollow(P):                                        # an almond in the chest, its edge a thick rolled lip
    A = mir(P)
    w = .255 * np.sqrt(np.maximum(1 - np.square((A[:, 2] - 1.745) / .40), 0)) ** 1.25
    q = np.hypot(np.maximum(A[:, 0] - w, 0), np.maximum(np.abs(A[:, 2] - 1.745) - .40, 0))
    inn = np.where(A[:, 0] < w, -np.minimum(w - A[:, 0], .2) * .7, q)
    return np.where(A[:, 1] < .1, inn, .5)


def whole(P):
    d = flesh(P)
    h_ = hollow(P)
    d = smax(d, -np.maximum(h_, P[:, 1] + .13), .05)
    rim = np.hypot(h_ - .035, np.minimum(np.abs(flesh(P)), .3)) - .052
    return smin(d, rim, .04)


body = melt(whole, (-1.82, -.74, -.06), (1.80, .66, 2.86), .070, 4)
nr = body.normals()
body.grad(BARK3, BARK, 'z', .0, 1.5)
body.tint(BARK, lambda v, n: smoothstep(np.abs(v[:, 0]), .72, .95) * (v[:, 2] < 1.6))
body.tint(BARK2, lambda v, n: smoothstep(n[:, 2] - .25 * n[:, 1], .05, .95) * .85)
body.tint('#7a4a12', lambda v, n: smoothstep(-hollow(v), -.03, .02) * (v[:, 1] < .0) * smoothstep(np.abs(v[:, 2] - 1.745), .5, .42))
groups = [(core(mir(body.v)), ('hips', 'spine', 'chest', 'neck'))]
for s, q in (('.L', V(1, 1, 1)), ('.R', V(-1, 1, 1))):
    A = body.v * q
    side = np.where(A[:, 0] > 0, 0, .5)
    groups += [(np.minimum(arm_f(A), hand_f(A)) + side, ('clav' + s, 'arm1' + s, 'arm2' + s, 'hand' + s)), (leg_f(A) + side, ('leg1' + s, 'leg2' + s, 'foot' + s))]
body = m.flesh(body, groups, k=.045, power=4)
# The fists are finer: four rolled fingers and a thumb on a stub that sits in the wrist
fist = melt(lambda P: smin(hand_f(P), pipe(P, [AR[2] + V(0, .02, .06), FC], [.165, .17]), .06), FC - V(.42, .46, .36), FC + V(.42, .42, .50), .041, 4)
fist.grad(BARK, BARK2, 'z', FC[2] - .25, FC[2] + .22)
m.add(fist, 'hand.L', mirror=True)
from mathutils.kdtree import KDTree
_kd = KDTree(len(body.v))
for _i, _p in enumerate(body.v):
    _kd.insert(_p, _i)
_kd.balance()


def ride(g):
    """A part that lies on the body takes the weights of the skin below it."""
    names, W = body.w[1], body.w[2]
    out = np.zeros((len(g.v), W.shape[1]))
    for i, p in enumerate(g.v):
        near = _kd.find_n(p, 4)
        k = np.array([1 / (d + .01) for _, _, d in near])
        out[i] = (W[[j for _, j, _ in near]] * k[:, None]).sum(0) / k.sum()
    cut = np.sort(out, 1)[:, -4:-3]
    out = np.where((out >= cut) & (out > .015), out, 0)
    g = g.copy()
    g.w, g.fx = ('table', names, out / out.sum(1, keepdims=True)), False
    m.parts.append(g)


def flip(g):
    h_ = g.copy()
    h_.v[:, 0] *= -1
    h_.f = [q[::-1] for q in h_.f]
    return h_


def strand(pts, r, mirror=True, cols=(STR, STR2), n=6, sink=.40, sides=7):
    """One long line of bark, half sunk into the skin, thin at both ends."""
    P = pchip_(np.linspace(0, 1, len(pts)), np.array(pts, float), np.linspace(0, 1, n))
    P = onto(flesh, P, -r * sink, 6)
    rr = r * np.sin(np.pi * np.clip(np.linspace(.03, .97, n), 0, 1)) ** .55
    g = tube(P, np.stack([rr * 1.45, rr * .85], 1), sides=sides, res=3, up=slope(flesh, P[len(P) // 2][None])[0], sharp=180)
    g.col[:, :3] = mix(cols[0], cols[1], smoothstep(g.v[:, 2], .1, 2.4))
    tidy(g)
    ride(g)
    if mirror:
        ride(flip(g))


for pts, r in (
        # up the shin and thigh, over the hip, towards the ribs
        ([(.44, -.34, .16), (.44, -.32, .50), (.40, -.36, .85), (.30, -.40, 1.18), (.38, -.50, 1.52)], .050),
        ([(.62, -.20, .16), (.63, -.18, .55), (.60, -.16, .95), (.52, -.18, 1.30), (.60, -.30, 1.65)], .052),
        ([(.70, .06, .18), (.66, .10, .62), (.62, .16, 1.05), (.55, .22, 1.40), (.70, .28, 1.80)], .050),
        ([(.50, .28, .20), (.48, .28, .62), (.42, .38, 1.05), (.30, .42, 1.45), (.36, .52, 1.90)], .052),
        # the flanks and the back
        ([(.16, .45, 1.10), (.12, .42, 1.45), (.14, .52, 1.85), (.22, .52, 2.25)], .050),
        ([(.55, -.36, 1.45), (.66, -.34, 1.75), (.70, -.34, 2.05), (.60, -.32, 2.35)], .050),
        # from the breast over the shoulder and down the arm
        ([(.42, -.46, 1.62), (.52, -.48, 1.95), (.72, -.36, 2.20), (.98, -.22, 2.10), (1.16, -.10, 1.80)], .052),
        ([(.50, .40, 2.05), (.75, .36, 2.35), (1.02, .22, 2.18), (1.18, .28, 1.85), (1.28, .30, 1.60)], .052),
        ([(.92, -.26, 2.05), (1.08, -.10, 1.75), (1.18, -.16, 1.50), (1.24, -.28, 1.22)], .044),
        ([(1.02, .12, 2.28), (1.22, .14, 1.98), (1.38, .14, 1.68), (1.50, .02, 1.38), (1.50, -.10, 1.10)], .052),
        ([(1.20, .32, 1.68), (1.32, .22, 1.45), (1.36, .12, 1.20), (1.38, .06, 1.00)], .044),
        ([(1.02, .0, 1.62), (1.08, -.04, 1.42), (1.16, -.10, 1.22), (1.22, -.14, 1.02)], .040)):
    strand(pts, r)
# A clean rolled lip round the opening in the chest
P = []
for t in np.linspace(0, 2 * math.pi, 19):
    s_, c_ = math.sin(t), math.cos(t)
    P.append((.285 * math.copysign(abs(s_) ** 1.15, s_), -.62, 1.745 + .435 * c_))
P = onto(flesh, P, .012, 8)
P[-1] = P[0]
g = tube(P, np.linspace(.058, .058, 19), sides=8, res=2, cap='none', sharp=180)
g.col[:, :3] = mix(STR, STR2, smoothstep(g.v[:, 2], 1.3, 2.2))
ride(tidy(g))
# The heart's own light runs over the shoulders into the fists, and down the back
for pts, r in (([(.30, -.46, 1.98), (.46, -.42, 2.22), (.74, -.26, 2.42), (1.00, -.14, 2.10), (1.20, -.12, 1.72), (1.33, -.30, 1.30), (1.40, -.30, .92)], .034),
               ([(.30, .30, 2.45), (.34, .50, 2.10), (.24, .46, 1.65), (.32, .44, 1.20)], .032)):
    P = onto(flesh, pchip_(np.linspace(0, 1, len(pts)), np.array(pts), np.linspace(0, 1, 13)), .004, 6)
    g = round_tube(P, r * np.sin(np.pi * np.linspace(.04, .96, 13)) ** .5, '#cd8e00', '#d8b040', 8, 2, mat='glow:#ffb52a')
    ride(g)
    ride(flip(g))
# Root toes, and moss-green nails of leaf on the knees
for a, L in ((-52, .30), (-14, .36), (24, .34), (62, .30), (168, .22)):
    r = math.radians(a)
    d = V(math.sin(r), -math.cos(r), 0)
    p = V(.46, -.06, .10) + d * V(.17, .22, 0)
    g = round_tube([p, p + d * L * .45 - V(0, 0, .015), p + d * L * .85 - V(0, 0, .045), p + d * L * 1.12 - V(0, 0, .040)], [.105, .085, .055, .018], BARK3, STR2, 8, 3)
    m.add(g, 'foot.L', mirror=True)
for i, (dx, L) in enumerate(((0, .36), (.85, .27), (-.85, .27))):
    p = V(.44, -.27, .74)
    d = unit(V(.55 * dx, -.30, -1))
    m.add(blade([p, p + d * L * .5 + V(0, -.05, 0), p + d * L + V(0, -.06, 0)], .20, (0, -1, .2), HEART, -.5, .028, 7, LEAFC, rib=RIB, edge='#b9ec74', fine=False), 'leg2.L', mirror=True)


# ================================================================ blossoms


def blossom(R, cols=(BL, BL2), eye=GOLD, k=5, n=5):
    out = []
    for i in range(k):
        a = 2 * math.pi * i / k
        d = V(math.cos(a), math.sin(a), 0)
        out.append(blade([d * R * .08, d * R * .55 + V(0, 0, R * .20), d * R + V(0, 0, R * .34)], R * .90, (0, 0, 1), [(0, .28), (.25, .66), (.55, .98), (.75, 1), (.92, .66), (1, 0)], .35, .05 * R + .006, n, cols, ribh=0, sheet=True))
    e = ball((R * .22, R * .22, R * .17), 8, 5).grad(GOLD, GOLD2).move(0, 0, R * .12)
    out.append(tidy(e))
    return join(out)


# ================================================================ the golden heart


def heart_f(P):
    q = (P - HRT) / .205
    x, y, z = np.abs(q[:, 0]), q[:, 1] / .62, q[:, 2] + .12
    d = smin(np.linalg.norm(np.column_stack([x - .42, y, z - .30]), axis=1) - .56, np.linalg.norm(np.column_stack([x, y, z + .20]), axis=1) - .52, .30)
    d = smin(d, np.linalg.norm(np.column_stack([x, y * 1.3, z + .72]), axis=1) - .20, .45)
    return d * .205 * .62


hb = melt(heart_f, HRT - .30, HRT + .30, .026, 3)
hb.col[:, :3] = ramp(smoothstep(hb.v @ unit(V(-.3, -.5, 1)), *(np.quantile(hb.v @ unit(V(-.3, -.5, 1)), (.02, .98)))), (0, '#b26200'), (.5, '#cd8e00'), (1, '#d8b040'))
m.add(tidy(hb.use('glow:#ffb52a', 180)), 'heart')
for s in (1, -1):                                     # two small roots hold it
    for z0, z1, x in ((2.03, 1.87, .15), (1.42, 1.57, .14)):
        m.add(round_tube([V(s * .03, -.05, z0 + (.10 if z0 > 2 else -.10)), V(s * x * 1.35, -.20, z0), V(s * (x + .06), -.40, (z0 + z1) / 2), V(s * .09, -.455, z1)], [.055, .046, .034, .018], GOLD, GOLD2, 8, 3, mat='metal'), 'chest')

# ================================================================ head


def face(P):
    A = mir(P) - HD
    d = smin(ell(A, (0, .06, .06), (.255, .29, .30)), ell(A, (0, -.04, -.16), (.205, .22, .17)), .10)
    d = smin(d, pipe(A, [(0, -.262, .165), (.10, -.262, .190), (.215, -.185, .245), (.29, -.06, .31)], [.054, .064, .062, .045], 4), .045)      # brow
    d = smin(d, pipe(A, [(0, -.265, .10), (0, -.340, -.02), (0, -.355, -.085)], [.040, .055, .066], 4), .040)                                   # nose
    d = smin(d, ell(A, (.045, -.315, -.085), (.045, .045, .036)), .025)
    d = smin(d, ell(A, (.165, -.175, -.035), (.090, .090, .070)), .06)                                                                   # cheek
    d = smax(d, -(np.linalg.norm((A - V(.118, -.262, .060)) * V(1, 1, 1.25), axis=1) - .078), .030)                                      # socket
    d = smax(d, -(pipe(A, [(0, -.29, -.205), (.075, -.265, -.200), (.125, -.21, -.215)], [.024, .021, .008], 4)), .020)                      # mouth
    return smin(d, pipe(A, [(0, -.27, -.262), (.08, -.245, -.255)], [.036, .026], 3), .025)


head = melt(face, HD - V(.42, .48, .42), HD + V(.42, .42, .46), .029, 4)
head.grad(BARK, BARK2, 'z', HD[2] - .2, HD[2] + .25)
head.tint(BARK3, lambda v, n: smoothstep(-np.linalg.norm((mir(v) - HD - V(.112, -.262, .055)) * V(1, .8, 1.3), axis=1), -.095, -.055) * .9)
m.add(head, 'head')
for s in (1, -1):
    e = HD + V(s * .118, -.258, .066)
    g = ball((.074, .046, .062), 18, 10)
    g.col[:, :3] = ramp(np.clip(np.linalg.norm(g.v[:, [0, 2]] / V(.074, .062), axis=1), 0, 1), (0, '#e0b848'), (.6, '#cd8e00'), (1, '#a85200'))
    m.add(tidy(g.use('glow:#ffc23a', 180)).rot(-24, -14 * s, 14 * s).move(*e), 'head')
hw = lambda P: face(P)
for pts, r in (([(.10, -.36, .22), (.13, -.25, .32), (.14, -.05, .38)], .024), ([(.0, -.34, .20), (0, -.27, .33), (0, -.05, .385)], .028), ([(.25, -.16, -.02), (.28, -.02, .10), (.27, .12, .20)], .024)):
    P = onto(hw, pchip_([0, .5, 1], np.array(pts) + HD, np.linspace(0, 1, 7)), -r * .3, 6)
    g = round_tube(P, r * np.sin(np.pi * np.linspace(.05, .95, 7)) ** .5, STR, STR2, 8, 3)
    m.add(g, 'head', mirror=bool(pts[0][0]))

# A cap of leaves with one blossom on the brow
for a, L in ((0, .30), (62, .27), (-62, .27), (120, .25), (-120, .25), (180, .24)):
    r = math.radians(a)
    d = V(math.sin(r), math.cos(r), 0)
    p = HD + V(0, .02, .345)
    m.add(blade([p, p + d * L * .5 + V(0, 0, .035), p + d * L - V(0, 0, .045)], .20, (0, 0, 1), HEART, -.4, .020, 7, LEAFC, rib=RIB, fine=False), 'head')
m.add(blossom(.125, (WIS, WIS2)).aim(HD + V(0, -.06, .385), (0, -.45, 1)), 'head')

# Beard and moustache of wisteria: hanging clusters, violet at the root, pale at the tip


def wisteria(p0, p1, p2, R, tiers, bones, mirror):
    C = spline([p0, p1, p2], 12)
    parts = [round_tube([p0 + V(0, .02, .05), p0 * .6 + p1 * .4, p1, p1 * .3 + p2 * .7, p2], [R * .55, R * .60, R * .50, R * .32, .012], WIS3, WIS, 9, 3)]
    for i in range(tiers):
        u = (i + .4) / tiers
        c = np.array([np.interp(u, np.linspace(0, 1, len(C)), C[:, k]) for k in range(3)])
        f = math.sin(math.pi * min(.18 + .82 * u + .06, 1)) ** .7 * (1 - .35 * u) if u < .8 else .42 * (1.35 - u)
        k = max(3, round(6 * f + 1.4))
        for j in range(k):
            a = 2 * math.pi * (j + .5 * (i % 2)) / k + math.pi / 2 * 0
            d = V(math.cos(a), math.sin(a), -.25)
            r = R * (.52 - .22 * u)
            b = ball((r, r * .74, r * .86), 7, 4)
            b.col[:, :3] = mix(ramp(u, (0, WIS), (.55, '#a879ff'), (1, '#efe2ff')), WIS2, smoothstep(b.v[:, 2] - b.v[:, 1] * .4, -.2 * r, r) * .55)
            parts.append(tidy(b.aim(c + d * R * f * .80, unit(d + V(0, 0, -.5)))))
    b = ball((.026, .026, .05), 8, 5).paint('#fbf5ff').move(*p2)
    parts.append(tidy(b))
    m.add(join(parts), bones=bones, power=5, mirror=mirror)


for i, (a, L, p, bones) in enumerate(BEARD):
    b1, b2 = m.bones[bones[1]][0], m.bones[bones[1]][1]
    wisteria(p, b1, b2, .118 - .012 * i, max(3, round(L * 12)), bones, a > 0)
for s in (1, -1):
    p = HD + V(s * .03, -.325, -.150)
    m.add(blade([p, p + V(s * .11, -.030, .012), p + V(s * .24, .035, -.05), p + V(s * .30, .10, -.16)], .115, (0, -1, .4), LEAF, -.5, .035, 11, (WIS, WIS2), ribh=.4, fine=False), 'head')

# ================================================================ crown
PUFF = [((0, .40, 3.34), .46, 'T'), ((.42, .10, 3.20), .34, 'C'), ((.82, .18, 2.98), .35, 'C'), ((.52, .56, 3.20), .37, 'C'), ((0, .92, 3.06), .42, 'B'), ((.84, .66, 2.84), .34, 'B'), ((.44, 1.00, 2.76), .37, 'B')]
SPUF = [((1.00, .06, 2.66), .32), ((1.24, .16, 2.46), .23), ((1.00, .40, 2.50), .25)]


def cloud(balls, k=.045):
    """Round clouds of leaves, melted together only where they touch."""
    C = [(np.asarray(c, float), r) for c, r in balls]
    A, R = np.array([c for c, _ in C]), np.array([r for _, r in C])

    def f(P):
        P = mir(P)
        out = np.empty(len(P))
        for i in range(0, len(P), 20000):
            D = np.linalg.norm(P[i:i + 20000, None] - A[None], axis=2) - R
            mn = D.min(1)
            out[i:i + 20000] = mn - k * .5 * np.log(np.exp(-(D - mn[:, None]) / (k * .5)).sum(1))
        return out
    return f


def leafy(g, balls):
    """Every cloud has its own light top and deep foot."""
    A, R = np.array([c for c, _ in balls], float), np.array([r for _, r in balls])
    P = mir(g.v)
    D = np.linalg.norm(P[:, None] - A[None], axis=2) - R
    w = np.exp(-(D - D.min(1, keepdims=True)) / .03)
    t = ((P[:, None, 2] - A[None, :, 2]) / R * w).sum(1) / w.sum(1)
    g.col[:, :3] = ramp(t, (-.62, CR3), (.10, CR), (1, CR2))
    return g


crown_f = cloud([(c, r) for c, r, _ in PUFF])
crown = leafy(melt(crown_f, (-1.25, -.50, 2.20), (1.25, 1.50, 3.98), .078, 3), [(c, r) for c, r, _ in PUFF])
m.add(crown, bones=['puffT', 'puffC.L', 'puffC.R', 'puffB'], power=3)
sh_f = cloud(SPUF)
g = melt(lambda P: np.where(P[:, 0] > 0, sh_f(P), .5), (.45, -.40, 2.10), (1.55, .76, 3.12), .076, 3)
m.add(leafy(g, SPUF), 'puffS.L', mirror=True)
FL = []
for q, R, bone in (((0, -.10, 4.2), .24, 'puffT'), ((.34, .20, 4.2), .19, 'puffT'), ((-.30, .42, 4.2), .20, 'puffT'), ((.92, -.05, 3.8), .20, 'puffC.L'), ((-.80, -.22, 3.8), .21, 'puffC.R'), ((.45, -.60, 3.7), .18, 'puffC.L'), ((-.42, -.62, 3.5), .17, 'puffC.R'),
                  ((0, 1.6, 3.35), .30, 'puffB'), ((.62, 1.4, 3.15), .21, 'puffB'), ((-.62, 1.4, 3.15), .21, 'puffB'), ((1.10, .62, 3.2), .18, 'puffC.L'), ((-1.10, .62, 3.2), .18, 'puffC.R'), ((.34, 1.5, 2.72), .18, 'puffB'), ((-.34, 1.5, 2.72), .18, 'puffB')):
    p = onto(crown_f, [q], .012, 14)[0]
    n = slope(crown_f, p[None])[0]
    m.add(blossom(R).aim(p + n * .035, n), bone)
    t = unit(np.cross(n, (.3, .2, 1)))
    for j in range(3):
        a = 2 * math.pi * j / 3 + R * 40
        d = t * math.cos(a) + np.cross(n, t) * math.sin(a)
        m.add(blade([p + n * .02, p + d * R * .9 + n * .05, p + d * R * 1.7 + n * .02], R * .95, n, LEAF, .4, .018, 6, LEAFC, rib=RIB, sheet=True), bone)
for q, R in (((1.10, -.40, 2.95), .17), ((1.35, .30, 2.9), .17), ((.95, .80, 2.75), .15)):
    p = onto(sh_f, [q], .010, 14)[0]
    m.add(blossom(R).aim(p, slope(sh_f, p[None])[0]), 'puffS.L', mirror=True)
for a, L in ((28, .40), (58, .46), (90, .50), (122, .50), (152, .50)):        # broad leaves hang out from under the crown
    r = math.radians(a)
    d = V(math.sin(r), -math.cos(r), 0)
    p = V(0, .22, 2.80) + d * V(.72, .82, 0)
    m.add(blade([p, p + d * L * .45 + V(0, 0, .02), p + d * L * .80 - V(0, 0, .14), p + d * L * .92 - V(0, 0, .36)], .34, d * .6 + V(0, 0, 1), HEART, .4, .030, 11, LEAFC, rib=RIB, edge='#b9ec74', fine=False), 'puffC.L' if a < 100 else 'puffB', mirror=True)
# Antlers: smooth branches that rise from the brow through the leaves
for path, rad in (([(.20, -.60, 2.80), (.36, -.72, 3.05), (.62, -.68, 3.34), (.74, -.50, 3.62), (.70, -.40, 3.86)], [.078, .070, .055, .036, .012]),
                  ([(.46, -.71, 3.17), (.68, -.86, 3.26), (.90, -.88, 3.42), (.98, -.82, 3.58)], [.052, .044, .030, .010]),
                  ([(.70, -.60, 3.48), (.88, -.56, 3.62), (1.02, -.48, 3.80)], [.038, .030, .009])):
    m.add(round_tube(path, rad, STR, STR2, 9, 3), 'head', mirror=True)
for p, d in (((.98, -.82, 3.56), (.3, -.1, 1)), ((.70, -.40, 3.84), (-.1, .2, 1)), ((1.02, -.48, 3.78), (.6, .1, 1))):
    p, d = V(*p), unit(d)
    u = unit(np.cross(d, (0, 1, 0)))
    for s in (1, -1):
        m.add(blade([p, p + d * .08 + u * s * .06, p + d * .15 + u * s * .15], .10, d - u * s, LEAF, .4, .018, 7, LEAFC, rib=RIB, fine=False), 'head', mirror=True)

# ================================================================ leaves he wears
for i, (z, n, L, w, t) in enumerate(((1.44, 7, .34, .235, .12), (1.26, 7, .30, .215, .10))):       # cuffs on the forearms, growing upwards like a flower
    u0 = unit(AR[2] - AR[1])
    c = AR[1] + (AR[2] - AR[1]) * ((1.66 - z) / .68) + V(.03, -.01, .01)
    e1 = unit(np.cross(u0, (0, 1, 0)))
    e2 = np.cross(u0, e1)
    for j in range(n):
        a = 2 * math.pi * (j + .5 * i) / n
        d = e1 * math.cos(a) + e2 * math.sin(a)
        r0 = (.225, .215)[i]
        m.add(blade([c + d * r0 * .92 + u0 * .08, c + d * (r0 + .045) - u0 * L * .35, c + d * (r0 + t) - u0 * L * .80, c + d * (r0 + t + .07) - u0 * L], w, d, HEART, -.5, .026, 7, LEAFC if i else ('#177a40', '#55b944'), rib=RIB, fine=False), 'arm2.L', mirror=True)
    if i:
        m.add(tidy(ring(r0 - .020, .036, 26, 7, sharp=180).grad(GOLD, GOLD2, 'y').use('metal', 180)).aim(c + u0 * .085, u0), 'arm2.L', mirror=True)
for q, b, L, w in (((0, -.40, 1.18), 'apron', .62, .40), ((.27, -.33, 1.18), 'apron.L', .54, .34)):
    p = onto(lambda P: core(mir(P)), [q], .02)[0]
    d = unit(V(q[0] * .5, -1, 0))
    m.add(blade([p + V(0, 0, .04), p + d * .07 - V(0, 0, L * .35), p + d * .09 - V(0, 0, L * .72), p + d * .16 - V(0, 0, L)], w, d, HEART, -.55, .034, 10, LEAFC, rib=RIB, edge='#b9ec74', fine=False), b, mirror=b != 'apron')
for x, L, w in ((0, .60, .40), (.30, .52, .34), (-.30, .52, .34)):
    p = onto(lambda P: core(mir(P)), [(x, .40, 1.20)], .02)[0]
    d = unit(V(x * .8, 1, 0))
    m.add(blade([p + V(0, 0, .04), p + d * .07 - V(0, 0, L * .35), p + d * .09 - V(0, 0, L * .72), p + d * .16 - V(0, 0, L)], w, d, HEART, -.55, .034, 10, LEAFC, rib=RIB, edge='#b9ec74', fine=False), 'apronB')
P = [onto(lambda P: core(mir(P)), [(.62 * math.sin(a), .06 - .52 * math.cos(a), 1.23)], .022, 8)[0] for a in np.linspace(0, 2 * math.pi, 21)]
m.add(round_tube(P, .042, GOLD, GOLD, 9, 2, mat='metal'), 'hips')
p = P[0]
m.add(blossom(.15, (WIS, WIS2)).aim(p + V(0, -.03, 0), (0, -1, .15)), 'hips')
# ================================================================ effects

HOT, WARM, COOL = '#fff3b8', '#ffc83a', '#8be84a'
T0 = V(0, -6.2, 0)                                    # where the spear rises


def fx_(g, bone):
    g.v = g.v + FXH
    m.add(g, bone, fx=True)


# Roots of light run along the floor: one long braid, cut into six lengths that light up one after another.
Y0, SEG = -1.35, .80


def braid(i, y):
    return V(.20 * math.sin(y * 3.4 + i * 2.0944) * (1 + .25 * math.sin(y * 1.1)), y, .085 + .055 * math.cos(y * 3.4 + i * 2.0944))


for s in range(6):
    ys = np.linspace(Y0 - SEG * s, Y0 - SEG * (s + 1), 7)
    o = V(0, ys[0], 0)
    for i in range(3):
        g = tube([braid(i, y) - o for y in ys], .060, sides=6, res=2, cap='round', sharp=180).use('fx')
        g.paint((HOT, WARM, COOL)[i], alpha=.97)
        fx_(g, f'fx_run{s}')
    g = ribbon([V(0, y, .015) - o for y in ys[::2]], .95, (1, 0, 0), (WARM, WARM), (.55, .55), 1, (0, 1, 0), prof=(1, 1))
    fx_(g, f'fx_run{s}')
for s in range(5):                                    # blossoms and leaves spring up beside it
    for q in (1, -1):
        p = V(q * .40, .16 * q, 0)
        fx_(round_tube([p * .6, p + V(q * .02, 0, .16), p + V(q * .06, 0, .30)], [.030, .026, .018], '#2f9a45', '#a8e85a', 6, 2), f'fx_bud{s}')
        fx_(blossom(.19, (BL, BL2) if (s + (q > 0)) % 2 else (WIS, WIS2), n=4).aim(p + V(q * .06, 0, .29), (q * .4, -.2, 1)), f'fx_bud{s}')
        fx_(blade([p * .6, p * .9 + V(0, -.12, .10), p * 1.25 + V(0, -.27, .05)], .15, (0, 0, 1), LEAF, .5, .02, 6, LEAFC, rib=RIB, sheet=True), f'fx_bud{s}')
# The spear: three roots wind up into one golden blade
for i in range(3):
    a0 = 2 * math.pi * i / 3
    P = [V(math.cos(a0 + 5.6 * t) * r, math.sin(a0 + 5.6 * t) * r, 2.45 * t) for t, r in zip(np.linspace(0, 1, 9), (.62, .40, .31, .26, .22, .185, .15, .115, .07))]
    fx_(round_tube(P, [.155, .150, .140, .125, .110, .095, .080, .065, .040], BARK3, STR2, 9, 3), 'fx_spear')
    a0 += math.pi / 3
    P = [V(math.cos(a0 + 5.6 * t) * r, math.sin(a0 + 5.6 * t) * r, 2.5 * t) for t, r in zip(np.linspace(0, 1, 9), (.60, .38, .30, .25, .21, .175, .14, .105, .06))]
    g = tube(P, [.055] * 8 + [.03], sides=7, res=2, sharp=180).use('fx').paint(WARM, alpha=.97)
    fx_(g, 'fx_spear')
sp = lathe([(0, 2.28), (.12, 2.36), (.215, 2.62), (.185, 2.95), (.085, 3.35), (0, 3.72)], 8, 3, sharp=180)
sp.scale(1, .62, 1).grad('#ff9a1e', '#fff0a0')
fx_(sp.use('glow:#ffc23a', 180), 'fx_spear')
for i in range(6):
    a = 2 * math.pi * i / 6
    d = V(math.cos(a), math.sin(a), 0)
    fx_(blade([d * .25, d * .62 + V(0, 0, .16), d * 1.05 + V(0, 0, .13), d * 1.32 + V(0, 0, .02)], .42, (0, 0, 1), LEAF, .5, .03, 7, LEAFC, rib=RIB, edge='#b9ec74', fine=False), 'fx_bloom2')
for j, (n, R, h_, w, c) in enumerate(((7, .92, .34, .56, (BL, BL2)), (6, .62, .62, .42, ('#ff6fae', '#ffd0e4')))):
    for i in range(n):
        a = 2 * math.pi * (i + .5 * j) / n
        d = V(math.cos(a), math.sin(a), 0)
        fx_(blade([d * .10, d * R * .50 + V(0, 0, h_ * .25), d * R * .85 + V(0, 0, h_ * .75), d * R + V(0, 0, h_)], w, (0, 0, 1), PETAL, .7, .026, 7, c, ribh=.2, fine=False), 'fx_bloom')
fx_(halo(1.0, .045, HOT, .95, 46, 5), 'fx_ring')
fx_(halo(1.14, .026, WARM, .85, 46, 4), 'fx_ring')
fx_(halo(1.0, .035, WARM, .9, 48, 5), 'fx_ring2')
for i in range(10):
    a = 2 * math.pi * i / 10
    d = V(math.cos(a), 0, math.sin(a))
    fx_(blade([d * .04, d * .55, d * (1.12 if i % 2 else .74)], .24, (0, -1, 0), LEAF, .1, .06, 5, ('#ffffff', WARM), ribh=0, fine=False).use('fx', 180), 'fx_star')
    fx_(blade([d * .30, d * .48, d * (.72 if i % 2 else .58)], .11, (0, -1, 0), LEAF, .1, .04, 5, ('#ffffff', WARM), ribh=0, fine=False).use('fx', 180), 'fx_wstar')
fx_(orb(.16, '#ffffff', .95), 'fx_star')
for i in range(12):                                   # sparks of gold, like pollen
    a, r = i * 2.39996, .45 + .75 * ((i * .618) % 1)
    fx_(orb(.045 + .02 * (i % 3), HOT if i % 2 else WARM, .95, seg=10).move(r * math.cos(a), r * math.sin(a), 1.4 * ((i * .37) % 1)), 'fx_motes')
for i in range(12):                                   # rays round the heart
    a = 2 * math.pi * i / 12
    d = V(math.cos(a), 0, math.sin(a))
    fx_(blade([d * .37, d * .45, d * (.60 if i % 2 else .52)], .070, (0, -1, 0), LEAF, .1, .03, 5, (HOT, WARM), ribh=0, fine=False).use('fx', 180), 'fx_glow')
for q in (1, -1):                                     # the blow of the two fists
    fx_(halo(.55, .040, HOT, .95, 36, 5).move(q * .96, 0, .03), 'fx_slam')
    fx_(halo(.66, .024, COOL, .85, 36, 4).move(q * .96, 0, .03), 'fx_slam')
    for i in range(7):
        a = 2 * math.pi * i / 7
        d = V(math.cos(a), math.sin(a), 0)
        fx_(blade([d * .42, d * .62 + V(0, 0, .15), d * .86 + V(0, 0, .10)], .17, (0, 0, 1), LEAF, .5, .02, 6, LEAFC, rib=RIB, sheet=True).move(q * .96, 0, 0), 'fx_dust')

# The living wall: ten roots weave past each other on an arc before him; each pair has its own bone.
WR = 1.95


def wall_at(i, z, out_=0.0):
    a = math.radians((i - 4.5) * 12.5 + 9.5 * math.sin(z * 2.5 + math.pi * i))
    r = WR + .10 * math.cos(z * 2.5 + math.pi * i) * (1 if i % 2 else -1) + out_
    return V(r * math.sin(a), -r * math.cos(a), z)


for i in range(10):
    H = 2.75 - .35 * abs(i - 4.5) / 4.5 - .16 * (i % 2)
    zs = np.linspace(-.05, H, 11)
    P = [wall_at(i, z) for z in zs]
    e = unit(P[-1] - P[-2])
    sd = unit(np.cross(e, V(P[-1][0], P[-1][1], 0))) * (1 if i > 4 else -1)
    P += [P[-1] + e * .14 + sd * .10, P[-1] + e * .16 + sd * .24, P[-1] + e * .05 + sd * .27]          # curled at the end
    fx_(round_tube(P, list(np.linspace(.165, .085, 11)) + [.068, .050, .026], BARK3, STR2, 8, 2), f'fx_wall{i // 2}')
    if i % 2:
        g = tube([wall_at(i, z, .10) for z in zs[:-1]], [.03] + [.042] * 8 + [.02], sides=5, res=2, sharp=180).use('fx').paint(WARM, alpha=.97)
        fx_(g, f'fx_wall{i // 2}')
for k, (i, z) in enumerate(((1, .70), (3, 1.55), (4, .62), (6, 1.20), (8, 1.75), (5, 2.10), (2, 2.20), (7, .45))):
    p = wall_at(i, z, .15)
    n = unit(V(p[0], p[1], .5))
    b = f'fx_wall{i // 2}'
    fx_(blossom(.27 if k % 2 else .22, (BL, BL2) if k % 3 else (WIS, WIS2)).aim(p, n), b)
    for s in (1, -1):
        d = unit(np.cross(n, (0, 0, 1)) * s + V(0, 0, -.35))
        fx_(blade([p, p + d * .20 + n * .05, p + d * .42], .20, n, LEAF, .4, .02, 6, LEAFC, rib=RIB, sheet=True), b)
fx_(halo(1.0, .030, HOT, .95, 60, 6), 'fx_wring')
for k in range(2):                                    # blossoms that drift down while he rests
    for i in range(3):
        a = 2 * math.pi * i / 3 + k
        d = V(math.cos(a), math.sin(a), 0)
        q = d * .55 + V(0, 0, .35 * i)
        fx_(blade([q - d * .07, q + V(0, 0, .02), q + d * .08], .12, (0, 0, 1), PETAL, .6, .014, 6, (BL, BL2), ribh=0, fine=False), f'fx_petal{k}')

# ================================================================ the moves
LIMB, BASE = {}, {}
for s, q in SIDE.items():
    f = V(s, 1, 1)
    LIMB['arm' + q] = ('arm1' + q, 'arm2' + q, 'hand' + q, 'go', V(.5, .85, 0) * f)
    LIMB['leg' + q] = ('leg1' + q, 'leg2' + q, 'foot' + q, 'go', V(0, -1, 0))
    BASE['|arm' + q], BASE['|leg' + q] = (s * .8, .7, .1), (s * .35, -1, 0)
BASE |= {'go@': (0, 0, 0), 'hips@': (0, .02, -.075), 'hips': (5, 0, -5), 'spine': (3, 0, 0), 'chest': (3, 0, -3), 'neck': (-4, 0, 2), 'head': (-40, 0, 6), 'head#': (1.32,), 'head@': (0, -.06, .13), 'jaw': (0, 0, 0), 'heart#': (1,),
         '>leg.L': (.50, -.10, .17, 12, 0, 0), '>leg.R': (-.52, .18, .17, -22, 0, 0),
         '>arm.L': (1.36, -.46, 1.08, 18, -14, 0), '>arm.R': (-1.42, -.22, .98, -14, -6, 0), 'clav.L': (0, 0, 0), 'clav.R': (0, 0, 0)}
S = Stage(m, BASE, LIMB, {'beard': (.34, .62, .80), 'apron': (.40, .58, .80), 'puffS': (.55, .55, .97), 'puffC': (.42, .60, .985), 'puffT': (.38, .62, .985), 'puffB': (.40, .60, .985)}, home=tuple(FXH))
IDLE = 90
at = lambda B, f, b, p: S.at(B[f], b, p)


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['hips@'] = c['hips@'] + V(.025 * s, 0, -.030 * u)
    c['hips'] = c['hips'] + V(0, 1.0 * s, 1.5 * s)
    c['spine'] = c['spine'] + V(-1.5 * u, .8 * s, 0)
    c['chest'] = c['chest'] + V(-3.5 * u, -1.0 * s, 2.0 * s)
    c['neck'] = c['neck'] + V(1.2 * u, 1.5 * math.sin(w - .8), 1.5 * s)
    c['head'] = c['head'] + V(2.0 * u, 2.0 * math.sin(w - .5), 5 * math.sin(w + .6))
    for q, g in (('.L', 1), ('.R', -1)):
        c['clav' + q] = c['clav' + q] + V(0, -4 * u * g, 0)
        c['>arm' + q] = c['>arm' + q] + V(.03 * u * g, -.03 * s, .045 * u, 0, -3 * u, 0)
    b = (f % 30) / 30                                  # the heart beats three times
    c['heart#'] = V(1 + .13 * math.exp(-((b - .15) / .07) ** 2) + .08 * math.exp(-((b - .36) / .07) ** 2))
    for i in range(4):
        for q in (('', 1),) if i == 0 else (('.L', 1), ('.R', -1)):
            c[f'beard{i}_1{q[0]}'] = V(3 * math.sin(w - .4 * i), 3 * math.sin(2 * w + i), 0)


def idle_fx(B):
    out = [('fx_glow', 2, IDLE - 2, lambda f, t: (at(B, f, 'heart', HRT) + (0, -.20, .03), (0, f * 2, 0), .78 + .14 * math.exp(-(((f % 30) / 30 - .15) / .09) ** 2)))]
    for k, (f0, p) in enumerate(((6, V(1.05, -.55, 2.5)), (42, V(-1.0, .75, 2.5)))):
        out.append((f'fx_petal{k}', f0, f0 + 42, lambda f, t, p=p: (p + V(.25 * math.sin(5 * t), -.15 * math.sin(4 * t), -2.4 * t), (25 * math.sin(7 * t), 20 * math.cos(6 * t), 200 * t), pop(t, .12, .86))))
    return out


S.clip('idle', IDLE, {}, breathe, loop=True, fx=lambda B: idle_fx(B)[1:])

HIT = 41
FEET = {'>leg.L': (.62, -.22, .17, 14, 0, 0), '>leg.R': (-.62, .10, .17, -20, 0, 0)}
high = {'hips@': (0, .06, -.085), 'hips': (-6, 0, 0), 'spine': (-7, 0, 0), 'chest': (-10, 0, 0), 'neck': (2, 0, 0), 'head': (-6, 0, 0), 'jaw': (14, 0, 0), **lr('clav', 0, -16, 0),
        '>arm.L': (1.38, -.50, 2.84, 10, -165, -14), '>arm.R': (-1.38, -.50, 2.84, -10, -165, 14), '|arm.L': (1, .5, -.4), '|arm.R': (-1, .5, -.4), 'heart#': (1.25,)}
down = {'hips@': (0, -.26, -.36), 'hips': (20, 0, 0), 'spine': (14, 0, 0), 'chest': (13, 0, 0), 'neck': (-10, 0, 0), 'head': (-38, 0, 0), 'jaw': (10, 0, 0), **lr('clav', 0, 8, -8),
        '>arm.L': (.96, -1.42, .50, 0, 0, 0), '>arm.R': (-.96, -1.42, .50, 0, 0, 0), '|arm.L': (1, .45, .35), '|arm.R': (-1, .45, .35), 'heart#': (1.3,), **FEET}
ATT = {
    7: {'hips@': (0, .02, -.20), 'hips': (12, 0, 0), 'spine': (8, 0, 0), 'chest': (9, 0, 0), 'head': (-22, 0, 0), '>arm.L': (1.20, -.62, 1.00, 10, -20, 0), '>arm.R': (-1.20, -.62, 1.00, -10, -20, 0), 'heart#': (.85,), 'jaw': (0, 0, 0)},
    13: {'>arm.L': (1.62, -.80, 2.10, 14, -95, -6), '>arm.R': (-1.62, -.80, 2.10, -14, -95, 6), '|arm.L': (1, .7, -.3), '|arm.R': (-1, .7, -.3), 'hips@': (0, .05, -.06), 'hips': (2, 0, 0)},
    19: {**high},
    22: {**high, 'hips@': (0, .07, -.075), 'chest': (-12, 0, 0)},
    24: {'>arm.L': (1.35, -1.25, 2.20, 6, -90, -6), '>arm.R': (-1.35, -1.25, 2.20, -6, -90, 6), '|arm.L': (1, .5, 0), '|arm.R': (-1, .5, 0), 'hips@': (0, -.08, -.10), 'hips': (6, 0, 0), 'spine': (4, 0, 0), 'chest': (2, 0, 0), **FEET},
    26: {**down, 'hips@': (0, -.28, -.42)},
    29: {**down},
    34: {**down, 'hips@': (0, -.28, -.40), 'heart#': (1.1,)},
    HIT: {**down, 'hips@': (0, -.24, -.32), 'spine': (11, 0, 0), 'chest': (10, 0, 0), 'head': (-42, 0, 0), 'jaw': (18, 0, 0), 'heart#': (1.4,)},
    50: {**down, 'heart#': (1.1,)},
    60: {'hips@': (0, -.06, -.20), 'hips': (11, 0, -2), 'spine': (8, 0, 0), 'chest': (8, 0, 0), 'neck': (-4, 0, 0), 'head': (-28, 0, 2), 'jaw': (0, 0, 0), '>arm.L': (1.22, -.90, .98, 10, -18, 0), '>arm.R': (-1.22, -.76, .92, -8, -12, 0), **FEET, 'clav.L': (0, 0, 0), 'clav.R': (0, 0, 0)},
    66: {'>leg.L': (.56, -.16, .28, 12, 8, 0), 'hips@': (-.05, .0, -.11)},
    70: {'>leg.L': (.50, -.10, .17, 12, 0, 0)},
    73: {'>leg.R': (-.56, .15, .26, -22, 8, 0), 'hips@': (.05, .02, -.09)},
    77: {'>leg.R': (-.52, .18, .17, -22, 0, 0)},
}


def attack_fx(B):
    fade = lambda f, a, n=6: 1 - float(smoothstep(f, a, a + n))
    out = [('fx_glow', 22, 58, lambda f, t: (at(B, f, 'heart', HRT) + (0, -.20, .03), (0, f * 4, 0), lerp(f, (4, 20, 26, 41, 58), (.3, 1.15, 1.35, 1.3, .1)))),
           ('fx_slam', 26, 36, lambda f, t: ((0, -1.46, 0), (0, 0, 0), (1, 1, .5 + .9 * t ** .6) if 0 else (.80 + .35 * t ** .6) * (1 - float(smoothstep(t, .7, 1))))),
           ('fx_dust', 26, 39, lambda f, t: ((0, -1.46, .05 + .5 * t - .35 * t * t), (0, 0, 0), (.85 + .35 * t ** .5) * (1 - float(smoothstep(t, .6, 1)))))]
    for s in range(6):
        f0 = 26 + 2 * s
        out.append((f'fx_run{s}', f0, 60 + s, lambda f, t, s=s, f0=f0: ((0, Y0 - SEG * s, 0), (0, 0, 0), (fade(f, 53 + s), fade(f, 53 + s) * (1 + .5 * math.exp(-((f - f0 - 2) / 1.5) ** 2)), min(1, (f - f0 + 1) / 3)))))
        if s < 5:
            out.append((f'fx_bud{s}', f0 + 3, 63 + s, lambda f, t, s=s, f0=f0: ((0, Y0 - SEG * (s + .55), 0), (0, 0, 8 * math.sin(f * .15 + s)), lerp(f - f0 - 3, (0, 2, 4, 6), (.2, .9, 1.2, 1.0)) * fade(f, 56 + s))))
    rise = lambda f: lerp(f, (37, 39, 41, 43, 45), (.06, .55, 1.12, .97, 1.0)) * fade(f, 58, 8)
    out += [('fx_spear', 37, 66, lambda f, t: (T0, (0, 0, lerp(f, (37, 43, 66), (-120, 0, 20))), (lerp(f, (37, 40), (.5, 1.0)) * (1 - .6 * float(smoothstep(f, 60, 66))), rise(f), lerp(f, (37, 40), (.5, 1.0)) * (1 - .6 * float(smoothstep(f, 60, 66)))))),
            ('fx_bloom', HIT, 64, lambda f, t: (T0 + (0, 0, 1.95 * min(rise(f), 1.05)), (-8, 0, 30 * t), lerp(f - HIT, (0, 2, 4, 6), (.35, 1.0, 1.18, 1.05)) * fade(f, 57))),
            ('fx_bloom2', 38, 65, lambda f, t: (T0 + (0, 0, .03), (0, 0, -15 * t), lerp(f - 38, (0, 3, 5, 7), (.2, 1.0, 1.1, 1.0)) * fade(f, 58))),
            ('fx_ring', 38, 48, lambda f, t: (T0 + (0, 0, .06), (0, 0, 0), (.55 + 1.0 * t ** .6) * (1 - float(smoothstep(t, .7, 1))))),
            ('fx_ring2', HIT, HIT + 9, lambda f, t: (T0 + (0, 0, 2.1), (-8, 0, 0), (.5 + 1.15 * t ** .6) * (1 - float(smoothstep(t, .65, 1))))),
            ('fx_star', HIT, HIT + 5, lambda f, t: (T0 + (0, .35, 1.9), (-25, 20 * t, 0), (.8, 1.5, 1.35, .9, .5, .1)[f - HIT])),
            ('fx_motes', HIT, HIT + 22, lambda f, t: (T0 + (0, 0, .5 + 1.0 * t), (0, 0, 80 * t), (.6 + .7 * t ** .5) * (1 - float(smoothstep(t, .65, 1)))))]
    return out


S.clip('attack', 86, ATT, fx=attack_fx, hit=HIT)

guard = {'hips@': (0, .06, -.24), 'hips': (9, 0, 0), 'spine': (6, 0, 0), 'chest': (6, 0, 0), 'neck': (-4, 0, 0), 'head': (-28, 0, 0), 'jaw': (0, 0, 0), **lr('clav', 0, -6, -6), '>leg.L': (.60, -.20, .17, 12, 0, 0), '>leg.R': (-.60, .24, .17, -24, 0, 0),
         '>arm.L': (.98, -.92, 1.72, -10, -105, 0), '>arm.R': (-.98, -.92, 1.72, 10, -105, 0), '|arm.L': (1, .2, -.7), '|arm.R': (-1, .2, -.7), 'heart#': (1.2,)}
DEF = {
    5: {'hips@': (0, -.02, -.24), 'hips': (13, 0, 0), 'spine': (9, 0, 0), 'chest': (9, 0, 0), 'head': (-30, 0, 0), '>arm.L': (1.08, -.86, .82, 4, -20, 0), '>arm.R': (-1.08, -.86, .82, -4, -20, 0), '|arm.L': (1, .5, 0), '|arm.R': (-1, .5, 0), '>leg.L': (.56, -.16, .26, 12, 0, 0)},
    8: {'>leg.L': (.60, -.20, .17, 12, 0, 0)},
    13: {**guard, 'hips@': (0, .06, -.14), 'chest': (0, 0, 0), '>arm.L': (1.02, -.95, 2.02, -10, -125, 0), '>arm.R': (-1.02, -.95, 2.02, 10, -125, 0)},
    18: {**guard},
    28: {**guard},
    30: {**guard, 'hips@': (0, .20, -.30), 'hips': (3, 0, 3), 'chest': (0, 0, 2), 'head': (-20, 0, 0), 'jaw': (12, 0, 0), '>arm.L': (.98, -.78, 1.70, -10, -105, 0), '>arm.R': (-.98, -.78, 1.70, 10, -105, 0), 'heart#': (1.45,)},
    35: {**guard, 'hips@': (0, .08, -.24)},
    46: {**guard},
    56: {'hips@': (0, .02, -.13), 'hips': (6, 0, -3), 'spine': (4, 0, 0), 'chest': (4, 0, 0), 'head': (-26, 0, 4), '>arm.L': (1.30, -.62, 1.10, 14, -24, 0), '>arm.R': (-1.34, -.45, 1.02, -12, -16, 0), '|arm.L': (.8, .7, .1), '|arm.R': (-.8, .7, .1), 'heart#': (1,), 'clav.L': (0, 0, 0), 'clav.R': (0, 0, 0)},
    60: {'>leg.L': (.55, -.15, .24, 12, 6, 0), '>leg.R': (-.60, .24, .17, -24, 0, 0)},
    63: {'>leg.L': (.50, -.10, .17, 12, 0, 0)},
    65: {'>leg.R': (-.56, .21, .24, -23, 6, 0)},
    68: {'>leg.R': (-.52, .18, .17, -22, 0, 0)},
}


def defend_fx(B):
    jolt = lambda f: math.exp(-((f - 29.5) / 1.8) ** 2)
    out = [('fx_glow', 4, 56, lambda f, t: (at(B, f, 'heart', HRT) + (0, -.20, .03), (0, f * 4, 0), lerp(f, (4, 14, 29, 30, 46, 56), (.3, 1.1, 1.0, 1.4, 1.0, .1))))]
    for k in range(5):
        f0 = 8 + abs(k - 2)
        out.append((f'fx_wall{k}', f0, 58, lambda f, t, k=k, f0=f0: ((0, .10 * jolt(f), 0), (-5 * jolt(f), 0, 0), (1 - .75 * float(smoothstep(f, 52, 58)), lerp(f - f0, (0, 3, 6, 8, 10), (.08, .55, 1.08, .98, 1.0)) * (1 - .92 * float(smoothstep(f, 46 + abs(k - 2), 56))), 1 - .75 * float(smoothstep(f, 52, 58))))))
    out += [('fx_wstar', 29, 34, lambda f, t: ((0, -2.25, 1.5), (0, 25 * t, 0), (1.2, 2.0, 1.8, 1.2, .7, .2)[f - 29])),
            ('fx_wring', 29, 39, lambda f, t: ((0, -2.12, 1.5), (90, 0, 0), (.4 + 1.15 * t ** .6) * (1 - float(smoothstep(t, .65, 1))))),
            ('fx_ring', 8, 18, lambda f, t: ((0, 0, .06), (0, 0, 0), (1.2 + .75 * t ** .6) * (1 - float(smoothstep(t, .7, 1))))),
            ('fx_motes', 29, 50, lambda f, t: ((0, -2.0, .5 + .9 * t), (0, 0, 60 * t), (.7 + .6 * t ** .5) * (1 - float(smoothstep(t, .65, 1)))))]
    return out


# The entrance: he kneels like an old stump, his heart kindles, he rises, throws his arms wide, and one step shakes the ground.
kneel = {'hips@': (0, .06, -.46), 'hips': (26, 0, 0), 'spine': (18, 0, 0), 'chest': (16, 0, 0), 'neck': (8, 0, 0), 'head': (4, 0, 0), 'jaw': (0, 0, 0), 'heart#': (.7,), **FEET,
         '>arm.L': (.92, -1.02, .50, 6, 0, 0), '>arm.R': (-.92, -1.02, .50, -6, 0, 0), '|arm.L': (1, .45, .3), '|arm.R': (-1, .45, .3), **lr('clav', 0, 8, -8)}
wide = {'hips@': (0, .06, -.07), 'hips': (-3, 0, 0), 'spine': (-6, 0, 0), 'chest': (-10, 0, 0), 'neck': (-2, 0, 0), 'head': (-30, 0, 0), 'jaw': (20, 0, 0), 'heart#': (1.4,), **lr('clav', 0, -10, 6),
        '>arm.L': (1.84, -.52, 2.05, 20, -90, -20), '>arm.R': (-1.84, -.52, 2.05, -20, -90, 20), '|arm.L': (.6, .5, -.8), '|arm.R': (-.6, .5, -.8)}
SUM = {
    0: {**kneel}, 9: {**kneel},
    13: {**kneel, 'hips@': (0, .05, -.50), 'heart#': (1.3,)},
    18: {**kneel, 'hips@': (0, .02, -.42), 'head': (-20, 0, 0), 'heart#': (1.0,)},
    25: {'hips@': (0, -.02, -.22), 'hips': (14, 0, 0), 'spine': (10, 0, 0), 'chest': (8, 0, 0), 'neck': (-4, 0, 0), 'head': (-34, 0, 0), '>arm.L': (1.24, -.92, .98, 10, -20, 0), '>arm.R': (-1.24, -.92, .98, -10, -20, 0), 'heart#': (1.2,)},
    34: {**wide}, 42: {**wide, 'chest': (-12, 0, 0), 'jaw': (23, 0, 0)},
    46: {'>leg.L': (.56, -.18, .40, 12, 10, 0), 'hips@': (-.06, .03, -.10), 'jaw': (6, 0, 0), 'chest': (-2, 0, -2)},
    50: {'>leg.L': (.50, -.10, .17, 12, 0, 0), '>leg.R': (-.58, .14, .17, -21, 0, 0), 'hips@': (.02, .0, -.17), 'hips': (9, 0, -4), 'spine': (6, 0, 0), 'chest': (6, 0, -3), 'neck': (-4, 0, 2), 'head': (-36, 0, 4), 'jaw': (0, 0, 0), 'heart#': (1.1,), 'clav.L': (0, 0, 0), 'clav.R': (0, 0, 0),
         '>arm.L': (1.40, -.60, 1.02, 18, -18, 0), '>arm.R': (-1.44, -.40, .94, -14, -12, 0), '|arm.L': (.8, .7, .1), '|arm.R': (-.8, .7, .1)},
    55: {'>leg.R': (-.55, .16, .23, -22, 5, 0)}, 59: {'>leg.R': (-.52, .18, .17, -22, 0, 0)},
}


def summon_fx(B):
    return [('fx_glow', 10, 46, lambda f, t: (at(B, f, 'heart', HRT) + (0, -.20, .03), (0, f * 4, 0), lerp(f, (10, 14, 18, 34, 42, 46), (.2, 1.2, .9, 1.35, 1.3, .1)))),
            ('fx_motes', 12, 40, lambda f, t: ((0, 0, .1 + 1.3 * t), (0, 0, 110 * t), (1.0 + .5 * t ** .5) * float(smoothstep(t, 0, .15)) * (1 - float(smoothstep(t, .7, 1))))),
            ('fx_ring2', 32, 44, lambda f, t: ((0, 0, .06), (0, 0, 0), (1.0 + 1.0 * t ** .6) * (1 - float(smoothstep(t, .7, 1))))),
            ('fx_ring', 50, 61, lambda f, t: ((.50, -.15, .05), (0, 0, 0), (.45 + .85 * t ** .6) * (1 - float(smoothstep(t, .65, 1)))))]


S.clip('summon', 65, SUM, fx=summon_fx)
S.clip('defend', 74, DEF, fx=defend_fx, guard=(16, 46))

if __name__ == '__main__':
    m.count()
    m.finish(ao=.35, card=dict(clip='attack', frame=20, yaw=24, pitch=13, zoom=1.06, shift=(0, -.015)))
