"""Mantissa, Orchid Duellist: an orchid mantis who fences with her forearms.

Seen from behind, five large petals on her back form one orchid: a high collar, two shoulder petals, two long coat tails,
with a gold column in the middle. All poses are solved from a few controls: hips, feet, wrists and blade directions.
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
                if b.startswith('fx') and all(hid(b, i + k) for k in (-1, 0, 1)):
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

m = Fig('mantissa', 'Mantissa, Orchid Duellist', attribute='WIND', type='Insect', level=6, atk=2400, defense=1700,
        accent='#ff5fa8', deck='Garden', role='medium', range='melee', reach=3.9,
        lore='She bows to every opponent, and it is the only slow thing she has ever done. '
             'The petals fall first, and the news of the duel comes after them.')

WHITE, CREAM, BLUSH, PINK, ROSE, MAG, WINE = '#fffafc', '#ffeef4', '#ffcfe2', '#ff9cc6', '#f4569b', '#cf1f74', '#7d0f4c'
IVORY0, IVORY1 = '#e6d6bd', '#fff8ea'
GOLD0, GOLD1 = '#d98a1c', '#ffd766'
L0, L1, L2, L3, L4 = '#1c5f2a', '#2f8034', '#469f3e', '#68ba4c', '#a9dc7c'
LEAFY = [(0, L0), (.25, L1), (.65, L2), (1, L3)]
PETAL = [(0, ROSE), (.16, PINK), (.42, BLUSH), (.75, WHITE), (1, WHITE)]

# ---------------------------------------------------------------- skeleton
HIP = A(0, 0, 1.15)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', HIP, HIP + (0, 0, .13), 'root')
m.bone('chest', (0, 0, 1.30), (0, 0, 1.75), 'hips')
m.bone('neck', (0, .0, 1.86), (0, -.01, 2.02), 'chest')
m.bone('head', (0, -.01, 2.02), (0, -.02, 2.30), 'neck')
SH, EL, WR = A(.195, .0, 1.765), A(.46, .10, 1.50), A(.66, -.20, 1.30)
B0, E0 = unit(A(.10, -1, .10)), unit(A(-.15, -.08, -1))          # blade direction and cutting side at rest
HJ, KN, AN, TO = A(.115, 0, 1.13), A(.205, -.17, .70), A(.215, .13, .345), A(.225, -.115, .045)
for q, n in ((A(1, 1, 1), '.L'), (A(-1, 1, 1), '.R')):
    m.bone('arm1' + n, SH * q, EL * q, 'chest'); m.bone('arm2' + n, EL * q, WR * q, 'arm1' + n)
    m.bone('blade' + n, WR * q, (WR + B0 * .5) * q, 'arm2' + n)
    m.bone('leg1' + n, HJ * q, KN * q, 'hips'); m.bone('leg2' + n, KN * q, AN * q, 'leg1' + n)
    m.bone('foot' + n, AN * q, TO * q, 'leg2' + n)
AB = [A(0, .06, 1.16), A(0, .30, 1.07), A(0, .54, 1.08), A(0, .75, 1.22), A(0, .86, 1.44)]
abd = m.chain('abd', AB, 'hips')

# ---------------------------------------------------------------- body
g = tube([(0, .01, 1.05), (0, 0, 1.13), (0, 0, 1.235), (0, -.005, 1.40), (0, -.005, 1.58), (0, .0, 1.735), (0, .0, 1.835), (0, -.002, 1.91), (0, -.008, 2.0), (0, -.012, 2.06)],
         [(.11, .11), (.150, .134), (.104, .098), (.138, .120), (.184, .146), (.180, .132), (.098, .090), (.058, .058), (.052, .052), (.055, .055)], 36, 5, sharp=180)
z = g.v[:, 2]
g.col[:, :3] = ramp([(1.05, L1), (1.20, L2), (1.35, L3), (1.7, L4), (1.84, L3), (1.92, L2), (2.05, L1)], z)
h, k, l = smoothstep(z, 1.20, 1.36), smoothstep(z, 1.80, 1.90), smoothstep(z, 1.97, 2.05)
m.add(weigh(g, hips=1 - h, chest=h * (1 - k), neck=k * (1 - l), head=k * l))


def trunk(a, z, off=0.0):
    """Point of the trunk at angle a (0 = front, + = her left) and height z."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    zz = [1.05, 1.13, 1.235, 1.40, 1.58, 1.735, 1.835, 1.91]
    rx, ry = (pchip(zz, q, z) + off for q in ([.11, .150, .104, .138, .184, .180, .098, .058], [.11, .134, .098, .120, .146, .132, .09, .058]))
    return np.stack([rx * sin(a), -ry * cos(a), z], -1)


def lay(a, z, W, thick=.016, cup=-.12, off=.010, stops=PETAL, bone='chest', sides=16, **kw):
    """A petal that follows the trunk: centre line angles a and heights z."""
    n = 16
    t = 1 - (1 - np.linspace(0, 1, n)) ** 1.5
    x = np.linspace(0, 1, len(a))
    A_, Z_ = np.interp(t, x, a), np.interp(t, x, z)
    P = trunk(A_, Z_, off)
    N = np.stack([sin(A_), -cos(A_), 0 * A_], 1)
    w = W * bud(n, .35, .4, .55)[1] / 2
    g = sweep(P, N, w, np.minimum(thick, w * .6), cup, sides, .004)
    m.add(tone(g, stops, **kw), bone)
    return P


# Fencing jacket: two breast petals that cross, a waist of green sepals.
JACK = [(0, L1), (.35, L2), (1, L3)]
lay([-1.25, -.75, -.12, .10], [1.77, 1.66, 1.50, 1.34], .25, stops=JACK, off=.012, rim=PINK, rimw=.10)
lay([1.25, .75, .12, -.16], [1.77, 1.66, 1.50, 1.32], .26, stops=JACK, off=.026, rim=PINK, rimw=.10)
# Over it the armour, in leaves that lie one on the other: a gorget, two breast plates with a rose edge, hip plates.
for i in range(7):
    a = 2 * pi * i / 7 + pi / 7
    r = A(sin(a), -cos(a), 0)
    m.add(tone(petal(r * [.105, .098, 0] + A(0, 0, 1.848), r * .80 - UP * .42, r * .5 + UP, .185, .165, 34, bud(12, .35, .75, .5), .020, -.22, 16), LEAFY, under=L0, rim=PINK, rimw=.08), 'chest')
for q in (1, -1):
    for k, (a, z, W) in enumerate((([.92, .84, .62, .38], [1.44, 1.40, 1.31, 1.245], .150), ([1.06, .92, .66, .40], [1.60, 1.545, 1.43, 1.345], .185))):
        lay([q * v for v in a], z, W, .030, -.20, .024 + .012 * k, stops=[(0, L0), (.5, L2), (1, L4)], rim=GOLD1 if k else ROSE, rimw=.10)
    m.add(tone(petal(A(q * .085, -.030, 1.868), (q, -.12, -.10), (0, -.45, 1), .27, .27, 46, bud(16, .40, .6, .5), .026, -.55, 22, 0, .006), LEAFY, under=L0, rim=GOLD1, rimw=.07), 'chest')
    for k, (a, z, L, W) in enumerate(((1.12, 1.150, .30, .24), (.66, 1.170, .25, .20))):
        r = A(q * sin(a), -cos(a), 0)
        m.add(tone(petal(r * [.118, .106, 0] + A(0, 0, z + .055), r * .62 - UP, r + UP * .2, L, W, 34, bud(15, .45, .45, .5), .026, -.24, 18, 14, .006), LEAFY, under=L0, rim=GOLD1, rimw=.07), 'hips')
