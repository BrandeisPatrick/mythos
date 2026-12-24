"""Scarabront, Jewel Colossus: a horned beetle who walks upright in a shell cut like an emerald.

The shell halves and the shoulder shield are smooth domes with the steps of an emerald cut laid into them and gold in every
seam. All poses are solved from a few controls (hips, feet, wrists, shell, wings), so that he can turn his whole back.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

# ==== helpers (the three Garden monsters pollenna, mantissa and scarabront each carry their own copy)
import forge as _kit
from forge import _stitch

A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
sin, cos, pi = np.sin, np.cos, np.pi
UP, FRONT = A(0, 0, 1), A(0, -1, 0)
_ao0 = _kit._bake_ao
AO_KEEP = .5


def _ao_soft(ob, *a, **kw):
    """Half of the kit's crease shading: petals and shells stay clean where they overlap."""
    at = ob.data.color_attributes['Color'].data
    c0, c1 = (np.empty(len(ob.data.vertices) * 4, np.float32) for _ in range(2))
    at.foreach_get('color', c0)
    _ao0(ob, *a, **kw)
    at.foreach_get('color', c1)
    at.foreach_set('color', c0 * (1 - AO_KEEP) + c1 * AO_KEEP)


_kit._bake_ao = _ao_soft


class Fig(Monster):
    """Monster with exact weights ('map'), plain smooth surfaces everywhere, and glow that keeps its colour in the arena."""

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .72
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


def weigh(g, **w):
    """Exact weights: weigh(g, hips=array, ...). Use _L and _R for .L and .R."""
    g.w = ('map', {(k[:-2] + '.' + k[-1] if k[-2:] in ('_L', '_R') else k): np.broadcast_to(v, len(g.v)).astype(float) for k, v in w.items()}, 0)
    return g


def ramp(stops, t):
    """Colour along t through [(position, colour), ...]."""
    x, c = [q[0] for q in stops], np.array([rgb(q[1]) for q in stops])
    return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)


def frame_along(P, nrm):
    """Tangent, side and normal along a path; nrm is a rough outward direction (one, or one a point)."""
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    N = np.broadcast_to(np.asarray(nrm, float), P.shape).copy()
    N -= T * (N * T).sum(1, keepdims=True)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    return T, np.cross(T, N), N


def sweep(P, nrm, w, t, cup=0.0, sides=20, crest=0.0, close=True, sq=1.0):
    """Closed skin of flat oval rings along P: half width w, half thickness t (numbers or one a point), cup bends the edges
    towards the normal, crest raises the middle line. sq < 1 makes the oval boxier.
    g.u (-1..1 across), g.t (0..1 along) and g.top (True on the outer side) help to colour it."""
    P = np.asarray(P, float)
    n = len(P)
    w, t, cup, crest = (np.broadcast_to(np.asarray(q, float), n) for q in (w, t, cup, crest))
    T, S, N = frame_along(P, nrm)
    a = np.linspace(0, 2 * pi, sides, endpoint=False)
    ca, sa = np.sign(cos(a)) * np.abs(cos(a)) ** sq, np.sign(sin(a)) * np.abs(sin(a)) ** sq
    rows = []
    for i in range(n):
        lift = t[i] * sa + cup[i] * w[i] * (ca ** 2 - .5) + crest[i] * (1 - np.abs(ca)) ** 2 * (sa > 0)
        rows.append(P[i] + np.outer(w[i] * ca, S[i]) + np.outer(lift, N[i]))
    g = _stitch(rows, close, 180)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    tail = [0, 1] if close else []
    g.u, g.t = np.concatenate([np.tile(ca, n), np.zeros(len(tail))]), np.concatenate([np.repeat(d / d[-1], sides), tail])
    g.top = np.concatenate([np.tile(sa >= -1e-6, n), np.ones(len(tail), bool)])
    g.p0 = np.stack([g.u * w.max(), np.where(g.top, 0, .1), g.t * d[-1]], 1)
    return g


def bud(n=16, pointed=.5, base=.35, wide=.55, tip=0.02):
    """(t, width) of a petal: base width, widest at `wide`, round (pointed 0) to pointed (1) end. Rows gather at the tip."""
    t = 1 - (1 - np.linspace(0, 1, n)) ** 1.6
    a = base + (1 - base) * sin(pi / 2 * np.clip(t / wide, 0, 1)) ** 1.2
    x = np.clip((t - wide) / (1 - wide), 0, 1)
    b = (1 - pointed) * np.sqrt(np.maximum(1 - x ** 2, 0)) + pointed * (1 - x ** 1.6) ** 1.15
    return t, np.maximum(np.where(t < wide, a, b), tip)


def petal(o, d, nrm, L, W, bend=0.0, shape=None, thick=.012, cup=.25, sides=18, curl=0.0, crest=0.0):
    """One petal or leaf from o along d, outer side towards nrm. bend: degrees it leans towards -nrm along its length;
    curl: extra degrees near the tip (positive turns the tip outwards). W is the full width."""
    t, w = shape or bud()
    d, nrm = unit(d), np.asarray(nrm, float)
    nrm = unit(nrm - d * nrm.dot(d))
    fine = np.linspace(0, 1, 80)
    ang = np.radians(-bend * fine + curl * np.maximum(fine - .55, 0) / .45)
    st = np.outer(cos(ang), d) + np.outer(sin(ang), nrm)
    Q = np.vstack([[0, 0, 0], np.cumsum((st[1:] + st[:-1]) / 2, 0) / 79]) * L + o
    P = np.stack([np.interp(t, fine, Q[:, k]) for k in range(3)], 1)
    an = np.interp(t, fine, ang)
    N = np.outer(cos(an), nrm) - np.outer(sin(an), d)
    th = np.minimum(thick * np.minimum(1, .35 + w), w * W * .45)
    return sweep(P, N, w * W / 2, th / 2 + .001, cup * np.minimum(1, t * 4 + .3), sides, crest)


def tone(g, stops, under=None, rim=None, rimw=.2, mid=None, midw=.16):
    """Colour a sweep along its length; optional darker underside, clean rim and midrib."""
    g.col[:, :3] = ramp(stops, g.t)
    if rim is not None:
        e = np.maximum(np.abs(g.u), smoothstep(g.t, .82, 1.0))
        g.tint(rim, smoothstep(e, 1 - rimw - .1, 1 - rimw + .1))
    if mid is not None:
        g.tint(mid, smoothstep(np.abs(g.u), midw + .06, midw - .06) * smoothstep(g.t, .97, .7) * g.top)
    if under is not None:
        g.tint(under, (~g.top) * .8)
    return g


def rings(rows, close=False, sharp=180):
    return _stitch([np.asarray(r, float) for r in rows], close, sharp)


def rod(P, r, sides=14, res=6, **kw):
    """A round tube with smooth shading."""
    return tube(P, r, sides, res, sharp=180, **kw)


def flat(outline, thick=.006, bulge=.004, rows=4):
    """Thin pillow in the XZ plane, front -Y, its back on y = 0. For decals with onto()."""
    o = np.asarray(outline, float)
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    c, k = o.mean(0), len(o)
    lay = lambda q, y: np.stack([(c + (o - c) * q)[:, 0], np.full(k, y), (c + (o - c) * q)[:, 1]], 1)
    rs = [lay(1, 0), lay(1, -thick * .7), lay(.94, -thick - bulge * .1)]
    rs += [lay(q, -thick - bulge * (1 - q * q)) for q in np.linspace(.94, 0, rows + 1)[1:-1]]
    return _stitch(rs + [np.array([[c[0], -thick - bulge, c[1]]])], False, 60)


def oval(rx, rz, n=28, cx=0, cz=0, egg=0.0):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.stack([cx + rx * cos(a) * (1 - egg * sin(a)), cz + rz * sin(a)], 1)


def onto(g, fn, lift=0.0):
    """Lay a flat part on a surface fn(x, z) -> points; its thickness follows the normal."""
    x, y, z = g.v.T
    e = 1e-3
    n = np.cross(fn(x + e, z) - fn(x - e, z), fn(x, z + e) - fn(x, z - e))
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    g.p0 = g.v.copy()
    g.v = fn(x, z) + n * (lift - y)[:, None]
    return g


def fib(n, turn=0.0):
    """n even directions on a sphere."""
    k = np.arange(n) + .5
    z, a = 1 - 2 * k / n, pi * (1 + 5 ** .5) * k + turn
    r = np.sqrt(1 - z * z)
    return np.stack([r * cos(a), r * sin(a), z], 1)


# -- movement: keys are filled in to every frame, bodies get true positions, soft parts swing after them

quat = lambda r: Euler([math.radians(v) for v in r], 'XYZ').to_quaternion()
deg = lambda q: tuple(math.degrees(v) for v in q.to_euler('XYZ'))


