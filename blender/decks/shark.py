"""shark - what every monster of the Shark deck is made of: one hull with a mouth cut into it, fins, eyes, teeth, the painted coat, the way they swim.

A species file gives the stations of the hull, the mouth, the fins and its own pattern; everything else comes from here. See shark.md.
The hull lies straight along Y at rest (snout at -Y) and is bent by its bones, so every pattern can be painted in straight coordinates.
In the painters of the hull t.x is the height on the body (-1 keel, 0 the widest line, +1 the ridge of the back), t.y the metres along it (as t.wy).
In the painters of a fin t.x runs from the front edge (0) to the back edge (1), t.y from the root (0) to the tip (1)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *  # noqa: E402,F403
from forge import _norm  # noqa: E402,F401

BLUE, DEEP, SKY, MILK, CORAL, INK, GUM, IVORY = '#1f63c4', '#123f8c', '#5da2ea', '#eef5f6', '#ff6a3a', '#071a3c', '#d8546a', '#fbf4e2'
GOLD = '#e8b04a'
A = lambda *v: np.array(v, float)
PAL = dict(main=BLUE, deep=DEEP, sky=SKY)


def palette(main, deep, sky):
    """The own shift of blue of a species; call it before the first coat or fin."""
    PAL.update(main=main, deep=deep, sky=sky)


def pchip(x, y, q):
    """Smooth curve through points that never swings past them."""
    x, y, q = np.asarray(x, float), np.asarray(y, float), np.asarray(q, float)
    if len(x) == 1:
        return np.full(q.shape, y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    if len(x) > 2:
        m[0], m[-1] = d[0], d[-1]
    q = np.clip(q, x[0], x[-1])
    i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(h) - 1)
    t = (q - x[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


class Hull:
    """stations: rows (y, z of the axis, half width, height above, depth below, roundness: 2 oval, 1.7 keeled, 3 boxy).
    nose: metres over which the snout rounds off; flat=True keeps its width there (hammer, shovel). warp(P, v, y) -> P shapes details."""

    def __init__(s, stations, nose=.2, flat=False, warp=None):
        s.q, s.nose, s.flat, s.warp_ = np.array(stations, float), nose, flat, warp
        s.y0, s.y1 = s.q[0, 0], s.q[-1, 0]

    def row(s, y):
        r = [pchip(s.q[:, 0], s.q[:, k], y) for k in range(1, 6)]
        k = np.clip((np.asarray(y, float) - s.y0) / s.nose, 0, 1)
        k = np.sqrt(np.maximum(1 - (1 - k) ** 2, 0))
        r[2], r[3] = r[2] * k, r[3] * k
        e = .10 + .90 * np.sin(np.clip((s.y1 - np.asarray(y, float)) / (.13 * (s.y1 - s.y0)), 0, 1) * math.pi / 2) ** .8     # runs out inside the tail fin
        r[1], r[2], r[3] = r[1] * e, r[2] * e, r[3] * e
        if not s.flat:
            r[1] = r[1] * k
        return r

    def pos(s, y, a):
        """Point at y and angle a (radians: -pi/2 keel, 0 left side, pi/2 back, pi right side)."""
        y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float))
        zc, w, up, dn, p = s.row(y)
        c, n = np.cos(a), np.sin(a)
        e = 2 / p
        x = w * np.sign(c) * np.abs(c) ** e
        z = zc + np.where(n > 0, up, dn) * np.sign(n) * np.abs(n) ** e
        P = np.stack([x, y, z], -1)
        return s.warp_(P, n, y) if s.warp_ else P

    def at(s, y, v, side=1):
        """Point and outward normal at height v (-1..1) on the left (1) or right (-1)."""
        a = math.asin(max(-1, min(1, v)))
        a = a if side > 0 else math.pi - a
        e = 1e-3
        P = s.pos(y, a)
        n = np.cross(s.pos(y, a + e) - s.pos(y, a - e), s.pos(y - e, a) - s.pos(y + e, a))
        n = n / (np.linalg.norm(n) + 1e-12)
        zc = s.row(y)[0]
        return P, n if n @ (P - A(0, y, zc)) > 0 else -n

    def rings(s, fine, coarse, head):
        """Ring places: close together at the head, wider towards the tail."""
        out, k = [], 9
        out += [s.y0 + s.nose * (1 - math.cos(math.pi / 2 * i / k)) for i in range(1, k)]
        y = s.y0 + s.nose
        while y < s.y1 - 1e-3:
            out.append(y)
            y += fine + (coarse - fine) * float(smoothstep(y, head, head + .8))
        return np.array(out + [s.y1])


class Shark(Monster):
    """Monster with weights of its own: hull, fins and lids bend together because they ask the same function."""

    def __init__(s, slug, name, hull, joints, jaw=None, fore=(), **info):
        """joints: y of the joints from the skull back: [skull, chest, middle, tail1, tail2 ..., end]. The bones: head, chest, (body), tail1.. .
        jaw: dict(y0 front of the mouth, y1 its corner, w half width there, hz=height of the hinge).
        fore: y of further joints before the skull, for a long snout: bones snout1, snout2 ..."""
        super().__init__(slug, name, deck='Shark', attribute='WATER', **info)
        s.hull, s.J, s.mouth = hull, list(joints), jaw
        z = lambda y: float(hull.row(y)[0])
        s.bone('root', (0, 0, 0), (0, 0, .3))
        J = s.J
        mid = J[2]
        s.bone('body', (0, mid, z(mid)), (0, mid, z(mid) + .3), 'root')
        s.bone('chest', (0, mid, z(mid)), (0, J[1], z(J[1])), 'body')
        s.bone('neck', (0, J[1], z(J[1])), (0, J[0], z(J[0])), 'chest')
        F_ = [*fore, hull.y0]
        s.bone('head', (0, J[0], z(J[0])), (0, F_[0], z(F_[0])), 'neck')
        s.fore = [s.bone(f'snout{i + 1}', (0, F_[i], z(F_[i])), (0, F_[i + 1], z(F_[i + 1])), f'snout{i}' if i else 'head') for i in range(len(F_) - 1)]
        par, s.tail = 'body', []
        for i in range(2, len(J) - 1):
            par = s.bone(f'tail{i - 1}', (0, J[i], z(J[i])), (0, J[i + 1], z(J[i + 1])), par)
            s.tail.append(par)
        # hats: every bone rules around the middle of its stretch
        s.row_ = [(b, (F_[i] + F_[i + 1]) / 2) for i, b in reversed(list(enumerate(s.fore)))] + [('head', (J[0] + F_[0]) / 2 if fore else J[0] - .35 * (J[1] - J[0])), ('neck', (J[0] + J[1]) / 2), ('chest', (J[1] + J[2]) / 2)] + [(b, (J[i + 2] + J[i + 3]) / 2) for i, b in enumerate(s.tail)]
        if jaw:
            M = s.mouth
            hz = M.get('hz', z(M['y1']) - .1 * float(hull.row(M['y1'])[3]))
            s.bone('jaw', (0, M['y1'], hz), (0, M['y0'], hz - .05), 'head')
            s.bone('gum', (0, M['y1'], hz + .02), (0, M['y0'], hz + .02), 'head')

    def _weights(s, g):
        if g.w[0] != 'own':
            return super()._weights(g)
        return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}

    def spine(s, y):
        """Share of every spine bone at y."""
        y = np.asarray(y, float)
        at = [c for _, c in s.row_]
        i = np.clip(np.searchsorted(at, y) - 1, 0, len(at) - 2)
        t = np.clip((y - np.take(at, i)) / (np.take(at, i + 1) - np.take(at, i)), 0, 1)
        t = t * .5 + smoothstep(t) * .5
        W = np.zeros((len(y), len(at)))
        W[np.arange(len(y)), i] += 1 - t
        W[np.arange(len(y)), i + 1] += t
        return W

    def own(s, g, W, names=None):
        g.w = ('own', names or [b for b, _ in s.row_], W)
        return g

    def ride(s, geo, y=None, mirror=False):
        """A part that lies on the hull and bends with it."""
        g = geo.copy()
        s.own(g, s.spine(g.v[:, 1] if y is None else np.full(len(g.v), y)))
        return s._put(g, mirror)

    def _put(s, g, mirror=False):
        g.fx = g.mat.split(':')[0] == 'fx'
        s.parts.append(g)
        if mirror:
            h = g.copy()
            h.v[:, 0] *= -1
            h.f = [q[::-1] for q in h.f]
            k, names, W = g.w
            h.w = (k, [n[:-2] + '.R' if n.endswith('.L') else n for n in names], W)
            h.fx = g.fx
            s.parts.append(h)
        return g

    # ---------------------------------------------------------------- the hull and its mouth
    def _r(s, x, y):
        M = s.mouth
        p = M.get('p', 2.2)
        return (np.abs(x / M['w']) ** p + np.abs((M['y1'] - y) / (M['y1'] - M['y0'])) ** p) ** (1 / p)

    def body(s, coat, fine=.035, coarse=.075, cols=64, head=None, mouth=None, up=.12, down=.1, mat='skin', throat=.35, inset=.028, chin=.0, guard_=None):
        """Skins the hull; with a mouth it is slit along the lips and lined inside. up, down: how high the palate and how deep the floor lie."""
        H, M = s.hull, s.mouth
        ys = H.rings(fine, coarse, s.J[1] if head is None else head)
        a = np.linspace(-math.pi / 2, 1.5 * math.pi, cols + 1)[:-1]
        n = len(ys)
        Y, Q = np.repeat(ys, cols), np.tile(a, n)
        V = H.pos(Y, Q)
        own = np.stack([np.sin(Q), Y, V[:, 0]], 1)
        tip, end = H.pos(H.y0, 0) * A(0, 1, 1), H.pos(H.y1, 0) * A(0, 1, 1)
        if H.flat:
            tip = None
        F = [(i * cols + j, i * cols + (j + 1) % cols, (i + 1) * cols + (j + 1) % cols, (i + 1) * cols + j) for i in range(n - 1) for j in range(cols)]
        V, own = list(V), list(own)
        if tip is not None:
            V.append(tip)
            own.append(A(0, H.y0, 0))
            F += [(len(V) - 1, (j + 1) % cols, j) for j in range(cols)]
        else:   # a broad front: sew the upper and the lower half of the first ring together
            h = cols // 2
            for j in range(cols // 4):
                for back_, q in ((True, (j, j + 1, h - j - 1, h - j)), (False, (cols - j, cols - j - 1, h + j + 1, h + j))):
                    q = tuple(dict.fromkeys(i % cols for i in q))
                    if len(q) > 2:
                        F.append(q[::-1] if back_ else q)
        V.append(end)
        own.append(A(0, H.y1, 0))
        F += [(len(V) - 1, (n - 1) * cols + j, (n - 1) * cols + (j + 1) % cols) for j in range(cols)]
        low = set()
        if M:
            V, own, F, loops, low = s._slit(V, own, F, fine)
            r = np.where(V[:, 1] < M['y1'], s._r(V[:, 0], np.minimum(V[:, 1], M['y1'])), np.abs(V[:, 0]) / M['w'])     # a full lower jaw with a chin
            L_ = M['y1'] - M['y0']
            fall = 1 - smoothstep(V[:, 1], M['y0'] + .35 * L_, M['y1'] + .85 * L_)
            V[:, 2] -= np.where((own[:, 0] < -.02) & (r < 1), chin * np.clip(1 - r ** 2.4, 0, 1) ** (.5 + 1.1 * smoothstep(V[:, 1], M['y0'] + .15 * L_, M['y1'] - .1 * L_)) * fall, 0)
            plain_, coat = coat, None

            def coat(t):
                plain_(t)
                y = np.minimum(t.y, M['y1'])
                r = np.where(t.x < -.02, s._r(t.wx, y), 9.)
                on = (t.y < M['y1'] + .01).astype(np.float32)
                t.shade(.8, np.exp(-((r - 1.0) / .035) ** 2) * on, '#0b1734')              # the edge of the lips
                t.shade(.30, np.exp(-((r - 1.10) / .06) ** 2) * on, '#4a78b4')               # their fold
                t.shade(.22, np.exp(-((r - .70) / .05) ** 2) * on, '#4a78b4')                # the line of the chin
                if guard_:          # the lower jaw is shod: dark horn with the trim line of the armour
                    h_ = smoothstep(M['y1'] - t.y - .16 * (M['y1'] - M['y0']) * (1.6 - r), -.006, .006)
                    k = t.soft(r - guard_, .008) * (r < 1.0) * h_
                    t.paint(t.ramp(r, [(guard_, '#0b1734'), (1, '#24427c')]), k)
                    t.paint(GOLD, t.soft(.020 - np.abs(r - guard_ - .02)) * h_ * (r < 1)).raise_(.008, k)
        g = Geo(np.array(V), F, sharp=180)
        vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[j]], g.v[q[j + 1]])) for q in g.f for j in range(1, len(q) - 1))
        flip = vol < 0
        if flip:
            g.f = [q[::-1] for q in g.f]
        g.p0 = np.array(own)
        g.use(mat).surface('smooth').brush(coat)
        g.col[:, :3] = mix(MILK, BLUE, smoothstep(g.p0[:, 0], -.25, .0))
        W, names = s.spine(g.v[:, 1]), [b for b, _ in s.row_]
        if M:
            jw = s._jaw(g.v, g.p0[:, 0], low)
            W = np.column_stack([W * (1 - jw)[:, None], jw])
            names = names + ['jaw']
        s.skin_ = s._put(s.own(g, W, names))
        if M:
            s._maw(g, loops, mouth or maw, up, down, throat, inset)
        return g

    def _jaw(s, P, v, low):
        """How much a point of the skin follows the jaw."""
        M = s.mouth
        L = M['y1'] - M['y0']
        x, y = P[:, 0], P[:, 1]
        g = 1 - smoothstep(y, M['y1'] - .1 * L, M['y1'] + M.get('fade', .55) * L)
        side = 1 - smoothstep(np.abs(x) / M['w'], .75, 1.3)
        out = g * side * smoothstep(-v, .0, .35)
        inside = np.zeros(len(P), bool)
        inside[list(low)] = True
        front = y < M['y1']
        return np.where(front, np.where(inside, g, 0), out)

    def _slit(s, V, own, F, cell):
        M = s.mouth
        L = min(M['w'], M['y1'] - M['y0'])
        P, O = np.array(V), np.array(own)
        under = O[:, 0] < -.02
        r = np.where(under, s._r(P[:, 0], P[:, 1]), 9.)
        d = (1 - r) * L
        near = under & (P[:, 1] < M['y1']) & (np.abs(d) < cell * .22)
        k = 1 / np.maximum(r[near], 1e-6)
        P[near, 0] *= k
        P[near, 1] = M['y1'] - (M['y1'] - P[near, 1]) * k
        O[near, 1], O[near, 2] = P[near, 1], P[near, 0]
        d[near] = 0
        P, O, d, made, out = list(P), list(O), list(d), {}, []

        def cut(i, j):
            e = (min(i, j), max(i, j))
            if e not in made:
                t = d[i] / (d[i] - d[j])
                p, o = P[i] * (1 - t) + P[j] * t, O[i] * (1 - t) + O[j] * t
                q = 1 / float(s._r(p[0], p[1]))
                if .8 < q < 1.25:
                    p = A(p[0] * q, M['y1'] - (M['y1'] - p[1]) * q, p[2])
                o = A(o[0], p[1], p[0])
                made[e] = len(P)
                P.append(p)
                O.append(o)
                d.append(0.)
            return made[e]
        def crosses(i, j):
            if d[i] * d[j] >= 0:
                return False
            t = d[i] / (d[i] - d[j])
            return abs(d[i] - d[j]) < 3 and P[i][1] * (1 - t) + P[j][1] * t < M['y1'] + cell * .5      # behind the corners there is no cut
        for q in F:
            zero = [k for k, i in enumerate(q) if d[i] == 0]
            if not zero and not any(crosses(q[k], q[(k + 1) % len(q)]) for k in range(len(q))):
                out.append(tuple(q))
                continue
            if len(q) == 4:
                tris = [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if not (d[q[1]] == 0 and d[q[3]] == 0) else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
            else:
                tris = [tuple(q)]
            for t in tris:
                poly = []
                for k in range(3):
                    i, j = t[k], t[(k + 1) % 3]
                    poly.append(i)
                    if crosses(i, j):
                        poly.append(cut(i, j))
                z = [k for k, i in enumerate(poly) if d[i] == 0]
                if len(z) >= 2 and (z[1] - z[0]) % len(poly) not in (1, len(poly) - 1):
                    out += [tuple(poly[z[0]:z[1] + 1]), tuple(poly[z[1]:] + poly[:z[0] + 1])]
                elif len(poly) == 4:
                    k = z[0] if poly[z[0]] not in t else next(q for q in z if poly[q] not in t)
                    p = poly[k:] + poly[:k]
                    out += [(p[0], p[1], p[2]), (p[0], p[2], p[3])]
                else:
                    out.append(tuple(poly))
        P, O, d = np.array(P), np.array(O), np.array(d)
        used = np.zeros(len(P), bool)
        used[[i for q in out for i in q]] = True
        lip = np.nonzero((d == 0) & used)[0]
        ang = np.arctan2(P[lip, 0] / M['w'], (M['y1'] - P[lip, 1]) / (M['y1'] - M['y0']))
        lip = lip[np.argsort(ang)]
        cr, cl, lip = lip[0], lip[-1], lip[1:-1]
        twin = {int(i): len(P) + k for k, i in enumerate(lip)}
        P, O = np.vstack([P, P[lip]]), np.vstack([O, O[lip]])
        d = np.concatenate([d, np.zeros(len(lip))])
        F2, low = [], set()
        for q in out:
            c = np.mean(P[list(q)], 0)
            if c[1] < M['y1'] + cell and np.mean(O[list(q), 0]) < 0 and float(s._r(c[0], c[1])) < 1:
                q = tuple(twin.get(int(i), int(i)) for i in q)
                low.update(q)
            F2.append(q)
        low -= {int(cr), int(cl)}
        low = {i for i in low if d[i] >= 0}
        loops = ([int(cr), *map(int, lip), int(cl)], [int(cr), *(twin[int(i)] for i in lip), int(cl)])
        return P, O, F2, loops, low

    def _maw(s, g, loops, paint, up, down, throat, inset):
        """The lining: a palate and a floor that run from the lips to the throat, and two rolls of gum in which the teeth sit."""
        M = s.mouth
        L = M['y1'] - M['y0']
        zc = float(s.hull.row(M['y1'])[0])
        T = A(0, M['y1'] + throat * L, zc - .25 * float(s.hull.row(M['y1'])[3]))
        ks = np.array([0, .09, .2, .34, .5, .66, .82, 1])
        s.lips = []
        for which, (loop, hz) in enumerate(zip(loops, (up, -down))):
            P = g.v[loop]
            rows = []
            for k in ks:
                q = P + (T - P) * k
                q[:, 2] += hz * math.sin(math.pi * min(k * 1.08, 1)) * np.sin(np.linspace(0, math.pi, len(P))) ** .5
                q[:, 0] = P[:, 0] * (1 - k) ** .7
                rows.append(q)
            n = len(P)
            f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(ks) - 1) for j in range(n - 1)]
            c = Geo(np.vstack(rows), f, sharp=180).use('skin').surface('smooth').brush(paint).paint('#360a20')
            t = np.repeat(ks, n)
            nn = c.normals()[:, 2].sum()
            if (nn < 0) == bool(which):         # the lining looks into the mouth
                c.f = [q[::-1] for q in c.f]
            c.p0 = np.stack([np.tile(np.linspace(-1, 1, n), len(ks)), np.full(len(t), float(which)), t], 1)
            W = s.spine(c.v[:, 1])
            names = [b for b, _ in s.row_] + ['jaw' if which else 'gum']
            if which:
                jw = np.concatenate([g.w[2][loop, -1]] + [np.ones(n) * (1 - k) ** .8 for k in ks[1:]])
            else:
                jw = np.concatenate([np.zeros(n)] + [np.sin(np.linspace(0, math.pi, n)) ** .3 * (1 - smoothstep(k, .1, .9)) for k in ks[1:]])
            s._put(s.own(c, np.column_stack([W * (1 - jw)[:, None], jw]), names))
            q = rows[1].copy()
            if which:                           # the lower row sits a little further in, or its gum would come through the chin
                h = (T - q) * A(1, 1, 0)
                q += h / (np.linalg.norm(h, axis=1, keepdims=True) + 1e-9) * inset * np.sin(np.linspace(0, math.pi, n))[:, None] ** .5 + A(0, 0, inset * .45)
            s.lips.append(q)

    def _bite(s, g, which, P):
        """Gum and teeth. The upper row slides with the bone gum, but its ends stay at the corners of the mouth, just as the lining does."""
        if which:
            return s.add(g, 'jaw')
        i = np.argmin(((g.v[:, None] - P[None]) ** 2).sum(2), 1)
        w = np.sin(math.pi * i / (len(P) - 1)) ** .3 * (1 - float(smoothstep(.09, .1, .9)))
        return s._put(s.own(g, np.column_stack([w, 1 - w]), ['gum', 'head']))

    def gums(s, r=.022, inset=(.0, .0), colour=GUM, cut=.06):
        for which, P in enumerate(s.lips):
            n = len(P)
            q = P[int(n * cut):n - int(n * cut)]
            q = q[np.linspace(0, len(q) - 1, 14).round().astype(int)] + A(0, 0, (.35 if which == 0 else -.35) * r)
            rr = r * np.sin(np.linspace(.35, math.pi - .35, len(q))) ** .5
            s._bite(tube(q, rr, 8, 3, sharp=180).paint(colour).surface('smooth').brush(lambda t: t.shade(.35, t.hollow, '#7a1038').light(.2, np.maximum(t.n[:, 1] * -1, 0))), which, P)

    def teeth(s, n=(16, 14), size=(.09, .07), wide=.62, lean=.25, profile=None, span=.9, thick=.34, hook=.25, drop=(0, 0), sizes=(1., .58, .80, .58), sink=.0):
        """Rows of teeth, upper and lower; size falls towards the corners. profile(k in -1..1) -> factor."""
        profile = profile or (lambda k: 1 - .62 * abs(k) ** 1.6)
        for which, P in enumerate(s.lips):
            d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            out = None
            N = n[which]
            for i in range(N):
                k = (2 * (i + .5) / N - 1) * span
                u = (k + 1) / 2 * d[-1]
                at = lambda u: np.array([np.interp(u, d, P[:, c]) for c in range(3)])
                p, e = at(u), at(min(u + .02, d[-1])) - at(max(u - .02, 0))
                e /= np.linalg.norm(e)
                h = size[which] * profile(k) * sizes[(abs(2 * i - N + 1) // 2) % len(sizes)]          # three sizes, the same on both sides
                p = p - A(0, 0, -1 if which == 0 else 1) * sink
                w = h * wide
                out_ = np.cross(e, A(0, 0, 1))
                out_ /= np.linalg.norm(out_)
                if out_ @ (p - A(0, s.mouth['y1'], p[2])) < 0:
                    out_ = -out_
                down = A(0, 0, -1 if which == 0 else 1)
                a = np.linspace(0, 2 * math.pi, 8, endpoint=False)
                v = []
                for t, m in ((-.2, .9), (.1, 1.), (.5, .62), (.82, .26)):
                    c = p + down * h * t + out_ * h * (lean * t - hook * t * t) + out_ * drop[which]
                    v += [c + e * math.cos(q) * w / 2 * m + out_ * math.sin(q) * w / 2 * m * thick / wide * .9 for q in a]
                v.append(p + down * h + out_ * h * (lean - hook) + out_ * drop[which])
                f = [(b * 8 + j, b * 8 + (j + 1) % 8, b * 8 + 8 + (j + 1) % 8, b * 8 + 8 + j) for b in range(3) for j in range(8)]
                f += [(24 + j, 24 + (j + 1) % 8, 32) for j in range(8)]
                T = Geo(np.array(v), f, sharp=180)
                vol = sum(np.dot(T.v[q[0]] - p, np.cross(T.v[q[j]] - p, T.v[q[j + 1]] - p)) for q in T.f for j in range(1, len(q) - 1))
                if vol < 0:
                    T.f = [q[::-1] for q in T.f]
                T.p0 = np.column_stack([np.zeros(33), np.zeros(33), np.append(np.repeat([-.2, .1, .5, .82], 8), 1)])
                out = T if out is None else out + T
            web(out, 33, 8)
            s._bite(out.use('bone').surface('smooth').paint(IVORY).brush(ivory).tile('bone', plain=True), which, P)

    # ---------------------------------------------------------------- eyes
    def eye(s, y, v, r=.05, iris=CORAL, sink=.66, brow=12, slit=True, look=(0, -.55, .12), lid=72, pitch=-8, coat=None, bone='head', pupil=.34):
        """A dark wet eye with one ring of coral and a lid like a brow, which gives it its will. brow: how steeply the lid falls to the front."""
        P, n = s.hull.at(y, v)
        c = P - n * r * (sink * 2 - 1)
        f = n + A(*look) * .55
        f /= np.linalg.norm(f)
        e = ball(r, 20, 12).aim(c, (0, 0, 1), f).use('gem').surface('smooth').paint(INK)

        def ink(t):
            q = np.hypot(t.x, t.z) / r
            on = t.y < 0
            t.paint('#04102a')
            t.paint(t.ramp(q, [(.2, '#ffd08a'), (.42, iris), (.66, '#a02c1c')]), t.soft((.66 - q) * r) * on)
            t.paint('#02060f', t.soft((pupil - np.hypot(t.x / (.42 if slit else 1), t.z * (.8 if slit else 1)) / r) * r) * on)
            t.paint('#fff6ea', t.soft((.15 - np.hypot(t.x / r + .26, t.z / r - .34)) * r) * on)
        s.add(e.brush(ink), bone, mirror=True)
        if lid is None:
            return c, f
        R, lo = r * 1.13, math.radians(lid)
        q = np.linspace(0, lo, 9)
        prof = [(R * math.sin(k), R * math.cos(k)) for k in q]
        prof += [(R * 1.02 * math.sin(lo + .10) , R * 1.02 * math.cos(lo + .10)), (r * .99 * math.sin(lo + .12), r * .99 * math.cos(lo + .12))]
        prof += [(r * .97 * math.sin(k), r * .97 * math.cos(k)) for k in q[::-2]]
        prof[0], prof[-1] = (0, R), (0, r * .97)
        g = lathe(prof, 26, 1, sharp=180).rot(0, brow, 0).rot(pitch, 0, 0).aim(c, (0, 0, 1), f)
        vv = np.full(len(g.v), v + .2)
        g.p0 = np.column_stack([vv, g.v[:, 1], g.v[:, 0]])
        g.use('skin').surface('smooth').paint(BLUE).brush(coat or eyelid)
        s.add(g, bone, mirror=True)
        return c, f

    def slit(s, y, v, long=.16, high=.36, tilt=20, colour='#f04a14', heart='#ffb043', sink=.25, bone='head', turn=.35):
        """An eye that burns: a long almond of one light, falling towards the snout, no white, no pupil. It lies under the brow of the helm."""
        P, n = s.hull.at(y, v)
        f = n + A(0, -turn, .10)
        f /= np.linalg.norm(f)
        g = ball((long / 2, long * .20, long * high / 2), 22, 10)
        x = g.v[:, 0] / (long / 2)
        g.v[:, 2] *= np.clip(1 - np.abs(x) ** 2.2, .02, 1) ** .55
        g.v[:, 2] += np.where(g.v[:, 2] > 0, -.55 * np.maximum(g.v[:, 2], 0), 0)            # the lid is a straight cut
        g.rot(0, tilt, 0).aim(P - n * long * .20 * sink, (0, 0, 1), f)

        def burn(t):
            q = np.hypot(t.x / (long * .5), t.z / (long * high * .5))
            t.paint(t.ramp(q, [(.0, heart), (.45, colour), (.8, '#a81c08'), (1, '#3c0604')]))
        s.add(g.use(f'glow:{colour}').surface('smooth').paint(colour).brush(burn), bone, mirror=True)
        return P, f

    def gem(s, y, size=.12, out=.05, bone='head', colour='#ff5a30'):
        """The one gem of the armour, set in gold on the keel: a long drop, cut in facets, lit from inside."""
        P = s.hull.pos(y, math.pi / 2)
        Q = s.hull.pos(y + .05, math.pi / 2)
        d = (Q - P) / np.linalg.norm(Q - P)
        n = np.cross(d, A(1, 0, 0))
        n = n if n[2] > 0 else -n
        F = lambda k, h: lathe([(0, -.4 * h), (k * .62, -.2 * h), (k * .62, .25 * h), (k * .36, h), (0, h)], 6, 1, sharp=20)
        c = P + n * out
        s.add(F(size * 1.45, size * .32).scale(1, 1.75, 1).aim(c, n, -d).use('metal').surface('smooth').paint(GOLD).brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-.4, '#7e5220'), (.3, '#c08a34'), (1, '#f4cf7c')]))), bone)
        s.add(F(size, size * .55).scale(1, 1.75, 1).aim(c, n, -d).use(f'glow:{colour}').surface('smooth').paint(colour).brush(lambda t: t.paint(t.ramp(t.z / size, [(0, '#6a0c06'), (.4, '#d83a12'), (.56, '#ff8a30')]))), bone)

    def rails(s, r=(.05, .034), cut=.03, colour='#16294f', trim=GOLD, lift=(.0, .0), out=.0):
        """The hard edges of the jaws, out of which the teeth grow: horn, not gum, with the trim line of the armour."""
        for which, P in enumerate(s.lips):
            n = len(P)
            q = P[int(n * cut):n - int(n * cut)]
            q = q[np.linspace(0, len(q) - 1, 18).round().astype(int)].copy()
            c = q - A(0, s.mouth['y1'], 0)
            c[:, 2] = 0
            q += c / (np.linalg.norm(c, axis=1, keepdims=True) + 1e-9) * out + A(0, 0, (1 if which == 0 else -1) * r[1] * .35 + lift[which])
            k = np.sin(np.linspace(.30, math.pi - .30, len(q))) ** .45
            g = tube(q, np.stack([r[0] * k, r[1] * k], 1), 12, 3, sharp=180)

            def horn(t, sgn=1 if which == 0 else -1):
                t.paint(t.ramp(t.n[:, 2], [(-1, '#0b1734'), (.2, colour), (1, '#34548c')]))
                t.paint(trim, t.band(t.y * sgn, .25 * r[1], .30 * r[1], .003) * (np.abs(t.x) > .3 * r[0]))
            s._bite(g.use('bone').surface('smooth').paint(colour).brush(horn), which, P)

    def armour(s, y0, y1, half, c=90, H=.05, crest=0., horn=0., sweep=0., flare=.0, brow=None, rows=26, cols=41, paint=None, mirror=False, mat='metal', at=.72, thin=.022, ends=(1, 1), bone=None):
        """A plate that has grown out of the body and follows it. It runs from y0 to y1 along the ridge (c=90) or along another line round the body (c in degrees, 0 the left side);
        half: how far it reaches down on both sides in degrees, [(0..1 along the plate, degrees), ...]. H: how far it stands out; crest: a keel along its middle; horn: its hind corners
        run out into points this long, at `at` of the way down; sweep: the lower edges lie further back; flare: the hind edge stands off; brow=(y, strength, width): a hard overhang."""
        u, w = np.meshgrid(np.linspace(0, 1, rows), np.linspace(-1, 1, cols), indexing='ij')
        hu = np.radians(pchip([q[0] for q in half], [q[1] for q in half], u))
        aw = np.abs(w)
        spike = np.exp(-((aw - at) / .16) ** 2) * smoothstep(u, .55, 1.0) ** 1.6
        y = y0 + (y1 - y0) * u + sweep * aw ** 1.6 * smoothstep(u, 0, .4)
        a = math.radians(c) - w * hu
        a_ = np.clip(a, -math.pi / 2, 1.5 * math.pi)
        yy = np.clip(y, s.hull.y0 + 1e-3, s.hull.y1)
        P = s.hull.pos(yy, a_)
        e = 1e-3
        n = np.cross(s.hull.pos(yy, a_ + e) - s.hull.pos(yy, a_ - e), s.hull.pos(np.minimum(yy + e, s.hull.y1), a_) - s.hull.pos(np.maximum(yy - e, s.hull.y0), a_))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        ax = np.stack([0 * yy, yy, s.hull.row(yy)[0]], -1)
        n = np.where(((n * (P - ax)).sum(-1) < 0)[..., None], -n, n)
        du = np.minimum(u / max(ends[0], 1e-3), (1 - u) / max(ends[1], 1e-3)) * abs(y1 - y0)
        dw = (1 - aw) * hu * np.linalg.norm(P - ax, axis=-1)
        edge = np.minimum(du, dw)
        rim = np.sqrt(np.clip(1 - (1 - np.clip(edge / (H * 1.3), 0, 1)) ** 2, 0, 1))
        off = -.012 + (H + .012) * rim + crest * np.exp(-(w * hu / .16) ** 2) * np.sin(math.pi * np.clip(u * .92 + .04, 0, 1)) ** .6 + flare * smoothstep(u, .55, 1) ** 2 + horn * .30 * spike
        if brow:
            by, bs, bw = brow
            off = off + bs * np.exp(-((y - by) / bw) ** 2) * np.exp(-((1 - aw) / .22) ** 2) * rim
        V = P + n * off[..., None] + np.stack([0 * u, horn * spike, 0 * u], -1)
        I = V - n * np.minimum(thin + .0 * u, np.maximum(off + .012, .004))[..., None]
        R, C = rows, cols
        idx = lambda i, j, k=0: k * R * C + i * C + j
        F = [(idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)) for i in range(R - 1) for j in range(C - 1)]
        F += [(idx(i, j, 1), idx(i + 1, j, 1), idx(i + 1, j + 1, 1), idx(i, j + 1, 1)) for i in range(R - 1) for j in range(C - 1)]
        for i in range(R - 1):
            F += [(idx(i, 0), idx(i + 1, 0), idx(i + 1, 0, 1), idx(i, 0, 1)), (idx(i, C - 1), idx(i, C - 1, 1), idx(i + 1, C - 1, 1), idx(i + 1, C - 1))]
        for j in range(C - 1):
            F += [(idx(0, j), idx(0, j, 1), idx(0, j + 1, 1), idx(0, j + 1)), (idx(R - 1, j), idx(R - 1, j + 1), idx(R - 1, j + 1, 1), idx(R - 1, j, 1))]
        g = Geo(np.vstack([V.reshape(-1, 3), I.reshape(-1, 3)]), F, sharp=180)
        fc = [F[q] for q in range((R - 1) * (C - 1))]
        k = fc[len(fc) // 2 + C // 3]
        nn = np.cross(g.v[k[1]] - g.v[k[0]], g.v[k[2]] - g.v[k[0]])
        if nn @ n.reshape(-1, 3)[k[0]] < 0:
            g.f = [q[::-1] for q in g.f]
        rimd = np.minimum(du + horn * spike * 0, dw)
        g.p0 = np.vstack([np.stack([w, u, rimd], -1).reshape(-1, 3), np.stack([w, u, rimd * 0 - .05], -1).reshape(-1, 3)])
        g.use(mat).surface('smooth').paint('#22386a').brush(paint or plating())
        if bone:
            return s.add(g, bone, mirror=mirror)
        W = s.spine(np.concatenate([yy.reshape(-1)] * 2))
        return s._put(s.own(g, W), mirror)

    # ---------------------------------------------------------------- fins
    def fin(s, name, le, te, thick=.05, paint=None, bones=None, flare=2.2, mirror=False, chord=11, res=5, spread=None, both_ends=False, hold=.22, mat='skin', dome=0., rigid_root=None):
        """A fin between its front edge and its back edge (points from the root to the tip; both_ends: from tip to tip, thick in the middle).
        It is moulded like a wing: round in front, thin behind, wider where it grows out of the body. bones: its own bones, root to tip."""
        a, b = spline(le, res), spline(te, res)
        n, k = len(a), chord
        t = np.linspace(0, 1, n)
        L_ = max(np.linalg.norm(np.diff((a + b) / 2, axis=0), axis=1).sum(), 1e-6)
        def close(a, b, end):       # a round tip: a few more sections, each shorter than the last
            i, j = (-1, -2) if end else (0, 1)
            w, d = b[i] - a[i], (a[i] + b[i] - a[j] - b[j]) / 2
            e = np.linalg.norm(d) + 1e-9
            fast = (np.linalg.norm(b[j] - a[j]) - np.linalg.norm(w)) / e          # a fin that closes quickly needs only a short cap
            d = d / e * np.linalg.norm(w) * .55 * np.clip(1 - .55 * fast, .25, 1)
            q = [(a[i] + d * h + w * .5 * (1 - math.sqrt(1 - h * h)) * .9, b[i] + d * h - w * .5 * (1 - math.sqrt(1 - h * h)) * 1.1) for h in (.45, .75, .93, .995)]
            return np.array([x for x, _ in q]), np.array([y for _, y in q])
        ea, eb = close(a, b, True)
        a, b = np.vstack([a, ea]), np.vstack([b, eb])
        if both_ends:
            ea, eb = close(a, b, False)
            a, b = np.vstack([ea[::-1], a]), np.vstack([eb[::-1], b])
        t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((a + b) / 2, axis=0), axis=1))])
        t, n = t / t[-1], len(a)
        root_ = int(np.argmin(np.abs(t - (spread or .5))))
        c = (1 - np.cos(np.linspace(0, math.pi, k))) / 2 * .9 + np.linspace(0, 1, k) * .1
        prof = 2.6 * np.sqrt(c) * (1 - c) ** .9 + .10 * c + .02
        prof[0] = 0
        spanv = np.gradient((a + b) / 2, axis=0)
        ch = b - a
        N = np.cross(spanv, ch)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        for i in range(1, n):       # the same side all along, also when the fin is twisted
            if N[i] @ N[i - 1] < 0:
                N[i] = -N[i]
        for _ in range(3):
            N[1:-1] = (N[:-2] + 2 * N[1:-1] + N[2:]) / 4
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        long = np.linalg.norm(ch, axis=1)
        if both_ends:
            th = thick * (.16 + .84 * np.exp(-((t - (spread or .5)) / .16) ** 2))
        else:
            th = thick * ((1 - t) * .8 + .2) * (1 + (flare - 1) * np.exp(-(t / .11) ** 2))
        th = np.minimum(th, long * .42) / 2
        th[-1] *= .35
        if both_ends:
            th[0] *= .35
        rows, own = [], []
        for i in range(n):
            up = a[i] + np.outer(c, ch[i]) + np.outer(prof * th[i] + dome * long[i] * np.sin(math.pi * c), N[i])
            dn = a[i] + np.outer(c, ch[i]) - np.outer(prof * th[i] - dome * long[i] * np.sin(math.pi * c), N[i])
            rows.append(np.vstack([up, dn[-1:0:-1]]))
            own.append(np.column_stack([np.concatenate([c, c[-1:0:-1]]), np.full(2 * k - 1, t[i]), np.concatenate([np.ones(k), -np.ones(k - 1)])]))
        m = 2 * k - 1
        V, O = np.vstack(rows), np.vstack(own)
        F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
        for i, rev in ((0, True), (n - 1, False)):
            q = [(i * m + j, i * m + j + 1, i * m + m - j - 1, i * m + (m - j) % m) for j in range(k - 1)]
            q = [tuple(dict.fromkeys(x)) for x in q]
            F += [x[::-1] if rev else x for x in q if len(x) > 2]
        g = Geo(V, F, sharp=180)
        vol = sum(np.dot(V[q[0]] - V[0], np.cross(V[q[j]] - V[0], V[q[j + 1]] - V[0])) for q in F for j in range(1, len(q) - 1))
        if vol < 0:
            g.f = [q[::-1] for q in F]
        g.p0 = O
        g.use(mat).surface('smooth').paint(BLUE).brush(paint or finish_fin())
        W, names = s.spine(np.clip(V[:, 1], *sorted((a[0][1], b[0][1]))) if not both_ends else np.full(len(V), s.J[-1])), [q for q, _ in s.row_]
        if bones:
            if both_ends:
                up_, lo_ = bones
                e = O[:, 1] - (spread or .5)
                w = np.column_stack([smoothstep(e, .03, .28), smoothstep(-e, .03, .28)])
            else:
                own_ = smoothstep(O[:, 1], .04, hold)
                if len(bones) == 1:
                    w = own_[:, None]
                else:
                    q = O[:, 1] * len(bones) - .5
                    w = np.stack([np.clip(1 - np.abs(q - i), 0, 1) for i in range(len(bones))], 1)
                    w[:, 0] = np.where(q < 0, 1, w[:, 0])
                    w[:, -1] = np.where(q > len(bones) - 1, 1, w[:, -1])
                    w *= own_[:, None]
            W = np.column_stack([W * (1 - w.sum(1))[:, None], w])
            names = names + list(bones)
        return s._put(s.own(g, W, names), mirror)

    def finbones(s, name, pts, parent, side='.L'):
        """Bones of a fin along points; with side '.L' the twin is made too."""
        out = s.chain(name, pts, parent, side)
        if side:
            f = A(-1, 1, 1)
            for i, b in enumerate(out):
                h, t, p = s.bones[b]
                s.bones[b[:-2] + '.R'] = (h * f, t * f, p[:-2] + '.R' if i else p)
        return out

    def bent(s, *pts):
        return [A(*p) for p in pts]

    # ---------------------------------------------------------------- motion
    def swim(s, name, L, tracks=None, cycles=1, amp=1., gain=None, extra=(), scull=5., bob=.03, step=2, rear=None, **kw):
        """A clip in which the whole body swims: a wave runs from the skull to the tail and grows on its way. tracks: {bone: dict(rot=[(frame, (x, y, z)), ...], loc=, scale=)}
        on top of it. amp: strength of the wave in the idle; gain: [(frame, factor)] over the clip (1 at both ends, so that all clips join).
        At rest every shark stands in the air with its breast towards the rival (style rear: degrees); rear: [(frame, share)] when it lies down for the strike."""
        T, keys = tracks or {}, {}
        s_, n = s.style, len(s.tail)
        fr = sorted(set(range(0, L + 1, step)) | {L} | set(extra))

        def tr(k, f):
            fs = [q[0] for q in k]
            return tuple(float(pchip(fs, [np.atleast_1d(q[1])[c] for q in k], f)) for c in range(len(np.atleast_1d(k[0][1]))))
        R_ = s_.get('rear', 15)
        if rear is None:
            H = kw.get('hit')
            rear = [(0, 1), (H * .45, .75), (H - 4, .35), (H, 0), (H + 9, .1), (L * .86, .95), (L, 1)] if H else [(0, 0), (L * .5, 0), (L * .9, 1), (L, 1)] if name == 'summon' else [(0, 1), (12, .55), (L - 14, .55), (L, 1)] if name == 'defend' else [(0, 1), (L, 1)]
        for f in fr:
            g = tr(gain, f)[0] if gain else 1.
            share = tr(rear, f)[0]
            up, turn = share * R_, s_['curve'] * (.35 + .65 * share)       # it rests in a tight turn, like a swimmer at the wall, and straightens for the strike
            ph = 2 * math.pi * cycles * f / L
            P = {}
            wave = lambda lag, a, still=0.: a * g * amp * math.sin(ph - lag) + still
            P['head'] = [A(0, 0, wave(-1.3, s_['yaw'], -turn * .5)), A(0, 0, 0), None]
            P['neck'] = [A(0, 0, wave(-.9, s_['yaw'] * .7, -turn * .35)), A(0, 0, 0), None]
            P['chest'] = [A(0, 0, wave(-.4, s_['yaw'] * .4, -turn * .15)), A(0, 0, 0), None]
            P['body'] = [A(1.5 * math.sin(ph + .6), 2.5 * math.sin(ph + .3), 0) * g, A(.02 * math.sin(ph) * amp, 0, bob * math.sin(ph + 1)), None]
            for i, b in enumerate(s.tail):
                k = (i + 1) / n
                P[b] = [A(s_.get('droop', 0) * k, 0, wave(.5 + i * s_.get('lag', .62), s_['tail'] * (.35 + .65 * k), turn * (1 - .25 * k) * (1 if i < n - 1 else .3))), A(0, 0, 0), None]
            for side, q in (('.L', 1), ('.R', -1)):
                for b, a in s_.get('fins', {}).items():
                    if b + side in s.bones:
                        P[b + side] = [A(0, q * scull * a * math.sin(ph + .8 * q) - q * (12 * share if b == 'pec1' else 0), 0), A(0, 0, 0), None]
            for b, lag, a in s_.get('soft', ()):
                P[b] = [A(0, 0, wave(lag, a)) + (P[b][0] if b in P else 0), A(0, 0, 0), None]
            for i, b in enumerate(s.fore):
                P[b] = [A(0, 0, wave(-1.6 - .4 * i, s_['yaw'] * .6)), A(0, 0, 0), None]
            for b, k in (('body', -.62), ('chest', -.20), ('neck', -.10), ('head', -.08)):
                P[b][0] = P[b][0] + A(k * up, 0, 0)
            P['body'][1] = P['body'][1] + A(0, .05, s_.get('lift', .15)) * share
            P['body'][0] = P['body'][0] + A(0, 0, turn * .85)
            for b, r in s_.get('lay', {}).items():
                P[b] = [A(*r) * share + (P[b][0] if b in P else 0), A(0, 0, 0), None]
            for i, b in enumerate(s.tail):          # the tail comes back to the level and swings up at its end
                P[b][0] = P[b][0] + A(up * s_.get('level', .95) / n * (1.5 - i / n), 0, 0)
            P['jaw'] = [A(s_.get('gape', 12) + 2.5 * math.sin(ph) * g, 0, 0), A(0, 0, 0), None]
            for b, k in T.items():
                e = P.setdefault(b, [A(0, 0, 0), A(0, 0, 0), None])
                if 'rot' in k:
                    e[0] = e[0] + A(*tr(k['rot'], f))
                if 'loc' in k:
                    e[1] = e[1] + A(*tr(k['loc'], f))
                if 'scale' in k:
                    q = tr(k['scale'], f)
                    e[2] = max(q[0], 1e-6) if len(q) == 1 else tuple(max(x, 1e-6) for x in q)
            keys[f] = {}
            for b, (r, l, c) in P.items():
                if b not in s.bones:
                    continue
                keys[f][b] = dict(rot=tuple(r + A(*s_.get('hold', {}).get(b, (0, 0, 0)))), loc=tuple(l), **({} if c is None else dict(scale=c)))
        s.clip(name, L, keys, **kw)

    def done(s, fill=.93, loose=('pilot',), water=True, **card):
        """Final step. The card is framed by itself: the shark in this pose fills `fill` of the picture. loose: bones whose parts may leave it. water=False: without effects."""
        import forge
        plain = forge._card

        def framed(m, body, fx, path, clip, frame, yaw, pitch, fov=32, **kw):
            m.pose(clip, frame)
            e = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            co = np.empty(len(e.data.vertices) * 3)
            e.data.vertices.foreach_get('co', co)
            co = co.reshape(-1, 3)
            cen, rad = (co.min(0) + co.max(0)) / 2, np.linalg.norm(co.max(0) - co.min(0)) / 2
            out = {g.index for g in body.vertex_groups if g.name.startswith(tuple(loose))} if loose else set()
            co = co[[not any(g.group in out for g in v.groups) for v in body.data.vertices]] - cen
            y, p, h = math.radians(yaw), math.radians(pitch), math.radians(fov) / 2
            d = A(math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))
            r = A(math.cos(y), math.sin(y), 0)
            u = np.cross(d, r)
            lo, hi = .3, 4.
            for _ in range(30):
                z = (lo + hi) / 2
                k = 1 / np.maximum(rad / math.sin(h) / z * .92 - co @ d, .05) / (2 * math.tan(h))
                a, b = co @ r * k, co @ u * k
                lo, hi = (z, hi) if max(np.ptp(a), np.ptp(b)) < fill else (lo, z)
            import battle
            shine = battle.lit

            def matt(q):        # shark skin is matt: no varnish, and the light from behind is the blue of water, not the coral of the accent
                shine(q)
                if q.name.partition(':')[0].partition('|')[0] == 'skin':
                    for n in q.node_tree.nodes:
                        if n.type == 'BSDF_PRINCIPLED':
                            n.inputs['Roughness'].default_value, n.inputs['Coat Weight'].default_value = .74, .03
            battle.lit = matt
            accent, m.info['accent'] = m.info['accent'], '#1f5fb8'
            if fx and not water:
                fx.hide_render, fx = True, None
            plain(m, body, fx, path, clip, frame, yaw, pitch, z, ((a.min() + a.max()) / 2, (b.min() + b.max()) / 2), fov, **kw)
            battle.lit, m.info['accent'] = shine, accent
        forge._card = framed
        s.finish(ao=.42, ao_tint='#0c2f78', ao_dist=.35, soft=1, card=card)


# ==================================================================== painters
def plating(top='#294a82', main='#14264d', deep='#070f25', trim=GOLD, line=.030, at=None, keel=True, mark=None, inlay=None, glow=None):
    """Old ship's armour grown into the skin: a dark core, one narrow bright band a third of the way in, a trim of worn gold along every edge and a second, thin line inside it."""
    def fn(t):
        w, u, d = t.x, t.y, t.z
        n = t.noise(.22, 7, 2, on='w', stretch=(1, 2, 1))
        t.paint(t.ramp(t.n[:, 2] + n * .10, [(-.4, deep), (.25, main), (.9, top), (1, '#36609c')]))
        t.shade(.35, smoothstep(np.abs(w), .55, 1), deep)
        if keel:        # facets: a sharp keel, and two long hollows on each side of it that run back like the lines of a hull
            for c, k in ((.30, .6), (.58, .8)):
                x = np.abs(w) - c * (.55 + .45 * u)
                t.shade(.65, np.exp(-(np.maximum(x, 0) / .10) ** 2) * (x > 0) * smoothstep(u, .04, .2), deep).light(.34 * k, np.exp(-((x + .022) / .020) ** 2) * smoothstep(u, .04, .2), '#9cc4f4')
                t.raise_(.012, smoothstep(-x, 0, .02))
            t.light(.30, np.exp(-(w / .020) ** 2), '#bcd8fa')
        if inlay:
            inlay(t)
        a_ = at if at is not None else line * 2.2
        t.shade(.7, np.exp(-((d - a_ - line * .95) / (line * .30)) ** 2), '#050c20').paint(deep, t.soft(a_ - line * .5 - d, .004))
        e = t.band(d, a_, line, .003)
        t.paint(t.ramp(t.n[:, 2] + n * .2, [(-.5, '#6e4418'), (.3, '#c08a34'), (1, '#f4cf7c')]), e).raise_(.006, e)
        t.paint('#b98a3c', t.band(d, a_ + line * 1.5, line * .30, .003) * .8)
        if mark:
            sign(t, colour='#f2c868', **mark)
        t.shade(.55, t.hollow, '#050c20')
    return fn