for i in range(9):
    a = 2 * pi * (i + .5) / 9
    r = A(sin(a), -cos(a), 0)
    m.add(tone(petal(trunk(a, 1.205, -.006), r * .10 + UP, r, .19, .095, -10, bud(12, .75, .8, .35), .013, -.3, 14), [(0, L0), (.6, L1), (1, L2)]), 'chest')
g = lathe([(.095, 1.195), (.116, 1.202), (.124, 1.222), (.116, 1.242), (.095, 1.25)], 40, 3, sharp=180).paint(GOLD1).use('metal')
m.add(g, 'hips')

# Skirt: orchid petals around the hips, open at the front, and the striped lip as a sash.
SK = []
for j, (a, L, W, z0, r0, sl, bend) in enumerate(((.95, .56, .34, 1.185, .085, .62, 26), (1.75, .66, .38, 1.185, .085, .60, 24), (2.62, .60, .34, 1.180, .080, .50, 22))):
    for q, n in ((1, '.L'), (-1, '.R')):
        r = A(q * sin(a), -cos(a), 0)
        o, d = r * r0 + A(0, 0, z0), unit(r * sl - UP * .8)
        b = m.chain(f'skirt{j}', [o, o + d * L * .45, o + d * L * .95], 'hips', n)
        g = petal(o, d, r + UP * .7, L, W, bend, bud(17, .22, .35, .60), .020, -.22, 20, 40, .006)
        m.add(tone(g, PETAL, under=PINK, mid=PINK, midw=.05), bones=['hips'] + b, power=5)
        SK += b
for i in range(7):                                                # short upper tier
    a = 2 * pi * (i + .5) / 7 if i != 3 else pi
    a = [.62, 1.35, 2.15, pi, -2.15, -1.35, -.62][i]
    r = A(sin(a), -cos(a), 0)
    m.add(tone(petal(r * .075 + A(0, 0, 1.205), r * .9 - UP * .5, r * .6 + UP, .27, .22, 42, bud(14, .3, .45, .6), .016, -.25, 16), LEAFY, under=L0, rim=L4, rimw=.08), 'hips')
lip = m.chain('lip', [A(0, -.085, 1.18), A(0, -.16, .98), A(0, -.17, .76)], 'hips')
P = spline([(0, -.080, 1.19), (0, -.135, 1.10), (0, -.155, .98), (0, -.150, .86), (0, -.175, .77), (0, -.215, .72)], 5)
t = np.linspace(0, 1, len(P))
w = pchip([0, .2, .42, .68, .86, 1], [.035, .070, .060, .125, .110, .012], t)
g = sweep(P, (0, -1, .25), w, np.minimum(.014, w * .6), -.16, 24, .006)
g.col[:, :3] = ramp([(0, GOLD1), (.12, '#ffb36a'), (.3, ROSE), (.7, MAG), (1, ROSE)], g.t)
for c in (-.5, 0, .5):
    g.tint('#ffd9e8', smoothstep(np.abs(g.u - c), .13, .05) * smoothstep(g.t, .30, .45) * smoothstep(g.t, .95, .80) * g.top * .85)
m.add(g, bones=['hips'] + lip, power=5)

# Abdomen: six smooth shells, one over the other, curling up behind her.
C = spline(AB, 12)
s = np.linspace(0, 1, len(C))
T, S, N = frame_along(C, (0, 0, 1))
at = lambda q: tuple(np.array([np.interp(q, s, X[:, k]) for k in range(3)]) for X in (C, T, N))
RA = lambda q: float(pchip([0, .2, .5, .8, 1.0], [.075, .125, .135, .095, .035], q))
for i in range(6):
    a, b = i / 6 * .94, (i + 1.35) / 6 * .94
    b = min(b, 1)
    rows, cols = [], []
    aa = np.linspace(0, 2 * pi, 28, endpoint=False)
    for u, k in ((0, .80), (.2, .93), (.5, 1.02), (.8, 1.05), (.94, 1.03), (1.0, .97), (.97, .88), (.7, .80)):
        c, t_, n_ = at(a + (b - a) * u)
        r = RA(min(a + (b - a) * u, 1)) * k + .004 * (i % 2 == 0)
        x = np.cross(t_, n_)
        rows.append(c + np.outer(r * cos(aa) * 1.12, x) + np.outer(r * .9 * sin(aa), n_))
        base = mix(mix(L3, L1, i / 6), L0, smoothstep(u, .74, .90) * .85)
        cols.append(np.tile(base, (28, 1)))
    g = rings(rows, True)
    g.col[:-2, :3] = np.vstack(cols)
    g.tint(L4, np.concatenate([np.tile(smoothstep(sin(aa), .90, 1.0) * .55, 8), [0, 0]]))
    qa = np.clip((a + b) / 2 * 4, 0, 3.999)
    m.add(g, abd[int(qa)])
m.add(tone(petal(AB[-1] - unit(AB[-1] - AB[-2]) * .03, AB[-1] - AB[-2], (0, 1, -.3), .16, .075, 12, bud(12, .9, .7, .35), .05, 0, 14), [(0, L1), (.5, ROSE), (1, MAG)]), abd[-1])

# ---------------------------------------------------------------- the orchid on her back
O = A(0, .125, 1.70)
BIG = lambda n=20: bud(n, .18, .22, .56)
VEIN = [(0, MAG), (.10, ROSE), (.30, PINK), (.60, BLUSH), (.85, WHITE), (1, WHITE)]


def orchid(o, d, nrm, L, W, bend, shape, bones, curl=0, power=6, veins=2, thick=.024, green=False):
    g = petal(o, d, nrm, L, W, bend, shape, thick, -.16, 26, curl, .008)
    tone(g, LEAFY if green else VEIN, under=L1 if green else '#ffb9d8', **(dict(rim=PINK, rimw=.07) if green else {}))
    for i in range(-veins, veins + 1):                            # clean veins that fan out from the heart
        c = i / (veins + .9) * smoothstep(g.t, -.1, .45)
        g.tint(L4 if green else ROSE, smoothstep(np.abs(g.u - c), .085, .02) * smoothstep(g.t, .80, .35) * (.35 if green else .75))
    m.add(g, **(dict(bone=bones) if isinstance(bones, str) else dict(bones=bones, power=power)))
    return g