def pchip(x, y, q):
    """Smooth curve through keys that never overshoots; it rests at the first, the last and at every turning point."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) == 1:
        return np.full(np.shape(q), y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    s = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            s[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2)
    t = np.clip((q - x[i]) / h[i], 0, 1)
    return y[i] * (1 + 2 * t) * (1 - t) ** 2 + s[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + s[i + 1] * h[i] * t * t * (t - 1)


class Act:
    """One clip. keys: {frame: {bone: (x, y, z) or dict(rot, loc, scale)}}, as in the kit. `live(act, f)` may then place
    bones by true position (put, reach); `soft` chains swing behind; `done()` writes a dense key table for the kit."""

    def __init__(s, m, L, keys, live=None, soft=(), loop=False, step=2):
        s.m, s.L, s.loop, s.step = m, L, loop, step
        s.order = list(m.bones)
        s.st = {b: quat(k.get('rot', (0, 0, 0))) for b, k in m._stance.items()}
        s.stl = {b: Vector(k.get('loc', (0, 0, 0))) for b, k in m._stance.items()}
        s.h = {b: Vector(q[0]) for b, q in m.bones.items()}
        s.tl = {b: Vector(q[1]) for b, q in m.bones.items()}
        s.par = {b: q[2] for b, q in m.bones.items()}
        tr = {}
        fx = lambda b: b.startswith('fx')
        for f in sorted(keys):
            for b, k in keys[f].items():
                if b not in m.bones:
                    raise KeyError(f'unknown bone {b!r}')
                k = k if isinstance(k, dict) else {'rot': k}
                for w, v in k.items():
                    if np.isscalar(v):
                        v = (v,) * 3
                    tr.setdefault((b, w), {})[f] = v
        s.cur = []
        fr = np.arange(L + 1)
        tab = {}
        for (b, w), t in tr.items():
            rest = (HIDDEN if fx(b) else 1.0,) * 3 if w == 'scale' else (0, 0, 0)
            t.setdefault(0, rest); t.setdefault(L, t[0] if loop else rest)
            x = sorted(t)
            tab[b, w] = np.stack([pchip(x, [t[q][i] for q in x], fr) for i in range(3)], 1)
        s.poses = []
        for f in fr:
            P = {}
            for (b, w), a in tab.items():
                P.setdefault(b, {})[w] = a[f]
            s.P = {b: [quat(k.get('rot', (0, 0, 0))), Vector(k.get('loc', (0, 0, 0))),
                       tuple(k['scale']) if 'scale' in k else ((HIDDEN,) * 3 if fx(b) else (1, 1, 1))] for b, k in P.items()}
            s.D = {}
            if live:
                live(s, int(f))
            s.poses.append(s.P)
        for c in soft:
            s._swing(**c)

    # true transforms: D[b] maps rest points to posed points
    def d(s, b):
        if b is None:
            return Matrix.Identity(4)
        if b not in s.D:
            q, lo, sc = s.P.get(b, (Quaternion(), Vector((0, 0, 0)), (HIDDEN,) * 3 if b.startswith('fx') else (1, 1, 1)))
            q = q @ s.st.get(b, Quaternion())
            h = s.h[b]
            S = Matrix.Identity(4)
            if tuple(sc) != (1, 1, 1):
                B = s.basis(b)
                S = (B @ Matrix.Diagonal(sc) @ B.transposed()).to_4x4()
            s.D[b] = s.d(s.par[b]) @ Matrix.Translation(h + lo + s.stl.get(b, Vector((0, 0, 0)))) @ q.to_matrix().to_4x4() @ S @ Matrix.Translation(-h)
        return s.D[b]

    def basis(s, b):
        """Rest axes of a bone, as Blender makes them (roll 0)."""
        y = (s.tl[b] - s.h[b]).normalized()
        return bpy.types.Bone.MatrixFromAxisRoll(y, 0.0)

    def at(s, b, x):
        return s.d(b) @ Vector(x)

    def _set(s, b, q=None, lo=None, sc=None):
        o = s.P.get(b, [Quaternion(), Vector((0, 0, 0)), (HIDDEN,) * 3 if b.startswith('fx') else (1, 1, 1)])
        s.P[b] = [o[0] if q is None else q, o[1] if lo is None else lo, o[2] if sc is None else ((sc,) * 3 if np.isscalar(sc) else tuple(sc))]
        s.D.clear()

    def turn(s, b, W):
        """Give bone b the true rotation W (rest axes -> world)."""
        p = s.d(s.par[b]).to_quaternion()
        s._set(b, p.inverted() @ W @ s.st.get(b, Quaternion()).inverted())

    def put(s, b, pos, W=None, sc=None):
        """Bring the head of bone b to a true position, with true rotation W."""
        pd = s.d(s.par[b])
        lo = pd.inverted() @ Vector(pos) - s.h[b] - s.stl.get(b, Vector((0, 0, 0)))
        s._set(b, None, lo, sc)
        if W is not None:
            s.turn(b, W)

    def reach(s, up, low, end, target, pole, W=None):
        """Two-bone limb: the head of `end` goes to target, the joint bends towards pole."""
        T, h = Vector(target), s.h
        P = s.at(up, h[up])
        a, b = (h[low] - h[up]).length, (h[end] - h[low]).length
        v = T - P
        D = min(max(v.length, abs(a - b) + 1e-3), (a + b) * .9985)
        u = v.normalized()
        pl = Vector(pole)
        pl = (pl - u * pl.dot(u)).normalized()
        x = (a * a + D * D - b * b) / (2 * D)
        K, E = P + u * x + pl * math.sqrt(max(a * a - x * x, 0)), P + u * D
        # keep the hinge: the plane of the limb at rest turns into the plane of the posed limb
        hinge0 = (h[low] - h[up]).cross(h[end] - h[low])
        r = {up: (h[low] - h[up], K - P), low: (h[end] - h[low], E - K)}
        hinge1 = (K - P).cross(E - K)
        for bn in (up, low):
            v0, v1 = r[bn]
            if hinge0.length < 1e-4 or hinge1.length < 1e-6:
                s.turn(bn, v0.rotation_difference(v1))
            else:
                M = lambda y, n: Matrix((y.normalized(), n.normalized(), y.normalized().cross(n.normalized()))).transposed()
                s.turn(bn, (M(v1, hinge1) @ M(v0, hinge0).transposed()).to_quaternion())
        if W is not None:
            s.turn(end, W)

    def _swing(s, bones, w=.5, z=.35, gain=1.0, amp=2.0, axis=(1, 0, 0), cycles=1, phase=0.0, lag=.7, most=40, lift=0.0):
        """Damped followers: the tip of each bone trails behind where the body carries it, plus a small steady breeze."""
        n = s.L + 1
        for i, b in enumerate(bones):
            tip, hd = np.zeros((n, 3)), np.zeros((n, 3))
            for f in range(n):
                s.P = s.poses[f]; s.D = {}
                tip[f], hd[f] = s.at(b, s.tl[b]), s.at(b, s.h[b])
            wi = w * (.86 ** i)
            y, v, out = tip[0].copy(), np.zeros(3), np.zeros((n, 3))
            for r in range(3 if s.loop else 1):
                for f in range(n):
                    for _ in range(4):
                        v += (wi * wi * (tip[f] - y) - 2 * z * wi * v) / 4
                        y = y + v / 4
                    out[f] = y
            for f in range(n):
                s.P = s.poses[f]; s.D = {}
                e = 1 if s.loop else min(1, (s.L - f) / 8, f / 2)
                r0 = tip[f] - hd[f]
                L = np.linalg.norm(r0)
                dd = (out[f] - tip[f]) * gain * e
                k = np.linalg.norm(dd)
                lim = L * math.tan(math.radians(most)) if L > 1e-6 else 0
                if k > 1e-9:
                    dd *= lim * math.tanh(k / (lim + 1e-9)) / k
                q = Vector(r0).rotation_difference(Vector(r0 + dd)) if L > 1e-6 else Quaternion()
                an = math.radians(amp) * math.sin(2 * pi * cycles * f / s.L + phase - lag * i)
                W = q @ s.d(b).to_quaternion() @ Quaternion(Vector(axis), an)
                s.turn(b, W)
                s.poses[f] = s.P

    def done(s):
        """-> dense keys for Monster.clip"""
        out = {}
        moved = {b for P in s.poses for b in P}
        frames = sorted(set(range(0, s.L + 1, s.step)) | {s.L})
        hid = lambda b, i: max(s.poses[frames[min(max(i, 0), len(frames) - 1)]].get(b, (0, 0, (0, 0, 0)))[2]) < 1e-5
        for i, f in enumerate(frames):
            for b in moved | {b for b in s.order if b.startswith('fx')}:
                q, lo, sc = s.poses[f].get(b, (Quaternion(), Vector((0, 0, 0)), (HIDDEN,) * 3 if b.startswith('fx') else (1, 1, 1)))
                if b.startswith('fx') and s.par[b] == 'root' and all(hid(b, i + k) for k in (-1, 0, 1)):
                    q, lo = Quaternion(), Vector((0, 0, 1)) - s.h[b]     # what is hidden waits inside the body, so pictures stay small
                out.setdefault(f, {})[b] = dict(rot=deg(q), loc=tuple(lo), scale=tuple(max(v, HIDDEN) for v in sc))
        return out


def show(keys, bone, *k):
    """Keys of an effect: (frame, scale[, loc[, rot]]) ... It is hidden before the first and after the last."""
    big = lambda v: np.max(v) > 1e-5
    if big(k[0][1]):
        k = ((k[0][0] - 1, 0, *k[0][2:]), *k)
    if big(k[-1][1]):
        k = (*k, (k[-1][0] + 1, 0, *k[-1][2:]))
    for q in k:
        d = keys.setdefault(q[0], {}).setdefault(bone, {})
        d['scale'] = q[1] if not np.isscalar(q[1]) else max(q[1], HIDDEN)
        if len(q) > 2:
            d['loc'] = q[2]
        if len(q) > 3:
            d['rot'] = q[3]


def fxg(g, c, al=1.0):
    return g.paint(c, alpha=al).use('fx')


def disc_ring(R, w, seg=64, c0='#ffffff', c1='#ffffff', a0=1.0, a1=0.0, h=0.0):
    """Flat ring about Z, colour and alpha from its outer edge (0) to its inner edge (1)."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    v, f, c = [], [], []
    for q, r in enumerate((R, R - w * .5, R - w)):
        v.append(np.stack([r * cos(a), r * sin(a), np.full(seg, h)], 1))
        k = q / 2
        c.append(np.tile(np.append(mix(c0, c1, k), a0 + (a1 - a0) * k), (seg, 1)))
    for q in range(2):
        for i in range(seg):
            j = (i + 1) % seg
            f.append((q * seg + i, q * seg + j, (q + 1) * seg + j, (q + 1) * seg + i))
    return Geo(np.vstack(v), f, np.vstack(c), 'fx', 180)
# ==== end of helpers

m = Fig('scarabront', 'Scarabront, Jewel Colossus', attribute='EARTH', type='Insect', level=7, atk=2700, defense=2700,
        accent='#3fe08a', deck='Garden', role='ace', range='melee', reach=4.1,
        lore='Kings sent armies to cut one stone from his back, and the garden grew well where they camped. '
             'He kneels to nobody; when he turns away, it is so that the light may fall on what they came for.')