def rings(t, every=.17, low=-.30, y0=-9., y1=9.):
    """The belly in broad rings, like the plates under a sea serpent."""
    v = smoothstep(-t.x, -low - .04, -low + .10) * smoothstep(t.y, y0, y0 + .2) * smoothstep(-t.y, -y1, -y1 + .3)
    k = ((t.y + .10 * (1 + t.x) ** 2) / every) % 1
    t.shade(.42, smoothstep(k, .72, 1.0) * v, '#4a6c9c').light(.35, np.exp(-((k - .12) / .09) ** 2) * v, '#ffffff').raise_(.008, smoothstep(k, 0, .15) * (1 - smoothstep(k, .85, 1)) * v)


def eyelid(t):
    t.paint(t.ramp(t.n[:, 2], [(-.2, PAL['deep']), (.35, PAL['main']), (1, PAL['main'])])).shade(.3, t.hollow, INK)


def maw(t):
    """Inside of the mouth: deep wine at the back, coral at the lips, soft ribs across the palate."""
    t.paint(t.ramp(t.z, [(0, '#3a1228'), (.12, '#5e1730'), (.40, '#360a20'), (1, '#0c0210')]))
    t.shade(.4, t.stripes(t.z, .13, .35, soft=.012) * (t.y < .5) * smoothstep(.75 - t.z, 0, .2), '#3a0420')
    t.light(.10, t.soft(.33 - np.abs(t.x), .1) * (t.y > .5) * t.band(t.z, .34, .4, .1), '#c24a5a')