m.bone('collar', O + (0, .0, .08), O + (0, .22, .50), 'chest')
orchid(O + (0, .01, .06), (0, .50, .87), (0, 1, -.4), .66, .40, 10, bud(20, .55, .30, .50), 'collar', -22, green=True)
for q, n in ((1, '.L'), (-1, '.R')):
    d = A(q * .86, .34, .40)
    m.bone('mantle' + n, O + (q * .05, .0, .03), O + unit(d) * .55, 'chest')
    orchid(O + (q * .045, .012, .03), d, (-q * .35, .75, .70), .70, .62, 26, bud(20, .08, .16, .60), 'mantle' + n, -12, veins=3)
    d = A(q * .36, .42, -.83)
    p = O + A(q * .035, .02, -.05)
    b = m.chain('tail', [p, p + unit(d) * .36, p + unit(d) * .72, p + unit(d) * 1.05], 'chest', n)
    orchid(p, d, (q * .10, 1, .30), 1.10, .36, 4, bud(24, .62, .25, .46), b, 34, green=True)
g = tube([O + (0, -.02, -.03), O + (0, .05, .0), O + (0, .10, .035), O + (0, .115, .085)], [.045, .062, .052, .028], 22, 5, sharp=180)
m.add(g.grad(GOLD0, GOLD1, 'z').use('metal'), 'chest')
m.add(lathe([(0, -.05), (.026, -.03), (.034, 0), (.024, .035), (0, .075)], 22, 4, sharp=180).aim(O + A(0, .135, .03), (0, .5, .87)).grad(MAG, '#ff8fc0', 'z').use('gem').surface('smooth'), 'chest')
for q in (1, -1):
    m.add(tone(petal(O + (q * .02, .05, -.02), (q * .8, .55, -.25), (0, .6, .8), .17, .12, 30, bud(12, .2, .5, .6), .014, .2, 14), [(0, GOLD1), (.4, ROSE), (1, MAG)]), 'chest')

# ---------------------------------------------------------------- head: a closed fencing mask in the long triangle of a mantis
HD = A(0, -.035, 2.13)
FZ = [-.225, -.195, -.14, -.06, .0, .05, .095, .125]