EM0, EM1, EM2, EM3, EM4 = '#04523a', '#0a8a55', '#1fbd74', '#6df0a8', '#d4ffe2'
BODY0, BODY1, BODY2 = '#0d3a3f', '#17605c', '#2f9080'
JADE0, JADE1, JADE2 = '#7fc08a', '#c3e8a8', '#f2ffd9'
GOLD0, GOLD1 = '#cf8418', '#ffd45e'
AMB0, AMB1, AMB2 = '#ff7a12', '#ffb52e', '#ffe98c'
LEAF0, LEAF1, LEAF2 = '#2f8a3c', '#6fc24a', '#c8f08a'

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .04, 1.02), (0, .04, 1.30), 'root')
m.bone('chest', (0, .04, 1.38), (0, .02, 1.95), 'hips')
m.bone('head', (0, -.42, 2.02), (0, -.90, 2.16), 'chest')
SH, EL, WR = A(.74, -.02, 1.92), A(1.05, .06, 1.44), A(1.13, -.24, 1.02)
HJ, KN, AN = A(.33, .02, .98), A(.42, -.12, .56), A(.42, .02, .17)
for q, n in ((A(1, 1, 1), '.L'), (A(-1, 1, 1), '.R')):
    m.bone('pad' + n, SH * q, (SH + (.25, 0, .10)) * q, 'chest')
    m.bone('arm1' + n, SH * q, EL * q, 'chest'); m.bone('arm2' + n, EL * q, WR * q, 'arm1' + n)
    m.bone('hand' + n, WR * q, (WR + (.0, -.10, -.22)) * q, 'arm2' + n)
    m.bone('fing' + n, (WR + (.0, -.11, -.20)) * q, (WR + (-.02, -.18, -.36)) * q, 'hand' + n)
    m.bone('leg1' + n, HJ * q, KN * q, 'hips'); m.bone('leg2' + n, KN * q, AN * q, 'leg1' + n)
    m.bone('foot' + n, AN * q, (AN + (0, -.30, -.10)) * q, 'leg2' + n)
    m.bone('ely' + n, A(.13, .46, 2.22) * q, A(.30, .80, 1.6) * q, 'chest')
    m.bone('wing' + n, A(.14, .52, 1.98) * q, A(.50, .70, 1.7) * q, 'chest')
    m.bone('jaw' + n, A(.13, -.74, 1.90) * q, A(.10, -.95, 1.84) * q, 'head')

# ---------------------------------------------------------------- plates


def shell(fn, us, vs, thick, stops=None, under=None, back=.012, edge=.10, bump=None):
    """A closed, rounded plate on a surface fn(u, v) -> points (outside along the normal). us, vs: sample lists.
    bump(U, V) adds relief. Returns the part with g.U, g.V and g.out for colouring."""
    us, vs = np.asarray(us, float), np.asarray(vs, float)
    U, V = np.meshgrid(us, vs)
    e = 1e-3
    P = fn(U, V)
    N = np.cross(fn(U + e, V) - fn(U - e, V), fn(U, V + e) - fn(U, V - e))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    c = P.mean((0, 1)) - fn.core
    if (N.mean((0, 1)) * c).sum() < 0:
        N = -N
    du = np.minimum(U - us[0], us[-1] - U) / (us[-1] - us[0])
    dv = np.minimum(V - vs[0], vs[-1] - V) / (vs[-1] - vs[0])
    r = lambda d: np.sqrt(np.clip(1 - (1 - np.clip(d / edge, 0, 1)) ** 2, 0, 1))
    k = r(du) * r(dv)
    h = thick * k + (bump(U, V) * k if bump else 0)
    F = P + N * h[..., None]
    B = P - N * (back * k + .002)[..., None]
    nv, nu = U.shape
    v = np.vstack([F.reshape(-1, 3), B.reshape(-1, 3)])
    f, M = [], nu * nv
    for i in range(nv - 1):
        for j in range(nu - 1):
            a = i * nu + j
            f += [(a, a + 1, a + nu + 1, a + nu), (M + a, M + a + nu, M + a + nu + 1, M + a + 1)]
    ring_ = [j for j in range(nu)] + [i * nu + nu - 1 for i in range(1, nv)] + [(nv - 1) * nu + j for j in range(nu - 2, -1, -1)] + [i * nu for i in range(nv - 2, 0, -1)]
    for a, b in zip(ring_, ring_[1:] + ring_[:1]):
        f.append((b, a, M + a, M + b))
    g = Geo(v, f, sharp=180)
    q = f[0]
    if np.dot(np.cross(v[q[2]] - v[q[0]], v[q[3]] - v[q[1]]), N[0, 0]) < 0:
        g.f = [x[::-1] for x in g.f]
    g.U, g.V, g.out = np.tile(U.ravel(), 2), np.tile(V.ravel(), 2), np.arange(2 * M) < M
    g.p0 = np.stack([g.U, ~g.out * .1, g.V], 1)
    if stops is not None:
        g.col[:, :3] = ramp(stops, (g.V - vs[0]) / (vs[-1] - vs[0]))
    if under is not None:
        g.tint(under, (~g.out) * 1.0)
    return g


def surf(core):
    """Marks a surface function with a point inside the body, so that plates know which side is out."""
    def deco(fn):
        fn.core = np.asarray(core, float)
        return fn
    return deco


def seam(fn, uv, w=.020, h=.013, lift=0.0, bone=None, bump=None, c=(GOLD0, GOLD1), n=0, mirror=False, taper=False):
    """A round gold line laid along (u, v) points of a surface."""
    uv = np.asarray(uv, float)
    if n:
        s = np.linspace(0, 1, len(uv))
        uv = np.stack([np.interp(np.linspace(0, 1, n), s, uv[:, k]) for k in (0, 1)], 1)
    u, v = uv.T
    e = 1e-3
    N = np.cross(fn(u + e, v) - fn(u - e, v), fn(u, v + e) - fn(u, v - e))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    P = fn(u, v)
    N *= np.sign(((P - fn.core) * N).sum(-1).mean())
    P = P + N * ((bump(u, v) if bump else 0) + lift)[..., None] if bump else P + N * lift
    t = np.linspace(0, 1, len(P))
    ww = w * (np.maximum(sin(pi * (.04 + .92 * t)), 0) ** .4 if taper else np.ones(len(P)))
    g = sweep(P, N, ww, h * ww / w, 0, 10)
    m.add(g.paint(GOLD1).grad(GOLD0, GOLD1, 'z').use('metal'), bone, mirror=mirror)


# ---------------------------------------------------------------- body
ZT = [.86, 1.00, 1.20, 1.50, 1.75, 1.92, 2.02, 2.06]
RX, RY, YC = [.30, .43, .55, .64, .68, .56, .38, .24], [.28, .38, .46, .50, .46, .40, .32, .22], [.04, .04, .02, .02, .02, -.02, -.12, -.16]