def ivory(t):
    t.paint(t.ramp(t.z, [(-.2, '#d9a98a'), (.15, '#f3e2bf'), (.5, '#fffaf0'), (1, '#ffffff')]))


def web(g, n, k):
    """Joins a row of teeth (n points each, the first k their root) into one piece, by a thin strip that lies hidden in the gum."""
    for i in range(len(g.v) // n - 1):
        a, b = g.v[i * n:i * n + k], g.v[(i + 1) * n:(i + 1) * n + k]
        d = b.mean(0) - a.mean(0)
        p, q = int(np.argmax(a @ d)), int(np.argmin(b @ d))
        g.f.append((i * n + p, i * n + (p + 1) % k, (i + 1) * n + q, (i + 1) * n + (q + 1) % k))
    return g


def gills(t, y, step=.075, n=5, low=-.42, high=.38, width=.02, curve=.10, lean=.05, glow=CORAL):
    """The gill slits: a cut with a coral lining and a lip that catches the light. All members carry five of them before the fin on the breast."""
    mid, half = (low + high) / 2, (high - low) / 2
    for i in range(n):
        k = 1 - .10 * abs(i - 1.5)
        q = (t.x - mid) / (half * k)
        c = y + i * step + curve * q * q * half + lean * q
        w = np.sqrt(np.clip(1 - q * q, 0, 1))
        d = t.y - c
        lip = np.exp(-((d + width * 1.3) / (width * 1.1)) ** 2) * w
        cut = t.soft(width * .55 * w - np.abs(d)) * (w > .05)
        t.light(.32, lip, '#bfe0ff').raise_(.012, lip)
        t.shade(.35, np.exp(-(np.maximum(d, 0) / (width * 2.2)) ** 2) * (d > 0) * w, INK)
        t.paint('#3a0a22', cut).raise_(-.014, cut)
        t.paint(glow, t.soft(width * .30 * w - np.abs(d - width * .33)) * (w > .15))


CREST = [(-.36, -.05), (-.18, .13), (.02, .18), (.17, .06), (.09, -.07), (.0, -.03)]


def sign(t, at, size=.3, colour='#f4fbff', view='top', mask=1., turn=180, on='w'):
    """The sign of the family, painted on the back before the great fin: a ring of tide, open in front, and in it a wave that curls over a coral drop."""
    a = np.radians(np.linspace(118, 422, 26))
    R = lambda p: (np.asarray(p, float) * size @ np.array([[math.cos(math.radians(turn)), math.sin(math.radians(turn))], [-math.sin(math.radians(turn)), math.cos(math.radians(turn))]])) + at
    ring_ = t.line(R(np.stack([np.cos(a), np.sin(a)], 1) * .5), size * .075, view, on, res=1, taper=.55)
    wave = t.line(R(CREST), size * .085, view, on, taper=.75)
    under = t.line(R([(-.32, -.22), (-.1, -.14), (.1, -.24), (.32, -.16)]), size * .06, view, on, taper=.8)
    m = np.clip(np.maximum(np.maximum(ring_, wave), under), 0, 1) * mask
    t.shade(.45, t.shape(R(np.stack([np.cos(a), np.sin(a)], 1) * .56), view, on, soft=size * .1) * mask, DEEP)
    t.paint(colour, m).raise_(.005, m)
    x, y, seen = t._flat(view, on)
    c = R([(.0, .06)])[0]
    drop = t.soft(size * .05 - np.hypot(x - c[0], y - c[1])) * seen * mask
    t.paint(CORAL, t.soft(size * .055 - np.hypot(x - R([(.27, .2)])[0][0], y - R([(.27, .2)])[0][1])) * seen * mask)
    return drop


def coat(line=-.12, wobble=.05, every=.3, top=None, main=None, low=None, belly=MILK, hem='#0f3a86', soft=.03, pattern=None, gill=None, mark=None, seam=None,
         after=None, seed=0, ridge=.16, eyes=None, nose=None, cape=None, water=.42):
    """The countershaded coat. line: height of the water line (number or function of y); pattern(t, back) paints the species on the blue; gill, mark: arguments of
    gills() and sign(); seam: (y0, y1, v) the line of the side; eyes: (x, y, z, r) of the left eye, for the shade around it;
    nose: (y, v, length) of the nostrils;
    cape: (v, waves a metre, depth) the darker cape along the ridge, with an even scalloped hem; water: size of the light net on the back, 0 leaves it out."""
    top, main, low = top or PAL['deep'], main or PAL['main'], low or PAL['sky']

    def fn(t):
        v, y = t.x, t.y
        at = line(y) if callable(line) else line
        d = v - at + t.noise(every, 11 + seed, 2, on='w') * wobble
        back = smoothstep(d, -soft, soft).astype(np.float32)
        t.paint(t.ramp(v, [(-1, '#d3e3ea'), (-.55, belly), (0, '#fbfdfc')]))
        t.shade(.35, t.hollow * (1 - back), '#5f8fc4')
        t.paint(t.ramp(d, [(0, low), (.28, main), (.62, main), (1.02, top)]), back)
        t.shade(.55, t.hollow * back, '#0a2a78')
        # the skin of a shark is matt: broad strokes of tone drawn out along the body, clouds where the blue meets the white, water light on the back
        g = t.noise(.16, 21, 2, on='w', stretch=(1, 3.2, 1))
        t.shade(.17, np.clip(g, 0, 1) * back, top).light(.11, np.clip(-g, 0, 1) * back, low)
        c = np.exp(-((d - .16) / .13) ** 2) * smoothstep(t.noise(.15, 33, 2, on='w'), .05, .55)
        t.light(.34, c * back, '#a9cdf0')
        t.shade(.22, smoothstep(t.noise(.17, 41, 2, on='w'), .25, .7) * (1 - back) * smoothstep(d, -.42, -.05), '#6d9bd0')
        _, rim, _ = t.cells(water, 57, on=(t.wx + t.noise(.4, 58, 1, on='w') * .05, y, y * 0), jitter=.9, stretch=(1, 1.35, 1)) if water else (0, np.ones(len(y)), 0)
        t.light(.20, (1 - smoothstep(rim, .03, .20)) * back * smoothstep(v, .15, .6), '#bfe6ff')
        if cape:
            cv, n, a = cape
            e = v - cv - a * np.abs(np.sin(math.pi * n * y))
            k = smoothstep(e, -.012, .012) * back
            t.shade(.42, k, '#0a2f86').light(.30, np.exp(-((e + .035) / .022) ** 2) * back, '#a8d4ff').raise_(.004, k)
        if pattern:
            pattern(t, back)
        t.shade(.5, np.exp(-((d - .02) / .035) ** 2) * back, hem)               # the hem of the blue, one clean darker edge
        t.light(.55, np.exp(-((d + .035) / .03) ** 2) * (1 - back), '#ffffff')
        t.light(.20, np.exp(-((v - .55) / ridge) ** 2) * back, '#a8d4ff')       # light on the shoulder
        if seam:
            a, b, h = seam
            m = t.band(v, h, .035, .008) * smoothstep(y, a, a + .15) * smoothstep(-y, -b, -b + .3)
            t.light(.4, m, '#cfe8ff').raise_(.004, m)
        if eyes:
            ex, ey, ez, er = eyes
            q = np.sqrt((np.abs(t.wx) - ex) ** 2 + (t.wy - ey) ** 2 + (t.wz - ez) ** 2) / er
            t.paint('#050a1a', np.exp(-(np.maximum(q - 1, 0) / .42) ** 2) * .95)            # a deep dark socket
        if nose:
            ny, nv, nl = nose
            u, w = (t.y - ny) / nl, t.x - nv
            q = t.soft(nl * .20 * np.sqrt(np.clip(1 - u * u, 0, 1)) - np.abs(w * nl * 1.6 - nl * .35 * u * u)) * (np.abs(u) < 1)
            t.paint(INK, q).raise_(-.01, q)
        if gill:
            gills(t, **gill)
        if mark:
            sign(t, mask=(v > .2), **mark)
        if after:
            after(t, back)
    return fn


def finish_fin(top=None, dark=None, edge='#0f3a86', tip=None, tip_at=.8, under=None, hem=None, rays=.0, pale=None, pattern=None, both_ends=False):
    """A fin: dark front edge, light running out to the back edge, quiet rays. tip: colour of its end; under: colour of its lower side (pectoral fins)."""
    top, dark, sky = top or PAL['main'], dark or PAL['deep'], PAL['sky']

    def fn(t):
        c, s = t.x, t.y
        e = np.abs(s - .5) * 2 if both_ends else s
        t.paint(t.ramp(c, [(0, dark), (.22, top), (.65, top), (1, sky)]))
        g = t.noise(.16, 23, 2, on='w', stretch=(1, 2.5, 1))
        t.shade(.18, np.clip(g, 0, 1), dark).light(.12, np.clip(-g, 0, 1), sky)
        t.light(.22, np.exp(-((c - .30) / .10) ** 2) * (e < .9), '#a8d4ff')
        if rays:
            q = t.stripes(c + .12 * s, .11, .32, soft=.02) * smoothstep(c, .35, .6) * smoothstep(e, .1, .35)
            t.shade(.28, q, edge).raise_(-.003, q)
        if pattern:
            pattern(t, e)
        if tip:
            m = smoothstep(e + .10 * c, tip_at - .012, tip_at + .012)
            t.paint(tip, m).shade(.4, t.band(e + .10 * c, tip_at - .02, .03, .01), edge)
        if hem:
            t.paint(hem, smoothstep(c, .925, .94) * smoothstep(e, .06, .2))
        if under:
            low = smoothstep(-t.n[:, 2], .0, .12)
            t.paint(t.ramp(c, [(0, '#c5d9e6'), (.3, under), (1, '#ffffff')]), low)
            if tip:
                t.paint(dark, low * smoothstep(e + .10 * c, tip_at + .05, tip_at + .09))
        t.shade(.4, t.hollow, '#0a2a78')
    return fn


def edge(t, e):
    """Fins as blades: the front edge shod with worn gold, the point nearly black."""
    t.shade(.60, smoothstep(e, .55, 1.0), '#081430')
    k = t.soft(.055 * (1 - .4 * e) - t.x, .006) * smoothstep(e, .10, .16)
    t.paint(t.ramp(t.n[:, 2], [(-.4, '#7e5220'), (.3, '#c08a34'), (1, '#f4cf7c')]), k).raise_(.004, k)


# ==================================================================== water
def lamps(m, y, step, n=5, low=-.42, high=.34, curve=.10, lean=.05, r=.012, colour='#ff7a3c', lift=.004):
    """The gill slits of a boss burn: a thread of light lies in each. The same numbers as in gills()."""
    mid, half = (low + high) / 2, (high - low) / 2
    for side in (1, -1):
        out = None
        for i in range(n):
            k = 1 - .10 * abs(i - 1.5)
            pts = []
            for q in np.linspace(-.80, .80, 9):
                P, no = m.hull.at(y + i * step + curve * q * q * half + lean * q, mid + q * half * k, side)
                pts.append(P + no * lift)
            g = tube(pts, r * np.sin(np.linspace(.25, math.pi - .25, 9)), 6, 3, sharp=180).paint('#ffb070').use(f'glow:{colour}')
            out = g if out is None else out + g
        m.ride(out)


def crescent(r0, r1, a0, a1, colour='#7fd0ff', rim='#f2fbff', alpha=.85, seg=30, bend=.0):
    """A soft curved blade of water in the XZ plane: blue inside, a pale edge."""
    g = arc(r0, r1, a0, a1, seg)
    k = g.col[:, 3].copy()
    g.col[:, :3] = mix(colour, rim, smoothstep(k, .6, 1.))
    g.col[:, 3] = k * alpha
    if bend:
        g.v[:, 1] += bend * (np.hypot(g.v[:, 0], g.v[:, 2]) ** 2)
    return g


def hoop(R, w=.12, h=.05, colour='#8fd6ff', rim='#f2fbff', alpha=.8, seg=72, waves=0, amp=.0):
    """A ring of water on the ground plane: thick in the middle, fading to both sides."""
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V, C, F = [], [], []
    for k, (q, z, al) in enumerate(((-1, 0, 0), (-.35, .8, .7), (.15, 1, 1), (1, 0, 0))):
        r = R + q * w + amp * .4 * np.sin(a * waves) * (1 if waves else 0)
        V.append(np.stack([r * np.cos(a), r * np.sin(a), np.full(seg, z * h)], 1))
        C.append(np.column_stack([np.tile(mix(colour, rim, np.array(al >= 1, float)), (seg, 1)), np.full(seg, al * alpha)]))
    for i in range(3):
        F += [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for j in range(seg)]
    return Geo(np.vstack(V), F, np.vstack(C), mat='fx', sharp=180)


def surge(R=(1.25, 1.05), turn=(50, 330), top=1.5, wide=.95, claws=7, thick=.07, seg=110, rows=13, hook=.45):
    """One band of water that breaks: it leaves the ground beside the body, sweeps round behind it, climbs, and ends in a hooked crest. turn: degrees, 0 the front, 90 its left, 180 behind.
    Its upper edge runs out into claws of foam that lean the way it runs. t.x along it 0..1, t.y from the lower edge 0 to the crest 1."""
    u = np.linspace(0, 1, seg)
    a = np.radians(turn[0] + (turn[1] - turn[0]) * u)
    r0 = R[0] + (R[1] - R[0]) * u
    zb = top * u ** 1.9 - .02
    k = (u * claws * (1 + .25 * u)) % 1                              # saw teeth, steep in front, long behind: they lean forward
    claw = np.where(k < .78, (k / .78) ** 1.7, 1 - ((k - .78) / .22) ** .8) * smoothstep(u, .03, .2)
    h = wide * np.sin(math.pi * np.clip(u, 0, 1) ** .75 * .97 + .03) ** .8 * (.72 + .28 * claw) + .004
    V, O = [], []
    for side in (0, 1):
        for i in range(rows):
            q = i / (rows - 1)
            curl = q ** 2.4
            r = r0 + .16 * q * (1 - q) * 4 * h - hook * curl * h * (.55 + .45 * claw) + (1 if side else -1) * thick / 2 * (math.sin(math.pi * min(q * .92 + .06, 1)) ** .5)
            b = a + np.radians(16) * curl * claw
            V.append(np.stack([r * np.sin(b), -r * np.cos(b), np.maximum(zb + h * math.sin(q * 1.8) / math.sin(1.57), -.02)], 1))
            O.append(np.stack([u, np.full(seg, q), claw], 1))
    F = []
    for s_ in (0, 1):
        for i in range(rows - 1):
            for j in range(seg - 1):
                q = tuple((s_ * rows + i + p) * seg + j + k_ for p, k_ in ((0, 0), (0, 1), (1, 1), (1, 0)))
                F.append(q if s_ else q[::-1])
    for j in range(seg - 1):
        for i, o in ((rows - 1, 1), (0, 0)):
            q = (i * seg + j, i * seg + j + 1, (rows + i) * seg + j + 1, (rows + i) * seg + j)
            F.append(q[::-1] if o else q)
    for j in (0, seg - 1):
        for i in range(rows - 1):
            q = (i * seg + j, (i + 1) * seg + j, (rows + i + 1) * seg + j, (rows + i) * seg + j)
            F.append(q if j else q[::-1])
    g = Geo(np.vstack(V), F, sharp=180)
    c = (rows + 5) * seg + seg // 2
    if g.normals()[c] @ (g.v[c] * A(1, 1, 0)) < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.vstack(O)

    def paint(t):
        x, v, c = t.x, t.y, t.z
        t.paint(t.ramp(v * .75 + x * .35, [(0, '#0a2a66'), (.35, '#1260b4'), (.72, '#2f9fdc'), (1.05, '#a8ecf6')]))
        for k in range(3):
            t.light(.36, np.exp(-((v - (.22 + .19 * k) - .05 * np.sin(x * 26 + 2 * k)) / .024) ** 2) * smoothstep(x, .04, .15), '#cdf4ff')
        rim_ = .90 - .12 * (1 - c) - .10 * x
        foam = smoothstep(v - rim_, -.012, .012)
        t.shade(.5, np.exp(-((v - rim_ + .05) / .04) ** 2), '#0a3a7c')
        t.paint('#f4fcff', foam).raise_(.006, foam)
        t.paint('#f4fcff', smoothstep(.05 - v + .025 * np.sin(x * 60), 0, .02) * (x < .6))
        t.shade(.30, t.hollow, '#0a2a66')
    return g.use('bone').surface('smooth').paint('#2fa0dc').brush(paint)


def drops(n, spread, size=(.03, .07), seed=0, colour='#9fdcff', alpha=.9, shape=None):
    """Round drops, thrown from the origin. shape(rng) -> place, or a cone upwards."""
    r = np.random.RandomState(seed)
    out = None
    for i in range(n):
        p = shape(r) if shape else A(*(r.uniform(-1, 1, 2)), r.uniform(.1, 1)) * spread
        s_ = r.uniform(*size)
        b = ball((s_, s_, s_ * 1.25), 10, 6).move(*p).paint(colour, alpha).use('fx')
        b.col[:, :3] = mix(colour, '#f6fdff', smoothstep(b.v[:, 2] - p[2], 0, s_))
        out = b if out is None else out + b
    return out


def shell(R=1., turns=(-70, 70), rise=(-50, 62), colour='#5fb8f4', rim='#eefaff', alpha=.5, seg=28, rows=14, rings=3):
    """A wall of water before the body, part of a globe: clear in the middle, bright at the rim, with quiet rings running over it."""
    a, b = np.radians(np.linspace(*turns, seg + 1)), np.radians(np.linspace(*rise, rows + 1))
    V, C = [], []
    for q in b:
        for p in a:
            V.append((R * math.sin(p) * math.cos(q), -R * math.cos(p) * math.cos(q), R * math.sin(q)))
            u, w = (p - a[0]) / (a[-1] - a[0]) * 2 - 1, (q - b[0]) / (b[-1] - b[0]) * 2 - 1
            e = min(1, math.sqrt((abs(u) ** 2.4 + abs(w) ** 2.4)))
            k = .5 + .5 * math.cos(e * math.pi * 2 * rings)
            hem = float(np.exp(-((e - .86) / .07) ** 2))
            C.append((*mix(colour, rim, min(1, hem + .25 * k)), alpha * (.22 + .30 * k * e + .75 * hem) * float(1 - smoothstep(e, .92, 1.0))))
    n = seg + 1
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(rows) for j in range(seg)]
    return Geo(np.array(V), F, np.array(C), mat='fx', sharp=180).move(0, 0, .36 * R)       # as high as the raised breast


