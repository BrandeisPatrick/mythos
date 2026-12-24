"""Pollenna, Dandelion Fairy: a sly forest sprite, masked with leaves, in a dress of green leaves edged with yellow, who hangs from a dandelion clock.

She is modelled in her floating pose, so the stance is almost empty. Every seed of the clock has its own bone: the seeds
that fly in the attack and the globe that closes round her in the defence are the very seeds she carries.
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

m = Fig('pollenna', 'Pollenna, Dandelion Fairy', attribute='WIND', type='Fairy', level=4, atk=1600, defense=1800,
        accent='#ffd84a', deck='Garden', role='small', range='ranged',
        lore='She has never once landed, for the ground keeps whatever it is given. '
             'Make a wish on her clock and it will be heard, though the garden decides whose wish it was.')

SKIN0, SKIN1 = '#4f8f4a', '#a9d68a'
MINT0, MINT1, MINT2, MINT3 = '#1f6b2c', '#4fa83d', '#86cf55', '#d2f58e'
LEAF0, LEAF1, LEAF2, LEAF3 = '#1f6b3a', '#3f9e45', '#8fd455', '#d6f294'
GOLD0, GOLD1, GOLD2, GOLD3 = '#f79a14', '#ffc424', '#ffde3c', '#fff291'
SILK, PEARL, SKY = '#ffffff', '#f4f7ff', '#b9cdf0'
INK = '#123524'

# ---------------------------------------------------------------- skeleton

HC = A(0, -.01, 1.075)
HAND_L = A(.385, .03, 1.045)
STEM = unit(A(.30, .52, .86))
C = HAND_L + STEM * .66                    # middle of the clock
CR, NS = .345, 36                          # its radius, its seeds
WAIST = .655

m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('float', (0, 0, .5), (0, 0, .6), 'root')
m.bone('hips', (0, 0, .60), (0, 0, .69), 'float')
m.bone('chest', (0, 0, .69), (0, 0, .86), 'hips')
m.bone('head', (0, 0, .885), (0, 0, 1.2), 'chest')
SH, EL, WR = A(.105, .0, .815), A(.255, .035, .875), A(.365, .03, 1.005)
SR, ER, WQ = A(-.105, .0, .815), A(-.25, .01, .735), A(-.375, -.075, .775)
m.bone('arm1.L', SH, EL, 'chest'); m.bone('arm2.L', EL, WR, 'arm1.L'); m.bone('hand.L', WR, HAND_L + (0, 0, .02), 'arm2.L')
m.bone('arm1.R', SR, ER, 'chest'); m.bone('arm2.R', ER, WQ, 'arm1.R'); m.bone('hand.R', WQ, WQ + A(-.08, -.03, .02), 'arm2.R')
LEGS = {'.L': (A(.062, 0, .50), A(.070, -.045, .325), A(.072, .015, .165), A(.074, -.045, .060)),
        '.R': (A(-.062, 0, .50), A(-.068, -.075, .335), A(-.062, .070, .235), A(-.060, .115, .120))}
for n, (a, b, c, d) in LEGS.items():
    m.bone('leg1' + n, a, b, 'hips'); m.bone('leg2' + n, b, c, 'leg1' + n); m.bone('foot' + n, c, d, 'leg2' + n)
NK = 10
for i in range(NK):
    a = 2 * pi * i / NK
    m.bone(f'sk{i}', (.10 * sin(a), -.10 * cos(a), .60), (.34 * sin(a), -.34 * cos(a), .36), 'hips')
m.bone('stem', HAND_L, HAND_L + STEM * .4, 'hand.L')
m.bone('clock', C, C + STEM * .2, 'stem')
m.bone('core', C, C + STEM * .1, 'clock')
DIR = fib(NS, .4)
R0 = np.array(Vector((0, 0, 1)).rotation_difference(Vector(STEM)).to_matrix())
DIR = DIR @ R0.T
for i, n in enumerate(DIR):
    m.bone(f'seed{i}', C + n * CR, C + n * (CR + .1), 'clock')

# ---------------------------------------------------------------- head
dew = lambda r, p, b, c0='#8fd8ff', c1='#f2fdff': m.add(ball((r, r, r * 1.12), 20, 12).move(*p).grad(c0, c1, 'z').use('gem').surface('smooth'), b)


def skull(az, el, off=0.0):
    """Point of the head; az 0 = face, + = her left; el up. A narrow face with high cheekbones and a pointed chin."""
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    low = smoothstep(-z, .15, .95)
    r = .205 + off
    fx = 1 + .03 * smoothstep(np.abs(z + .25), .4, 0)
    return HC + np.stack([x * r * (.95 * fx - .40 * low), y * r * (.98 - .10 * low * smoothstep(y, -.3, .6)) - .012 * low, z * r * (1.0 + .10 * low)], -1)


face = lambda x, z: skull(np.asarray(x) / .205, np.asarray(z) / .205 - .06)
on = lambda dx, dz: (lambda x, z: face(x + dx, z + dz))
azs = np.linspace(0, 2 * pi, 56, endpoint=False)
els = np.linspace(-pi / 2, pi / 2, 30)
g = rings([skull(0, -pi / 2)[None]] + [skull(azs, e) for e in els[1:-1]] + [skull(0, pi / 2)[None]])
g.grad(SKIN0, SKIN1, 'z', .84, 1.02)
m.add(g, 'head')
m.add(tube([face(0, z_) + A(0, -d_, 0) for z_, d_ in ((.030, -.004), (.0, .004), (-.030, .011), (-.046, .010), (-.056, -.002))], [.006, .008, .0105, .0115, .006], 12, 4, sharp=180).paint(mix(SKIN0, SKIN1, .75)), 'head')

EX, EZ = .080, .012


def almond(w, h, tilt=.36, n=30):
    """Outline of a narrow eye on her left: flat below, arched above, the outer corner raised."""
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    x, s = cos(a), sin(a)
    z = np.where(s > 0, .95, .62) * h * np.sign(s) * np.abs(s) ** 1.35
    return np.stack([x * w, z + tilt * w * x], 1)


side = lambda o, q: o * [q, 1]
for q, n in ((1, '.L'), (-1, '.R')):
    c = face(q * EX, EZ)
    m.bone('eye' + n, c, c + A(0, 0, .05), 'head')
    b = face(q * .082, .070)
    m.bone('brow' + n, b, b + A(0, 0, .04), 'head')
    f = on(q * EX, EZ)
    m.add(onto(flat(side(almond(.056, .030), q), .003, .003), f).paint('#0b2413').use('bone'), 'eye' + n)
    g = flat(side(almond(.044, .0195), q), .004, .004)
    r = np.abs(g.v[:, 0]) / .044
    g.col[:, :3] = ramp([(0, '#fff3a8'), (.45, '#ffd23a'), (1, '#ff8a12')], r)
    m.add(onto(g, f, .0055).use('glow:#ffc62e'), 'eye' + n)
    m.add(onto(flat(oval(.0048, .0165, 18, q * -.004, .001), .003, .002, 2), f, .0120).paint('#2a1400').use('glow:#2a1400'), 'eye' + n)
    u = np.linspace(-1, 1.35, 13)                                  # the lid: one heavy line that runs out into a point
    lx = u * .054
    lz = .36 * lx + .027 * np.maximum(1 - np.minimum(np.abs(u), 1) ** 2, 0) ** .8
    P = f(lx * q, lz)
    m.add(sweep(P + (P - HC) * .045, P - HC, .0025 + .0075 * sin(pi * np.linspace(.04, .97, 13)) ** .8, .005, 0, 10).paint(LEAF0).use('bone'), 'eye' + n)


def lay(pts, W, lift, stops, bone='head', pointed=.95, **kw):
    """A leaf of the mask, laid on the face along (x, z) points."""
    t, w = bud(16, pointed, .30, .42)
    x = np.linspace(0, 1, len(pts))
    q_ = spline(np.asarray(pts, float), 6)
    s_ = np.linspace(0, 1, len(q_))
    X, Z = np.interp(t, s_, q_[:, 0]), np.interp(t, s_, q_[:, 1])
    P = face(X, Z)
    N = P - HC
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    P = P + N * (lift + .030 * t[:, None] ** 3)
    m.add(tone(sweep(P, N, w * W / 2, np.minimum(.008, w * W * .3), -.10, 14, .004), stops, **kw), bone)


# Mask: leaves that spring from the bridge of the nose and sweep over brow and cheekbone to the temples.
for q, n in ((1, '.L'), (-1, '.R')):
    lay([(q * .030, -.030), (q * .075, -.046), (q * .140, -.028), (q * .235, .040)], .052, .007, [(0, LEAF0), (.5, LEAF1), (1, LEAF2)], rim=GOLD2, rimw=.08)
    lay([(q * .014, .034), (q * .060, .062), (q * .130, .092), (q * .240, .165)], .068, .012, [(0, LEAF0), (.4, LEAF1), (1, LEAF3)], 'brow' + n, rim=GOLD2, rimw=.08)
lay([(0, -.040), (0, .030), (0, .090), (0, .170)], .070, .013, [(0, LEAF1), (.5, LEAF2), (1, LEAF3)], rim=GOLD2, rimw=.08)
dew(.0125, face(0, .072) + A(0, -.028, 0), 'head', '#ff9a1a', '#ffe98a')
# A thin crooked smile, and the round mouth that blows.
c = face(0, -.100)
m.bone('smile', c, c + A(0, 0, .03), 'head')
m.bone('blow', c, c + A(0, 0, .03), 'head')
bx = np.linspace(-.042, .052, 11)
m.add(sweep(face(bx, -.108 + 5.5 * bx ** 2 + .16 * bx) + A(0, -.003, 0), (0, -1, 0), .0016 + .0052 * sin(pi * np.linspace(.03, .97, 11)), .0035, 0, 8).paint('#0f2a17').use('bone'), 'smile')
m.add(onto(flat(oval(.015, .017), .006, .004), on(0, -.106), .001).paint('#3f7a3c'), 'blow')
m.add(onto(flat(oval(.009, .011), .004, .002), on(0, -.106), .009).paint('#12301a'), 'blow')
for q in (1, -1):                                                # small leaf ears
    o = skull(q * 1.50, -.06, -.012)
    m.add(tone(petal(o, (q * .80, .62, .46), (q * .4, -1, .1), .215, .070, 10, bud(14, .95, .7, .30), .022, .30, 16), [(0, SKIN0), (.4, SKIN1), (1, LEAF3)]), 'head')

# Hair: overlapping locks shaped like leaves, laid from the crown, tips flicked up.
CROWN = unit(A(.0, .38, 1))
e1 = unit(np.cross(CROWN, A(1, 0, 0)))                            # towards her back
e1 = e1 if e1[1] > 0 else -e1
e2 = np.cross(CROWN, e1); e2 = e2 if e2[0] > 0 else -e2


def scalp(a, th, off):
    """Point over the head, th radians from the crown towards angle a (0 = face, + = her left, pi = back)."""
    a, th, off = np.broadcast_arrays(*(np.asarray(q, float) for q in (a, th, off)))
    d = np.outer(cos(th), CROWN) + np.outer(-cos(a) * sin(th), e1) + np.outer(sin(a) * sin(th), e2)
    return skull(np.arctan2(d[:, 0], -d[:, 1]), np.arcsin(np.clip(d[:, 2], -1, 1)), off)


edge = lambda a: .98 + .90 * smoothstep(np.abs(a), .75, 1.75)    # the hairline
aa = np.linspace(-pi, pi, 56, endpoint=False)
g = rings([scalp(aa, edge(aa) * q, .004 + .004 * sin(pi * min(q, 1))) for q in np.linspace(.02, 1, 14)] + [scalp(aa, edge(aa), -.01)], True)
m.add(g.paint(MINT0), 'head')
for k in range(3):
    b0 = scalp(np.array([0, -1.05, 1.05][k] + pi), 1.35, .03)[0]
    m.bone(f'hair{k}a', b0, b0 + A(0, .03, -.13), 'head')
    m.bone(f'hair{k}b', b0 + A(0, .03, -.13), b0 + A(0, .10, -.22), f'hair{k}a')
LOCKS = [(a, L, W, f, 1) for a, L, W, f in ((pi, 2.12, .150, .19), (-2.55, 2.10, .140, .17), (2.55, 2.10, .140, .17), (-1.98, 2.00, .135, .16), (1.98, 2.00, .135, .16))]
LOCKS += [(-1.46, 1.86, .125, .10, 0), (1.46, 1.90, .125, .10, 0), (-1.04, 1.72, .140, .045, 0), (1.04, 1.70, .140, .045, 0), (-.60, 1.46, .150, .022, 0), (.62, 1.50, .150, .022, 0), (-.16, 1.20, .135, .012, 0), (.20, 1.24, .135, .014, 0)]
for j, (a, L, W, flick, back) in enumerate(LOCKS):
    t = 1 - (1 - np.linspace(0, 1, 20)) ** 1.45
    th = .10 + (L - .10) * t
    swirl = a + (.42 * t ** 1.6 if abs(a) < 1.1 else 0) * (1 if a > 0 else -1)
    out = .018 + .003 * (j % 2) + .016 * sin(pi * np.minimum(t * 1.15, 1)) + flick * smoothstep(t, .60, 1.05) ** 1.3
    P = scalp(swirl, th, out)
    P[:, 2] += flick * .35 * smoothstep(t, .80, 1) ** 1.5 - back * .13 * smoothstep(t, .45, .95)
    N = P - HC - A(0, 0, .02)
    N[:, 2] += flick * 2.2 * smoothstep(t, .7, 1)
    w = W * np.maximum(np.minimum(.30 + 1.0 * sin(np.minimum(th, 1.5)), 1.08) * np.maximum(1 - (np.maximum(t - .40, 0) / .60) ** 1.45, 0) ** .95, .035)
    g = sweep(P, N, w, np.minimum(.018, w * .5), -.10, 16, .006)
    tone(g, [(0, MINT0 if j % 2 else '#2c7f34'), (.30, MINT1), (.72, MINT2), (1, MINT3)], under=MINT0)
    if back:
        k = 0 if abs(a) > 3 else 1 if a < 0 else 2
        s1, s2 = smoothstep(g.t, .45, .72), smoothstep(g.t, .74, .95)
        weigh(g, head=1 - s1, **{f'hair{k}a': s1 * (1 - s2), f'hair{k}b': s1 * s2})
        m.add(g)
    else:
        m.add(g, 'head')


def bloom(o, d, R, tiers, bone, face_=(0, -1, 0), heart=.24):
    """A round golden flower: tiers of (petals, length, how far it stands up in degrees)."""
    d = unit(d)
    x = unit(np.cross(d, face_)); y = np.cross(d, x)
    for q, (n, L, el) in enumerate(tiers):
        for i in range(n):
            a = 2 * pi * (i + .5 * (q % 2)) / n
            r = x * cos(a) + y * sin(a)
            e = math.radians(el)
            dr, nr = r * cos(e) + d * sin(e), d * cos(e) - r * sin(e)
            g = petal(o + r * R * .10 + d * R * .07 * q, dr, nr, R * L, R * L * 2.0 * pi / n * .92 * (.62 + .1 * q), 26, bud(9, .12, .42, .66), R * .075, -.16, 10)
            m.add(tone(g, [[(0, GOLD0), (.45, GOLD1), (1, GOLD2)], [(0, GOLD0), (.5, GOLD2), (1, '#ffe45c')], [(0, GOLD1), (1, GOLD3)]][min(q, 2)], under=GOLD0), bone)
    m.add(ball((R * heart, R * heart, R * heart * .8), 22, 12).aim(o + d * R * .22, d).grad(GOLD0, GOLD2, d).use('bone'), bone)


b = scalp(np.array(.0), .02, .045)[0]
m.bone('bloom', b, b + CROWN * .06, 'head')
bloom(b, CROWN, .150, [(11, 1.0, 4), (9, .78, 30), (7, .52, 55)], 'bloom')
for a in (2.35, -2.35, 0):
    d = -e1 * cos(a) + e2 * sin(a)
    m.add(tone(petal(b + d * .05 - CROWN * .012, d * .96 + CROWN * .05, CROWN, .165, .085, 30, bud(13, .75, .5, .5), .012, .2, 16), [(0, LEAF1), (1, LEAF2)], under=LEAF0, mid=LEAF3), 'bloom')

# The whole head is grown at one size and set smaller on her neck.
K0, KH = A(0, -.005, .885), .80
for g_ in m.parts:
    g_.v = K0 + (g_.v - K0) * KH
for b, (h, t_, q_) in list(m.bones.items()):
    if b[:3] in ('eye', 'bro', 'smi', 'blo', 'hai'):
        m.bones[b] = (K0 + (h - K0) * KH, K0 + (t_ - K0) * KH, q_)
HC = K0 + (HC - K0) * KH

# ---------------------------------------------------------------- body

g = tube([(0, 0, .56), (0, 0, .625), (0, 0, .70), (0, 0, .77), (0, 0, .825), (0, 0, .865), (0, 0, .91)],
         [(.092, .085), (.080, .072), (.078, .068), (.092, .076), (.090, .070), (.046, .044), (.040, .040)], 32, 5, sharp=180)
z = g.v[:, 2]
g.col[:, :3] = np.where((z < .845)[:, None], mix(LEAF1, LEAF2, smoothstep(z, .62, .84)), rgb(SKIN1))
m.add(weigh(g, hips=1 - smoothstep(z, .63, .74), chest=smoothstep(z, .63, .74) * (1 - smoothstep(z, .87, .92)), head=smoothstep(z, .87, .92)))
# Bodice of leaves, collar of petals, one drop of dew.
for i in range(7):
    a = 2 * pi * i / 7
    r = A(sin(a), -cos(a), 0)
    g = petal(r * [.066, .058, 0] + A(0, 0, .655), r * .12 + UP, r, .165, .098, -14, bud(10, .7, .85, .35), .012, -.35, 12)
    m.add(tone(g, [(0, LEAF1), (.6, LEAF2), (1, LEAF3)], under=LEAF0, mid=LEAF3, midw=.08), 'chest')
for i in range(9):
    a = 2 * pi * (i + .5) / 9
    r = A(sin(a), -cos(a), 0)
    g = petal(r * .034 + A(0, .002, .872), r + UP * .10, UP * 1 + r * .1, .098, .082, 48, bud(9, .15, .5, .62), .010, -.2, 12)
    m.add(tone(g, [(0, GOLD1), (1, GOLD3)], under=GOLD1), 'chest')
dew(.024, (0, -.098, .815), 'chest')

# Skirt: three tiers of round petals, golden below, lemon above; a calyx of leaves on top.


def skirt_w(g, a, soft=1.0):
    """The petal swings with the skirt bones on either side of it."""
    q = (a / (2 * pi) * NK) % NK
    i, t = int(q), q % 1
    s = smoothstep(g.t, .02, .5) * soft
    w = {'hips': 1 - s, f'sk{i % NK}': s * (1 - t)}
    j = f'sk{(i + 1) % NK}'
    w[j] = w.get(j, 0) + s * t
    return weigh(g, **w)


TIERS = [(10, .0, .385, .235, .070, .640, .46, 30, [(0, '#1d5f2c'), (.6, '#2f8336'), (1, '#3f9a3c')], '#1d5f2c'),
         (10, .5, .310, .205, .078, .655, .62, 34, [(0, '#2f8336'), (.6, '#4fa83d'), (1, '#63ba45')], '#2f8336'),
         (8, .25, .215, .180, .076, .668, .86, 40, [(0, '#4fa83d'), (.6, '#7cc94f'), (1, '#9bdc62')], '#4fa83d')]
for n, off, L, W, r0, z0, sl, bend, cols, un in TIERS:
    for i in range(n):
        a = 2 * pi * (i + off) / n
        r = A(sin(a), -cos(a), 0)
        g = petal(r * r0 + A(0, 0, z0), r * sl * 1.5 - UP * .72, r + UP * .8, L, W, bend, bud(12, .10, .40, .68), .014, -.22, 14, 34)
        tone(g, cols, under=un, rim=GOLD2, rimw=.09)
        g.tint(LEAF3, smoothstep(np.abs(g.u), .16, .02) * smoothstep(g.t, .85, .4) * g.top * .40)
        m.add(skirt_w(g, a))
for i in range(10):
    a = 2 * pi * (i + .5) / 10
    r = A(sin(a), -cos(a), 0)
    g = petal(r * .064 + A(0, 0, .690), r * .95 - UP * .42, r + UP, .150, .066, 38, bud(12, .85, .8, .32), .012, -.2, 14)
    m.add(skirt_w(tone(g, [(0, LEAF1), (.6, LEAF2), (1, LEAF3)], under=LEAF0), a, .5))
g = lathe([(.074, .674), (.086, .680), (.090, .690), (.086, .700), (.074, .706)], 36, 3, sharp=180).paint(LEAF3)
m.add(g, 'hips')
g = lathe([(.07, .63), (.12, .57), (.185, .48), (.225, .42), (.21, .415), (.15, .47), (.06, .52), (0, .53)], 40, 3, sharp=180).grad('#ffe9a0', '#ffffff', 'z', .62, .42)
m.add(g, 'hips')

# Legs and leaf shoes.
for n, (a, b, c, d) in LEGS.items():
    k = ['leg1' + n, 'leg2' + n, 'foot' + n]
    fwd = unit(d - c)
    g = rod([a + A(0, 0, .03), (a + b) / 2, b, b * .45 + c * .55 + (b - (a + c) / 2) * .25, c, c + fwd * .05], [.056, .050, .039, .040, .027, .026], 20, 6)
    m.add(g.grad(SKIN0, SKIN1, 'z', .15, .45), bones=k, power=7)
    s = unit(np.cross(fwd, A(1, 0, 0)))
    s = s if s[1] < 0 or s[2] > 0 else -s
    g = sweep(spline([c - fwd * .012 - s * .004, c + fwd * .045 + s * .006, c + fwd * .095 + s * .010, c + fwd * .140 + s * .002, c + fwd * .165 - s * -.012], 5),
              s, spline([(q,) for q in (.030, .039, .038, .023, .005)], 5)[:, 0], spline([(q,) for q in (.030, .033, .027, .017, .005)], 5)[:, 0], 0, 20)
    m.add(g.grad(LEAF2, LEAF1, fwd), 'foot' + n)
    for i in range(6):
        q = 2 * pi * i / 6
        x, y = unit(np.cross(fwd, s)), s
        r = x * cos(q) + y * sin(q)
        g = petal(c + fwd * .012 + r * .022, r * .9 - fwd * .55, r * .6 + fwd, .062, .044, -30, bud(10, .6, .7, .4), .009, .1, 12)
        m.add(tone(g, [(0, LEAF2), (1, LEAF3)], under=LEAF1), 'foot' + n)

# ---------------------------------------------------------------- arms


def hand(o, d, palm, bone, bones, curl, q):
    """A small round hand: palm, three fingers and a thumb melted together. curl: how far the fingers close, degrees."""
    d, palm = unit(d), unit(palm - np.dot(palm, unit(d)) * unit(d))
    s = np.cross(d, palm) * q
    parts = [tube([o - d * .035, o + d * .002], [.021, .021], 16, 3), ball((.031, .020, .031), 18, 12).aim(o + d * .030, d, palm)]
    for j, l in ((-1, .050), (0, .058), (1, .050)):
        p, e = [o + d * .046 + s * j * .0185], 0
        for h in range(3):
            e += math.radians(curl / 3)
            p.append(p[-1] + (d * cos(e) + palm * sin(e)) * l / 3 + s * j * .001)
        parts.append(tube(p, [.0125, .0125, .0118, .0105], 12, 4))
    e = math.radians(curl * .45)
    p = [o + d * .016 - s * .022, o + d * .034 - s * .040 + palm * .008, o + d * (.052 - .01 * sin(e)) - s * (.044 - .012 * sin(e)) + palm * (.010 + .028 * sin(e))]
    parts.append(tube(p, [.0135, .0128, .0110], 12, 4))
    g = fuse(parts, voxel=.0085, smooth=5, tris=9000).paint(SKIN1)
    m.add(g, bones=bones, power=9)


# Left hand closes round the stem: the palm faces it.
g = rod([SH + A(-.03, 0, -.005), SH, (SH + EL) / 2 + A(0, .004, -.006), EL, (EL + WR) / 2 + A(.006, 0, 0), WR], [.036, .037, .032, .030, .028, .022], 20, 6)
m.add(g.grad(SKIN0, SKIN1, 'x', .1, .3), bones=['chest', 'arm1.L', 'arm2.L', 'hand.L'], power=7)
g = rod([SR + A(.03, 0, -.005), SR, (SR + ER) / 2 + A(0, .004, .004), ER, (ER + WQ) / 2 + A(-.004, .004, 0), WQ], [.036, .037, .032, .030, .028, .022], 20, 6)
m.add(g.grad(SKIN0, SKIN1, 'x', -.1, -.3), bones=['chest', 'arm1.R', 'arm2.R', 'hand.R'], power=7)
dl = unit(np.cross(STEM, A(1, .25, 0))); dl = dl if dl[1] < 0 else -dl       # fingers run across the stem
pl = unit(np.cross(STEM, dl)); pl = pl if pl[0] > 0 else -pl
hand(HAND_L - pl * .034 - dl * .030, dl, pl, 'hand.L', ['hand.L'], 150, 1)
hand(WQ, (-.88, -.40, .18), (0.1, -.35, 1), 'hand.R', ['arm2.R', 'hand.R'], 40, -1)
for s_, e_, n in ((SH, EL, '.L'), (SR, ER, '.R')):                      # petal sleeves
    d = unit(e_ - s_)
    x = unit(np.cross(d, UP)); y = np.cross(x, d)
    for i in range(6):
        a = 2 * pi * (i + .5) / 6
        r = x * cos(a) + y * sin(a)
        g = petal(s_ - d * .022 + r * .030, d * .80 + r * .75, r, .112, .090, 50, bud(12, .12, .6, .6), .010, -.25, 14)
        m.add(tone(g, [(0, LEAF1), (.6, '#6fc24a'), (1, LEAF2)], under=LEAF1, rim=GOLD2, rimw=.10), 'arm1' + n)
for e_, w_, n in ((EL, WR, '.L'), (ER, WQ, '.R')):
    d = unit(w_ - e_)
    p = w_ - d * .022
    m.add(ring(.027, .0085, 28, 10, sharp=180).aim(p, d).paint(LEAF2), 'arm2' + n)
    u = unit(UP - d * d[2]) if n == '.R' else unit(A(0, -1, .4) - d * np.dot(A(0, -1, .4), d))
    m.add(tone(petal(p + u * .028, u * .8 - d * .6, u, .06, .042, 20, bud(10, .8, .6, .4), .009, .2, 12), [(0, LEAF1), (1, LEAF3)]), 'arm2' + n)
    dew(.0135, p + u * .036, 'arm2' + n)

# ---------------------------------------------------------------- wings: round leaves with rays of light veins


def round_leaf(o, stalk, nrm, R, bone, veins=9, cup=.16):
    """A round leaf on a short stalk, slightly funnel shaped, even waves at the edge."""
    d = unit(stalk); n = unit(np.asarray(nrm, float) - d * np.dot(nrm, d)); s = np.cross(d, n)
    m.add(rod([o, o + d * R * .25 - n * .01, o + d * R * .95], [.013, .011, .009], 12, 5).grad(LEAF1, LEAF3, d), bone)
    c = o + d * R * .95
    a = np.linspace(-pi, pi, 72, endpoint=False)
    ed = R * (1 + .022 * cos(veins * a) - .30 * np.exp(-((np.abs(a) - pi) / .20) ** 2))
    rows, col = [], []
    prof = [(q, 1) for q in (.04, .16, .32, .48, .64, .78, .90, .97)] + [(1.0, 0)] + [(q, -1) for q in (.95, .70, .35, .05)]
    for q, side in prof:
        r = ed * q
        h = cup * R * (q ** 2) - .05 * R + .022 * R * q ** 2 * cos(veins * a) + side * .0055 * min(1, (1 - q) * 9 + .25)
        rows.append(c + np.outer(r * cos(a), d) + np.outer(r * sin(a), s) + np.outer(h, n))
        vein = np.maximum(cos(veins * a / 2) ** 2, 0) ** 14 * smoothstep(q, 1.0, .75) + smoothstep(q, .10, .04)
        base = ramp([(0, '#55b44a'), (.55, '#7ccf52'), (.88, '#b7e86c'), (1, LEAF3)], np.full(len(a), q))
        base = base * (1 - np.minimum(vein, 1)[:, None] * .85) + rgb('#eefbb4') * np.minimum(vein, 1)[:, None] * .85
        col.append(base if side >= 0 else base * .6 + rgb(LEAF2) * .4)
    g = rings(rows, True)
    g.col[:, :3] = np.vstack(col + [rgb(LEAF3)[None], rgb(LEAF2)[None]])
    m.add(g, bone)
    return c, n


for q, n in ((1, '.L'), (-1, '.R')):
    o = A(q * .030, .070, .79)
    for nm, d, nn, R in (('wing', (q * .90, .42, .30), (-q * .10, .55, .80), .245), ('winglet', (q * .78, .60, -.42), (q * .10, .60, .75), .165)):
        d = unit(d)
        m.bone(nm + n, o, o + d * .2, 'chest')
        c, k = round_leaf(o, d, nn, R, nm + n, 9 if nm == 'wing' else 7)
        if nm == 'wing':
            dew(.022, c + unit(d) * R * .45 + k * .032 + np.cross(d, k) * R * .30 * q, nm + n)
m.add(ball((.05, .03, .05), 20, 12).move(0, .068, .79).paint(LEAF2), 'chest')

# ---------------------------------------------------------------- the clock

down = -STEM
hk = unit(A(1, -.3, 0) - STEM * np.dot(A(1, -.3, 0), STEM))
E0 = HAND_L + down * .33
P = [C - STEM * .05, C - STEM * .3, HAND_L, HAND_L + down * .18, E0]
P += [E0 + hk * .06 * (1 - cos(q)) * (1 - .055 * q) + down * .06 * sin(q) * (1 - .055 * q) for q in np.linspace(.6, 4.6, 8)]
m.add(rod(P, [.017, .0165, .0165, .016, .0155] + list(np.linspace(.015, .010, 8)), 14, 5).grad(LEAF1, LEAF3, STEM), 'stem')
sd = unit(np.cross(STEM, A(0, 0, 1)))
for q, k in ((1, .20), (-1, .16)):
    o = HAND_L + down * k + A(.01, -.02, 0) * (k / .18)
    m.add(tone(petal(o, sd * q * .85 + down * .25, STEM, .15, .072, 34, bud(14, .85, .5, .45), .012, .22, 16), [(0, LEAF1), (.7, LEAF2), (1, LEAF3)], under=LEAF0, mid=LEAF3), 'stem')
m.add(ball(.074, 28, 18).move(*C).grad(LEAF2, GOLD2, STEM, *(C @ STEM + A(-.07, .05))), 'core')
for i in range(8):
    a = 2 * pi * i / 8
    x = sd; y = np.cross(STEM, sd)
    r = x * cos(a) + y * sin(a)
    m.add(tone(petal(C - STEM * .062 + r * .02, r - STEM * .3, r * .2 - STEM, .105, .046, 40, bud(10, .8, .7, .4), .010, .1, 12), [(0, LEAF1), (1, LEAF3)]), 'core')

LOBES = 12


def tuft(R):
    """The parasol of one seed, about the origin, opening along +Z: a shallow dish with eight round lobes."""
    a = np.linspace(0, 2 * pi, 36, endpoint=False)
    ed = (1 + .085 * cos(LOBES * a))
    rows, col = [], []
    for q, h, c in ((.13, .040, '#fffbe6'), (.19, .031, '#f3e3a6'), (.23, .028, SILK), (.68, .014, SILK), (1.0, -.017, '#cfdefc'),
                    (.90, -.017, SKY), (.45, .006, SKY)):
        e = R * q * ed ** (q > .5)
        rows.append(np.stack([e * cos(a), e * sin(a), np.full(36, h)], 1))
        col.append(np.tile(rgb(c), (36, 1)))
    g = rings(rows, True)
    g.col[:, :3] = np.vstack(col + [rgb(SKY)[None], rgb(GOLD2)[None]])      # end caps: _stitch adds the first row's middle first
    g.col[-2:, :3] = [rgb(GOLD2), rgb(SKY)]
    return g


TR = .102
for i, n in enumerate(DIR):
    m.add(tuft(TR).aim(C + n * CR, n).use('cloth'), f'seed{i}')
    m.add(rod([C + n * .085, C + n * (CR + .008)], [.0085, .0075], 7, 1, cap='none').grad('#f3e6a4', '#ffffff', n).use('cloth'), f'seed{i}')
    m.add(tube([C + n * .066, C + n * .085, C + n * .118, C + n * .14], [.006, .014, .012, .006], 8, 1, cap='flat', sharp=180).paint('#d9c65a').use('bone'), f'seed{i}')

# ---------------------------------------------------------------- effects

SUN0, SUN1, SUN2, SUN3 = '#ff9a1a', '#ffc21f', '#ffe15a', '#fffbd8'
HIT = A(0, -6.3, 1.35)
MOUTH = A(0, -.34, 1.18)


def sun(o, R, n, bone, rings_=2):
    """A small clean sun lying flat for the high camera: a white heart, a halo and rounded rays."""
    k = 12 if R < .5 else 22
    m.add(fxg(ball(R * .34, k, k // 2, 180), SUN3).move(*o), bone)
    m.add(fxg(ball(R * .47, k, k // 2, 180), SUN2, .62).move(*o), bone)
    for q in range(rings_):
        for i in range(n):
            a = 2 * pi * (i + .5 * q) / n
            r = A(cos(a), sin(a), .12 - .2 * q)
            L, w = (1.0, .15) if q == 0 else (.74, .13)
            t = np.linspace(.40, L, 5 if R < .5 else 7)
            s = (t - .40) / (L - .40)
            g = sweep(o + np.outer(t * R, r), UP, R * w * np.maximum(sin(pi * (.22 + .78 * s)), .03) ** .8, R * .035, 0, 6)
            g.col[:, :3] = ramp([(0, SUN2), (1, SUN0 if q == 0 else SUN1)], g.t)
            g.col[:, 3] = .95
            m.add(g.use('fx'), bone)


fxb = lambda n, h, t=(0, 0, .2), par='root': m.bone(n, h, np.asarray(h, float) + t, par)
SUNS = []
for i, n in enumerate(fib(9, .7)):
    p = HIT + n * A(1.05, .95, .62)
    SUNS.append(p)
    fxb(f'fx_sun{i}', p)
    sun(p, .46, 8, f'fx_sun{i}', 1)
fxb('fx_big', HIT); fxb('fx_shock', HIT + A(0, 0, -.5)); fxb('fx_floor', HIT * [1, 1, 0] + A(0, 0, .03))
sun(HIT, 1.25, 12, 'fx_big')
m.add(disc_ring(1.45, .16, 72, SUN3, SUN1, 1, .15).move(*(HIT + A(0, 0, -.5))), 'fx_shock')
m.add(disc_ring(1.25, .30, 72, SUN2, SUN0, .9, 0).move(*(HIT * [1, 1, 0] + A(0, 0, .03))), 'fx_floor')
for i in range(8):                                                      # sparks: single dots of pollen
    fxb(f'fx_dot{i}', HIT)
    m.add(fxg(ball(.062, 10, 6, 180), SUN2).move(*HIT), f'fx_dot{i}')
for i in range(3):                                                      # the breath: three ribbons wound round one axis
    fxb(f'fx_wind{i}', MOUTH, (0, -.3, 0))
    t = np.linspace(0, 1, 44)
    a = 2 * pi * (i / 3 + .95 * t)
    R = .08 + .42 * sin(pi * np.minimum(t * .92 + .04, 1)) ** .8
    P = MOUTH + (HIT - MOUTH) * t[:, None] + np.stack([R * cos(a), 0 * t, R * sin(a)], 1)
    ax = MOUTH + (HIT - MOUTH) * t[:, None]
    g = sweep(P, P - ax, .085 * sin(pi * t) ** .7 + .004, .006, 0, 6)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.6, '#fff6bf'), (1, SUN2)], g.t)
    g.col[:, 3] = .7 * sin(pi * np.clip(g.t, 0, 1)) ** .6
    m.add(g.use('fx'), f'fx_wind{i}')
G, GR = A(0, 0, 1.0), .84                                               # the silver globe
fxb('fx_glow', G); fxb('fx_halo', G); fxb('fx_halo2', G)
m.add(fxg(ball(.70, 32, 18, 180), '#ffd75a', .80).move(*G), 'fx_glow')
m.add(disc_ring(1.18, .09, 80, '#ffffff', '#cfe0ff', 1, .1).move(*G), 'fx_halo')
m.add(disc_ring(1.36, .05, 80, SUN2, SUN1, .95, .1).move(*(G + A(0, 0, .07))), 'fx_halo2')

# ---------------------------------------------------------------- moves

m.stance({'float': dict(loc=(0, 0, .13), rot=(4, 3, 0)), 'head': (-17, 6, 4), 'blow': dict(scale=HIDDEN)})
SOFT = [dict(bones=[f'hair{k}a', f'hair{k}b'], w=.5, amp=3, phase=k) for k in range(3)]
SOFT += [dict(bones=[f'sk{i}'], w=.42, z=.30, gain=.9, amp=2.4, phase=-2 * pi * i / NK, axis=(cos(2 * pi * i / NK), sin(2 * pi * i / NK), 0), most=30) for i in range(NK)]
SOFT += [dict(bones=['bloom'], w=.7, amp=1.5)]
lerp = lambda a, b, t: np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def curve(f, t):
    x = sorted(t)
    v = [np.atleast_1d(np.asarray(t[q], float)) for q in x]
    r = np.array([pchip(x, [q[i] for q in v], float(f)) for i in range(len(v[0]))])
    return r if len(r) > 1 else float(r[0])


turn_to = lambda d: Vector(STEM).rotation_difference(Vector(unit(d)))
eyes = lambda k: {'eye.L': dict(scale=(1, k, 1)), 'eye.R': dict(scale=(1, k, 1))}


def grip(a, w, pos, d, spin=0.0):
    """Left hand and clock: w = 0 as the pose has it, 1 = the hand at pos with the stem along d."""
    if w < 1e-3:
        return
    h0, q0 = a.at('hand.L', HAND_L), a.d('hand.L').to_quaternion()
    W = q0.slerp(Quaternion(Vector(unit(d)), math.radians(spin)) @ turn_to(d), w)
    p = Vector(lerp(h0, pos, w))
    a.reach('arm1.L', 'arm2.L', 'hand.L', p - W @ Vector(HAND_L - WR), (.8, .1, -.8), W)


def right(a, w, pos, W=(0, 0, 0)):
    if w < 1e-3:
        return
    q0 = a.d('hand.R').to_quaternion()
    p = Vector(lerp(a.at('hand.R', WQ), pos, w))
    a.reach('arm1.R', 'arm2.R', 'hand.R', p, (-.7, .2, -.8), q0.slerp(quat(W), w))


# Idle: she sways under the clock, looks up at it, and blinks.
IDLE = 90
keys = {0: {'blow': dict(scale=HIDDEN), **eyes(1)}, IDLE: {'blow': dict(scale=HIDDEN)}, 58: eyes(1), 61: eyes(.08), 65: eyes(1)}
for f in range(0, IDLE + 1, 5):
    p = 2 * pi * f / IDLE
    k = keys.setdefault(f, {})
    k['float'] = dict(loc=(.018 * sin(p), 0, .045 * sin(p)), rot=(2 * sin(p + .6) - 2 * sin(.6), 3.5 * sin(p), 2 * sin(p)))
    k['arm1.R'] = (0, 7 * sin(p), 0); k['hand.R'] = (0, 9 * sin(p - .7) + 9 * sin(.7), 0)
    k['leg2.L'] = (6 * sin(p), 0, 0); k['leg2.R'] = (8 * sin(p - .8) + 8 * sin(.8), 0, 0)
    for q, n in ((1, '.L'), (-1, '.R')):
        k['wing' + n] = (0, q * 7 * sin(2 * p), q * 5 * sin(2 * p)); k['winglet' + n] = (0, q * 6 * sin(2 * p - .6) + q * 6 * sin(.6), 0)
keys.setdefault(25, {})['head'] = (-5, 6, 8)
keys.setdefault(70, {})['head'] = (2, -5, -5)


def sway(a, f):
    p = 2 * pi * f / IDLE
    for i, n in enumerate(DIR):                                         # a wave of air runs over the seeds
        s = sin(p - 1.6 * n[2] + n[0]) - sin(-1.6 * n[2] + n[0])
        a._set(f'seed{i}', None, Vector(n * .008 * s), None)


m.clip('idle', IDLE, Act(m, IDLE, keys, sway, SOFT, True, 3).done(), loop=True)

flutter = lambda f, q, k=26: {'wing.L': (0, k * q, k * q * .7), 'wing.R': (0, -k * q, -k * q * .7), 'winglet.L': (0, k * q * .7, 0), 'winglet.R': (0, -k * q * .7, 0)}

# Attack: she draws a breath, blows, and the seeds sail out in a double spiral that ends as small suns.
ATT, BLOW, HITF = 66, 16, 34
order = sorted(range(NS), key=lambda i: float(DIR[i] @ unit(A(.25, -.9, .15))), reverse=True)[:18]
keys = {
    0: {'blow': dict(scale=HIDDEN), 'smile': dict(scale=1), **eyes(1), **flutter(0, 0)},
    7: {'float': dict(loc=(0, .10, .10), rot=(-4, 2, -6)), 'chest': (-5, 0, -4), 'head': (4, 0, 2), **flutter(0, .8), 'leg1.L': (12, 0, 0), 'leg1.R': (16, 0, 0)},
    13: {'float': dict(loc=(0, .20, .14), rot=(-12, 0, -8)), 'chest': (-12, 0, -4), 'head': (-2, -4, 0), **eyes(1.1), **flutter(0, -.5), 'smile': dict(scale=.3),
         'blow': dict(scale=.6), 'leg1.L': (-12, 0, 0), 'leg1.R': (-6, 0, 0), 'leg2.L': (20, 0, 0)},
    BLOW - 1: {'smile': dict(scale=HIDDEN)},
    BLOW + 2: {'float': dict(loc=(0, -.10, .02), rot=(14, 0, 4)), 'chest': (14, 0, 4), 'head': (-10, 0, 0), **eyes(.42), **flutter(0, 1.2), 'blow': dict(scale=1.5),
               'leg1.L': (30, 0, 0), 'leg1.R': (36, 0, 0), 'leg2.L': (12, 0, 0)},
    BLOW + 10: {'float': dict(loc=(0, -.06, .03), rot=(12, 0, 4)), 'chest': (13, 0, 4), 'head': (-9, 0, 0), **eyes(.42), **flutter(0, .3), 'blow': dict(scale=1.35),
                'leg1.L': (28, 0, 0), 'leg1.R': (32, 0, 0)},
    BLOW + 14: {'blow': dict(scale=.4), 'smile': dict(scale=.4), **eyes(1)},
    HITF + 2: {'float': dict(loc=(0, .02, .08), rot=(0, 4, 0)), 'chest': (0, 0, 0), 'head': (-4, 4, 0), 'blow': dict(scale=HIDDEN), 'smile': dict(scale=1.25), **eyes(1.12), **flutter(0, -.4)},
    HITF + 12: {'float': dict(loc=(0, 0, .12), rot=(0, 6, 0)), 'head': (-2, 8, 0), **eyes(1.12), **flutter(0, .6), 'smile': dict(scale=1.2)},
}
POS, DR = A(.20, -.20, 1.00), A(-.26, -.80, .52)


def flight(j, f):
    """Seed j of the 18: (progress, place, direction)."""
    t0 = BLOW + .5 + j * .42
    end = SUNS[j % 9]
    T = 16.5

    def p(t):
        u = np.clip(t, 0, 1) ** 1.15
        a = pi * (j % 2) + .30 * j + 2 * pi * 1.15 * t
        R = (.95 * sin(pi * min(t * .95 + .02, 1)) ** .8) * min(1, t * 3)
        return start * (1 - u) + end * u + A(R * cos(a), 0, R * .8 * sin(a) + .25 * sin(pi * t))
    start = A(0, -.75, 1.35) + DIR[order[j]] * .3
    t = (f - t0) / T
    return t, p(max(t, 0)), p(min(max(t, 0) + .03, 1.03)) - p(max(t, 0) - .001)


def blow(a, f):
    w = curve(f, {0: 0, 10: 1, HITF - 2: 1, HITF + 14: 0})
    shake = 4 * sin(f * 2.4) * curve(f, {0: 0, BLOW: 0, BLOW + 2: 1, BLOW + 12: 0})
    grip(a, w, POS + A(0, curve(f, {0: 0, 13: .05, BLOW + 2: -.10, HITF: -.04}), 0), DR + A(0, 0, .02 * shake), shake)
    right(a, curve(f, {0: 0, 10: .9, 14: 1, BLOW + 4: 1, BLOW + 14: 0}), a.at('head', HC) + Vector((-.15, -.22, -.12)), (0, 40, -60))
    for j, i in enumerate(order):
        t, p, d = flight(j, f)
        b = f'seed{i}'
        if t <= 0:
            q = curve(f, {0: 0, BLOW - 1: 0, BLOW + 1: 1})
            a._set(b, None, Vector(DIR[i] * .03 * q), None)
        elif t < 1.0:
            W = Vector(DIR[i]).rotation_difference(Vector(unit(d)))
            back = a.d(b).to_quaternion()
            s = curve(t, {0: 1, .35: 2.0, .9: 2.1, 1: 1.2})
            a.put(b, lerp(a.at(b, C + DIR[i] * CR), p, min(1, t * 6)), Quaternion(Vector(unit(d)), 5 * t) @ back.slerp(W, min(1, t * 5)), (s, .65 * s + .35, s))
        else:                                                           # a new seed opens in its place
            a._set(b, None, None, max(HIDDEN, curve(f, {0: 0, 44 + j * .5: 0, 51 + j * .5: 1.12, 54 + j * .5: 1})))


for j in range(18):
    if j < 9:
        f = int(round(BLOW + .5 + j * .42 + 16.0))
        show(keys, f'fx_sun{j}', (f - 1, 0), (f + 2, 1.15), (f + 5, 1.0), (f + 10, 0, (0, 0, .25), (0, 0, 40)))
show(keys, 'fx_big', (HITF - 1, 0), (HITF + 2, 1.1, (0, 0, 0), (0, 0, 0)), (HITF + 6, 1.0, (0, 0, 0), (0, 0, 18)), (HITF + 13, 0, (0, 0, .1), (0, 0, 50)))
show(keys, 'fx_shock', (HITF, .2), (HITF + 5, 1.25), (HITF + 7, 1.35), (HITF + 10, 0))
show(keys, 'fx_floor', (HITF - 1, 0), (HITF + 4, 1.1), (HITF + 7, 1.25), (HITF + 10, 0))
for i in range(8):
    a_ = 2 * pi * i / 8 + .2
    d = A(cos(a_), sin(a_), .35 + .3 * (i % 2)) * 1.7
    show(keys, f'fx_dot{i}', (HITF, 0, (0, 0, 0)), (HITF + 4, 1.4, tuple(d * .7)), (HITF + 9, 1.1, tuple(d)), (HITF + 15, 0, tuple(d * 1.15 - A(0, 0, .3))))
for i in range(3):
    f = BLOW + i * 2
    show(keys, f'fx_wind{i}', (f, 0), (f + 6, (.9, .75, .9)), (f + 11, 1), (f + 16, (.5, 1, .5)), (f + 19, 0))
m.clip('attack', ATT, Act(m, ATT, keys, blow, SOFT).done(), hit=HITF)

# Defend: the seeds let go, sink around her from the top down and close as a globe that glows from inside.
DEF, G0, G1 = 64, 15, 43
keys = {
    0: {'blow': dict(scale=HIDDEN), **eyes(1), **flutter(0, 0)},
    5: {'float': dict(loc=(0, 0, .08), rot=(-6, 0, 0)), 'chest': (-4, 0, 0), 'head': (-4, 0, 0), **eyes(1.15), **flutter(0, .8)},
    G0 - 3: {'float': dict(loc=(0, .04, .02), rot=(-2, -3, 0)), 'chest': (6, 0, 0), 'head': (20, -4, -4), **eyes(.1), **flutter(0, -1.6), 'leg1.L': (-34, 0, 0), 'leg2.L': (46, 0, 0), 'leg1.R': (-34, 0, 0), 'leg2.R': (20, 0, 0)},
    G1: {'float': dict(loc=(0, .04, .02), rot=(-2, -3, 0)), 'chest': (6, 0, 0), 'head': (18, -4, -4), **eyes(.1), **flutter(0, -1.6), 'leg1.L': (-34, 0, 0), 'leg2.L': (46, 0, 0), 'leg1.R': (-34, 0, 0), 'leg2.R': (20, 0, 0)},
    G1 + 9: {'float': dict(loc=(0, 0, .09), rot=(-3, 0, 0)), 'head': (-4, 4, 0), **eyes(1.1), **flutter(0, .7)},
}


def shut(a, f):
    w = curve(f, {0: 0, 10: 1, G1 + 1: 1, G1 + 15: 0})
    grip(a, w, G + A(.05, -.17, -.10), A(0, .10, 1))
    right(a, w, G + A(-.03, -.17, -.22), (0, -30, -70))
    a._set('core', None, None, curve(f, {0: 1, 10: .45, G1 + 2: .45, G1 + 13: 1}))
    r = curve(f, {0: 1, G0: 1, 22: 1, 25: .93, 29: 1.04, 33: 1, G1: 1})       # the blow is felt
    for i, n in enumerate(DIR):
        b, k = f'seed{i}', (1 - n[2]) / 2
        s = curve(f, {3 + 5 * k: 0, 9 + 6 * k: 1, G1 + 1 + 4 * (1 - k): 1, G1 + 9 + 5 * (1 - k): 0})
        if s < 1e-3:
            continue
        spin = Quaternion(Vector((0, 0, 1)), math.radians(110 * (s - 1) + .9 * (f - G0)))
        home, q0 = a.at(b, C + n * CR), a.d(b).to_quaternion()
        d = spin @ Vector(n)
        c = lerp(a.at('clock', C), G, s)
        rad = CR + (GR * r + (i % 3 - 1) * .032 - CR) * s + .22 * sin(pi * s)
        p = Vector(lerp(home, c + np.array(d) * rad, min(1, s * 3)))
        a.put(b, p, q0.slerp(spin, min(1, s * 1.5)), tuple(1 + (q - 1) * s for q in (2.95, 1.0, 2.95)))


show(keys, 'fx_glow', (G0 - 6, 0), (G0, 1), (22, .98), (25, 1.04), (G1, 1), (G1 + 5, 0))
show(keys, 'fx_halo', (G0 - 2, 0, (0, 0, .35)), (G0 + 4, 1.0, (0, 0, 0), (0, 0, 0)), (24, 1.0), (28, 1.12), (G1 - 4, 1.0, (0, 0, 0)), (G1 + 3, 0, (0, 0, -.3)))
show(keys, 'fx_halo2', (22, .4), (27, 1.0), (32, 1.2), (35, 0))
m.clip('defend', DEF, Act(m, DEF, keys, shut, SOFT).done(), guard=(G0, G1))

# Summon: a silver globe hangs over the grass and glows; it bursts open, the seeds stream together to the clock, her wings spread.
SUM = 60
curled = {'float': dict(loc=(0, .04, .02), rot=(-2, -3, 0)), 'chest': (10, 0, 0), 'head': (24, -4, -4), **flutter(0, -1.6), 'leg1.L': (-34, 0, 0), 'leg2.L': (46, 0, 0), 'leg1.R': (-34, 0, 0), 'leg2.R': (20, 0, 0)}
keys = {
    0: {'blow': dict(scale=HIDDEN), **eyes(.08), **curled}, 22: {**eyes(.08), **curled},
    32: {'float': dict(loc=(0, -.02, .16), rot=(-8, 0, 0)), 'chest': (-10, 0, 0), 'head': (-6, 0, 0), **eyes(.85), **flutter(0, 1.3), 'leg1.L': (10, 0, 0), 'leg2.L': (6, 0, 0), 'leg1.R': (16, 0, 0), 'leg2.R': (8, 0, 0)},
    40: {**flutter(0, -.6), 'float': dict(loc=(0, 0, .12), rot=(-3, 3, 0)), 'head': (3, 4, 6), **eyes(.72)},
    49: {**flutter(0, .4), 'head': (3, 2, 4), **eyes(.72)}, 60: {'blow': dict(scale=HIDDEN), **eyes(1)}}


def unfold(a, f):
    w = curve(f, {0: 1, 24: 1, 44: 0, SUM: 0})
    grip(a, w, G + A(.05, -.17, -.10), A(0, .10, 1))
    right(a, curve(f, {0: 1, 22: 1, 34: 0, SUM: 0}), G + A(-.03, -.17, -.22), (0, -30, -70))
    a._set('core', None, None, curve(f, {0: .45, 26: .45, 42: 1, SUM: 1}))
    out = curve(f, {0: 0, 20: 0, 24: -.06, 31: .42, 44: 0, SUM: 0})              # a breath in, then the globe bursts
    for i, n in enumerate(DIR):
        b, k = f'seed{i}', (1 + n[2]) / 2
        s = curve(f, {0: 1, 26 + 5 * k: 1, 40 + 9 * k: 0, SUM: 0})
        if s < 1e-3:
            continue
        spin = Quaternion(Vector((0, 0, 1)), math.radians(1.1 * f + 130 * (1 - s)))
        home, q0 = a.at(b, C + n * CR), a.d(b).to_quaternion()
        d = spin @ Vector(n)
        c = lerp(a.at('clock', C), G, s)
        rad = CR + (GR + out + (i % 3 - 1) * .032 - CR) * s + .15 * sin(pi * s)
        g_ = curve(f, {0: 2.95, 24: 2.95, 32: 1.9, SUM: 1.9})
        a.put(b, Vector(lerp(home, c + np.array(d) * rad, min(1, s * 3))), q0.slerp(spin, min(1, s * 1.5)), tuple(1 + (q - 1) * s for q in (g_, 1.0, g_)))


show(keys, 'fx_glow', (2, .3), (12, 1), (20, .98), (24, .90), (28, 0))
show(keys, 'fx_halo', (23, .5), (29, 1.15), (32, 1.3), (34, 0))
show(keys, 'fx_halo2', (25, .5), (32, 1.25), (36, 1.45), (38, 0))
m.clip('summon', SUM, Act(m, SUM, keys, unfold, SOFT).done())

if os.environ.get('COUNT'):
    n = {}
    for g in m.parts:
        k = max(g.w[1], key=lambda b: g.w[1][b].max()) if g.w[0] == 'map' else g.w[1][0]
        k = ''.join(c for c in k if not c.isdigit())
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print('COUNT', sorted(n.items(), key=lambda q: -q[1]))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=20, yaw=16, pitch=5, zoom=1.12), ao_tint='#6a5a20', ao=0 if '--draft' in sys.argv else .55)