@surf((0, .04, 1.5))
def trunk(a, z, off=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    sh = z.shape
    q = z.ravel()
    rx, ry, yc = (np.reshape(pchip(ZT, k, q), sh) for k in (RX, RY, YC))
    return np.stack([(rx + off) * sin(a), yc - (ry + off) * cos(a), z], -1)


g = tube([(0, y, z) for y, z in zip(YC, ZT)], list(zip(RX, RY)), 32, 4, up=(0, 1, 0), sharp=180).grad(BODY0, BODY1, 'z', .9, 2.1)
z = g.v[:, 2]
h = smoothstep(z, 1.22, 1.62)
m.add(weigh(g, hips=1 - h, chest=h))
# Belly: five broad jade bands, each over the one below.
for i in range(5):
    z0, z1 = 1.02 + .175 * i, 1.02 + .175 * i + .235
    fn = surf((0, .1, z0))(lambda u, v, z0=z0, z1=z1, i=i: trunk(u * (.98 - .05 * abs(i - 2)), z0 + (z1 - z0) * v + .035 * u * u, .012 + .030 * (1 - v)))
    g = shell(fn, np.linspace(-1, 1, 25), np.linspace(0, 1, 9), .040, [(0, GOLD0), (.10, GOLD1), (.16, JADE0), (.45, JADE1), (1, JADE2)], JADE0, edge=.16)
    h = smoothstep(z0, 1.15, 1.5)
    m.add(weigh(g, hips=1 - h, chest=h))

EC = A(0, .10, 1.42)


@surf(EC)
def elytron(u, v):
    """Left shell half: u from the middle seam (0) to the outer edge (1), v from the shoulder (0) to the tip (1)."""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    t0 = 43 + 20 * u ** 2
    th = np.radians(t0 + (171 - t0) * v)
    ph = np.radians(1.5 + (102 - 26 * v ** 3) * u)
    s = np.maximum(sin(th), 0) ** .72
    return EC + np.stack([.93 * sin(ph) * s, .78 * cos(ph) * s + .05 * v, 1.0 * cos(th)], -1)


BU, BV = .19, .13                                                   # the steps of the cut: width of the outer facets
U2, V2 = .34, .26


def steps(u, v):
    d = np.minimum(np.minimum(u, 1 - u) / BU, np.minimum(v, 1 - v) / BV)
    d2 = np.minimum((np.minimum(u, 1 - u) - BU) / (U2 - BU), (np.minimum(v, 1 - v) - BV) / (V2 - BV))
    return .030 * np.clip(d, 0, 1) + .026 * np.clip(d2, 0, 1)


def facets(g, k=1.0):
    """One clean tone a facet: light on the upper steps, deep on the lower ones, a bright table in the middle."""
    u, v = g.U, g.V
    eu, ev = np.minimum(u, 1 - u) / BU, np.minimum(v, 1 - v) / BV
    outer = np.minimum(eu, ev) < 1 - 1e-6
    e2u, e2v = (np.minimum(u, 1 - u) - BU) / (U2 - BU), (np.minimum(v, 1 - v) - BV) / (V2 - BV)
    mid = ~outer & (np.minimum(e2u, e2v) < 1 - 1e-6)
    vert = np.where(outer, ev < eu, e2v < e2u)
    top = v < .5
    tone_ = np.where(vert, np.where(top, 3.0, .55), np.where(u < .5, 1.75, 1.2))
    tone_ = np.where(mid, np.where(vert, np.where(top, 3.6, 1.0), np.where(u < .5, 2.35, 1.7)), tone_)
    table = 2.75 - 1.3 * smoothstep(v, .2, .85) + .5 * smoothstep(u, .75, .3)
    tone_ = np.where(outer | mid, tone_, table)
    g.col[:, :3] = ramp([(0, EM0), (1, EM1), (2, EM2), (3, EM3), (4, EM4)], tone_ * k)
    g.tint(BODY0, (~g.out) * 1.0)
    return g


lines = lambda a, b, n: np.concatenate([np.linspace(0, a, 4)[:-1], np.linspace(a, b, 4)[:-1], np.linspace(b, 1 - b, n)[:-1], np.linspace(1 - b, 1 - a, 4)[:-1], np.linspace(1 - a, 1, 4)])
m.add(facets(shell(elytron, lines(BU, U2, 9), lines(BV, V2, 13), .045, edge=.05, back=.02, bump=steps)).use('gem').surface('smooth'), 'ely.L', mirror=True)
SE = dict(bone='ely.L', mirror=True, lift=.043, bump=steps)
box = lambda a, b, n: np.array([(a + (1 - 2 * a) * t, b) for t in np.linspace(0, 1, n)] + [(1 - a, b + (1 - 2 * b) * t) for t in np.linspace(0, 1, n)[1:]]
                               + [(1 - a - (1 - 2 * a) * t, 1 - b) for t in np.linspace(0, 1, n)[1:]] + [(a, 1 - b - (1 - 2 * b) * t) for t in np.linspace(0, 1, n)[1:]])


def soft_box(a, b, n, r=.45):
    q = box(a, b, n)[:-1]
    for _ in range(3):
        q = q * (1 - r) + r * (np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2
    return np.vstack([q, q[:2]])


seam(elytron, soft_box(BU, BV, 13), .017, .012, **SE)
seam(elytron, soft_box(U2, V2, 11), .013, .010, **SE)
seam(elytron, soft_box(.012, .010, 17), .034, .030, bone='ely.L', mirror=True, lift=.010)
for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
    f = lambda t: (abs(a - (.03 + (U2 - .03) * t)), abs(b - (.025 + (V2 - .025) * t)))
    seam(elytron, [f(t) for t in np.linspace(0, 1, 9)], .013, .010, **SE)
# Body under the shell, and the small wings folded there.
for i in range(5):
    z0, z1 = .98 + .19 * i, .98 + .19 * i + .25
    fn = surf((0, .1, z0))(lambda u, v, z0=z0, z1=z1: trunk(pi + u * 1.15, z0 + (z1 - z0) * v, .010 + .02 * (1 - v)))
    g = shell(fn, np.linspace(-1, 1, 19), np.linspace(0, 1, 6), .028, [(0, AMB0), (1, AMB1)], edge=.2)
    h = smoothstep(z0, 1.15, 1.5)
    m.add(weigh(g, hips=1 - h, chest=h))
WO = A(.14, .52, 1.98)
WD, WN = unit(A(.52, .80, .26)), unit(A(-.10, -.24, .96))
WL = 1.70
for k_, (dz, L, W, sw) in enumerate(((0, WL, .60, 0), (-.05, WL * .74, .46, -34))):
    d = np.array(Quaternion(Vector(WN), math.radians(-sw)) @ Vector(WD))
    g = petal(WO + (0, -.02 * k_, dz), d, WN, L, W, 6, bud(18, .12, .20, .66), .016, .05, 22)
    g.col[:, :3] = ramp([(0, AMB0), (.3, AMB1), (1, AMB2)], g.t)
    for cc in (-.62, -.2, .25, .66):
        g.tint('#fff6c8', smoothstep(np.abs(g.u - cc * smoothstep(g.t, -.05, .5)), .075, .02) * smoothstep(g.t, .96, .7) * .9)
    g.tint(GOLD0, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .85, 1)), .82, .97) * .7)
    m.add(g, 'wing.L', mirror=True)

# ---------------------------------------------------------------- shoulder shield, with its own cut


@surf((0, .1, 1.6))
def shield(u, v):
    """u from his right (-1) to his left (1), v from the front edge (0) over the shoulders to the back (1)."""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    al = np.radians(80) * u
    R = .64 + .29 * sin(pi * (.12 + .60 * v))
    y = -.36 + .96 * v + .16 * u * u * (1 - v) + (.14 * (1 - u * u)) * v
    return np.stack([R * 1.08 * sin(al), y, 1.62 + (.84 * R) * cos(al) - .10 * (v - .45) ** 2 * 2 - .06 * v], -1)


su = lambda u: (np.asarray(u) + 1) / 2
BU, BV, U2, V2 = .12, .17, .30, .36
sh_steps = lambda u, v: steps(su(u), v)
us = np.concatenate([lines(BU, U2, 9)]) * 2 - 1
g = shell(shield, us, lines(BV, V2, 6), .05, edge=.05, back=.02, bump=sh_steps)
g.U = su(g.U)
m.add(facets(g).use('gem').surface('smooth'), 'chest')
for a, b, n, w in ((BU, BV, 13, .017), (U2, V2, 10, .013)):
    q = soft_box(a, b, n)
    seam(shield, np.stack([q[:, 0] * 2 - 1, q[:, 1]], 1), w, w * .72, bone='chest', lift=.047, bump=sh_steps)
q = soft_box(.008, .012, 19)
seam(shield, np.stack([q[:, 0] * 2 - 1, q[:, 1]], 1), .036, .032, bone='chest', lift=.012)
for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
    f = lambda t: (abs(a - (.02 + (U2 - .02) * t)) * 2 - 1, abs(b - (.03 + (V2 - .03) * t)))
    seam(shield, [f(t) for t in np.linspace(0, 1, 9)], .013, .010, bone='chest', lift=.047, bump=sh_steps)

# The one stone of his back, set in the table of the shoulder shield: both sides of the arena see it.
sc, nb = shield(0, .52), unit(A(0, .10, 1))
o8 = np.array([(cos(q), sin(q)) for q in np.linspace(0, 2 * pi, 40, endpoint=False)])
o8 = np.sign(o8) * np.abs(o8) ** .72
for q_, zz, c0, c1, mt in ((1.0, ((1.0, .075), (1.02, .105), (.95, .130), (.82, .130)), GOLD0, GOLD1, 'metal'), (.84, ((1.0, .100), (.97, .140), (.80, .168), (.55, .180), (.25, .185)), AMB0, AMB2, 'gem')):
    rows = [sc + np.outer(o8[:, 0] * .27 * q_ * k_, (1, 0, 0)) + np.outer(o8[:, 1] * .165 * q_ * k_, np.cross(nb, (1, 0, 0))) + nb * h_ - A(0, 0, .55 * .27 ** 2) * (o8[:, :1] * q_ * k_) ** 2 for k_, h_ in zz]
    g = rings(rows, True)
    m.add((g.paint(c1) if mt == 'metal' else g.grad(c0, c1, 'y', sc[1] + .15, sc[1] - .15)).use(mt).surface('smooth'), 'chest')

# ---------------------------------------------------------------- head and horn
HC = A(0, -.66, 2.13)
g = ball((.27, .30, .235), 40, 24, 180)
g.warp(lambda v: v * np.stack([1 - .16 * smoothstep(-v[:, 1], .05, .30), np.ones(len(v)), 1 - .10 * smoothstep(-v[:, 1], .1, .3)], 1))
m.add(g.grad(BODY0, BODY2, 'z').move(*HC), 'head')