def rise(m, L=66, z=2.6, back=.6, cycles=2, splash=1., extra_=None):
    """The entrance shared by all: a ring of water opens on the table, the shark climbs out of it nose first, arches over and settles into its lane.
    Needs the effect bones fx_pool, fx_pool2, fx_spray."""
    m.swim('summon', L, {
        'body': dict(rot=[(0, (-62, 0, 0)), (12, (-62, 0, 0)), (30, (-34, 0, 14)), (43, (17, 0, -6)), (54, (-5, 0, 0)), (L, (0, 0, 0))],
                     loc=[(0, (0, back, -z)), (12, (0, back, -z * .94)), (30, (0, .1, z * .22)), (43, (0, -.12, .12)), (54, (0, 0, -.05)), (L, (0, 0, 0))]),
        'head': dict(rot=[(0, (6, 0, 0)), (24, (-10, 0, 0)), (34, (-16, 0, 0)), (46, (6, 0, 0)), (L, (0, 0, 0))]),
        'jaw': dict(rot=[(0, (-6, 0, 0)), (22, (0, 0, 0)), (33, (24, 0, 0)), (44, (4, 0, 0)), (L, (0, 0, 0))]),
        **{b: dict(rot=[(0, (8, 0, 0)), (26, (-9, 0, 0)), (40, (9, 0, 0)), (52, (-3, 0, 0)), (L, (0, 0, 0))]) for b in m.tail},
        **(extra_ or {}),
        'fx_pool': dict(scale=[(0, 0), (9, 1), (30, 1.05), (44, 1.25), (50, 0), (L, 0)], rot=[(0, (0, 0, 0)), (L, (0, 0, 70))]),
        'fx_pool2': dict(scale=[(0, 0), (12, 0), (24, 1), (36, 1.5), (42, 0), (L, 0)], rot=[(0, (0, 0, 0)), (L, (0, 0, -60))]),
        'fx_spray': dict(scale=[(0, 0), (13, 0), (24, splash), (33, splash * 1.3), (39, 0), (L, 0)], loc=[(0, (0, 0, 0)), (24, (0, 0, .25)), (39, (0, 0, -.1)), (L, (0, 0, 0))]),
    }, cycles=cycles, gain=[(0, 1), (16, 1.7), (44, 1.4), (L, 1)])