def face(a, z, off=0.0):
    """Point of the head at angle a (0 = front, + = her left) and height z over its middle; a soft keel runs down the front."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    q = lambda v: pchip(FZ, v, z)
    rx, ry, cy = q([.012, .030, .054, .096, .132, .148, .132, .080]), q([.014, .032, .052, .076, .092, .098, .086, .054]), q([-.080, -.074, -.056, -.030, -.010, .002, .010, .014])
    keel = .013 * np.exp(-(a / .20) ** 2) * smoothstep(z, .11, .0)
    return HD + np.stack([(rx + off) * sin(a), cy - (ry + off + keel) * cos(a), z], -1)


def mask(x, z, off=0.0):
    """The same by metres across the face, so that ornaments keep their shape."""
    return face(np.asarray(x, float) / np.maximum(pchip(FZ, [.03, .04, .058, .092, .118, .128, .115, .08], z), .03), z, off)


aa = np.linspace(0, 2 * pi, 40, endpoint=False)
g = rings([face(aa, z) for z in np.linspace(FZ[0], FZ[-1], 22)], True)
g.col[:, :3] = ramp([(-.2, L1), (0, L2), (.12, L3)], g.v[:, 2] - HD[2])
m.add(g, 'head')
# The mask itself: ivory enamel with a rolled gilded edge.
MZ = np.linspace(-.219, .112, 26)
ML = pchip([-.225, -.15, -.04, .04, .112], [1.25, 1.30, 1.42, 1.30, .85], MZ)
s_ = np.linspace(-1, 1, 33)
rows = [face(s_ * l, z, .011 * (1 - np.abs(s_) ** 10) * min(1, 8 * (.115 - z) / .33 + .2)) for z, l in zip(MZ, ML)]
f = [(i * 33 + j, i * 33 + j + 1, (i + 1) * 33 + j + 1, (i + 1) * 33 + j) for i in range(25) for j in range(32)]
g = Geo(np.vstack(rows), f, sharp=180)
g.col[:, :3] = ramp([(-.22, IVORY0), (-.05, IVORY1), (.12, IVORY1)], g.v[:, 2] - HD[2])
m.add(g.use('bone').surface('smooth'), 'head')
for sgn in (1, -1):
    P = face(sgn * ML, MZ, .006)
    m.add(rod(P, .0085, 10, 2).grad(GOLD0, GOLD1, 'z').use('metal'), 'head')
m.add(rod(face(np.linspace(-ML[-1], ML[-1], 13), MZ[-1], .006), .0085, 10, 2).paint(GOLD1).use('metal'), 'head')
m.add(tone(petal(HD + A(0, -.092, -.196), (0, -.10, -1), (0, -1, .1), .062, .040, 0, bud(10, .8, .8, .3), .034, 0, 14), [(0, GOLD0), (1, GOLD1)]).use('metal'), 'head')
# Rose enamel: a drop on the brow, two long panels down the cheeks, barred like a fencer's visor.
m.add(onto(flat(spline([(0, -.040), (.017, .020), (.030, .066), (.018, .092), (0, .098), (-.018, .092), (-.030, .066), (-.017, .020), (0, -.040)], 4)[:-1], .006, .005, 4), lambda x, z: mask(x, z, .011)).grad(ROSE, MAG, 'z').use('gem').surface('smooth'), 'head')
for q in (1, -1):
    o = spline([(.016, -.186), (.034, -.160), (.066, -.108), (.106, -.050), (.092, -.040), (.052, -.052), (.026, -.066), (.019, -.120), (.016, -.186)], 4)[:-1] * [q, 1]
    m.add(onto(flat(o, .005, .004, 4), lambda x, z: mask(x, z, .010)).grad(WINE, MAG, 'z', -.19 + HD[2], -.04 + HD[2]).use('gem').surface('smooth'), 'head')
    for z, x0, x1 in ((-.074, .026, .072), (-.096, .024, .060), (-.118, .022, .048), (-.140, .021, .036)):      # slim gilded bars inside the panel
        x = np.linspace(x0, x1, 8)
        m.add(rod(mask(q * x, z + (x - x0) * .45, .0165), .0036 * sin(pi * np.linspace(.10, .90, 8)) ** .5, 8, 2).paint(GOLD1).use('metal'), 'head')

# Compound eyes: long dark almonds that rise outwards, smooth facets, and one narrow line of light.
def eye(q, r, t_, lift=0.0):
    """Point of the eye dome: r 0..1 from the middle to the rim, angle t_ (0 = the outer, upper end)."""
    u, v = .102 * r * cos(t_), .047 * r * sin(t_) * (1 - .22 * cos(t_))
    d, w_ = A(.60, .80), A(-.80, .60)
    x, z = .098 + u * d[0] + v * w_[0], .030 + u * d[1] + v * w_[1]
    P = mask(q * x, np.minimum(z, .124), .008)
    n = unit(A(q * .80, -.60, .06))
    return P + np.multiply.outer(.036 * np.sqrt(np.maximum(1 - np.asarray(r) ** 2, 0)) + lift, n), u, v


hexes = np.array([(i * .031 + (j % 2) * .0155, j * .0268) for i in range(-7, 8) for j in range(-5, 6)])
for q, n in ((1, '.L'), (-1, '.R')):
    NR, NA = 20, 72
    t_ = np.linspace(0, 2 * pi, NA, endpoint=False)
    rows, cols = [], []
    for r in sin(np.linspace(pi / 2, .0, NR))[:-1]:
        _, u, v = eye(q, r, t_)
        d = np.sort(np.linalg.norm(np.stack([u, v], -1)[:, None] - hexes[None], axis=2), axis=1)
        edge = smoothstep(d[:, 1] - d[:, 0], .0062, .0008)
        P, _, _ = eye(q, r, t_, 0)
        rows.append(P)
        cols.append(ramp([(-.10, '#5a1238'), (.0, '#3b1030'), (.10, '#1d3a2c')], u) * (1 - .5 * edge[:, None]) + rgb('#d0609a') * .5 * edge[:, None])
    g = rings(rows + [eye(q, 0, np.zeros(1))[0]], False)
    g.col[:-1, :3], g.col[-1, :3] = np.vstack(cols), rgb('#3b1030')
    if q > 0:
        g.f = [tuple(reversed(k_)) for k_ in g.f]
    m.add(g.use('bone').surface('smooth'), 'head')
    P = np.array([eye(q, math.hypot(x, .24), math.atan2(.24, x), .0015)[0] for x in np.linspace(-.80, .76, 21)])
    m.add(sweep(P, (q * .80, -.60, .06), .0062 * sin(pi * np.linspace(.03, .97, 21)) ** .7 + .0005, .0035, 0, 10).paint('#ff8cc0').use('glow:#ff8cc0'), 'head')
    P = eye(q, np.ones(41), np.linspace(0, 2 * pi, 41))[0]
    m.add(rod(P, .0075, 10, 1).paint(GOLD1).use('metal'), 'head')
    P = np.array([eye(q, 1.03, x, .010)[0] for x in np.linspace(-.25, pi + .10, 30)])           # the brow, low towards the nose
    m.add(tone(sweep(P, (q * .5, -.75, .55), .001 + .019 * sin(pi * np.linspace(.01, .99, 30)) ** .8, .009, .1, 14), [(0, L1), (1, L2)]), 'head')
    b = m.chain('ant', [HD + A(q * .045, -.055, .105), HD + A(q * .13, -.10, .36), HD + A(q * .27, .10, .56), HD + A(q * .38, .42, .60)], 'head', n)
    P = [HD + A(q * .045, -.045, .100), HD + A(q * .085, -.105, .24), HD + A(q * .15, -.075, .40), HD + A(q * .245, .06, .54), HD + A(q * .33, .25, .60), HD + A(q * .39, .42, .585)]
    g = rod(P, [.019, .0155, .0135, .012, .011, .010], 12, 6)
    m.add(g.grad(L1, L0, 'y', -.1, .4), bones=b, power=6)
    m.add(tone(petal(np.array(P[-1]) - unit(P[-1] - P[-2]) * .02, P[-1] - P[-2], (0, -.1, 1), .13, .036, 8, bud(12, .8, .4, .45), .024, 0, 12), [(0, GOLD0), (1, GOLD1)]).use('metal'), b[-1])
for q, L, W, el in ((1, .27, .13, .40), (-1, .27, .13, .40), (0, .36, .16, .55)):     # a crest of petals swept back like a plume
    m.add(tone(petal(HD + A(q * .055, .005, .100), (q * .42, 1 - el, el), (q * .1, -.3, 1), L, W, -4, bud(16, .7, .55, .45), .020, -.2, 18, 40, .005), [(0, L1), (.35, L2), (.7, PINK), (1, ROSE)] if q else [(0, WINE), (.4, MAG), (.8, ROSE), (1, PINK)], under=MAG), 'head')

# ---------------------------------------------------------------- arms and blades
SAB = 1.16                                                         # length of a blade


def limb(P, r, col, bones, power=7, sides=20):
    g = rod(P, r, sides, 6)
    g.col[:, :3] = ramp(col, np.clip(((g.v - P[0]) @ unit(A(*P[-1]) - P[0])) / np.linalg.norm(A(*P[-1]) - P[0]), 0, 1))
    m.add(g, bones=bones, power=power, mirror=True)


def both_(g, bone):
    m.add(g, bone, mirror=True)


limb([SH + (-.05, 0, 0), SH, (SH + EL) / 2 + (0, .006, .004), EL], [.070, .080, .066, .054], [(0, L3), (.6, L2), (1, L1)], ['chest', 'arm1.L', 'arm2.L'], 8)
limb([EL, EL * .72 + WR * .28 + (.012, .010, 0), EL * .35 + WR * .65, WR], [.054, .072, .062, .044], [(0, L1), (.4, L3), (1, L2)], ['arm1.L', 'arm2.L'], 9)
u1, u2 = unit(EL - SH), unit(WR - EL)
for i, (k, L, W) in enumerate(((.50, .24, .24), (.22, .28, .29), (-.08, .32, .34))):      # shoulder armour: three petals, the upper over the lower
    o = SH + u1 * (k * .37 - .03) + unit(A(.1, -.55, .85)) * (.052 + .012 * i)
    both_(tone(petal(o, u1 * .85 + UP * .35, UP + u1 * -.3 + A(.1, -.75, 0), L, W, 38, bud(15, .35, .7, .5), .026, -.62, 22, 0, .006), PETAL if i == 1 else LEAFY, under=PINK if i == 1 else L0, rim=None if i == 1 else GOLD1, rimw=.06), 'arm1.L')
n2 = unit(A(.75, .30, .55) - u2 * np.dot(A(.75, .30, .55), u2))
both_(tone(petal(EL + u2 * .30 + n2 * .050, -u2 + n2 * .16, n2, .44, .24, 0, bud(16, .55, .55, .42), .018, -.25, 18, 26), LEAFY, under=L0, mid=L4, midw=.05), 'arm2.L')
both_(tone(petal(EL - u2 * .085 + A(.030, .050, .010), u2, A(.55, .80, .1), .19, .125, 30, bud(12, .5, .6, .5), .022, -.35, 16), LEAFY, under=L0, rim=GOLD1, rimw=.07), 'arm2.L')
g = lathe([(.036, -.034), (.062, -.028), (.070, 0), (.062, .028), (.036, .034)], 28, 3, sharp=180).aim(WR - u2 * .015, B0).paint(GOLD1).use('metal')
both_(g, 'blade.L')
# The blade: a long petal of steel, pearl along the back, rose along the edge, bending towards the cut.
t = 1 - (1 - np.linspace(0, 1, 30)) ** 1.35
an = np.radians(-14 + 62 * t ** 1.25)
fine = np.linspace(0, 1, 200)
af = np.radians(-14 + 62 * fine ** 1.25)
Q = np.cumsum(np.outer(cos(af), B0) + np.outer(sin(af), E0 - B0 * np.dot(E0, B0)), 0) / 200 * SAB
P = WR + np.stack([np.interp(t, fine, Q[:, k]) for k in range(3)], 1)
side = np.cross(B0, E0)
edge_ = -np.outer(sin(an), B0) + np.outer(cos(an), E0)
w = pchip([0, .07, .16, .45, .75, .92, 1], [.036, .060, .108, .124, .094, .046, .003], t)
k = 18
aa = np.linspace(0, 2 * pi, k, endpoint=False)
rows, cols = [], []
for i in range(len(P)):
    x = cos(aa)                                                    # +1 = the edge
    th = np.minimum(.032, w[i] * .5) * np.where(x > 0, (1 - x) ** .75 * .9 + .1 * (1 - x ** 8), (1 - np.abs(x) ** 2.6) ** .5)
    rows.append(P[i] + np.outer(w[i] * x, edge_[i]) + np.outer(th * np.sign(sin(aa) + 1e-9) * (np.abs(sin(aa)) > 1e-6), side))
    c = np.tile(ramp([(0, L1), (.35, L2), (.75, L3), (1, L4)], t[i]), (k, 1))
    e = smoothstep(x, .35, .72)[:, None]
    cols.append(c * (1 - e) + ramp([(0, PINK), (.4, ROSE), (1, MAG)], t[i]) * e)
g = rings(rows, True, 60)
g.col[:-2, :3] = np.vstack(cols); g.col[-2:, :3] = [rgb(PINK), rgb(MAG)]
BLADE_PATH, BLADE_W, BLADE_E = P.copy(), w.copy(), edge_.copy()
both_(g.use('bone'), 'blade.L')
P_ = P + edge_ * (w * .97)[:, None]                                   # a gilded edge all along the cut, and a gilded rib down the middle
both_(sweep(P_[2:], side, np.minimum(.013, w[2:] * .5), .0075 * np.minimum(1, w[2:] / .05), 0, 10).grad(GOLD0, GOLD1, 'z').use('metal'), 'blade.L')
for q_ in (1, -1):
    both_(rod((P - edge_ * (w * .30)[:, None] + side * q_ * (np.minimum(.032, w * .5) * .94)[:, None])[3:-3], .0075 * sin(pi * np.linspace(.06, .97, len(P) - 6)) ** .6, 8, 1).paint(GOLD1).use('metal'), 'blade.L')
for i, (q, L) in enumerate(((.05, .13), (.13, .15), (.215, .12))):  # three round thorns on the back of the grip
    j = int(np.argmin(np.abs(t - q)))
    o = P[j] - edge_[j] * w[j] * .7
    both_(tube([o, o - edge_[j] * L * .45 + B0 * L * .2, o - edge_[j] * L * .75 + B0 * L * .75], [.026, .019, .006], 14, 5, sharp=180).grad(L0, L2, -edge_[j]).use('bone'), 'blade.L')

# ---------------------------------------------------------------- legs
limb([HJ + (-.02, 0, .03), HJ, (HJ + KN) / 2 + (.012, -.012, 0), KN], [.096, .104, .084, .056], [(0, L2), (.5, L3), (1, L1)], ['hips', 'leg1.L', 'leg2.L'], 8)
limb([KN, KN * .68 + AN * .32 + (0, .020, 0), KN * .3 + AN * .7, AN], [.056, .072, .048, .038], [(0, L1), (.4, L3), (1, L2)], ['leg1.L', 'leg2.L', 'foot.L'], 9)
u1, u2 = unit(KN - HJ), unit(AN - KN)
n1 = unit(A(1, .55, .1) - u1 * np.dot(A(1, .55, .1), u1))
both_(tone(petal(HJ + u1 * .03 + n1 * .075, u1 + n1 * .30, n1, .47, .36, 22, bud(18, .22, .35, .60), .022, -.26, 22, 24, .006), LEAFY, under=L0, mid=L4, midw=.05, rim=PINK, rimw=.07), 'leg1.L')
n2 = unit(A(.25, -1, .2) - u2 * np.dot(A(.25, -1, .2), u2))
both_(tone(petal(KN - u2 * .085 + n2 * .058, u2 + n2 * .02, n2, .40, .185, 4, bud(16, .75, .65, .35), .018, -.35, 18, 22), LEAFY, under=L0), 'leg2.L')
P = spline([AN + (0, .004, .02), AN + (0, -.01, -.03), (AN + TO) / 2 + (0, .010, -.006), TO + (.0, .035, .010), TO + (.004, -.055, -.006), TO + (.006, -.150, -.026)], 5)
n = len(P)
x = np.linspace(0, 1, n)
g = sweep(P, (0, -1, .8), pchip([0, .2, .5, .72, .88, 1], [.040, .043, .044, .062, .050, .008], x), pchip([0, .2, .5, .72, .88, 1], [.033, .034, .032, .034, .022, .006], x), 0, 20)
both_(tone(g, [(0, L2), (.5, L1), (1, L0)]), 'foot.L')
both_(tone(petal(AN + (0, -.028, .035), unit(TO - AN) + A(0, -.2, 0), (0, -1, .8), .24, .135, -8, bud(14, .6, .6, .4), .015, -.4, 16, -20), [(0, ROSE), (.4, PINK), (1, BLUSH)], under=PINK), 'foot.L')

# The head is modelled small and grown here, with its feelers.
K0 = A(0, -.012, 2.045)
for g_ in m.parts:
    if g_.w[0] != 'map' and g_.w[1][0].startswith(('head', 'ant')):
        g_.v = K0 + (g_.v - K0) * 1.2
for b, (h, t, q) in list(m.bones.items()):
    if b.startswith('ant'):
        m.bones[b] = (K0 + (h - K0) * 1.2, K0 + (t - K0) * 1.2, q)

# ---------------------------------------------------------------- effects

HIT = A(0, -3.75, 1.30)
F0, F1, F2, F3 = '#ff3f9b', '#ff86c0', '#ffc6e2', '#fff4fa'
fxb = lambda n, h, t=(0, 0, .2): m.bone(n, h, np.asarray(h, float) + t, 'root')
rs = np.random.RandomState(4)


def loose(o, d, n_, L, bone, k=0):
    """A loose orchid petal: solid, so that it throws a shadow."""
    g = petal(np.asarray(o, float) - unit(d) * L * .5, d, n_, L, L * .78, 34, bud(14, .06, .35, .6), .016, -.30, 14)
    m.add(tone(g, [[(0, MAG), (.3, ROSE), (1, PINK)], [(0, ROSE), (.4, PINK), (1, WHITE)]][k % 2], under=PINK), bone)


NP = 18
PT = []
for i, n in enumerate(fib(NP, 1.1)):                                # the petals that hang in the air
    o = HIT + n * A(1.30, .95, .75)
    PT.append(o)
    fxb(f'fx_pt{i}', o)
    loose(o, (sin(2.4 * i), cos(2.4 * i), .5 * sin(1.7 * i)), (.4 * sin(i), .4 * cos(3 * i), 1), .27 + .05 * (i % 3), f'fx_pt{i}', i)


def cut(o, ang, L, W, bow, bone, tilt=0):
    """One great cut seen from above: a white core in a rose crescent, pointed at both ends."""
    d = A(cos(math.radians(ang)), sin(math.radians(ang)), tilt)
    s_ = unit(np.cross(UP, d))
    t = np.linspace(-1, 1, 34)
    for w, c0, c1, h, al in ((1.0, F0, F1, -.012, .80), (.62, F1, F2, .0, .95), (.30, F3, F3, .012, 1)):
        P = o + np.outer(t * L / 2, d) + np.outer(bow * (1 - t * t), s_) + A(0, 0, h)
        g = sweep(P, UP, W * w / 2 * np.maximum(1 - np.abs(t) ** 2.2, .004), .004, 0, 6)
        g.col[:, :3] = ramp([(0, c0), (.5, c1), (1, c0)], g.t)
        g.col[:, 3] = al
        m.add(g.use('fx'), bone)


for n, a_, bw, z in (('fx_cutA', 38, .55, .06), ('fx_cutB', 142, -.55, .0)):
    d = A(cos(math.radians(a_)), sin(math.radians(a_)), 0)
    fxb(n, HIT + (0, 0, z), d * .3)
    cut(HIT + (0, 0, z), a_, 4.3, .62, bw, n)
    fxb(n.replace('cut', 'thin'), HIT + (0, 0, z), d * .3)
fxb('fx_star', HIT + (0, 0, .15)); fxb('fx_ring', HIT + (0, 0, -.2)); fxb('fx_floor', HIT * [1, 1, 0] + (0, 0, .03))
for i in range(8):
    a_ = 2 * pi * i / 8 + pi / 8
    r = A(cos(a_), sin(a_), 0)
    t = np.linspace(0, 1, 8)
    L = 1.15 if i % 2 else .75
    g = sweep(HIT + (0, 0, .15) + np.outer(t * L, r), UP, .15 * (1 - t) ** .8 + .003, .005, 0, 6)
    g.col[:, :3] = ramp([(0, F3), (.4, F2), (1, F0)], g.t); g.col[:, 3] = .95
    m.add(g.use('fx'), 'fx_star')
m.add(disc_ring(1.5, .20, 72, F3, F0, 1, .08).move(*(HIT + (0, 0, -.2))), 'fx_ring')
m.add(disc_ring(1.7, .34, 72, F1, F0, .85, 0).move(*(HIT * [1, 1, 0] + (0, 0, .03))), 'fx_floor')
for q, n in ((1, 'fx_dashL'), (-1, 'fx_dashR')):                    # her way across the floor
    fxb(n, (q * .30, .2, 1.1), (0, -.3, 0))
    t = np.linspace(0, 1, 26)
    P = np.stack([q * (.30 + .42 * sin(pi * t)), .2 - 2.7 * t, 1.15 + .25 * sin(2 * pi * t) * q], 1)
    g = sweep(P, (0, 0, 1), .11 * sin(pi * t) ** .8 + .003, .005, 0, 6)
    g.col[:, :3] = ramp([(0, F0), (.6, F1), (1, F3)], g.t); g.col[:, 3] = .8 * sin(pi * np.clip(g.t, 0, 1)) ** .5
    m.add(g.use('fx'), n)
for j, (R, z, n_, s0) in enumerate(((1.42, .75, 11, 1), (1.22, 1.45, 9, -1))):       # the whirl: two rings of petals that turn against each other
    b = f'fx_whirl{j}'
    fxb(b, (0, -.05, z))
    for i in range(n_):
        a_ = 2 * pi * i / n_
        r = A(cos(a_), sin(a_), 0)
        tt = A(-sin(a_), cos(a_), 0) * s0
        loose(r * R + (0, -.05, z + .10 * sin(2 * a_ + j)), tt + r * .25, r * .55 + UP, .40, b, i)
    for k_ in range(3):
        a_ = np.linspace(0, 2 * pi / 3 * .92, 24) + 2 * pi * k_ / 3
        P = np.stack([(R + .14) * cos(a_), (R + .14) * sin(a_) - .05, np.full(24, z - .05)], 1)
        t = np.linspace(0, 1, 24)
        g = sweep(P, UP, .075 * sin(pi * t) ** .7 + .003, .004, 0, 6)
        g.col[:, :3] = ramp([(0, F1), (1, F3)], g.t); g.col[:, 3] = .85 * sin(pi * np.clip(g.t, 0, 1)) ** .5
        m.add(g.use('fx'), b)
X = A(0, -.92, 1.62)
fxb('fx_spark', X)
for i in range(4):
    a_ = pi / 4 + pi / 2 * i
    r = A(cos(a_), 0, sin(a_)) * [1, 1, .9] + A(0, .25 * sin(a_), 0)
    t = np.linspace(0, 1, 7)
    g = sweep(X + np.outer(t * .55, r), (0, -.6, 1), .07 * (1 - t) ** .8 + .002, .004, 0, 6)
    g.col[:, :3] = ramp([(0, F3), (1, F0)], g.t)
    m.add(g.use('fx'), 'fx_spark')

# ---------------------------------------------------------------- poses

BASE = dict(hip=(0, .02, -.12), hrot=(6, 0, 26), chest=(2, 0, 4), neck=(-2, 0, -8), head=(-20, 0, -14), coil=0.0,
            fR=(-.13, -.44, 0), fL=(.23, .34, 0), yR=(0, 0, -4), yL=(0, 0, 42),
            wR=(-.40, -.58, 1.46), dR=(-.02, -.86, .50), eR=(.05, -.50, -.86),
            wL=(.70, .30, 1.90), dL=(.34, .16, .92), eL=(-.05, -.95, .05))
SIDE = {'.L': A(1, 1, 1), '.R': A(-1, 1, 1)}


def curve(f, t):
    x = sorted(t)
    v = [np.atleast_1d(np.asarray(t[q], float)) for q in x]
    r = np.array([pchip(x, [q[i] for q in v], float(f)) for i in range(len(v[0]))])
    return r if len(r) > 1 else float(r[0])


def frame2(d, e):
    d = unit(d); e = unit(np.asarray(e, float) - d * np.dot(e, d))
    return Matrix((d, e, np.cross(d, e))).transposed()


def solver(L, keys, extra=None, loop=False):
    """keys: {frame: {control: value}}. Controls that are not named stay as in BASE at both ends."""
    tr = {}
    for f, d in keys.items():
        for k, v in d.items():
            tr.setdefault(k, {})[f] = v
    for k, v in BASE.items():
        t = tr.setdefault(k, {})
        t.setdefault(0, v); t.setdefault(L, v)

    def live(a, f):
        c = {k: curve(f, t) for k, t in tr.items()}
        hip = A(*c['hip'])
        a._set('hips', quat(c['hrot']), Vector(hip))
        a._set('chest', quat(c['chest'])); a._set('neck', quat(c['neck'])); a._set('head', quat(c['head']))
        for i, b in enumerate(abd):
            a._set(b, quat((c['coil'] * (.5 + .3 * i), 0, 0)))
        for n, s in SIDE.items():
            k = n[1]
            fr = quat(c['y' + k])
            toe = A(TO[0] * 0, 0, 0) + c['f' + k]                      # the ball of the foot stands here
            an = Vector(toe) + A2V(A(0, 0, TO[2])) + fr @ Vector((AN - TO) * s)
            pole = fr @ Vector((s[0] * .35, -1, 0))
            a.reach('leg1' + n, 'leg2' + n, 'foot' + n, an, pole, fr)
            wr = hip + c['w' + k]
            d, e = c['d' + k], c['e' + k]
            R = frame2(d, e) @ frame2(B0 * s, E0 * s).transposed()
            if s[0] < 0:                                              # the mirrored blade: its third axis turns round
                R = frame2(d, e) @ Matrix.Diagonal((1, 1, 1)) @ frame2(B0 * s, E0 * s).transposed()
            sh = np.array(a.at('arm1' + n, SH * s))
            back = c.get('p' + k)
            pl = back if back is not None else (s[0] * .75, .25, -.6)
            a.reach('arm1' + n, 'arm2' + n, 'blade' + n, wr, pl, R.to_quaternion())
        if extra:
            extra(a, f, c)
    return live


A2V = Vector
SOFT = [dict(bones=[f'skirt{j}1{n}', f'skirt{j}2{n}'], w=.45, z=.32, gain=.8, amp=2.2, phase=j + (n == '.R'), axis=(1, 0, 0), most=32) for j in range(3) for n in SIDE]
SOFT += [dict(bones=lip, w=.5, gain=.8, amp=2.5, most=28)]
SOFT += [dict(bones=[f'tail{i}{n}' for i in (1, 2, 3)], w=.42, z=.34, gain=.75, amp=2.4, phase=.6 + 2 * (n == '.R'), most=30) for n in SIDE]
SOFT += [dict(bones=[f'ant{i}{n}' for i in (1, 2, 3)], w=.6, z=.3, gain=.8, amp=3.0, phase=1 + (n == '.R'), most=30) for n in SIDE]
SOFT += [dict(bones=['mantle' + n], w=.6, gain=.6, amp=2, phase=n == '.R', axis=(0, 1, 0), most=18) for n in SIDE] + [dict(bones=['collar'], w=.7, gain=.5, amp=1.2, most=12)]

IDLE = 90
off = lambda k, *d: tuple(np.asarray(BASE[k], float) + d)
keys = {
    45: dict(hip=off('hip', .01, -.02, -.035), hrot=off('hrot', 1.5, 0, 2), chest=off('chest', 2.5, 0, 1), head=off('head', 2, 3, -3), coil=5,
             wR=off('wR', -.01, .0, .045), dR=off('dR', .02, 0, .10), wL=off('wL', .02, .02, .035), dL=off('dL', .04, .06, 0)),
}
m.clip('idle', IDLE, Act(m, IDLE, {}, solver(IDLE, keys, None, True), SOFT, True, 3).done(), loop=True)
# Attack: the bow; three frames of nothing but motion; petals hang in the air; then the cut shows.
ATT, GO, DONE_, HITF = 66, 14, 18, 28
bowed = dict(hip=(0, .14, -.24), hrot=(20, 0, 8), chest=(26, 0, 4), neck=(8, 0, 0), head=(-8, 0, 0), coil=9,
             wR=(.12, -.62, 1.02), dR=(.86, -.10, -.16), eR=(-.10, -.95, -.2), wL=(.70, .22, 1.40), dL=(.52, .62, .45), eL=(.3, -.7, .5))
cross = dict(wR=(.10, -.62, 1.35), dR=(.55, -.85, .15), eR=(-.85, -.55, 0), wL=(-.10, -.66, 1.50), dL=(-.55, -.85, .25), eL=(.85, -.55, 0))
wide = dict(hip=(0, -2.25, -.33), hrot=(18, 0, 6), chest=(10, 0, 0), neck=(-6, 0, 0), head=(-26, 0, -6), coil=-6,
            fR=(-.16, -2.86, 0), fL=(.26, -1.66, 0), yL=(0, 0, 30), yR=(0, 0, 0),
            wR=(-.70, -.22, 1.12), dR=(-.80, -.40, .10), eR=(-.35, .85, -.1), wL=(.70, -.20, 1.16), dL=(.80, -.40, .14), eL=(.35, .85, -.1))
salute = dict(hip=(0, -2.15, -.10), hrot=(2, 0, 14), chest=(-2, 0, 4), neck=(-2, 0, -4), head=(-16, 0, -12), coil=2,
              wR=(-.16, -.50, 1.55), dR=(-.05, -.10, 1), eR=(0, -1, -.1), wL=(.62, .10, 1.20), dL=(.55, .30, -.45), eL=(.2, -.8, -.4))
keys = {
    4: dict(hip=(0, .02, -.04), chest=(-4, 0, 4), head=(-24, 0, -12), wR=(-.35, -.50, 1.70), dR=(-.02, -.35, .93)),
    9: bowed,
    GO - 1: {**bowed, 'hip': (0, .22, -.29), 'chest': (28, 0, 4), 'head': (-12, 0, 0), 'fR': BASE['fR'], 'fL': BASE['fL']},
    GO + 1: dict(fR=(-.15, -1.5, .22), fL=(.24, -.5, .16)),
    GO + 2: {**cross, 'hip': (0, -1.45, -.20), 'hrot': (26, 0, 4), 'chest': (8, 0, 0), 'head': (-26, 0, 0), 'coil': 0},
    DONE_: wide,
    HITF - 1: {**wide, 'hip': (0, -2.29, -.35), 'coil': -4},
    HITF + 1: {**wide, 'hip': (0, -2.25, -.31), 'wR': (-.66, -.28, 1.05), 'dR': (-.70, -.55, -.12), 'wL': (.66, -.26, 1.09), 'dL': (.70, -.55, -.08), 'head': (-20, 0, -6)},
    HITF + 8: {**wide, 'hip': (0, -2.23, -.30), 'wR': (-.66, -.28, 1.06), 'dR': (-.70, -.55, -.10), 'wL': (.66, -.26, 1.10), 'dL': (.70, -.55, -.06), 'head': (-20, 0, -6)},
    HITF + 15: salute,
    HITF + 19: {**salute, 'hip': (0, -2.10, -.18), 'fR': wide['fR'], 'fL': wide['fL']},
    HITF + 24: dict(hip=(0, -1.0, .22), hrot=(-6, 0, 20), fR=(-.15, -1.65, .36), fL=(.24, -.75, .46), coil=-8),
    HITF + 30: dict(hip=(0, .04, -.24), hrot=(10, 0, 26), fR=BASE['fR'], fL=BASE['fL'], coil=8, chest=(8, 0, 4)),
}
fx = {}
for i, o in enumerate(PT):
    n = unit(o - HIT)
    a_, h_ = (40 if i % 2 else -40), 1 + .12 * (i % 3)
    v = n * A(1.0, .9, .5) + A(-n[1], n[0], 0) * .45
    s = DONE_ - 1 + (i % 4) * .5
    f0 = int(round(s))
    show(fx, f'fx_pt{i}', (f0, .15, (0, 0, .05), (0, 0, 0)), (f0 + 3, h_, (0, 0, .02), (0, a_ * .15, a_ * .3)), (HITF, h_, tuple(A(0, 0, -.08)), (0, a_ * .5, a_ * .8)),
         (HITF + 4, h_ * 1.05, tuple(v * .75 + A(0, 0, .15)), (a_, a_, a_ * 2)), (HITF + 11, h_ * .9, tuple(v * 1.25 - A(0, 0, .10)), (a_ * 2, a_ * 1.5, a_ * 3)),
         (HITF + 15, 0, tuple(v * 1.4 - A(0, 0, .45)), (a_ * 3, a_ * 2, a_ * 4)))
for n, f in (('fx_cutA', HITF - 1), ('fx_cutB', HITF + 1)):          # scale axes: the bone lies along the cut
    show(fx, n, (f, (1, .25, 1)), (f + 1, (1.2, 1.0, 1.2)), (f + 4, (1, 1.05, 1)), (f + 7, (.45, 1.10, .45)), (f + 8, 0))
show(fx, 'fx_star', (HITF, .3), (HITF + 2, 1.15, (0, 0, 0), (0, 0, 0)), (HITF + 5, .9, (0, 0, 0), (0, 0, 14)), (HITF + 9, 0, (0, 0, 0), (0, 0, 30)))
show(fx, 'fx_ring', (HITF + 1, .3), (HITF + 6, 1.1), (HITF + 9, 1.25), (HITF + 10, 0))
show(fx, 'fx_floor', (HITF, .3), (HITF + 5, 1.0), (HITF + 9, 1.15), (HITF + 10, 0))
for n in ('fx_dashL', 'fx_dashR'):
    show(fx, n, (GO, (1, .1, 1)), (DONE_ - 1, (1, 1, 1)), (DONE_ + 2, (.7, 1, .7)), (DONE_ + 4, (.25, 1, .25)), (DONE_ + 5, 0))
m.clip('attack', ATT, Act(m, ATT, fx, solver(ATT, keys), SOFT, step=1).done(), hit=HITF)

# Defend: the blades cross, and petals whirl round her in two rings.
DEF, G0, G1 = 60, 12, 42
guard = dict(hip=(0, .10, -.24), hrot=(4, 0, 4), chest=(6, 0, 0), neck=(-2, 0, 0), head=(-10, 0, -2), coil=8,
             wR=(-.26, -.60, 1.34), dR=(.58, -.22, .84), eR=(.55, -.62, -.50), wL=(.26, -.66, 1.34), dL=(-.58, -.22, .84), eL=(-.55, -.62, -.50),
             fR=(-.24, -.36, 0), fL=(.26, .34, 0))
push = {**guard, 'hip': (0, .20, -.28), 'chest': (0, 0, 0), 'wR': (-.24, -.54, 1.34), 'wL': (.24, -.60, 1.34)}
keys = {4: dict(hip=(0, .04, -.04), hrot=(0, 0, 14), chest=(-6, 0, 0), wR=(-.62, -.35, 1.60), dR=(-.45, -.40, .8), wL=(.62, -.20, 1.65), dL=(.45, -.35, .82), eL=(-.3, -.9, -.2), fR=(-.18, -.40, .06)),
        10: guard, 22: guard, 25: push, 31: guard, G1: guard,
        G1 + 8: dict(hip=(0, .04, -.06), wR=(-.62, -.42, 1.50), dR=(-.50, -.55, .5), wL=(.72, -.05, 1.75), dL=(.50, -.15, .85), eL=(-.2, -.95, 0), chest=(-4, 0, 2))}
fx = {}
for f in range(0, DEF + 1, 3):
    s = curve(f, {0: 0, 5: 0, G0: 1, 22: 1, 25: .90, 29: 1.08, 34: 1, G1: 1, G1 + 5: 1.15, G1 + 10: 0, DEF: 0})
    for j, w_ in ((0, 11), (1, -13)):
        a_ = w_ * f % 360
        fx.setdefault(f, {})[f'fx_whirl{j}'] = dict(scale=max(s, HIDDEN), loc=(0, 0, .35 * curve(f, {0: -1, 5: -1, G0: 0, G1: 0, G1 + 10: 1, DEF: 1})))


def whirl(a, f, c):
    for j, w_ in ((0, 11), (1, -13)):
        a._set(f'fx_whirl{j}', Quaternion(Vector((0, 0, 1)), math.radians(w_ * f)))


show(fx, 'fx_spark', (9, .3), (11, 1.3), (14, 0), (22, .4), (25, 1.7, (0, 0, 0), (0, 40, 0)), (30, 0, (0, 0, 0), (0, 70, 0)))
m.clip('defend', DEF, Act(m, DEF, fx, solver(DEF, keys, whirl), SOFT).done(), guard=(G0, G1))

# Summon: she kneels behind crossed blades in a ring of petals, rises, throws both blades wide, salutes and takes guard.
SUM = 62
kneels = dict(hip=(0, .08, -.47), hrot=(8, 0, 8), chest=(24, 0, 0), neck=(6, 0, 0), head=(6, 0, 0), coil=10,
              fR=(-.17, -.34, 0), fL=(.22, .42, 0), wR=(-.22, -.56, 1.18), dR=(.56, -.26, .82), eR=(.55, -.62, -.50),
              wL=(.22, -.62, 1.18), dL=(-.56, -.26, .82), eL=(-.55, -.62, -.50))
flung = dict(hip=(0, -.02, -.02), hrot=(-2, 0, 12), chest=(-9, 0, 2), neck=(-4, 0, 0), head=(-24, 0, -6), coil=-5,
             wR=(-.76, -.16, 1.56), dR=(-.66, -.12, .74), eR=(-.30, -.90, -.2), wL=(.76, -.12, 1.58), dL=(.66, -.12, .74), eL=(.30, -.90, -.2))
keys = {
    0: kneels, 12: {**kneels, 'hip': (0, .10, -.49), 'chest': (27, 0, 0)},
    22: dict(hip=(0, .02, -.14), chest=(4, 0, 0), head=(-14, 0, 0), wR=(-.20, -.58, 1.42), wL=(.20, -.64, 1.42)),
    27: flung, 36: {**flung, 'hip': (0, -.02, -.04), 'chest': (-7, 0, 2), 'coil': -2, 'fR': (-.17, -.34, 0), 'fL': (.22, .42, 0)},
    40: dict(fR=(-.15, -.40, .07)),
    46: dict(hip=(0, .02, -.07), hrot=(4, 0, 20), chest=(0, 0, 4), head=(-18, 0, -12), wR=(-.14, -.52, 1.60), dR=(-.04, -.12, 1), eR=(0, -1, -.1),
             wL=(.74, .16, 1.70), dL=(.50, .20, .80), eL=(0, -.95, .05), fR=BASE['fR'], fL=(.22, .42, 0)),
    50: dict(wR=(-.14, -.52, 1.60), dR=(-.04, -.12, 1), eR=(0, -1, -.1), fL=(.225, .38, .06)), 55: dict(fL=BASE['fL'])}
fx = {}
for f in range(0, SUM + 1, 2):
    s = curve(f, {0: .62, 16: .62, 27: 1.12, 34: 1.25, 42: 0, SUM: 0})
    for j in (0, 1):
        fx.setdefault(f, {})[f'fx_whirl{j}'] = dict(scale=max(s, HIDDEN), loc=(0, 0, curve(f, {0: -.25, 16: -.25, 34: .10, 42: .5, SUM: .5})))
show(fx, 'fx_spark', (23, .3), (26, 1.7, (0, 0, 0), (0, 0, 0)), (31, 0, (0, 0, 0), (0, 60, 0)))
m.clip('summon', SUM, Act(m, SUM, fx, solver(SUM, keys, whirl), SOFT).done())

if os.environ.get('COUNT'):
    n = {}
    for g in m.parts:
        k = max(g.w[1], key=lambda b: g.w[1][b].max()) if g.w[0] == 'map' else g.w[1][0]
        k = ''.join(c for c in k if not c.isdigit())
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print('COUNT', sorted(n.items(), key=lambda q: -q[1]))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=45, yaw=28, pitch=9, zoom=1.2), ao_tint='#1d4a2c', ao=0 if '--draft' in sys.argv else .55)