@surf(HC)
def crown(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    a, b = np.radians(88) * u, np.radians(-62 + 128 * v)
    return HC + np.stack([.285 * sin(a) * cos(b) ** .6, .315 * sin(b), .25 * cos(a) * cos(b) ** .6], -1)


g = shell(crown, np.linspace(-1, 1, 19), np.linspace(0, 1, 13), .035, [(0, EM3), (.5, EM2), (1, EM0)], BODY0, edge=.12)
m.add(g.use('gem').surface('smooth'), 'head')
q = soft_box(.012, .02, 11)
seam(crown, np.stack([q[:, 0] * 2 - 1, q[:, 1]], 1), .020, .018, bone='head', lift=.010)


def horn_part(P, r):
    return tube(P, r, 20, 5, sharp=180)


HP = [A(0, -.66, 2.14), A(0, -.95, 2.29), A(0, -1.24, 2.52), A(0, -1.43, 2.82), A(0, -1.49, 3.00)]
parts = [horn_part(HP, [.165, .130, .112, .112, .112])]
for q in (1, -1):
    parts.append(horn_part([A(0, -1.475, 2.93), A(q * .17, -1.54, 3.10), A(q * .37, -1.62, 3.20), A(q * .50, -1.70, 3.38), A(q * .49, -1.74, 3.52)], [.098, .104, .098, .078, .048]))
    parts.append(horn_part([A(q * .34, -1.60, 3.17), A(q * .50, -1.65, 3.16), A(q * .66, -1.71, 3.22)], [.074, .072, .050]))
g = fuse(parts, voxel=.031, smooth=22, tris=12000)
z = g.v[:, 2] + .25 * np.abs(g.v[:, 0])
g.col[:, :3] = ramp([(2.1, EM0), (2.45, EM1), (2.9, EM2), (3.20, EM3), (3.24, GOLD1), (3.75, '#ffe79a')], z)
m.add(g.use('bone'), 'head')
for p, d, r in ((HP[0] * .55 + HP[1] * .45, HP[1] - HP[0], .148), (HP[2], HP[3] - HP[1], .118)):
    m.add(lathe([(r - .02, -.045), (r + .012, -.040), (r + .026, 0), (r + .012, .040), (r - .02, .045)], 36, 3, sharp=180).aim(p, d).paint(GOLD1).use('metal'), 'head')
H0 = len(m.parts)
for q, n in ((1, '.L'), (-1, '.R')):
    e = A(q * .195, -.775, 2.070)
    m.add(ball((.084, .062, .078), 26, 16, 180).rot(0, q * 10, q * 30).move(*e).grad('#ff5a0a', '#ffb92e', 'z').use('glow:#ffb52e'), 'head')
    m.add(ball((.024, .018, .046), 16, 10).move(*(e + A(q * .012, -.056, .020))).paint('#5a1c00').use('glow:#5a1c00'), 'head')
    P = [A(q * .035, -.865, 2.080), A(q * .110, -.840, 2.140), A(q * .200, -.720, 2.190), A(q * .300, -.590, 2.250)]      # heavy brow
    g = sweep(spline(P, 6), (0, -.45, 1), pchip([0, .3, .7, 1], [.022, .036, .044, .018], np.linspace(0, 1, 19)), .030, 0, 16)
    m.add(tone(g, [(0, EM1), (.5, EM2), (1, EM3)]).use('gem').surface('smooth'), 'head')
    P = [A(q * .150, -.70, 1.905), A(q * .215, -.86, 1.880), A(q * .165, -1.00, 1.865), A(q * .060, -1.05, 1.890)]     # jaws
    m.add(rod(P, [.062, .066, .048, .016], 16, 4).grad(EM2, GOLD1, 'y', -.80, -1.03).use('bone'), 'jaw' + n)
    P = [A(q * .20, -.76, 1.985), A(q * .34, -.87, 1.99), A(q * .43, -.95, 2.06)]                                      # feelers: a stalk and three round leaves
    m.add(rod(P, [.022, .020, .018], 12, 6).paint(GOLD0).use('metal'), 'head')
    for j, k_ in enumerate((-.42, 0, .42)):
        m.add(tone(petal(P[-1], (q * (.55 + .2 * k_), -.42, .55 + k_), (0, -1, -.4), .20, .075, 0, bud(10, .1, .5, .62), .026, 0, 12), [(0, GOLD0), (.5, AMB1), (1, AMB2)]), 'head')
g = sweep(spline([A(0, -.60, 2.27), A(0, -.77, 2.215), A(0, -.875, 2.10), A(0, -.90, 1.99), A(0, -.865, 1.915)], 6), (0, -1, .3),
          pchip([0, .3, .6, .85, 1], [.12, .100, .075, .095, .050], np.linspace(0, 1, 25)), .026, -.12, 20)
m.add(tone(g, [(0, EM2), (.6, EM1), (1, EM3)]).use('gem').surface('smooth'), 'head')
m.add(ball((.17, .10, .07), 24, 14).move(0, -.76, 1.90).paint(BODY0), 'head')

for g_ in m.parts[H0:]:                                             # the face, grown a little and set forward under the horn
    if g_.w[1][0] in ('head', 'jaw.L', 'jaw.R'):
        g_.v = A(0, -.75, 2.15) + (g_.v - A(0, -.66, 2.05)) @ np.array(Matrix.Rotation(math.radians(4), 3, 'X')).T * 1.16

# ---------------------------------------------------------------- arms
CH = ['chest', 'arm1.L', 'arm2.L', 'hand.L']


def both_(g, bone=None, **kw):
    m.add(g, bone, mirror=True, **kw)


both_(rod([SH + (-.16, 0, .02), SH, (SH + EL) / 2 + (.02, 0, 0), EL, EL * .6 + WR * .4], [.20, .215, .190, .150, .15], 24, 4).grad(BODY1, BODY0, 'z', 1.9, 1.4), bones=['chest', 'arm1.L', 'arm2.L'], power=7)


def dome(o, d, up, R, L, bone, stops, a0=-105, a1=105, lip=.03, nu=21, nv=12, mat='gem', th=.034):
    """A round shoulder or knee plate: a cap over the axis d, open towards -up."""
    d = unit(d); x = unit(np.asarray(up, float) - d * np.dot(up, d)); y = np.cross(d, x)

    def fn(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        a = np.radians(a0 + (a1 - a0) * u)
        t = np.radians(12 + 88 * v)
        r = R * sin(t) ** .8
        p = cos(t)
        return o + r[..., None] * (cos(a)[..., None] * x + sin(a)[..., None] * y) - (p * L)[..., None] * d * 1.0
    fn = surf(o + d * L * .3)(fn)
    g = shell(fn, np.linspace(0, 1, nu), np.linspace(0, 1, nv), th, stops, BODY0, edge=.12)
    m.add(g.use(mat).surface('smooth'), bone, mirror=True)
    seam(fn, [(t, .965) for t in np.linspace(.02, .98, 25)], .024, .020, bone=bone, mirror=True, lift=.020)
    return fn


down = unit(EL - SH)
for k_, (s, R, L) in enumerate(((.24, .285, .22), (.08, .34, .26))):
    fn = dome(SH + down * (s + .02), down, A(1, -.05, .5), R, L, 'arm1.L' if k_ == 0 else 'pad.L', [(0, EM3), (.45, EM2), (1, EM1)] if k_ else [(0, EM2), (1, EM0)], -118, 118)
c = SH + A(.17, -.02, .17)
fa = unit(WR - EL)
fo = unit(A(1, .15, .1) - fa * np.dot(A(1, .15, .1), fa))
both_(rod([EL - fa * .05, EL + fa * .12, EL + fa * .28, EL + fa * .42, WR - fa * .01], [.135, .215, .235, .190, .130], 24, 4).grad(BODY1, BODY2, 'z', 1.45, 1.05), 'arm2.L')
both_(ball((.150, .150, .150), 26, 16).move(*EL).paint(BODY1), 'arm2.L')
ax_ = np.cross(fa, fo)


@surf(EL + fa * .25)
def gaunt(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    t = -.02 + .50 * v
    R = np.interp(t, [-.05, .05, .14, .28, .42, .5], [.13, .19, .228, .245, .205, .150]) + .018
    a = np.radians(108) * u * (1 - .25 * np.abs(v - .45) ** 1.5)
    return EL + t[..., None] * fa + R[..., None] * (cos(a)[..., None] * fo + sin(a)[..., None] * ax_)


g = shell(gaunt, np.linspace(-1, 1, 23), np.linspace(0, 1, 15), .034, [(0, EM3), (.4, EM2), (1, EM0)], BODY0, edge=.10)
both_(g.use('gem').surface('smooth'), 'arm2.L')
q = soft_box(.012, .02, 13)
seam(gaunt, np.stack([q[:, 0] * 2 - 1, q[:, 1]], 1), .022, .020, bone='arm2.L', mirror=True, lift=.010)
q = soft_box(.26, .20, 9)
seam(gaunt, np.stack([q[:, 0] * 2 - 1, q[:, 1]], 1), .012, .009, bone='arm2.L', mirror=True, lift=.034)
both_(lathe([(.105, -.04), (.150, -.036), (.168, 0), (.150, .036), (.105, .04)], 32, 3, sharp=180).aim(WR - fa * .015, fa).paint(GOLD1).use('metal'), 'arm2.L')
# Fists: big round knuckles, three fingers and a thumb.
hd = unit(A(-.02, -.30, -1))
hs = unit(np.cross(hd, A(1, 0, 0)))                                 # across the fist, front to back
hp = np.cross(hs, hd); hp = hp if hp[0] < 0 else -hp                 # the palm looks inwards
pc = WR + hd * .13
both_(ball((.105, .13, .085), 18, 12).aim(pc + hd * .085 + hp * .075, hd, hp).paint(BODY0), 'hand.L')
both_(fuse([ball((.150, .115, .140), 24, 16).aim(pc, hd, hp), rod([WR - hd * .03, WR + hd * .10], [.105, .11], 20, 4)], voxel=.024, smooth=5, tris=6000).grad(BODY1, BODY2, 'z'), 'hand.L')
for j in (-1, 0, 1):
    b = pc + hd * .085 + hs * j * .100 - hp * .02
    P = [b, b + hd * .10 + hp * .012, b + hd * .165 + hp * .075, b + hd * .150 + hp * .155, b + hd * .085 + hp * .185]
    both_(rod(P, [.066, .070, .066, .060, .046], 14, 4).grad(BODY2, BODY1, 'z'), 'fing.L')
    both_(ball((.052, .052, .030), 20, 10).aim(b + hd * .055 - hp * .044, -hp).paint(EM2).use('gem').surface('smooth'), 'fing.L')
front = hs if hs[1] < 0 else -hs
P = [pc + front * .08 + hp * .02 - hd * .02, pc + front * .130 + hp * .075 + hd * .03, pc + front * .105 + hp * .150 + hd * .085, pc + front * .030 + hp * .190 + hd * .125]
both_(rod(P, [.060, .064, .058, .042], 14, 4).grad(BODY2, BODY1, 'z'), 'hand.L')

# ---------------------------------------------------------------- legs
both_(rod([HJ + (-.06, .0, .06), HJ + (.0, 0, -.03), (HJ + KN) / 2, KN], [.235, .245, .215, .160], 24, 4).grad(BODY1, BODY0, 'z', 1.0, .5), bones=['hips', 'leg1.L', 'leg2.L'], power=7)
both_(rod([KN, KN * .6 + AN * .4 + (0, .02, 0), AN + (0, .0, .05), AN + (0, 0, -.03)], [.160, .180, .150, .150], 22, 4).grad(BODY0, BODY1, 'z', .5, .15), bones=['leg1.L', 'leg2.L', 'foot.L'], power=8)
kd = A(0, -1, .22)
both_(lathe([(0, .150), (.075, .138), (.135, .098), (.168, .040), (.170, .0), (.13, -.03)], 32, 3, sharp=180).aim(KN + (0, -.035, .02), kd).grad(EM1, EM3, 'z').use('gem').surface('smooth'), 'leg2.L')
both_(ring(.168, .024, 36, 10, sharp=180).aim(KN + (0, -.035, .02), kd).paint(GOLD1).use('metal'), 'leg2.L')


@surf(AN + A(0, .05, .15))
def greave(u, v):
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    a = np.radians(112) * u
    z = .46 - .32 * v
    R = .195 + .030 * v ** 2
    c = A(.42, 0, 0) + np.stack([0 * z, np.interp(z, [.1, .17, .45], [.02, .01, -.05]), z], -1)
    return c + R[..., None] * np.stack([sin(a), -cos(a), 0 * a], -1)


g = shell(greave, np.linspace(-1, 1, 21), np.linspace(0, 1, 9), .030, [(0, EM2), (1, EM0)], BODY0, edge=.12)
both_(g.use('gem').surface('smooth'), 'leg2.L')
q = soft_box(.015, .03, 11)
seam(greave, np.stack([q[:, 0] * 2 - 1, q[:, 1]], 1), .020, .018, bone='leg2.L', mirror=True, lift=.008)
ft = [ball((.175, .20, .125), 24, 14).move(*(AN + A(0, -.02, -.05)))]
for j in (-1, 0, 1):
    ft.append(rod([AN + A(j * .07, -.08, -.06), AN + A(j * .12, -.24, -.075), AN + A(j * .145, -.36 + .03 * abs(j), -.095)], [.092, .090, .072], 16, 5))
g = fuse(ft, voxel=.030, smooth=4, tris=6000)
g.v[:, 2] = np.maximum(g.v[:, 2], .0)
both_(g.grad(BODY1, BODY2, 'z', 0, .25), 'foot.L')
for j in (-1, 0, 1):
    o = AN + A(j * .145, -.385 + .03 * abs(j), -.075)
    both_(tube([o + (0, .05, .015), o + (0, -.02, .005), o + (0, -.095, -.045), o + (0, -.125, -.075)], [.050, .052, .034, .012], 14, 3, sharp=180).grad(GOLD1, '#fff0b8', 'y').use('bone'), 'foot.L')

# Belt of broad leaves with one emerald: the garden he guards.
for i, a in enumerate((.42, -.42, 1.05, -1.05, 1.62, -1.62)):
    k_ = 'hips'
    r = A(sin(a), -cos(a) * .9, 0)
    o = trunk(a, 1.05, .045)
    g = petal(o, r * .50 - UP, r + UP * .4, .50 - .03 * (i // 2), .36, 12, bud(14, .60, .60, .45), .032, -.25, 16, 24, .010)
    m.add(tone(g, [(0, LEAF0), (.45, LEAF1), (1, LEAF2)], under=LEAF0, mid=LEAF2, midw=.06), bones=['hips', 'leg1.L' if a > 0 else 'leg1.R'], power=3)
beltp = trunk(np.linspace(-1.9, 1.9, 40), 1.06, .055)
m.add(sweep(beltp, beltp - A(0, .04, 1.06), .055, .030, 0, 14).paint(GOLD1).use('metal'), 'hips')
o = trunk(0, 1.05, .095)
m.add(ring(1, .16, 40, 10, sharp=180).scale(.125, .125, .16).aim(o, (0, -1, .05), UP).paint(GOLD1).use('metal'), 'hips')
m.add(ball((.108, .108, .055), 30, 16).aim(o, (0, -1, .05), UP).grad(EM1, EM4, 'z').use('gem').surface('smooth'), 'hips')

# ---------------------------------------------------------------- effects

HIT = A(0, -4.15, 1.25)
E0, E1, E2, E3 = '#12b866', '#4fe89a', '#b6ffd2', '#f4fff4'
Y0, Y1, Y2 = '#ff9a1a', '#ffc93a', '#fff0a6'


def fxb(n, h, t=(0, 0, .2), par='root'):
    m.bone(n, h, np.asarray(h, float) + t, par)


def ribbon(P, N, w, cols, al, bone, thick=.005, fade=.5):
    t = np.linspace(0, 1, len(P))
    g = sweep(P, N, w * np.maximum(sin(pi * t), .02) ** .7, thick, 0, 6)
    g.col[:, :3] = ramp(cols, g.t)
    g.col[:, 3] = al * np.maximum(sin(pi * np.clip(g.t, 0, 1)), 0) ** fade
    m.add(g.use('fx'), bone)


for q, n in ((1, '.L'), (-1, '.R')):                                # the wings blaze: tongues of light along each wing
    S_ = A(q, 1, 1)
    fxb('fx_blaze' + n, WO * S_, (WD * S_) * .4, 'wing' + n)
    for k_, (an, L, W) in enumerate(((-34, 1.40, .36), (-14, 1.85, .44), (6, 2.10, .46), (26, 1.70, .38))):
        d = np.array(Quaternion(Vector(WN), math.radians(an)) @ Vector(WD))
        for c0, c1, kk, h_, al in ((Y0, Y1, 1.0, -.035, .55), (Y1, Y2, .62, .035, .85)):
            g = petal(WO + WN * h_, d, WN, L * (1 if kk == 1 else .8), W * kk, 0, bud(16, .95, .30, .42), .008, 0, 10, 26)
            g.col[:, :3] = ramp([(0, c1), (.6, c1), (1, c0)], g.t)
            g.col[:, 3] = al * smoothstep(g.t, 1.02, .70) * .9 + .06
            g.v *= S_
            if q < 0:
                g.f = [x[::-1] for x in g.f]
            m.add(g.use('fx'), 'fx_blaze' + n)
fxb('fx_rush', (0, .6, 1.5), (0, -.3, 0))                            # the charge: long clean streaks beside the body
for i in range(5):
    a = math.radians(-84 + 168 * i / 4)
    r = A(sin(a), 0, cos(a))
    t = np.linspace(0, 1, 22)
    R = 1.50 - .30 * t ** 2
    P = A(0, 2.4, 1.45) + np.outer(R, r) + np.outer(-3.6 * t, (0, 1, 0))
    ribbon(P, r, .10 if i % 2 else .07, [(0, Y0 if i % 2 else E0), (.6, Y1 if i % 2 else E1), (1, E3)], .85, 'fx_rush')
fxb('fx_star', HIT + (0, 0, .2)); fxb('fx_ring', HIT + (0, 0, .1)); fxb('fx_floor', HIT * [1, 1, 0] + (0, 0, .03)); fxb('fx_floor2', HIT * [1, 1, 0] + (0, 0, .05))
for i in range(10):
    a = 2 * pi * i / 10
    r = A(cos(a), sin(a), 0)
    t = np.linspace(0, 1, 8)
    L = 1.75 if i % 2 else 1.15
    for kk, c0, c1, h_ in ((1, E1, E0, 0), (.5, E3, E2, .02)):
        g = sweep(HIT + (0, 0, .2 + h_) + np.outer(t * L * (.72 if kk < 1 else 1), r), UP, .23 * kk * (1 - t) ** .8 + .003, .005, 0, 6)
        g.col[:, :3] = ramp([(0, c0), (1, c1)], g.t); g.col[:, 3] = .95
        m.add(g.use('fx'), 'fx_star')
m.add(disc_ring(1.8, .22, 80, E3, E0, 1, .08).move(*(HIT + (0, 0, .1))), 'fx_ring')
m.add(disc_ring(2.0, .42, 80, E1, E0, .9, 0).move(*(HIT * [1, 1, 0] + (0, 0, .03))), 'fx_floor')
m.add(disc_ring(1.35, .20, 80, Y2, Y0, .95, .05).move(*(HIT * [1, 1, 0] + (0, 0, .05))), 'fx_floor2')
for j, (R0, w, turns, ph, cols) in enumerate(((1.15, .30, 1.15, 0, [(0, E0), (.5, E1), (1, E3)]), (.95, .20, 1.15, pi, [(0, Y0), (.6, Y1), (1, Y2)]))):   # the toss: two bands of light screw upwards
    b = f'fx_toss{j}'
    fxb(b, HIT * [1, 1, 0] + (0, 0, .05))
    t = np.linspace(0, 1, 46)
    a = ph + 2 * pi * turns * t - pi / 2
    R = R0 * (1 - .45 * t)
    P = HIT * [1, 1, 0] + np.stack([R * cos(a), R * sin(a), .15 + 3.3 * t ** 1.1], 1)
    ribbon(P, np.stack([cos(a), sin(a), 0 * a], 1), w, cols, .95, b, fade=.35)
    ribbon(P + np.stack([cos(a), sin(a), 0 * a], 1) * .02, np.stack([cos(a), sin(a), 0 * a], 1), w * .35, [(0, E3), (1, '#ffffff')], 1, b, fade=.3)


def cut_stone(R, H, c0, c1):
    """A cut stone with eight even sides, crisp facets."""
    a = np.arange(8) * pi / 4
    lv = [(0, -H), (R, -H * .15), (R, H * .12), (R * .58, H * .55), (0, H * .55)]
    v, f, col = [], [], []
    for i in range(4):
        for j in range(8):
            q = [np.append(np.array([cos(x), sin(x)]) * r, z) for (r, z), x in ((lv[i], a[j]), (lv[i], a[j] + pi / 4), (lv[i + 1], a[j] + pi / 4), (lv[i + 1], a[j]))]
            if lv[i][0] == 0:
                q = [q[0], q[2], q[3]]
            elif lv[i + 1][0] == 0:
                q = [q[0], q[1], q[2]]
            k = len(v)
            v += q; f.append(tuple(range(k, k + len(q))))
            c = mix(c0, c1, (.15, .45, .75, .95)[i] + (.12 if j % 2 else -.05))
            col += [np.append(c, 1)] * len(q)
    return Geo(v, f, col, 'gem', 5).surface('smooth')


GEMS = []
for i in range(10):                                                 # emeralds jump out of the ground
    a = 2 * pi * i / 10 + .2
    o = HIT * [1, 1, 0] + A(.55 * cos(a), .55 * sin(a), .25)
    GEMS.append((o, a))
    fxb(f'fx_gem{i}', o)
    s = (.17, .12)[i % 2]
    m.add(cut_stone(s, s * 1.25, *((EM1, '#4fe39a') if i % 3 else (AMB0, AMB1))).move(*o), f'fx_gem{i}')

# The shell shines: a clear glaze over both halves, a crown of light in the shape of the cut, and stars on the edges.
for q, n in ((1, '.L'), (-1, '.R')):
    fxb('fx_shine' + n, A(.13, .46, 2.22) * A(q, 1, 1), (0, .1, -.2), 'ely' + n)
    U_, V_ = np.meshgrid(np.linspace(.03, .97, 17), np.linspace(.02, .95, 25))
    P = elytron(U_, V_)
    P = P + (P - EC) * .165
    v = P.reshape(-1, 3) * A(q, 1, 1)
    f = [(i * 17 + j, i * 17 + j + 1, i * 17 + j + 18, i * 17 + j + 17) for i in range(24) for j in range(16)]
    d = (U_ * .9 + V_ * 1.0).ravel()
    band = np.exp(-((d - .85) / .20) ** 2)
    col = np.column_stack([mix(E2, '#ffffff', np.clip(band, 0, 1)), np.clip(.10 + .62 * band, 0, .8)])
    m.add(Geo(v, f, col, 'fx', 180), 'fx_shine' + n)
CC, CN = A(0, -.05, 1.05), unit(A(0, -.12, .99))
cx, cy = A(1, 0, 0), np.cross(CN, A(1, 0, 0))


def octa(R, w, cols, bone, h=0.0, al=(1, .15), cutc=.42, asp=1.0):
    """A frame in the outline of an emerald cut, bright on the outside."""
    k = 1 - cutc
    q = np.array([(1, k), (k, 1), (-k, 1), (-1, k), (-1, -k), (-k, -1), (k, -1), (1, -k)], float) * [1, asp]
    q = np.vstack([np.linspace(a_, b_, 5)[:-1] for a_, b_ in zip(q, np.roll(q, -1, 0))])
    v, col, n_ = [], [], len(q)
    for i, s in enumerate((R, R - w)):
        v.append(CC + np.outer(q[:, 0] * s, cx) + np.outer(q[:, 1] * s, cy) + CN * h)
        col.append(np.tile(np.append(rgb(cols[i]), al[i]), (n_, 1)))
    f = [(j, (j + 1) % n_, n_ + (j + 1) % n_, n_ + j) for j in range(n_)]
    m.add(Geo(np.vstack(v), f, np.vstack(col), 'fx', 180), bone)


for j, (R, w, cols) in enumerate(((1.86, .17, (E3, E0)), (1.74, .11, (E2, E0)), (1.58, .08, (Y2, Y0)))):
    fxb(f'fx_cut{j}', CC, CN * .3)
    octa(R, w, cols, f'fx_cut{j}', .42 * j)
for j, o in enumerate((A(.42, -1.02, 2.02), A(-.52, -.98, 1.35), A(.30, -.88, .85))):
    fxb(f'fx_glint{j}', o, CN * .2)
    for i in range(4):
        a = pi / 2 * i + .3
        t = np.linspace(0, 1, 7)
        L = .42 if i % 2 else .26
        g = sweep(o + np.outer(t * L, cx * cos(a) + cy * sin(a)), CN, .055 * (1 - t) ** .8 + .002, .004, 0, 6)
        g.col[:, :3] = ramp([(0, '#ffffff'), (1, E2)], g.t)
        m.add(g.use('fx'), f'fx_glint{j}')

# ---------------------------------------------------------------- poses
SIDE = {'.L': A(1, 1, 1), '.R': A(-1, 1, 1)}
BASE = dict(turn=0.0, hip=(0, .0, -.06), hrot=(2, 0, 0), chest=(3, 0, 0), head=(-32, 0, 12), jaw=0.0, ely=(0, 0, 0), wing=0.0, flap=0.0,
            fR=(-.52, -.20, 0), fL=(.52, .12, 0), yR=(0, 0, -16), yL=(0, 0, 20),
            wR=(-1.12, -.42, 1.10), hR=(-8, 0, 12), wL=(1.12, -.30, 1.08), hL=(-4, 0, -12), fist=0.0)


def curve(f, t):
    x = sorted(t)
    v = [np.atleast_1d(np.asarray(t[q], float)) for q in x]
    r = np.array([pchip(x, [q[i] for q in v], float(f)) for i in range(len(v[0]))])
    return r if len(r) > 1 else float(r[0])


def solver(L, keys, extra=None):
    tr = {}
    for f, d in keys.items():
        for k, v in d.items():
            tr.setdefault(k, {})[f] = v
    for k, v in BASE.items():
        t = tr.setdefault(k, {})
        t.setdefault(0, v); t.setdefault(L, v)

    def live(a, f):
        c = {k: curve(f, t) for k, t in tr.items()}
        Z = Quaternion(Vector((0, 0, 1)), math.radians(c['turn']))
        hip = np.array(Z @ Vector(c['hip']))
        a._set('hips', Z @ quat(c['hrot']), Vector(hip))
        a._set('chest', quat(c['chest'])); a._set('head', quat(c['head']))
        for n, s in SIDE.items():
            k = n[1]
            x, y, z = c['ely']
            a._set('ely' + n, quat((x, -y * s[0], z * s[0])))
            w = c['wing']
            a._set('wing' + n, quat((-62 * (1 - w) + c['flap'], 0, 0)), None, .25 + .75 * w)
            a._set('jaw' + n, quat((0, 0, s[0] * c['jaw'])))
            fr = Z @ quat(c['y' + k])
            an = Z @ Vector(c['f' + k]) + Vector((0, 0, AN[2]))
            a.reach('leg1' + n, 'leg2' + n, 'foot' + n, an, fr @ Vector((s[0] * .25, -1, 0)), fr)
            wr = Vector(hip) + Z @ Vector(c['w' + k])
            a.reach('arm1' + n, 'arm2' + n, 'hand' + n, wr, Z @ Vector((s[0] * 1, .9, -.1)), Z @ quat(c['h' + k]))
            a._set('fing' + n, quat((0, s[0] * -c['fist'], 0)))
            a._set('pad' + n, a.d('chest').to_quaternion().inverted() @ Quaternion().slerp(a.d('arm1' + n).to_quaternion() @ Quaternion(), 0) @ Quaternion() if 0 else Quaternion())
        if extra:
            extra(a, f, c)
    return live


SOFT = []
off = lambda k, *d: tuple(np.asarray(BASE[k], float) + d)
IDLE = 90
keys = {45: dict(hip=off('hip', .02, .01, -.045), chest=off('chest', 3.5, 0, 2), head=off('head', -2, 4, 5), jaw=9.0, ely=(6, 3, 0),
                 wR=off('wR', -.03, .0, .05), wL=off('wL', .03, 0, .05), fist=-14.0),
        68: dict(head=off('head', 1, -3, -4))}
m.clip('idle', IDLE, Act(m, IDLE, {}, solver(IDLE, keys), SOFT, True, 3).done(), loop=True)

# Attack: the shell opens, the wings blaze, he charges low over the ground and tosses the target with the horn.
ATT, HITF = 76, 30
OPEN = (34, 92, 22)
air = dict(fR=(-.42, -.30, .42), fL=(.42, -.10, .46), yR=(48, 0, -8), yL=(52, 0, 8))
keys = {
    7: dict(hip=(0, .10, -.18), chest=(16, 0, 0), head=(-8, 0, 0), ely=(0, 0, 0), wing=0.0, wR=(-1.10, -.15, .98), wL=(1.10, -.10, .98), fist=20.0, jaw=0.0),
    12: dict(ely=OPEN, wing=.75, hip=(0, .18, -.24), chest=(20, 0, 0), head=(4, 0, 0), jaw=14.0),
    17: dict(ely=OPEN, wing=1.0, flap=10.0, hip=(0, .32, -.27), hrot=(12, 0, 0), chest=(20, 0, 0), head=(16, 0, 0), wR=(-1.06, .42, 1.12), wL=(1.06, .46, 1.12), fR=BASE['fR'], fL=BASE['fL'], yR=BASE['yR'], yL=BASE['yL']),
    22: dict(flap=-14.0, hip=(0, -1.15, .08), hrot=(34, 0, 0), chest=(14, 0, 0), head=(14, 0, 0), wR=(-1.02, .55, 1.25), wL=(1.02, .55, 1.25),
             fR=(-.42, -.55, .34), fL=(.42, -.35, .40), yR=air['yR'], yL=air['yL']),
    27: dict(flap=12.0, hip=(0, -2.55, -.16), hrot=(26, 0, 0), chest=(20, 0, 0), head=(30, 0, 0), jaw=4.0, fR=(-.54, -2.95, 0), fL=(.54, -2.15, .05), yR=(0, 0, -14), yL=(10, 0, 18)),
    HITF: dict(flap=-20.0, hip=(0, -2.80, .02), hrot=(-6, 0, 0), chest=(-10, 0, 0), head=(-26, 0, 0), wR=(-1.22, -.10, 1.05), wL=(1.22, -.05, 1.05), fL=(.54, -2.15, 0), yL=(0, 0, 18)),
    33: dict(hip=(0, -2.80, .06), hrot=(-10, 0, 0), chest=(-16, 0, 0), head=(-40, 0, 0), jaw=24.0, wR=(-1.30, -.35, 1.66), wL=(1.30, -.30, 1.66), hR=(-60, 0, 10), hL=(-60, 0, -10)),
    43: dict(flap=6.0, hip=(0, -2.78, .02), hrot=(-9, 0, 0), chest=(-14, 0, 0), head=(-36, 0, 0), jaw=22.0, wR=(-1.30, -.32, 1.60), wL=(1.30, -.28, 1.60), hR=(-54, 0, 10), hL=(-54, 0, -10)),
    49: dict(flap=20.0, wing=1.0, ely=OPEN, hip=(0, -2.70, -.20), hrot=(8, 0, 0), chest=(8, 0, 0), head=(-10, 0, 0), jaw=0.0, wR=(-1.14, -.3, 1.0), wL=(1.14, -.3, 1.0), fR=(-.54, -2.95, 0), fL=(.54, -2.15, 0), hR=BASE['hR'], hL=BASE['hL'], yL=(0, 0, 18), yR=(0, 0, -14)),
    57: dict(flap=-16.0, hip=(0, -1.35, .42), hrot=(-4, 0, 0), chest=(4, 0, 0), fR=(-.46, -1.55, .55), fL=(.46, -1.25, .60), yR=(26, 0, -12), yL=(26, 0, 18)),
    65: dict(flap=10.0, wing=1.0, ely=OPEN, hip=(0, .0, -.16), hrot=(8, 0, 0), chest=(12, 0, 0), head=(-16, 0, 0), fR=BASE['fR'], fL=BASE['fL'], yR=BASE['yR'], yL=BASE['yL'], fist=16.0),
    71: dict(wing=.0, ely=(12, 5, 2), flap=0.0),
}
fx = {}
for n in SIDE:
    show(fx, 'fx_blaze' + n, (12, .2), (17, 1.0), (20, .86), (23, 1.08), (26, .92), (HITF, 1.12), (36, .85), (42, .7), (46, 0))
show(fx, 'fx_rush', (18, (1, .15, 1), (0, 0, 0)), (24, (1, .85, 1), (0, -.7, 0)), (28, (.9, 1, .9), (0, -1.5, 0)), (31, (.55, .8, .55), (0, -2.0, 0)), (32, 0, (0, -2.2, 0)))
show(fx, 'fx_star', (HITF - 1, .3), (HITF + 2, 1.1, (0, 0, 0), (0, 0, 0)), (HITF + 5, .95, (0, 0, 0), (0, 0, 10)), (HITF + 9, 0, (0, 0, 0), (0, 0, 24)))
show(fx, 'fx_ring', (HITF, .3), (HITF + 6, 1.15), (HITF + 9, 1.3), (HITF + 10, 0))
show(fx, 'fx_floor', (HITF - 1, .3), (HITF + 5, 1.05), (HITF + 9, 1.2), (HITF + 11, 0))
show(fx, 'fx_floor2', (HITF + 1, .3), (HITF + 7, 1.2), (HITF + 11, 1.45), (HITF + 12, 0))
for j in (0, 1):
    f = HITF - 1 + j * 2
    show(fx, f'fx_toss{j}', (f, (1, .12, 1), (0, 0, 0), (0, 0, -60)), (f + 4, (1.05, .85, 1.05), (0, 0, 0), (0, 0, 20)), (f + 8, (1, 1.05, 1), (0, 0, .2), (0, 0, 80)),
         (f + 12, (.55, 1.0, .55), (0, 0, .8), (0, 0, 130)), (f + 15, 0, (0, 0, 1.6), (0, 0, 170)))
for i, (o, a) in enumerate(GEMS):
    v = A(cos(a) * (1.5 + .5 * (i % 2)), sin(a) * (1.3 + .4 * (i % 3 == 0)), 0)
    T = 22 + 2 * (i % 3)
    for f in range(0, T + 1, 2):
        t = f / T
        z = (2.6 + .7 * (i % 3)) * 4 * t * (1 - t) - .05
        s = float(np.interp(t, [0, .12, .78, 1], [.4, 1.15, 1.0, 0]))
        d = fx.setdefault(HITF + f, {})[f'fx_gem{i}'] = dict(scale=max(s, HIDDEN), loc=tuple(v * t + A(0, 0, z)), rot=(300 * t * (1 if i % 2 else -1), 0, 200 * t))
    fx.setdefault(HITF - 1, {})[f'fx_gem{i}'] = dict(scale=HIDDEN)
m.clip('attack', ATT, Act(m, ATT, fx, solver(ATT, keys), SOFT, step=1).done(), hit=HITF)

# Defend: he turns his back and kneels; the shell takes the blow and shines like a stone.
DEF, G0, G1 = 68, 14, 46
kneel = dict(turn=180.0, hip=(0, .02, -.44), hrot=(10, 0, 0), chest=(22, 0, 0), head=(6, 0, 0), fR=(-.50, .42, 0), fL=(.54, -.34, 0), yR=(38, 0, -10), yL=(0, 0, 14),
             wR=(-.98, -.62, .92), wL=(.98, -.66, .92), fist=22.0, ely=(0, 0, 0))
push = {**kneel, 'hip': (0, -.10, -.48), 'chest': (27, 0, 0)}
keys = {3: dict(hip=(0, .02, -.14), turn=-6.0, chest=(10, 0, 0)),
        7: dict(turn=70.0, fR=(-.50, -.05, .22), fL=(.52, -.05, .0), hip=(0, 0, -.10)), 10: dict(turn=140.0, fR=(-.50, .30, .04), fL=(.54, -.24, .16), hip=(0, 0, -.22)),
        G0: kneel, 23: kneel, 26: push, 33: kneel, G1: kneel,
        G1 + 6: dict(turn=135.0, hip=(0, 0, -.18), fR=(-.50, .10, .18), fL=(.54, -.20, .0), yR=(0, 0, -12), head=(-8, 0, 0)), G1 + 11: dict(turn=45.0, hip=(0, 0, -.10), fR=(-.50, -.14, .0), fL=(.52, .06, .18)),
        G1 + 16: dict(turn=-4.0, hip=(0, 0, -.14), chest=(10, 0, 0), fR=BASE['fR'], fL=BASE['fL'])}
fx = {}
for n in SIDE:
    show(fx, 'fx_shine' + n, (G0 - 1, .97), (G1, 1), (G1 + 1, .97))
for j in range(3):
    f = G0 - 3 + 2 * j
    show(fx, f'fx_cut{j}', (f, .2, tuple(-CN * .5), (0, 0, 0)), (f + 5, 1.06, (0, 0, 0)), (f + 8, 1.0), (24, 1.0), (27, 1.14 - .05 * j, tuple(CN * .12 * (2 - j))), (32, 1.0, (0, 0, 0)), (G1 - 3, 1.0, (0, 0, 0)), (G1 + 3, 0, tuple(CN * .3)))
show(fx, 'fx_glint0', (G0 + 1, .2), (G0 + 4, 1.3, (0, 0, 0), (0, 0, 0)), (G0 + 9, 0, (0, 0, 0), (0, 40, 0)))
show(fx, 'fx_glint1', (24, .3), (27, 1.8, (0, 0, 0), (0, 0, 0)), (32, 0, (0, 0, 0), (0, 40, 0)))
show(fx, 'fx_glint2', (34, .2), (37, 1.3, (0, 0, 0), (0, 0, 0)), (42, 0, (0, 0, 0), (0, 40, 0)))
m.clip('defend', DEF, Act(m, DEF, fx, solver(DEF, keys), SOFT, step=1).done(), guard=(G0, G1))

# Summon: a stone among the grass. He lifts his head, stands up, tears the shell open over blazing wings, and closes it.
SUM = 64
crouch = dict(hip=(0, .08, -.44), hrot=(12, 0, 0), chest=(26, 0, 0), head=(26, 0, 0), fR=(-.50, -.32, 0), fL=(.54, .40, 0), yR=(0, 0, -12), yL=(38, 0, 12),
              wR=(-.92, -.62, .92), wL=(.92, -.60, .92), fist=22.0)
roar = dict(hip=(0, -.02, .0), hrot=(-6, 0, 0), chest=(-14, 0, 0), head=(-34, 0, 4), jaw=24.0, ely=OPEN, wing=1.0,
            wR=(-1.30, -.30, 1.62), wL=(1.30, -.26, 1.62), hR=(-56, 0, 10), hL=(-56, 0, -10), fist=18.0)
keys = {
    0: crouch, 11: {**crouch, 'hip': (0, .10, -.47), 'chest': (29, 0, 0)}, 16: dict(head=(-6, 0, 0), ely=(0, 0, 0), wing=0.0),
    22: dict(hip=(0, .02, -.16), hrot=(8, 0, 0), chest=(14, 0, 0), head=(-16, 0, 0), jaw=0.0, wR=(-1.10, -.30, 1.05), wL=(1.10, -.28, 1.05), ely=(10, 14, 4), wing=.25, fL=(.53, .24, .10), yL=(16, 0, 16)),
    28: {**roar, 'flap': -16.0, 'fL': BASE['fL'], 'yL': BASE['yL'], 'fR': (-.50, -.32, 0)}, 33: dict(flap=12.0), 38: {**roar, 'flap': -10.0, 'chest': (-12, 0, 0), 'head': (-36, 0, 8)},
    44: dict(fR=(-.51, -.26, .16), hip=(.05, .02, -.02), flap=6.0, wing=.9, ely=OPEN),
    49: dict(fR=BASE['fR'], hip=(0, 0, -.18), hrot=(6, 0, 0), chest=(12, 0, 0), head=(-22, 0, 8), jaw=6.0, wR=(-1.12, -.36, 1.0), wL=(1.12, -.30, 1.0), hR=BASE['hR'], hL=BASE['hL'], wing=.5, flap=0.0, ely=(24, 60, 14)),
    55: dict(ely=(0, 0, 0), wing=0.0, jaw=0.0)}
fx = {}
for n in SIDE:
    show(fx, 'fx_blaze' + n, (23, .2), (28, 1.1), (32, .9), (36, 1.05), (42, .7), (47, 0))
    show(fx, 'fx_shine' + n, (12, .97), (20, 1), (21, .97))
HOME = (0, -HIT[1], 0)
show(fx, 'fx_floor', (26, .3, HOME), (33, .95, HOME), (37, 1.1, HOME), (38, 0, HOME))
show(fx, 'fx_floor2', (48, .4, HOME), (53, 1.2, HOME), (57, 1.4, HOME), (58, 0, HOME))
m.clip('summon', SUM, Act(m, SUM, fx, solver(SUM, keys), SOFT, step=1).done())

if os.environ.get('COUNT'):
    n = {}
    for g in m.parts:
        k = max(g.w[1], key=lambda b: g.w[1][b].max()) if g.w[0] == 'map' else g.w[1][0]
        k = ''.join(c for c in k if not c.isdigit())
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print('COUNT', sorted(n.items(), key=lambda q: -q[1]))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=62, yaw=33, pitch=11, zoom=1.12), ao_tint='#0f3a48', ao=0 if '--draft' in sys.argv else .55)