def guard(m, L=58, turn=30, roll=12, back=.4, R=1.3, at=(0, -.55, 1.1), curl=9, jaw=-9, rot=(-8, 0), lift=.05, **extra):
    """The defence shared by most: it turns its flank, folds round like a wall, lifts the near fin, and clear water stands before it."""
    m.bone('fx_guard', (0, at[1], at[2]), (0, at[1], at[2] + .3), 'root')
    m.add(shell(R).move(*at), 'fx_guard')
    Z, a, b = (0, 0, 0), 12, L - 15
    q = 1 if turn > 0 else -1
    hold_ = lambda v: dict(rot=[(0, Z), (a, v), (b, v), (L, Z)])
    T = {'body': dict(loc=[(0, Z), (a, (.1, back * .85, lift)), (25, (.1, back, lift)), (29, (.1, back * 1.7, lift + .03)), (37, (.1, back, lift)), (b, (.1, back * .8, lift)), (L, Z)], rot=[(0, Z), (a, (rot[0], roll, turn)), (b, (rot[0], roll, turn)), (L, Z)]),
         'head': hold_((2, 0, -turn * .52)), 'neck': hold_((0, 0, -turn * .3)), 'jaw': hold_((jaw, 0, 0)), **{t: hold_((0, 0, curl * q)) for t in m.tail[:4]},
         ('pec1.L' if q > 0 else 'pec1.R'): hold_((0, 26 * q, -26 * q)),
         'fx_guard': dict(scale=[(0, 0), (6, 0), (13, 1), (26, 1), (29, 1.1), (35, 1), (b, 1), (b + 6, 0), (L, 0)]), **extra}
    m.swim('defend', L, T, cycles=1, gain=[(0, 1), (a, .4), (b, .4), (L, 1)], guard=(12, b))


