"""Briarlop, Bramble Scout: a plump hare in a coat of rose leaves, the small melee monster of the Garden deck.

The flesh is one distance field, meshed as even quads; the coat is a set of leaves laid on that field. `Stage` poses the
body from goals and lets ears, coat and tail trail on springs.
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


LEAFC = ('#1c8a3a', '#55bd3c')
LEAF2 = ('#157236', '#38a43c')
RIB, EDGE = '#d9f59a', '#b6e86a'
FUR, FUR2 = '#7ecb40', '#b2e663'                    # the hare's own soft green
CREAM, CREAM2 = '#fff4d8', '#f6dcae'
ROSE, ROSE2, ROSE3 = '#e2214f', '#ff6f93', '#a90f3b'
PINK = '#ff9db4'
THORN0, THORN1 = '#d42a55', '#ffe9c4'
VINE, VINE2 = '#2c7a35', '#58ad3f'

m = Garden('bramblit', 'Briarlop, Bramble Scout', deck='Garden', role='small', attribute='EARTH', type='Plant', level=3,
            atk=1400, defense=2000, accent='#ff5f86', range='melee', reach=3.6,
            lore='When hunters came to the edge of the garden, it grew a pair of ears and sent them ahead to listen. '
                 'The hunters were found at dusk, bound in bramble, and quite unable to describe him.')

# ================================================================ skeleton

HC = V(0, -.02, .945)                               # middle of the head
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('go', (0, 0, .001), (0, 0, .15), 'root')           # carries him about; effects stay on the ground
m.bone('hips', (0, .03, .27), (0, .02, .42), 'go')
m.bone('chest', (0, .02, .42), (0, 0, .68), 'hips')
m.bone('head', (0, 0, .72), (0, -.01, 1.12), 'chest')
SH = V(.135, -.005, .605)
AR = [SH, V(.255, -.01, .530), V(.355, -.03, .455)]
m.bone('arm1.L', AR[0], AR[1], 'chest')
m.bone('arm2.L', AR[1], AR[2], 'arm1.L')
m.bone('hand.L', AR[2], AR[2] + V(.08, -.015, -.05), 'arm2.L')
LG = [V(.135, .03, .285), V(.175, -.075, .175), V(.155, .075, .065)]
m.bone('leg1.L', LG[0], LG[1], 'hips')
m.bone('leg2.L', LG[1], LG[2], 'leg1.L')
m.bone('foot.L', LG[2], (.165, -.12, .05), 'leg2.L')
m.bone('toe.L', (.165, -.14, .05), (.17, -.27, .05), 'foot.L')
EB, ED = V(.095, .035, 1.13), unit(V(.34, .20, 1))
EP = [EB, EB + ED * .20, EB + ED * .39 + V(.03, .015, 0), EB + ED * .58 + V(.09, .02, -.02)]
m.chain('ear', EP, 'head', '.L')
EYE, EYEN = V(.118, -.198, .965), unit(V(.44, -1, .10))
m.bone('lid.L', EYE, EYE + V(.05, 0, 0), 'head')
m.bone('tuft.L', (.19, -.04, .86), (.31, .02, .83), 'head')
m.mirror_bones()
m.bone('tail', (0, .22, .30), (0, .38, .37), 'hips')
m.bone('quiff', (0, -.05, 1.15), (0, .06, 1.27), 'head')
HEM = []
for i, a in enumerate((-126, -84, -42, 0, 42, 84, 126)):
    r = math.radians(a)
    d = V(math.sin(r), math.cos(r), 0)
    HEM.append((a, m.bone(f'hem{i}', tuple(V(0, .02, .45) + d * .20), tuple(V(0, .02, .20) + d * .32), 'hips')))
fxb(m, 'fx_whip', 'fx_whip2', 'fx_petals', 'fx_hit', 'fx_ring', 'fx_puff0', 'fx_puff1', 'fx_puff2', 'fx_puff3', 'fx_glow', 'fx_ward', 'fx_spark')
fxb(m, *[f'fx_rose{i}' for i in range(11)])

# ================================================================ flesh


def torso(P):
    P = np.column_stack([np.abs(P[:, 0]), P[:, 1:]])
    d = smin(ell(P, (0, .015, .385), (.255, .235, .240)), ell(P, (0, .005, .60), (.155, .14, .15)), .12)
    return smin(d, ell(P, (.135, .02, .275), (.135, .180, .155)), .07)


def flesh(P):
    P = np.column_stack([np.abs(P[:, 0]), P[:, 1:]])
    d = torso(P)
    d = smin(d, pipe(P, [LG[1] + (0, .03, 0), LG[1] * .5 + LG[2] * .5, LG[2]], [.078, .066, .056]), .06)
    d = smin(d, pipe(P, [(.153, .09, .055), (.16, -.06, .052), (.168, -.21, .058)], [.050, .054, .066]), .05)
    for x, y in ((.128, -.265), (.172, -.285), (.215, -.262)):
        d = smin(d, ell(P, (x, y, .043), (.030, .045, .040)), .018)
    a = pipe(P, [AR[0], AR[1], AR[2]], [.058, .048, .052])
    a = smin(a, ell(P, AR[2] + V(.040, -.008, -.025), (.066, .058, .062)), .035)
    a = smin(a, ell(P, AR[2] + V(.028, -.060, .000), (.027, .040, .027)), .02)
    return smin(d, a, .05)


body = melt(flesh, (-.52, -.40, -.02), (.52, .34, .80), .0182)
body.paint(FUR).grad(FUR, FUR2, 'z', .05, .7)
belly = lambda v: .150 - np.sqrt(np.square(v[:, 0]) + np.square((v[:, 2] - .43) * .62)) - np.maximum(v[:, 1] + .02, 0) * 4
zone(body, belly, CREAM)
zone(body, lambda v: .355 - np.abs(v[:, 0]) if 0 else np.abs(v[:, 0]) - .362, CREAM)
zone(body, lambda v: np.minimum(-.165 - v[:, 1], .13 - v[:, 2]), CREAM)
groups = [(torso(body.v), ('hips', 'chest'))]
for s, q in (('.L', V(1, 1, 1)), ('.R', V(-1, 1, 1))):
    p = body.v * q
    leg = np.minimum(pipe(p, [LG[0] + (.03, .03, -.05), LG[1] + (0, .03, 0), LG[2]], [.05, .075, .052]), pipe(p, [(.153, .09, .055), (.168, -.25, .058)], [.05, .066]))
    groups += [(leg, ('leg1' + s, 'leg2' + s, 'foot' + s, 'toe' + s)), (pipe(p, [AR[0] + (.03, 0, 0), AR[1], AR[2], AR[2] + V(.04, -.01, -.02)], [.058, .048, .052, .064]), ('arm1' + s, 'arm2' + s, 'hand' + s))]
m.flesh(body, groups)

# ================================================================ head


def skull(P):
    P = np.column_stack([np.abs(P[:, 0]), P[:, 1:]])
    d = smin(ell(P, HC + (0, .01, .01), (.245, .225, .215)), ell(P, (.115, -.10, .865), (.125, .125, .105)), .09)
    d = smin(d, ell(P, (0, -.205, .885), (.075, .075, .062)), .06)
    d = smin(d, ell(P, (.040, -.238, .858), (.046, .046, .040)), .025)           # the two pads of the muzzle
    return smin(d, ell(P, (0, -.185, .818), (.050, .055, .034)), .03)


def face(P):
    d = skull(P)
    Q = np.column_stack([np.abs(P[:, 0]), P[:, 1:]])
    return smax(d, -(np.linalg.norm(Q - EYE - EYEN * .035, axis=1) - .088), .025)


head = melt(face, (-.29, -.33, .72), (.29, .27, 1.20), .0145)
head.grad(FUR, FUR2, 'z', .80, 1.12)
mask = lambda v: np.maximum(.150 - np.sqrt(np.square(v[:, 0] * .80) + np.square((v[:, 2] - .820) * 1.0)), .036 - np.hypot(v[:, 0], np.maximum(v[:, 2] - 1.03, 0))) - np.maximum(v[:, 1] + .10, 0) * 3
zone(head, mask, CREAM)
head.tint(PINK, lambda v, n: .75 * smoothstep(-np.linalg.norm((v * (1, 1, 1.25)) - V(.185, -.165, .855 * 1.25), axis=1), -.060, -.018))
head.tint(PINK, lambda v, n: .75 * smoothstep(-np.linalg.norm((v * (1, 1, 1.25)) - V(-.185, -.165, .855 * 1.25), axis=1), -.060, -.018))
m.add(head, 'head')

nose = ball((.030, .020, .021), 18, 12).warp(lambda v: v * np.column_stack([1 + v[:, 2] * 14, np.ones(len(v)), np.ones(len(v))]))
m.add(tidy(nose.grad(ROSE3, ROSE2).move(0, -.287, .908).use('gem', 180)), 'head')
smile = onto(skull, [(x, -.30, .838 + .30 * abs(x) ** 1.0 * (abs(x) > .03) - .012 * math.cos(x * 40)) for x in np.linspace(-.075, .075, 9)], .0005)
m.add(round_tube(smile, [.002] + [.0055] * 7 + [.002], '#7c1f3c', sides=8, res=3), 'head')
for q in (-1, 1):
    m.add(tidy(block((.022, .012, .034), .9, .005, 3).paint('#ffffff').use('bone', 180).move(q * .0125, -.262, .815)), 'head')

for g in eyeball(.082, ('#b3123f', '#ff7d8f'), size=.80, flat=.80):
    m.add(g.aim(EYE, (0, 0, 1), EYEN), 'head', mirror=True)
lid = cap(.0875, .101, 45).grad(FUR2, FUR2)
lid = lid.scale(1, .86, 1).aim(EYE - EYEN * .004, unit(V(-.42, .10, 1)), EYEN)
m.add(lid.grad(FUR, FUR2, 'z'), 'lid.L', mirror=True)
br = onto(skull, [EYE + V(-.092, 0, .068), EYE + V(-.045, 0, .112), EYE + V(.02, 0, .150), EYE + V(.095, .02, .190)], .022) + np.outer((0, 0, .15, 1), V(.045, 0, .050))
m.add(blade(br, .058, EYEN, LEAF, .3, .020, 9, (LEAF2[0], LEAF2[1]), ribh=.2), 'head', mirror=True)

# Ears: two long leaves, rose inside.
ear = blade(EP, .200, (.10, -1, .1), [(0, .34), (.12, .52), (.35, .92), (.52, 1), (.72, .78), (.88, .40), (1, 0)], 1.0, .026, 26, ('#ffb3bd', '#ff86a2'), rib='#ffe1dc', edge=EDGE, vein='#ffcfd0', veins=5, back=LEAFC, backrib=RIB)
m.add(ear, bones=['ear1.L', 'ear2.L', 'ear3.L'], mirror=True)
m.add(round_tube([EB - ED * .05, EB, EB + ED * .055], [.052, .046, .030], FUR2, LEAFC[1]), bones=['head', 'ear1.L'], mirror=True)
# Quiff and cheek tufts
for x, L, w, z in ((0, .25, .115, .10), (.85, .19, .095, .02), (-.85, .19, .095, .02)):
    p = V(x * .040, -.075, 1.155)
    d = unit(V(x * .8, -.15, 1))
    m.add(blade([p, p + d * L * .4, p + d * L * .72 + V(x * .02, .05, 0), p + d * L * .85 + V(x * .05, .13, 0)], w, (0, -1, .5), LEAF, .7, .018, 12, LEAFC, rib=RIB), 'quiff')
for a, L in ((-.28, .15), (.10, .19), (.50, .15)):
    p = onto(skull, [V(.225, -.02, .875 + a * .10)], -.012)[0]
    d = unit(V(.85, .30, a * .9 - .10))
    m.add(blade([p, p + d * L * .5, p + d * L + V(0, .02, .015)], .085, (.2, -.8, .5), LEAF, .5, .018, 11, LEAFC, rib=RIB), 'tuft.L', mirror=True)

# A mane of three broad leaves lies over the back of the head
for a, L, w, h in ((14, .235, .20, .012), (47, .235, .235, .036), (78, .235, .20, .060)):
    a = math.radians(a)
    P = walk(skull, HC + V(0, .26 * math.cos(a), .26 * math.sin(a)), (0, math.sin(a), -math.cos(a)), L, h, h)
    m.add(blade(P, w, (0, math.cos(a), math.sin(a)), HEART, 0, .020, 14, LEAFC, fine=False, rib=RIB, edge=EDGE, vein='#6fca4c', veins=4, cling=(skull, lambda u, v, h=h: h + .035 * np.asarray(u) ** 2.2 - .008 * np.abs(v) ** 2)), 'head')

# ================================================================ the coat: three rows of leaves with thorns along the hem

coat = lambda P: torso(P) - .004


def coat_leaf(a, z, L, w, h0, h1, bone, cols=LEAFC, n=14, sway=0.0, edge=EDGE, **kw):
    r = math.radians(a)
    d = V(math.sin(r), math.cos(r), 0)
    p = V(0, .02, z) + d * (.35 if z < .62 else .10)
    P = walk(coat, p, V(d[0] * .1 + d[1] * sway, d[1] * .1 - d[0] * sway, -1), L, h0, h0)
    g = blade(P, w, d, HEART, 0, .020, n, cols, fine=False, rib=RIB, edge=edge, vein='#6fca4c', veins=3, cling=(coat, lambda u, v: h0 + (h1 - h0) * np.asarray(u) ** 2.2 - .010 * np.abs(v) ** 2), **kw)
    m.add(g, bone)
    return P


for a, b in HEM:
    coat_leaf(a, .500, .30, .240, .010, .060, b, LEAF2, edge=ROSE)
for a in (-105, -63, -21, 21, 63, 105):
    coat_leaf(a, .675, .300, .225, .036, .062, 'chest', LEAFC)
for a in (-126, -84, -42, 0, 42, 84, 126):
    coat_leaf(a, .745, .235, .175, .058, .092, 'chest', ('#3fa23f', '#a3e055'))
for (a, b), (a2, b2) in zip(HEM, HEM[1:]):          # a big thorn between every two leaves of the hem
    r = math.radians((a + a2) / 2)
    d = V(math.sin(r), math.cos(r), 0)
    p = onto(coat, [V(0, .02, .265) + d * .3], .004)[0]
    m.add(horn([p - d * .02, p + d * .045 + V(0, 0, -.005), p + d * .095 + V(0, 0, .018), p + d * .125 + V(0, 0, .055)], [.036, .030, .017, 0], THORN0, THORN1), b if abs(a) < abs(a2) else b2)
for q in (1, -1):                                   # and two on each shoulder
    for a, L in ((68, 1.0), (108, .85)):
        r = math.radians(a)
        d = V(math.sin(r) * q, math.cos(r), .35)
        p = onto(coat, [V(0, .02, .655) + d * .3], .066)[0]
        m.add(horn([p - d * .02, p + d * .05 * L, p + d * .095 * L + V(0, 0, .012), p + d * .125 * L + V(0, 0, .045)], [.034 * L, .028 * L, .016 * L, 0], THORN0, THORN1), 'chest')
neck = np.array([V(.128 * math.sin(t), .012 - .118 * math.cos(t), .728 - .030 * math.cos(t)) for t in np.linspace(0, 2 * np.pi, 13)])
m.add(round_tube(neck, .024, VINE2, sides=12, res=4), 'chest')

# ================================================================ roses


def rose(R, layers=((5, .55, .20), (5, .85, .55), (6, 1.05, 1.0)), sepals=5, cols=(ROSE3, ROSE, ROSE2), n=10):
    """A rose that opens along +Z. Each layer: petals, size, how far it is open."""
    out = [tidy(tube([(0, 0, -.1 * R), (0, 0, .35 * R), (0, 0, .82 * R), (0, 0, .95 * R)], [.22 * R, .44 * R, .34 * R, .06 * R], sides=14, res=4, sharp=180).grad(cols[0], cols[1])),
           tidy(lathe([(0, -.08 * R), (.40 * R, 0), (.80 * R, .22 * R), (.78 * R, .30 * R), (.40 * R, .24 * R), (0, .22 * R)], 20, 3, sharp=180).paint(cols[0]))]
    for j, (k, s, o) in enumerate(layers):
        for i in range(k):
            a = 2 * math.pi * (i + .5 * (j % 2) + .13 * j) / k
            d, e = V(math.cos(a), math.sin(a), 0), V(0, 0, 1)
            r = R * (.36 + .17 * j)
            P = [d * r * .35, d * r * 1.05 + e * R * .26 * s, d * r * (1.05 + .25 * o) + e * R * .72 * s, d * r * (1.05 + .85 * o) + e * R * (1.02 - .12 * o) * s]
            out.append(blade(P, R * (.86 + .34 * j), -d + e * .2, PETAL, 1.25 - .25 * j, .055 * R + .003, n, (cols[1], cols[2]), ribh=0, back=(cols[0], cols[1]), fine=False))
    for i in range(sepals):
        a = 2 * math.pi * i / sepals
        d, e = V(math.cos(a), math.sin(a), 0), V(0, 0, 1)
        out.append(blade([d * .05 * R - e * .10 * R, d * .50 * R - e * .04 * R, d * .95 * R + e * .16 * R, d * 1.25 * R + e * .02 * R], .42 * R, e, LEAF, .5, .05 * R + .003, 9, LEAF2, ribh=.4, fine=False))
    return join(out)


bud = rose(.135, ((4, .86, -.12), (5, .98, .28), (6, 1.0, .90)))
m.add(bud.aim((0, .225, .305), (0, 1, .55), (0, 0, 1)), 'tail')
m.add(rose(.070, ((4, .7, .2), (6, .95, .9)), 5).aim((0, -.128, .690), (0, -1, .25), (0, 0, 1)), 'chest')

# The whip: a vine wound round the right forearm, with a bud at its end.
f0, f1 = AR[1] * V(-1, 1, 1), AR[2] * V(-1, 1, 1)
ax = unit(f1 - f0)
e1 = unit(np.cross(ax, (0, 1, 0)))
e2 = np.cross(ax, e1)
P = [f0 + (f1 - f0) * (.02 + .86 * t) + (e1 * math.cos(t * 6 * math.pi) + e2 * math.sin(t * 6 * math.pi)) * (.062 + .004 * t) for t in np.linspace(0, 1, 25)]
m.add(round_tube(P, [.006] + [.0145] * 23 + [.010], VINE, VINE2, sides=10, res=3), 'arm2.R')
m.add(rose(.040, ((5, .85, .5),), 4).aim(P[-1], unit(P[-1] - f1) + ax * .3, (0, 0, 1)), 'arm2.R')
for i in range(5):                                  # a cuff of leaves on the left wrist
    a = 2 * math.pi * i / 5 + .3
    ax2, c = unit(AR[2] - AR[1]), AR[2] - unit(AR[2] - AR[1]) * .012
    u1 = unit(np.cross(ax2, (0, 1, 0)))
    o = u1 * math.cos(a) + np.cross(ax2, u1) * math.sin(a)
    m.add(blade([c + o * .040, c + o * .062 - ax2 * .045, c + o * .090 - ax2 * .095], .075, o, LEAF, -.6, .016, 9, LEAFC, rib=RIB, fine=False), 'arm2.L')

# ================================================================ effects

HOT, WARM, COOL = '#ffd9e2', '#ff5a85', '#d3123f'


def pt(r, a, z=0.0):
    return V(r * math.sin(a), -r * math.cos(a), z)      # a = 0 is straight ahead, growing towards the left


# The whip: one turn of thorny vine that opens outwards, with leaves and a rose at its end. It turns with the kick.
def whip_at(t):
    return pt(.34 + 1.02 * t ** .9, (1 - t) * 4.4, .10 * math.sin(t * 5))


P = [whip_at(t) for t in np.linspace(0, 1, 15)]
parts = [round_tube(P, [.012] + [.034] * 6 + [.030] * 5 + [.022, .018, .016], VINE, VINE2, 10, 4)]
for i, t in enumerate(np.linspace(.14, .88, 9)):
    p, q = whip_at(t), whip_at(t + .02)
    d, out_ = unit(q - p), unit(p * (1, 1, 0))
    if i % 2:
        parts.append(horn([p, p + out_ * .07 + d * .01, p + out_ * .125 + d * .06], [.030, .019, 0], THORN0, THORN1, 12, 4).use('skin'))
    else:
        parts.append(blade([p, p + d * .10 + V(0, 0, .09), p + d * .24 + out_ * .03 + V(0, 0, .12)], .135, (0, 0, 1), LEAF, .5, .018, 10, LEAFC, rib=RIB, fine=False))
vine = join(parts)
vine.v += FXH
m.add(vine, 'fx_whip', fx=True)
end = rose(.150, ((4, .86, -.1), (5, .96, .3), (6, .95, .9)), 5).aim(P[-1] + FXH, unit(P[-1] - P[-2]), (0, 0, 1))
m.add(end, 'fx_whip', fx=True)
# Its trail: two bands of rose light
for r0, w, c, a, z in ((1.24, .34, (WARM, COOL), .85, .02), (1.36, .08, (HOT, WARM), 1, .03)):
    q = [pt(r0 * (.72 + .28 * min(1, t * 1.6)), (1 - t) * 3.4, z) for t in np.linspace(0, 1, 13)]
    g = ribbon(q, w, [unit(p * (1, 1, 0)) for p in q], c[::-1], (0, a * .55, a), fade=(.1, .55, 1), prof=(.1, .7, 1, .9))
    g.v += FXH
    m.add(g, 'fx_whip2')
# Petals that burst from the blow, and a ring
for i in range(12):
    a = 2 * math.pi * i / 12
    k = 1.0 if i % 2 else .72
    d = V(math.cos(a), 0, math.sin(a))
    s_ = V(-math.sin(a), 0, math.cos(a))
    p = d * .42 * k
    g = blade([p, p + d * .15 + V(0, -.05, 0), p + d * .33 * k + s_ * .06 + V(0, .02, 0)], .21 * k, (0, -1, 0), PETAL, .8, .014, 10, (ROSE, ROSE2) if i % 2 else (ROSE2, '#ffc4d0'), ribh=0, fine=False)
    g.v += FXH
    m.add(g, 'fx_petals', fx=True)
for i in range(8):
    a = 2 * math.pi * i / 8
    L = .62 if i % 2 else .38
    d = V(math.cos(a), 0, math.sin(a))
    g = blade([d * .02, d * L * .5, d * L], .15, (0, -1, 0), LEAF, .2, .05, 8, ('#ffffff', WARM), ribh=0, fine=False)
    g.v += FXH
    m.add(g.use('fx', 180), 'fx_hit')
g = orb(.07, '#ffffff', .95)
g.v += FXH
m.add(g, 'fx_hit')
g = halo(.62, .030, HOT, .95, 56, 8).rot(90, 0, 0)
g.v += FXH
m.add(g, 'fx_ring')
g = halo(.70, .016, WARM, .8, 56, 6).rot(90, 0, 0)
g.v += FXH
m.add(g, 'fx_ring')
# A curl of three leaves kicked up by every hop
for k in range(4):
    for i in range(5):
        a = 2 * math.pi * i / 5 + k
        d = V(math.cos(a), math.sin(a), 0)
        g = blade([d * .10, d * .22 + V(0, 0, .07), d * .36 + V(0, 0, .05)], .11, (0, 0, 1), LEAF, .5, .012, 7, LEAFC, rib=RIB, fine=False)
        g.v += FXH
        m.add(g, f'fx_puff{k}', fx=True)

# The rose that closes round him: five inner and six outer petals, each on its own bone, modelled closed.
for i in range(11):
    inn = i < 5
    k = 1.0 if inn else 1.14
    P = [V(0, 0, 0), V(0, -.30 * k, .10), V(0, -.43 * k, .40), V(0, -.36 * k, .80), V(0, -.17 * k, 1.12 * (1 if inn else .90)), V(0, (-.13 if inn else -.27) * k, 1.24 * (1 if inn else .88))]
    g = blade(P, .92 * k, (0, 1, .4), [(0, .22), (.12, .52), (.35, .88), (.55, 1), (.72, .95), (.86, .74), (.95, .44), (1, 0)], 1.45, .030, 22,  (ROSE3, ROSE2) if inn else (ROSE, '#ff86a4'), ribh=0,
              edge='#ffc2cf', back=(ROSE3, ROSE), flatten=.40, tip=1.8)
    g.v[:, 1] += (.20 if inn else .26) * g.v[:, 0] * smoothstep(g.v[:, 2], .05, .5)          # one edge under, one over its neighbour
    g.v += FXH
    m.add(g, f'fx_rose{i}', fx=True)
# The calyx it sits in: leaves and big thorns
for i in range(6):
    a = 2 * math.pi * (i + .5) / 6
    d = V(math.sin(a), -math.cos(a), 0)
    g = blade([d * .10 + V(0, 0, .02), d * .45 + V(0, 0, .03), d * .74 + V(0, 0, .09), d * .98 + V(0, 0, .02)], .36, (0, 0, 1), LEAF, .45, .024, 12, LEAF2, fine=False, rib=RIB, edge=EDGE, vein='#a6e063')
    g.v += FXH
    m.add(g, 'fx_ward', fx=True)
    a += math.pi / 6
    d = V(math.sin(a), -math.cos(a), 0)
    g = horn([d * .42 + V(0, 0, .03), d * .66 + V(0, 0, .07), d * .84 + V(0, 0, .20), d * .88 + V(0, 0, .40)], [.075, .062, .038, 0], THORN0, THORN1, 16, 5).use('skin')
    g.v += FXH
    m.add(g, 'fx_ward', fx=True)
g = halo(.80, .026, HOT, .9, 60, 8)
g.v += FXH
m.add(g, 'fx_glow')
for i in range(9):
    a = 2 * math.pi * i / 9
    d = V(math.cos(a), 0, math.sin(a))
    g = blade([d * .30, d * .48, d * (.72 if i % 2 else .60)], .085, (0, -1, 0), LEAF, .1, .03, 7, ('#ffffff', WARM), ribh=0, fine=False).use('fx', 180)
    g.v += FXH
    m.add(g, 'fx_spark')

# ================================================================ the moves

LIMB = {f'leg{s}': (f'leg1{s}', f'leg2{s}', f'foot{s}', 'go', V(0, -1, 0)) for s in ('.L', '.R')}
BASE = {
    'go@': (0, 0, 0), 'go': (0, 0, 0), 'go#': (1,), 'hips@': (0, .02, -.012), 'hips': (6, 0, -10), 'chest': (4, 0, -6), 'head': (-32, 0, 16),
    '>leg.L': (.165, -.03, .065, 8, 0, 0), '>leg.R': (-.175, .13, .065, -26, 0, 0), '|leg.L': (.35, -1, .1), '|leg.R': (-.5, -1, .1),
    'arm1.L': (0, 14, -48), 'arm2.L': (-20, -52, -38), 'hand.L': (0, -10, 0), 'arm1.R': (0, -4, 34), 'arm2.R': (-30, 50, 40), 'hand.R': (0, 10, 0),
    'ear1.L': (4, 10, 0), 'ear1.R': (4, -10, 0), 'ear2.L': (4, 4, 0), 'ear2.R': (4, -4, 0), 'ear3.L': (10, 10, 0), 'ear3.R': (10, -10, 0),
    'tail': (0, 0, 0), 'lid.L': (0, 0, 0), 'lid.R': (0, 0, 0), 'toe.L': (0, 0, 0), 'toe.R': (0, 0, 0)}
S = Stage(m, BASE, LIMB, {'ear2': (.42, .58, .70), 'ear3': (.32, .62, .66), 'quiff': (.42, .60, .75), 'tail': (.50, .55, .85), 'tuft': (.45, .55, .85), 'hem': (.45, .58, .82)})

IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u = math.sin(w), (1 - math.cos(2 * w)) / 2
    c['hips@'] = c['hips@'] + V(.008 * s, 0, -.012 * u)
    c['hips'] = c['hips'] + V(1.5 * u, 1.5 * s, 2.5 * s)
    c['chest'] = c['chest'] + V(-3.5 * u, -1.5 * s, 2 * s)
    c['head'] = c['head'] + V(2.5 * u, 3 * math.sin(w + .5), 5 * math.sin(w + .8))
    for q, g in (('.L', 1), ('.R', -1)):
        c['arm1' + q] = c['arm1' + q] + V(0, -4 * u * g, 3 * s)
        c['arm2' + q] = c['arm2' + q] + V(0, -5 * math.sin(2 * w - .5) * g, 0)
    t = math.exp(-((f - 26) / 2.6) ** 2) - .6 * math.exp(-((f - 31) / 2.2) ** 2)          # one ear flicks
    c['ear1.L'] = c['ear1.L'] + V(4 * s, 20 * t, 0)
    c['ear1.R'] = c['ear1.R'] + V(4 * s, -4 * u, 0)
    b = math.exp(-((f - 48) / 1.8) ** 2)
    for q in ('.L', '.R'):
        c['lid' + q] = V(48 * b, 0, 0)
    k = sum(math.exp(-((f - x) / 1.7) ** 2) for x in (58, 66))      # and he taps a foot, as hares do
    c['>leg.L'] = c['>leg.L'] + V(0, 0, .022 * k, 0, -16 * k, 0)
    c['tail'] = c['tail'] + V(0, 0, 9 * math.sin(3 * w))


S.clip('idle', IDLE, {}, breathe, loop=True)

HIT = 33
tuck = {'>leg.L': (.15, .02, .16, 4, 30, 0), '>leg.R': (-.15, .05, .15, -4, 30, 0)}
back = {'>leg.L': (.14, .24, .12, 4, 62, 0), '>leg.R': (-.14, .26, .10, -4, 62, 0)}
crouch = {'hips@': (0, .02, -.075), 'hips': (22, 0, 0), 'chest': (16, 0, 0), 'head': (-40, 0, 0), '>leg.L': (.165, -.01, .065, 8, 0, 0), '>leg.R': (-.165, .02, .065, -8, 0, 0),
          **lr('arm1', 0, 26, 42), **lr('arm2', 0, 10, -10), **lr('ear1', -34, 0, 0)}
fly = {'hips@': (0, 0, .03), 'hips': (18, 0, 0), 'chest': (4, 0, 0), 'head': (-26, 0, 0), **lr('arm1', 0, 8, -62), **lr('arm2', 0, -10, -20), **lr('ear1', -22, 4, 0)}
ATT = {
    5: {'hips@': (0, .05, -.085), 'hips': (20, 0, -6), 'chest': (18, 0, -4), 'head': (-38, 0, 8), **lr('arm1', 0, 30, 40), **lr('arm2', 0, 0, -20), **lr('ear1', -30, 4, 0), 'go@': (0, .06, 0)},
    8: {'go@': (0, -.02, .03), **fly, **back},
    11: {'go@': (0, -.40, .27), **tuck},
    14: {'go@': (0, -.76, 0), **crouch},
    16: {'go@': (0, -.86, .02), **fly, **back},
    19: {'go@': (0, -1.18, .30), **tuck},
    22: {'go@': (0, -1.52, 0), 'go': (0, 0, 0), **crouch},
    23: {'hips@': (0, .02, -.085)},
    25: {'go@': (0, -1.66, .06), 'go': (0, 0, 40), **back, 'hips': (4, 0, 30), 'chest': (-6, 0, 24), 'head': (-10, 0, -30), 'hips@': (0, 0, .02), **lr('arm1', 0, -10, -30)},
    29: {'go@': (0, -2.0, .46), 'go': (0, 0, -140), '>leg.L': (.13, .02, .13, 4, 30, 0), '>leg.R': (-.22, .04, .24, -30, 10, 20), 'hips': (-4, 14, -10), 'chest': (2, -8, -40), 'head': (-10, 0, 40),
         'arm1.L': (0, 10, -60), 'arm2.L': (0, 0, -40), 'arm1.R': (0, 0, 40), 'arm2.R': (0, 0, 40)},
    HIT: {'go@': (0, -2.28, .46), 'go': (0, 0, -345), '>leg.R': (-.09, -.36, .42, 10, -52, 10), '|leg.R': (-.4, -.3, 1), '>leg.L': (.12, .10, .11, 10, 40, 0), 'hips': (-24, 16, 30), 'hips@': (0, .02, .03),
          'chest': (8, -4, -28), 'head': (4, -6, 6), 'arm1.L': (0, -14, 30), 'arm2.L': (0, -10, 0), 'arm1.R': (0, 24, 50), 'arm2.R': (0, 0, 10), **lr('ear1', -6, 14, 0)},
    36: {'go@': (0, -2.36, .30), 'go': (0, 0, -385), '>leg.R': (-.06, -.33, .36, 24, -40, 10), 'hips': (-16, 12, 30)},
    40: {'go@': (0, -2.42, 0), 'go': (0, 0, -385), '>leg.R': (-.20, -.17, .065, -10, 0, 0), '|leg.R': (-.5, -1, .1), '>leg.L': (.19, .14, .065, 40, 0, 0), 'hips@': (0, 0, -.085), 'hips': (18, 0, 6), 'chest': (10, 0, 4), 'head': (-30, 0, 14),
         'arm1.L': (0, -20, 40), 'arm2.L': (0, -20, 0), 'arm1.R': (0, -16, 40), 'arm2.R': (0, 30, 40), **lr('ear1', -12, 8, 0)},
    45: {'go@': (0, -2.42, 0), 'go': (0, 0, -380), 'hips@': (0, 0, -.045), 'hips': (10, 0, 6), 'chest': (0, 0, 4), 'head': (-24, 0, 12)},
    48: {'go@': (0, -2.40, 0), 'go': (0, 0, -368), **crouch},
    50: {'go@': (0, -2.22, .08), 'go': (0, 0, -360), **lr('arm1', 0, -10, -40), 'hips': (-6, 0, 0), 'chest': (0, 0, 0), 'hips@': (0, 0, .03), '>leg.L': (.14, -.14, .10, 4, 20, 0), '>leg.R': (-.14, -.12, .10, -4, 20, 0)},
    54: {'go@': (0, -1.55, .42), 'go': (0, 0, -360), **tuck, 'hips': (4, 0, 0), 'head': (-14, 0, 0)},
    58: {'go@': (0, -.90, 0), 'go': (0, 0, -360), **crouch},
    60: {'go@': (0, -.76, .05), **lr('arm1', 0, -6, -30), 'hips': (-4, 0, 0), 'chest': (0, 0, 0), 'hips@': (0, 0, .02), '>leg.L': (.14, -.12, .10, 4, 20, 0), '>leg.R': (-.14, -.10, .10, -4, 20, 0)},
    63: {'go@': (0, -.36, .20), **tuck},
    67: {'go@': (0, 0, 0), 'go': (0, 0, -360), 'hips@': (0, .02, -.075), 'hips': (16, 0, -8), 'chest': (10, 0, -4), 'head': (-32, 0, 12), '>leg.L': (.165, -.03, .065, 8, 0, 0), '>leg.R': (-.175, .13, .065, -26, 0, 0), **lr('ear1', -20, 6, 0)},
    76: {'go': (0, 0, -360)},
}
BLOW = V(0, -3.62, .62)


def attack_fx(B):
    root = lambda f: np.array(B[f]['X']['go'])
    yaw = lambda f: lerp(f, (25, 29, 33, 36, 41), (-250, -120, 0, 26, 36))
    size = lambda f: lerp(f, (25, 27, 30, 33, 38, 42), (.06, .30, .78, 1.0, .98, .04))
    C = lambda f: root(f) + (0, 0, .30)
    out = [('fx_whip', 25, 42, lambda f, t: (C(f), (6 * math.sin(f), 0, yaw(f)), size(f))),
           ('fx_whip2', 28, 38, lambda f, t: (C(f), (0, 0, yaw(f) - 4), size(f) * (1 if f < 36 else (39 - f) / 3.2))),
           ('fx_hit', HIT, HIT + 5, lambda f, t: (BLOW, (0, 40 * t, 0), (.8, 1.45, 1.3, .9, .5, .1)[f - HIT])),
           ('fx_petals', HIT, HIT + 16, lambda f, t: (BLOW + (0, -.25 * t, .35 * t - .75 * t * t), (0, 70 * t, 0), (.5 + 1.25 * t ** .5) * (1 - smoothstep(t, .72, 1)))),
           ('fx_ring', HIT + 1, HIT + 9, lambda f, t: (BLOW, (0, 0, 0), .6 + 1.1 * t ** .6 if t < .8 else (1 - t) * 6))]
    for k, f0 in enumerate((8, 16, 25, 50)):
        p = root(f0) * (1, 1, 0) + (0, .10, .03)
        out.append((f'fx_puff{k}', f0, f0 + 11, lambda f, t, p=p, k=k: (p + (0, 0, .35 * t - .2 * t * t), (0, 0, 120 * t + 50 * k), (.5 + 1.0 * t ** .5) * (1 - smoothstep(t, .6, 1)))))
    return out


S.clip('attack', 76, ATT, fx=attack_fx, hit=HIT)

ball_ = {'go#': (.79,), 'hips@': (0, .10, -.150), 'hips': (14, 0, 0), 'chest': (18, 0, 0), 'head': (12, 0, 0), **lr('arm1', 0, 26, -66), **lr('arm2', 0, 10, -60), **lr('ear1', -64, -8, 0), **lr('ear2', -46, 0, 0), **lr('ear3', -40, 0, 0),
         '>leg.L': (.15, .06, .065, 6, 0, 0), '>leg.R': (-.15, .06, .065, -6, 0, 0), '|leg.L': (.5, -1, .4), '|leg.R': (-.5, -1, .4), 'lid.L': (55, 0, 0), 'lid.R': (55, 0, 0), 'tail': (30, 0, 0)}
DEF = {
    4: {'hips@': (0, .02, .045), 'hips': (-6, 0, -4), 'chest': (-10, 0, 0), 'head': (-22, 0, 4), **lr('arm1', 0, -50, -10), **lr('arm2', 0, -20, 0), **lr('ear1', -10, 10, 0), 'go@': (0, 0, .05), '>leg.L': (.15, .0, .055, 6, 14, 0), '>leg.R': (-.15, .0, .055, -6, 14, 0)},
    9: {**ball_, 'go@': (0, 0, 0)},
    26: {**ball_},
    28: {**ball_, 'hips@': (0, .06, -.150), 'chest': (34, 0, 0)},
    33: {**ball_},
    44: {**ball_},
    50: {'go#': (1.0,), 'hips@': (0, .02, .02), 'hips': (-2, 0, -4), 'chest': (-8, 0, 0), 'head': (-30, 0, 6), **lr('arm1', 0, -40, -20), **lr('arm2', 0, -10, 0), **lr('ear1', -8, 14, 0), 'lid.L': (0, 0, 0), 'lid.R': (0, 0, 0),
         '>leg.L': (.165, -.01, .065, 8, 0, 0), '>leg.R': (-.170, .06, .065, -16, 0, 0)},
}


def defend_fx(B):
    out = []
    jolt = lambda f: 1 + .07 * math.exp(-((f - 28) / 1.8) ** 2) - .04 * math.exp(-((f - 32) / 2) ** 2)
    for i in range(11):
        inn = i < 5
        a = 360 * (i / 5 if inn else (i - 5 + .5) / 6) + (0 if inn else 6)
        f0 = 5 + (i % 5) * .5 + (0 if inn else 1.5)
        e0 = 43 + (0 if inn else -2) + (i % 3) * .6

        def g(f, t, a=a, f0=f0, e0=e0, inn=inn):
            s = float(smoothstep(f, f0 - 2, f0 + 4) * (1 - smoothstep(f, e0 + 4, e0 + 10)))
            op = 78 * (1 - float(smoothstep(f, f0 + 1, f0 + 8))) + 74 * float(smoothstep(f, e0, e0 + 6)) - 5 * math.exp(-((f - f0 - 8.5) / 1.6) ** 2) + (4 if not inn else 0)
            op += 7 * math.exp(-((f - 29) / 2.0) ** 2) * (0 if inn else 1)
            sway = 5 * math.sin(f * .12)
            return (0, .03, .03), Quaternion((0, 0, 1), math.radians(a + sway)) @ Quaternion((1, 0, 0), math.radians(op)), s * jolt(f)
        out.append((f'fx_rose{i}', 4, 54, g))
    out += [('fx_ward', 4, 54, lambda f, t: ((0, .02, .0), (0, 0, 12 * math.sin(f * .10)), float(smoothstep(f, 4, 10) * (1 - smoothstep(f, 47, 54))))),
            ('fx_glow', 27, 36, lambda f, t: ((0, .02, .10 + .5 * t), (0, 0, 0), (.8 + .55 * t ** .6) * (1 - smoothstep(t, .65, 1)))),
            ('fx_spark', 27, 33, lambda f, t: ((0, -.62, .62), (0, 30 * t, 0), (.6, 1.2, 1.3, 1.1, .8, .4, .1)[f - 27])),
            ('fx_puff0', 47, 60, lambda f, t: ((0, 0, .45 + .3 * t), (0, 0, 150 * t), (.8 + 1.2 * t ** .5) * (1 - smoothstep(t, .6, 1))))]
    return out


# The entrance: a closed rose bursts open, he leaps out of it, the whip cracks once round him, and he lands on guard.
SUM = {
    0: {**ball_}, 13: {**ball_},
    16: {**ball_, 'go#': (.76,), 'hips@': (0, .10, -.165)},
    20: {'go#': (.94,), 'go@': (0, .02, .22), 'go': (0, 0, -60), **fly, **back, 'chest': (-8, 0, 0), 'lid.L': (0, 0, 0), 'lid.R': (0, 0, 0), 'tail': (0, 0, 0)},
    26: {'go#': (1.0,), 'go@': (0, 0, .62), 'go': (0, 0, -210), **tuck, 'hips': (-6, 0, 0), 'chest': (-10, 0, 0), 'head': (-14, 0, 0), **lr('arm1', 0, -34, -20), **lr('arm2', 0, -14, 0), **lr('ear1', 4, 14, 0), **lr('ear2', 0, 0, 0), **lr('ear3', 0, 0, 0)},
    33: {'go@': (0, 0, 0), 'go': (0, 0, -360), **crouch, 'hips@': (0, .02, -.095)},
    37: {'go@': (0, 0, 0), 'go': (0, 0, -360), **crouch, 'head': (-34, 0, 6)},
    45: {'go': (0, 0, -360), 'hips@': (0, .02, .01), 'hips': (2, 0, -12), 'chest': (-2, 0, -8), 'head': (-26, 0, 18), '>leg.L': (.165, -.03, .065, 8, 0, 0), '>leg.R': (-.175, .13, .065, -26, 0, 0), 'arm1.L': (0, 4, -56), 'arm2.L': (-20, -52, -38), 'arm1.R': (0, 6, 44), 'arm2.R': (-30, 50, 40), **lr('ear1', -4, 12, 0)},
    56: {'go': (0, 0, -360)},
}


def summon_fx(B):
    out = []
    for i in range(11):
        inn = i < 5
        a = 360 * (i / 5 if inn else (i - 5 + .5) / 6) + (0 if inn else 6)
        e0 = 14 + (0 if inn else -2) + (i % 3) * .5

        def g(f, t, a=a, e0=e0, inn=inn):
            op = 76 * float(smoothstep(f, e0, e0 + 6)) + (0 if inn else 4) - 4 * math.exp(-((f - 11) / 1.8) ** 2)
            return (0, .03, .03), Quaternion((0, 0, 1), math.radians(a)) @ Quaternion((1, 0, 0), math.radians(op)), 1 - float(smoothstep(f, 26, 36))
        out.append((f'fx_rose{i}', 0, 36, g))
    size = lambda f: lerp(f, (22, 25, 29, 33, 37, 41), (.05, .55, .95, 1.0, .9, .04))
    yaw = lambda f: lerp(f, (22, 26, 33, 37, 41), (-300, -190, 0, 30, 42))
    C = lambda f: np.array(B[f]['X']['go']) + (0, 0, .30)
    return out + [('fx_ward', 0, 37, lambda f, t: ((0, .02, 0), (0, 0, 0), 1 - float(smoothstep(f, 27, 37)))),
                  ('fx_whip', 22, 41, lambda f, t: (C(f), (6 * math.sin(f), 0, yaw(f)), size(f))),
                  ('fx_whip2', 25, 37, lambda f, t: (C(f), (0, 0, yaw(f) - 4), size(f) * (1 if f < 35 else (38 - f) / 3.2))),
                  ('fx_glow', 33, 43, lambda f, t: ((0, 0, .06), (0, 0, 0), (.7 + .8 * t ** .6) * (1 - float(smoothstep(t, .65, 1))))),
                  ('fx_puff0', 33, 45, lambda f, t: ((0, 0, .05 + .3 * t - .2 * t * t), (0, 0, 120 * t), (.7 + 1.2 * t ** .5) * (1 - float(smoothstep(t, .6, 1)))))]


S.clip('summon', 56, SUM, fx=summon_fx)
S.clip('defend', 62, DEF, fx=defend_fx, guard=(13, 43))

if __name__ == '__main__':
    m.count()
    m.finish(ao=.35, card=dict(clip='attack', frame=33, yaw=27, pitch=19, zoom=.84, shift=(.03, -.08)))