def drop(m, y, size, up=.0):
    """The one light of a boss: the coral drop in the sign on its back glows. y: middle of the sign, size as in sign()."""
    x, yy = -.27 * size, y - .20 * size
    a = math.acos(max(-1, min(1, x / float(m.hull.row(yy)[1]))))
    P = m.hull.pos(yy, a)
    n = A(P[0] * .4, 0, 1)
    g = ball((size * .075, size * .075, size * .035), 16, 8).aim(P + A(0, 0, up), n / np.linalg.norm(n), (0, -1, 0)).paint('#ff8a4a').use('glow:#ff6a3a')
    m.ride(g)


def pool(m, R=1., colour='#2f8fe0', y=.1):
    """The parts of the entrance."""
    for n, h in (('fx_pool', .25), ('fx_pool2', .25), ('fx_spray', .3)):
        m.bone(n, (0, y, .02), (0, y, h), 'root')
    m.add(hoop(R, .20 * R, .07, colour, waves=7, amp=.03 * R).move(0, y, .02), 'fx_pool')
    m.add(hoop(R * .72, .10 * R, .05, colour, waves=5, amp=.02 * R).move(0, y, .02), 'fx_pool')
    m.add(hoop(R * .95, .07 * R, .04, colour, waves=9, amp=.03 * R).move(0, y, .02), 'fx_pool2')
    m.add(drops(18, R, (.03 * R, .07 * R), 3, shape=lambda r: (lambda a, q: A(math.cos(a) * R * q, math.sin(a) * R * q, r.uniform(.15, .9) * R))(r.uniform(0, 6.28), r.uniform(.55, .95))).move(0, y, .05), 'fx_spray')
