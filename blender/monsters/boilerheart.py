"""Boilerheart, the Midnight Express: a steam locomotive that stood up and became a knight.

The chest is a boiler that lies on its side: firebox door in front, a clock drum on the hunched back. Driving wheels are
the pauldrons. Each arm is a true linkage in the plane of its wheel: the wheel, an elbow wheel with the same crank, the
coupling rod between them, and a second rod that drives a crosshead along the forearm. So the rods always fit exactly,
however the arm moves and the wheel turns. Every part rides on one bone; the clips are solved frame by frame (`Loco`).
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
import forge
from forge import *

TAU = 2 * math.pi
V = lambda *a: Vector(a)
A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
FIRE, GO, STOPL = 'glow:#ff8a2a', 'glow:#35f0a0', 'glow:#ff3a2a'

forge.SURFACES['gloss'] = lambda p: (p.noise(3, 1) * 0, p.noise(3, 1) * 0 + 1, .001)  # even paint, no pattern at all

PAL = {  # dark, middle, light, material
    'C': ('#b8633f', '#e09572', '#f9c6aa', 'metal'),   # polished copper, the main colour
    'D': ('#8a4427', '#bd6c47', '#dc9370', 'metal'),   # deep copper
    'B': ('#c48434', '#f2c468', '#ffeab4', 'metal'),   # pale brass trim
    'I': ('#22232c', '#3b3d4a', '#6a6d7e', 'metal'),   # blue-black iron
    'S': ('#9aa2ba', '#e2e6f0', '#ffffff', 'metal'),   # polished rods
    'E': ('#ecd9b0', '#fdf3dc', '#fffaf0', 'bone'),    # cream enamel
    'K': ('#1d1826', '#2b2436', '#3c3450', 'bone'),    # numerals, hands
    'N': ('#120d14', '#1d1420', '#2a1c28', 'bone'),    # dark insides
    'F': ('#ff5a10', '#ff9a2a', '#ffe08a', FIRE),
    'H': ('#ffc04a', '#ffe68a', '#fffbe0', FIRE),
    'G': ('#12b878', '#3cf2aa', '#d8ffee', GO),
    'R': ('#d81a14', '#ff4a34', '#ffc0a8', STOPL),
}


def paint(g, key, axis=2, k=1.0, lo=None, hi=None):
    """Smooth dark-to-light gradient of a palette colour along an axis."""
    d, c, l, mat = PAL[key]
    p = g.v[:, axis]
    lo, hi = p.min() if lo is None else lo, p.max() if hi is None else hi
    t = np.clip((p - lo) / max(hi - lo, 1e-6), 0, 1) if hi - lo > 1e-5 else np.full(len(p), .6)
    g.col[:, :3] = np.where((t < .5)[:, None], mix(d, c, smoothstep(t, -.4, .5)), mix(c, l, smoothstep(t, .5, 1.2)))
    if not mat.startswith('glow'):
        g.col[:, :3] *= k
    g.mat = mat
    g.surf = None if mat.startswith('glow') else ('gloss', 1.0, .5)
    return g


# ---------------------------------------------------------------- shapes

def fillet(p, r, seg=2, closed=False):
    """Round the corners of a polyline."""
    p = [np.asarray(q, float) for q in p]
    n, o = len(p), []
    for i, b in enumerate(p):
        if not closed and i in (0, n - 1):
            o.append(b)
            continue
        a, c = p[i - 1], p[(i + 1) % n]
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        if la < 1e-6 or lc < 1e-6 or np.dot((b - a) / la, (c - b) / lc) > .97:
            o.append(b)
            continue
        q = min(r, .45 * la, .45 * lc)
        s, e = b + (a - b) / la * q, b + (c - b) / lc * q
        for t in np.linspace(0, 1, seg + 1):
            o.append(s * (1 - t) ** 2 + 2 * b * t * (1 - t) + e * t * t)
    return o


def segs(n):
    """Round parts get fewer sides the smaller they are."""
    return max(10, int(round(n * .37)) * 2)


def turn(prof, key='C', seg=28, r=.012, res=1, k=1.0, fs=1, paint_=True):
    """Lathe about z with rounded corners. prof: (radius, z). It closes itself on the axis with flat caps."""
    prof = [tuple(q) for q in prof]
    if prof[0][0] > 1e-5:
        prof = [(0, prof[0][1])] + prof
    if prof[-1][0] > 1e-5:
        prof = prof + [(0, prof[-1][1])]
    if res > 1:
        prof = [tuple(q) for q in spline(prof, res)]
        prof = [(max(a, 0), b) for a, b in prof]
    else:
        prof = fillet(prof, r, fs)
    q = []
    for i, p in enumerate(prof):  # an inner ring keeps the caps from being long needles
        q.append(p)
        if i + 1 < len(prof):
            n = prof[i + 1]
            for a, b, inv in ((p, n, 0), (n, p, 1)):
                if a[0] < 1e-5 and b[0] > .05:
                    q.append((b[0] * .5, a[1] + (b[1] - a[1]) * .5))
                    break
    g = lathe(q, segs(seg), sharp=55)
    return paint(g, key, k=k) if paint_ else g


def hoop(R, sec, key='B', seg=40, r=.01, fs=1):
    """Closed ring about z with a rounded cross-section [(radius, z)...]."""
    sec = fillet([(a - R, b) for a, b in sec], r, fs, True)
    g = ring(R, seg=segs(seg), section=sec, sharp=55)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return paint(g, key)


def band(R, w, t=.02, z=0.0, key='B', seg=40, r=.008):
    return hoop(R, [(R - .02, z - w / 2), (R + t, z - w / 2), (R + t, z + w / 2), (R - .02, z + w / 2)], key, seg, r)


TOOTH = ((0, 1), (.20, .95), (.34, .08), (.5, 0), (.66, .08), (.80, .95))


def teeth(n):
    """-> angles and tooth height 0..1 of a cog with n teeth"""
    a = np.array([(i + t) / n * TAU for i in range(n) for t, _ in TOOTH])
    return a, np.array([h for _ in range(n) for _, h in TOOTH])


def cog(R, h, n, r_in, t, key='B', c=.012):
    """Solid cog about z: root radius R, teeth h high, bore r_in, thickness t."""
    a, u = teeth(n)
    ro = R + h * u
    rows = [(np.full_like(a, r_in), -t / 2), (np.full_like(a, r_in), t / 2), (np.full_like(a, R - .03), t / 2), (ro - c, t / 2), (ro, t / 2 - c), (ro, -t / 2 + c),
            (ro - c, -t / 2), (np.full_like(a, R - .03), -t / 2)]
    k, m_ = len(a), len(rows)
    v = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(k, z)], 1) for r, z in rows])
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % m_) * k + (j + 1) % k, ((i + 1) % m_) * k + j) for i in range(m_) for j in range(k)]
    g = Geo(v, f, sharp=50)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return paint(g, key)


def shell(prof, a0, a1, t=.03, n=14, key='C', e=.018, ends=1.0):
    """Curved plate: a profile [(radius, z)...] turned about z from angle a0 to a1 (degrees), with rounded borders."""
    p = np.asarray(prof, float)
    d = np.gradient(p, axis=0)
    nr = np.stack([d[:, 1], -d[:, 0]], 1)
    nr /= np.linalg.norm(nr, axis=1, keepdims=True)
    if np.mean(nr[:, 0]) < 0:
        nr = -nr
    tn = d / np.linalg.norm(d, axis=1, keepdims=True)
    k = len(p)
    w = np.ones(k)
    p = np.vstack([p[:1], p[:1] + tn[:1] * e, p[1:-1], p[-1:] - tn[-1:] * e, p[-1:]])
    nr = np.vstack([nr[:1], nr, nr[-1:]])
    w = np.r_[.35, 1, np.ones(k - 2), 1, .35]
    k += 2
    rm = p[:, 0].mean()
    da = math.degrees(e / rm)
    ang = np.r_[a0, np.linspace(a0 + da, a1 - da, n), a1]
    wa = np.r_[.35, np.ones(n), .35]
    v = []
    for a, q in zip(np.radians(ang), wa):
        for sg in (1, -1):
            r = p + nr * (sg * t / 2 * np.minimum(w, q))[:, None]
            v.append(np.stack([r[:, 0] * math.cos(a), r[:, 0] * math.sin(a), r[:, 1]], 1))
    v = np.concatenate(v)
    N, f = len(ang), []
    o, i_ = (lambda i, j: 2 * i * k + j), (lambda i, j: (2 * i + 1) * k + j)
    for i in range(N - 1):
        for j in range(k - 1):
            f += [(o(i, j), o(i + 1, j), o(i + 1, j + 1), o(i, j + 1)), (i_(i, j), i_(i, j + 1), i_(i + 1, j + 1), i_(i + 1, j))]
        f += [(o(i, 0), i_(i, 0), i_(i + 1, 0), o(i + 1, 0)), (o(i, k - 1), o(i + 1, k - 1), i_(i + 1, k - 1), i_(i, k - 1))]
    for j in range(k - 1):
        f += [(o(0, j), o(0, j + 1), i_(0, j + 1), i_(0, j)), (o(N - 1, j), i_(N - 1, j), i_(N - 1, j + 1), o(N - 1, j + 1))]
    g = Geo(v, f, sharp=60)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return paint(g, key)


def join(gs):
    v, f, c, p, n = [], [], [], [], 0
    for g in gs:
        v.append(g.v); c.append(g.col); p.append(g._p0())
        f += [tuple(i + n for i in q) for q in g.f]
        n += len(g.v)
    o = Geo(np.vstack(v), f, np.vstack(c), gs[0].mat, gs[0].sharp)
    o.p0, o.surf = np.vstack(p), gs[0].surf
    return o


def rivets(spots, r=.026, key='B'):
    """Round-headed rivets at [(point, normal)...]."""
    o = []
    for p, n in spots:
        a = np.arange(8) * TAU / 8
        v = [(q * math.cos(t), q * math.sin(t), z) for q, z in ((r, -.012), (r * .84, r * .58)) for t in a] + [(0, 0, r * .88)]
        g = Geo(v, [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [(8 + i, 8 + (i + 1) % 8, 16) for i in range(8)], sharp=180)
        o.append(paint(g, key).aim(p, n, (.123, -.7, .7)))
    return join(o)


def rivet_ring(R, z, n, r=.026, key='B', a0=0.0, a1=360.0, up=False, off=0.0):
    a = np.radians(a0 + (np.arange(n) + off) * (a1 - a0) / (n if a1 - a0 >= 359 else n - 1))
    return rivets([((R * math.cos(t), R * math.sin(t), z), (0, 0, 1) if up else (math.cos(t), math.sin(t), 0)) for t in a], r, key)


def rod(a, b, r, key='S', seg=16, c=.012):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    return turn([(r - c, 0), (r, c), (r, L - c), (r - c, L)], key, seg, r=.004, fs=1).aim(a, b - a, (.1, -.99, .1))


def pipe(pts, r, key='C', sides=12, res=8, cap='round', axis=2, **kw):
    return paint(tube(pts, r, sides=min(sides, 10), res=max(1, round(res * .6)), cap=cap, sharp=180, **kw), key, axis)


def pebble(p, r, key='C', seg=22, rings=12):
    return paint(ball(r, segs(seg), max(6, round(rings * .75))).move(*p), key)


def slab(poly, t, key='K', b=.006, sharp=50):
    """Flat raised shape in the XZ plane, front towards -Y, its back on y = 0."""
    return paint(extrude(poly, t, b, sharp=sharp).move(0, -t / 2, 0), key)


def box(sx, sy, sz, key='I', b=.03, seg=2, p=(0, 0, 0)):
    return paint(block((sx, sy, sz), bevel=b, seg=min(seg, 2)).move(*p), key)


OUT = {}


def put(bone, *gs, mirror=False):
    for g in gs:
        for q in (g if isinstance(g, (list, tuple)) else [g]):
            OUT.setdefault((bone, q.mat, q.surf, q.sharp), []).append(q)
            if mirror:
                OUT.setdefault((forge._flip(bone), q.mat, q.surf, q.sharp), []).append(q.mirrored())


def flush():
    """Join everything on one bone, and leave out the faces that nobody can ever see: those whose every line of sight ends
    in the same rigid group. One row of faces next to a visible one always stays, so no seam opens."""
    from mathutils.bvhtree import BVHTree
    k = np.arange(64) + .5
    ph, th = np.arccos(1 - 2 * k / 64), np.pi * (1 + 5 ** .5) * k
    dirs = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    bones = {}
    for (bone, *_), gs in OUT.items():
        bones.setdefault(bone, []).append(join(gs))
    for bone, gs in bones.items():
        al = join(gs)
        tree = BVHTree.FromPolygons([tuple(p) for p in al.v], al.f)
        for g in gs:
            seen = set()
            for q in g.f:
                p = g.v[list(q)]
                n = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                l_ = np.linalg.norm(n)
                if l_ < 1e-12:
                    continue
                n, c, ds = n / l_, p.mean(0), [Vector(d) for d in dirs[dirs @ (n / l_) > .05]]
                spots = [c] + [c + (x - c) * .82 for x in p] + [c + ((x + y) / 2 - c) * .82 for x, y in zip(p, np.roll(p, -1, 0))]
                if any(tree.ray_cast(Vector(o_ + n * .002), d)[0] is None for o_ in spots for d in ds):
                    seen.update(q)
            f = [q for q in g.f if any(i in seen for i in q)]
            used = sorted({i for q in f for i in q})
            mp = {i: j for j, i in enumerate(used)}
            if not used:
                continue
            g.p0 = g._p0()[used]
            g.v, g.col, g.f = g.v[used], g.col[used], [tuple(mp[i] for i in q) for q in f]
            m.add(g, bone)


def aimed(gs, *a):
    return [g.aim(*a) for g in gs]


# ---------------------------------------------------------------- a pose for every frame

def pchip(f, keys):
    """Smooth through {frame: value} without overshoot, so holds hold."""
    fr = sorted(keys)
    x, y = np.asarray(fr, float), np.asarray([keys[q] for q in fr], float)
    if len(x) == 1 or f <= x[0]:
        return y[0]
    if f >= x[-1]:
        return y[-1]
    h = np.diff(x)
    d = np.diff(y, axis=0) / (h if y.ndim == 1 else h[:, None])
    k = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b, w1, w2 = d[i - 1], d[i], 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        k[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b)), 0)
    i = min(int(np.searchsorted(x, f, 'right')) - 1, len(x) - 2)
    t = (f - x[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * k[i]
            + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * k[i + 1])


def ramp(f, a, b, lo=0.0, hi=1.0):
    return float(lo + (hi - lo) * smoothstep(f, a, b))


def spike(f, a, p, b):
    return ramp(f, a, p) * (1 - ramp(f, p, b))


def jolt(f, t0, decay=4.0, period=6.0):
    return 0.0 if f < t0 else math.exp(-(f - t0) / decay) * math.cos(TAU * (f - t0) / period)


def rot3(x=0, y=0, z=0):
    return Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_matrix()


def basis(a, b):
    a = Vector(a).normalized()
    b = Vector(b)
    b = (b - a * b.dot(a)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def bend(P, E, a, b, q):
    """Middle and end of a two-part limb from P towards E, the middle on the side of q."""
    d = E - P
    dist = d.length
    r = min(max(dist, abs(a - b) + 1e-3), (a + b) * .999)
    d.normalize()
    q = (q - d * q.dot(d)).normalized()
    x = (a * a + r * r - b * b) / (2 * r)
    return P + d * x + q * math.sqrt(max(a * a - x * x, 0)), P + d * r, dist - a - b


class Pose:
    """The body in one frame. D[bone] moves a point of the rest model to where it is now."""
    short = {}
    wrist = {}

    def __init__(s):
        s.D, s.scale = {}, {}

    def h(s, b):
        return V(*m.bones[b][0])

    def d(s, b):
        if b not in s.D:
            p = m.bones[b][2]
            s.D[b] = s.d(p).copy() if p else Matrix.Identity(4)
        return s.D[b]

    def par(s, b):
        return s.d(m.bones[b][2])

    def world(s, b, pos, R):
        s.D[b] = Matrix.Translation(pos) @ R.to_4x4() @ Matrix.Translation(-s.h(b))

    def fk(s, b, x=0, y=0, z=0, loc=(0, 0, 0)):
        h = s.h(b)
        s.D[b] = s.par(b) @ Matrix.Translation(h + V(*loc)) @ rot3(x, y, z).to_4x4() @ Matrix.Translation(-h)

    def hinge(s, b, axis, deg, loc=(0, 0, 0)):
        h = s.h(b)
        s.D[b] = s.par(b) @ Matrix.Translation(h + V(*loc)) @ Matrix.Rotation(math.radians(deg), 4, V(*axis)) @ Matrix.Translation(-h)

    def pt(s, b, p):
        return s.d(b) @ V(*p)

    def leg(s, b1, b2, end0, E, pole):
        P0, K0, E0 = s.h(b1), s.h(b2), V(*end0)
        u0, v0 = K0 - P0, E0 - K0
        P = s.par(b1) @ P0
        K, E2, over = bend(P, E, u0.length, v0.length, pole)
        s.over = max(getattr(s, 'over', 0), over)
        if over > .01:
            s.short[b2] = max(s.short.get(b2, 0), over)
        ref = V(1, 0, 0)  # the knee's hinge
        n = (K - P).cross(E2 - K)
        if n.dot(s.par(b1).to_3x3() @ ref) < 0:
            n = -n
        for b, p, u, w in ((b1, P, u0, K - P), (b2, K, v0, E2 - K)):
            s.world(b, p, basis(w, n) @ basis(u, ref).transposed())

    def arm(s, q, W, axis, phase):
        """The linkage. q: '.L' or '.R'; W: the wrist; axis: the wheel's outward axis (a wish); phase: wheel angle, degrees."""
        sg = 1 if q == '.L' else -1
        S = s.d('chest') @ s.h('shoulder' + q)
        d = W - S
        ax = Vector(axis) * sg
        ax = (ax - d * ax.dot(d) / d.length_squared).normalized()  # rest +X
        K, W2, over = bend(S, W, L1, L2, ax.cross(d))
        if over > .01:
            s.short['arm' + q] = max(s.short.get('arm' + q, 0), over)
        fr = lambda dn: Matrix((ax, (-dn).cross(ax), -dn)).transposed()  # columns x, y, z with -z along the bone
        d1, d2 = (K - S).normalized(), (W2 - K).normalized()
        R1, R2 = fr(d1), fr(d2)
        up = s.d('chest').to_3x3() @ V(0, 0, 1)
        up = (up - ax * up.dot(ax)).normalized()
        Rs = fr(-up)
        s.world('shoulder' + q, S, Rs)
        s.world('arm1' + q, S, R1)
        s.world('arm2' + q, K, R2)
        Rw = Rs @ rot3(phase)
        s.world('wheel' + q, S, Rw)
        s.world('ewheel' + q, K, Rw)
        pin = Rw @ V(0, -CR, 0)
        s.world('rod' + q, S + pin, R1)
        a, b = pin.dot(d2), (pin - d2 * pin.dot(d2)).length
        x = a + math.sqrt(RL * RL - b * b)
        s.world('cross' + q, K + d2 * x, R2)
        s.world('rod2' + q, K + pin, fr((d2 * x - pin).normalized()))
        return R2


class Loco(Monster):
    poser = None

    def _make_actions(s):
        ad = s.arm.animation_data_create()
        B = {b: s.arm.data.bones[b].matrix_local.to_quaternion() for b in s.bones}
        heads = {b: V(*q[0]) for b, q in s.bones.items()}
        for name, c in s.clips.items():
            L, data = c['length'], {b: [] for b in s.bones}
            for f in range(L + 1):
                P = Pose()
                s.poser(P, name, f, L)
                for b, (_, _, p) in s.bones.items():
                    M = (P.d(p).inverted() if p else Matrix.Identity(4)) @ P.d(b)
                    lo = B[b].inverted() @ (M @ heads[b] - heads[b])
                    q = B[b].inverted() @ M.to_3x3().to_quaternion() @ B[b]
                    if data[b] and Quaternion(data[b][-1][3:7]).dot(q) < 0:
                        q.negate()
                    sc = P.scale.get(b, HIDDEN if b.startswith('fx') else 1)
                    data[b].append((*lo, *q, *((sc,) * 3 if np.isscalar(sc) else sc)))
            act = bpy.data.actions.new(name)
            ad.action = act
            s.arm.pose.bones[0].keyframe_insert('location', frame=0)
            bag = act.layers[0].strips[0].channelbag(ad.action_slot)
            for fc in list(bag.fcurves):
                bag.fcurves.remove(fc)
            for b, rows in data.items():
                a = np.array(rows)
                for path, k0, n in (('location', 0, 3), ('rotation_quaternion', 3, 4), ('scale', 7, 3)):
                    still = np.ptp(a[:, k0:k0 + n], 0).max() < 1e-6
                    fr = np.array([0, L]) if still else np.arange(L + 1)
                    for i in range(n):
                        fc = bag.fcurves.new(f'pose.bones["{b}"].{path}', index=i, group_name=b)
                        fc.keyframe_points.add(len(fr))
                        fc.keyframe_points.foreach_set('co', np.column_stack([fr, a[fr, k0 + i]]).ravel())
                        fc.keyframe_points.foreach_set('interpolation', np.ones(len(fr), np.int32))
                        fc.update()
            tr = ad.nla_tracks.new()
            tr.name = name
            tr.strips.new(name, 0, act)
            tr.mute = True
            c['action'] = act
            ad.action = None
        for b, over in Pose.short.items():
            print(f'reach: {b} is {over:.2f} m short')
        print('largest wrist bend', {k: round(v) for k, v in Pose.wrist.items()})
        s.pose('idle', 0)
        for tr in ad.nla_tracks:
            tr.mute = tr.name != 'idle'


m = Loco('boilerheart', 'Boilerheart, the Midnight Express', deck='Clockwork', role='ace', attribute='FIRE', type='Machine', level=8,
         atk=3000, defense=2400, accent='#ff8a2a', range='melee', reach=3.6,
         lore='It left the last station a hundred years ago and has never once been late. '
              'Those who hear the whistle at midnight are already on the timetable.')

# ---------------------------------------------------------------- skeleton

B = m.bone
BZ, BR = 2.26, .72                      # boiler: height of its axis, radius
HIP, KNEE, ANK = (.42, .02, 1.30), (.47, -.05, .80), (.47, .03, .27)
SHO, L1, L2, CR, RL = (.98, -.02, 2.52), .80, .70, .165, .40  # shoulder, upper arm, forearm, crank, second rod
ELB, WRI = (SHO[0], SHO[1], SHO[2] - L1), (SHO[0], SHO[1], SHO[2] - L1 - L2)
FIST = .21                              # wrist to the middle of the grip
GRIP = (WRI[0], WRI[1], WRI[2] - FIST)
HD = (0, -.40, 3.01)                    # neck
CLK, CLD = A(0, .60, 2.86), unit((0, math.cos(math.radians(47)), math.sin(math.radians(47))))  # clock: centre of the dial, its direction
DOOR = (.47, -.80, BZ)
B('root', (0, 0, 0), (0, 0, .25))
B('hips', (0, .02, 1.30), (0, .02, 1.45), 'root')
B('waist', (0, .02, 1.46), (0, .02, 1.6), 'hips')
B('chest', (0, .02, 1.62), (0, .02, 2.2), 'waist')
B('head', HD, (0, -.40, 3.35), 'chest')
B('door', DOOR, (DOOR[0], DOOR[1], BZ + .3), 'chest')
B('heart', (0, -.74, BZ), (0, -.9, BZ), 'chest')
B('cogwheel', tuple(CLK), tuple(CLK + CLD * .2), 'chest')
for n in ('hour', 'minute', 'second'):
    B(n, tuple(CLK), tuple(CLK + CLD * .2), 'chest')
B('leg1.L', HIP, KNEE, 'hips')
B('leg2.L', KNEE, ANK, 'leg1.L')
B('foot.L', ANK, (ANK[0], ANK[1] - .2, ANK[2]), 'leg2.L')
B('skirt.L', (.50, .02, 1.32), (.62, .02, 1.0), 'hips')
B('shoulder.L', SHO, (SHO[0] + .2, SHO[1], SHO[2]), 'chest')
B('wheel.L', SHO, (SHO[0] + .2, SHO[1], SHO[2]), 'shoulder.L')
B('arm1.L', SHO, ELB, 'shoulder.L')
B('ewheel.L', ELB, (ELB[0] + .2, ELB[1], ELB[2]), 'arm1.L')
B('rod.L', (SHO[0], SHO[1] - CR, SHO[2]), (ELB[0], ELB[1] - CR, ELB[2]), 'arm1.L')
B('arm2.L', ELB, WRI, 'arm1.L')
CROSS = (ELB[0], ELB[1], ELB[2] - math.sqrt(RL * RL - CR * CR))
B('cross.L', CROSS, (CROSS[0], CROSS[1], CROSS[2] - .1), 'arm2.L')
_u = unit(A(*CROSS) - A(ELB[0], ELB[1] - CR, ELB[2]))
B('rod2.L', (ELB[0], ELB[1] - CR, ELB[2]), (ELB[0], ELB[1] - CR, ELB[2] - .3), 'arm2.L')  # modelled hanging straight down
B('hand.L', WRI, GRIP, 'arm2.L')
m.mirror_bones()
HAM = 1.42                              # grip to the middle of the hammer head
HX, HY, HZ = -GRIP[0], GRIP[1], GRIP[2]
B('hammer', (HX, HY, HZ), (HX, HY - .4, HZ), 'hand.R')
B('ram', (HX, HY - HAM, HZ), (HX, HY - HAM, HZ - .3), 'hammer')
B('ram2', (HX, HY - HAM, HZ), (HX, HY - HAM, HZ + .3), 'hammer')
B('lamp', GRIP, (GRIP[0], GRIP[1], GRIP[2] - .3), 'hand.L')
B('lantern', (GRIP[0], GRIP[1], GRIP[2] - .3), (GRIP[0], GRIP[1], GRIP[2] - .6), 'lamp')

# ---------------------------------------------------------------- boiler

FWD = lambda y=0.0, z=BZ, x=0.0: ((x, y, z), (0, -1, 0), (0, 0, 1))  # local z runs to the front, local -y up
boiler = turn(spline([(.001, -.72), (.30, -.70), (.54, -.60), (.68, -.40), (BR, -.12), (BR + .005, .18), (.705, .46)], 3), 'C', 60, paint_=False)
boiler.aim(*FWD())
put('chest', paint(boiler, 'C', lo=BZ - .75, hi=BZ + .8))
for s_ in (-.10, .24):
    put('chest', paint(band(BR, .075, .022, s_, 'B', 56).aim(*FWD()), 'B', lo=BZ - .7, hi=BZ + .75))
put('chest', paint(rivet_ring(BR + .022, .07, 30, .024, 'D', off=.5).aim(*FWD()), 'D', lo=BZ - .7, hi=BZ + .75))
# smokebox: iron ring with a bolted copper face
put('chest', paint(hoop(.72, [(.64, .40), (.765, .40), (.79, .46), (.79, .66), (.765, .735), (.70, .77), (.655, .755), (.64, .70)], 'C', 60, .02, 1).aim(*FWD()), 'C', lo=BZ - .8, hi=BZ + .8))
put('chest', paint(band(.79, .06, .016, .43, 'I', 60).aim(*FWD()), 'I', lo=BZ - .8, hi=BZ + .8))
put('chest', paint(hoop(.60, [(.50, .60), (.66, .60), (.66, .725), (.50, .725)], 'I', 56, .01).aim(*FWD()), 'I', lo=BZ - .8, hi=BZ + .8))
put('chest', paint(rivet_ring(.715, .762, 20, .030, up=True, off=.5).aim(*FWD()), 'B', lo=BZ - .7, hi=BZ + .7))
put('chest', paint(hoop(.55, [(.50, .70), (.565, .70), (.565, .775), (.50, .775)], 'B', 48, .02).aim(*FWD()), 'B', lo=BZ - .6, hi=BZ + .6))
put('chest', paint(turn([(.51, .62), (.51, .66)], 'N', 40, paint_=False).aim(*FWD()), 'N'))
g = lathe([(0, .675), (.18, .675), (.34, .675), (.44, .675)], 36)     # the fire behind the door
g.aim(*FWD())
g.f = [q for q in g.f]
r_ = np.hypot(g.v[:, 0], g.v[:, 2] - BZ)
g = paint(g, 'F')
g.col[:, :3] = mix('#ff8a1e', '#8e1804', smoothstep(r_, .10, .42))
put('chest', g)


def heart(s_=1.0, k=40):
    t = np.linspace(0, TAU, k, endpoint=False)
    x = 16 * np.sin(t) ** 3
    z = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    for _ in range(3):  # soften the notch and the point
        x, z = [(np.roll(q, 1) + 2 * q + np.roll(q, -1)) / 4 for q in (x, z)]
    return np.stack([x, z + 2.5], 1) / 16 * s_


o = heart(.27)
rows = [(0.001, .115), (.3, .11), (.6, .085), (.82, .05), (.95, .02), (1.0, 0)]
ci = o / np.linalg.norm(o, axis=1, keepdims=True) * .20   # round in the middle, a heart at the rim: no seam below the notch
mixed = lambda a: ci * (1 - smoothstep(a, .3, .95)) + o * smoothstep(a, .3, .95)
v = np.concatenate([np.stack([mixed(a)[:, 0] * a, np.full(len(o), -b), mixed(a)[:, 1] * a], 1) for a, b in rows])
k = len(o)
g = Geo(v, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k)], sharp=180)
q = np.linalg.norm(g.v[:, [0, 2]], axis=1)
g = paint(g.move(0, -.735, BZ), 'H')
g.col[:, :3] = mix('#fff8d8', '#ffc24a', smoothstep(q, .06, .25))
put('heart', g)
# door: a copper ring with a grille; it swings on two hinges at the monster's left
door = [hoop(.42, [(.335, .765), (.505, .765), (.505, .80), (.46, .845), (.375, .845), (.335, .815)], 'C', 48, .02, 3),
        hoop(.34, [(.325, .77), (.355, .77), (.355, .855), (.325, .855)], 'B', 44, .01)]
door = [paint(g.aim(*FWD()), key, lo=BZ - .5, hi=BZ + .5) for g, key in zip(door, 'CB')]
win = heart(.235, 44) * (1.0, 1.0)
wa = np.arctan2(win[:, 1], win[:, 0])
rows = [(1.0, -.03), (1.0, .012), (1.04, .022), (None, .022)]
v = np.concatenate([np.stack([*(win * q).T, np.full(len(win), h)], 1) if q else np.stack([.35 * np.cos(wa), .35 * np.sin(wa), np.full(len(win), h)], 1) for q, h in rows])
k = len(win)
g = Geo(np.stack([v[:, 0], -.79 - v[:, 2], BZ + v[:, 1]], 1), [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(3) for j in range(k)], sharp=50)
if np.sum(g.normals()[2 * k:3 * k, 1]) > 0:
    g.f = [q[::-1] for q in g.f]
door.append(paint(g, 'I', lo=BZ - .4, hi=BZ + .4))
q = np.stack([win[:, 0] * 1.06, np.full(k, -.815), BZ + win[:, 1] * 1.06], 1)
t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
t /= np.linalg.norm(t, axis=1, keepdims=True)
nn = np.cross(t, (0, 1, 0))
c = np.linspace(0, TAU, 8, endpoint=False)
v = np.concatenate([q + .021 * (math.cos(x) * nn + math.sin(x) * A(0, 1, 0)) for x in c])
g = Geo(v, [(i * k + j, i * k + (j + 1) % k, ((i + 1) % 8) * k + (j + 1) % k, ((i + 1) % 8) * k + j) for i in range(8) for j in range(k)], sharp=180)
if np.sum(g.normals() * (g.v - np.tile(q, (8, 1)))) < 0:
    g.f = [x[::-1] for x in g.f]
door.append(paint(g, 'B', lo=BZ - .3, hi=BZ + .3))
for z in (-.20, .20):
    door.append(box(.20, .05, .085, 'I', .02, 2, (.46, -.875, BZ + z)))
door.append(rod((.545, -.86, BZ - .30), (.545, -.86, BZ + .30), .032, 'I', 14))
door.append(pebble((-.43, -.90, BZ), .048, 'B', 16, 8))
put('door', *door)
# saddle, waist and turntable
put('chest', paint(turn(spline([(.34, 1.60), (.37, 1.66), (.46, 1.80), (.60, 1.98)], 3), 'D', 40).scale(1, 1.05, 1).move(0, .02, 0), 'D'))
put('waist', turn([(.36, 1.45), (.40, 1.47), (.40, 1.57), (.36, 1.61)], 'I', 40, .02).move(0, .02, 0))
put('waist', rivet_ring(.40, 1.52, 16, .026).move(0, .02, 0))
# handrails along the flanks of the boiler
for y0, y1 in ((-.40, .28),):
    a = math.radians(52)
    x, z = math.cos(a) * (BR + .085), BZ + math.sin(a) * (BR + .085)
    put('chest', pipe([(x, y0, z), (x, -.06, z + .004), (x, y1, z - .015)], .022, 'S', 10, 4), mirror=True)
    for y in (y0 + .03, (y0 + y1) / 2, y1 - .03):
        put('chest', rod((math.cos(a) * BR * .97, y, BZ + math.sin(a) * BR * .97), (x + .012, y, z + .012), .024, 'B', 10), mirror=True)
# whistles
WH = (.36, .06)
wz = BZ + math.sqrt(BR ** 2 - WH[0] ** 2)
put('chest', turn([(.075, -.06), (.075, .03), (.04, .045), (.04, .11), (.062, .125), (.066, .28), (.058, .33), (.02, .36), (.02, .385), (.034, .40), (.034, .43), (.012, .445)], 'B', 18, .008).move(*WH, wz), mirror=True)
# shoulder sockets
put('chest', paint(turn([(.36, 0), (.37, .05), (.33, .10), (.28, .20), (.25, .24)], 'I', 32, .02).aim((.56, SHO[1], SHO[2]), (1, 0, 0), (0, -1, 0)), 'I'), mirror=True)
put('chest', paint(hoop(.345, [(.32, .10), (.375, .10), (.375, .15), (.32, .15)], 'B', 32, .014).aim((.56, SHO[1], SHO[2]), (1, 0, 0), (0, -1, 0)), 'B'), mirror=True)

# ---------------------------------------------------------------- clock on the back

CA = lambda h=0.0: (tuple(CLK + CLD * h), tuple(CLD), (0, -1, 0))   # local z out of the dial, local -y up its face
DU = np.cross(CLD, (1, 0, 0))                                       # up along the dial
DU = DU if DU[2] > 0 else -DU
DX = np.cross(DU, -CLD)                                             # to the right, for somebody who reads the clock
on_dial = lambda gs, h=0.0: [g.aim(tuple(CLK + CLD * h), tuple(DU), tuple(CLD)) for g in gs]  # parts drawn in XZ, front -Y
put('chest', paint(turn(spline([(.40, -.62), (.47, -.50), (.52, -.34), (.55, -.17), (.56, -.10)], 3), 'C', 48).aim(*CA()), 'C'))
put('chest', paint(hoop(.555, [(.50, -.09), (.605, -.09), (.63, -.02), (.615, .05), (.56, .075), (.505, .045), (.50, 0)], 'C', 56, .016, 3).aim(*CA()), 'C'))
put('chest', paint(hoop(.51, [(.485, -.02), (.525, -.02), (.525, .068), (.485, .05)], 'B', 56, .01).aim(*CA()), 'B'))
put('cogwheel', paint(cog(.655, .085, 20, .54, .085, 'B').aim(*CA(-.145)), 'B'))
dial = turn([(.50, -.05), (.50, .0), (.36, .012), (.18, .018)], 'E', 56, .01, paint_=False).aim(*CA())
put('chest', paint(dial, 'E'))


def strokes(ch, h):
    """Roman letters as bold bars, [(x0, z0, x1, z1)...], and the width."""
    w = {'I': .26, 'V': .74, 'X': .74}[ch] * h
    return w, {'I': [(0, -.5, 0, .5)], 'V': [(-.30, .5, 0, -.5), (.30, .5, 0, -.5)], 'X': [(-.30, .5, .30, -.5), (.30, .5, -.30, -.5)]}[ch]


def bar(p, q, w, t=.012, key='K', w2=None):
    p, q = A(*p), A(*q)
    d = unit(q - p)
    n = A(-d[1], d[0])
    w2 = w if w2 is None else w2
    return slab([p - n * w / 2, q - n * w2 / 2, q + n * w2 / 2, p + n * w / 2], t, key, .003)


marks = []
for i in range(12):
    a = i * TAU / 12
    c, up, rt = A(math.sin(a), math.cos(a)), A(math.sin(a), math.cos(a)), A(math.cos(a), -math.sin(a))
    word = {0: 'XII', 3: 'III', 6: 'VI', 9: 'IX'}.get(i)
    if word:
        h = .135
        ws = [strokes(ch, h) for ch in word]
        x = -sum(w for w, _ in ws) / 2
        for w, st in ws:
            for x0, z0, x1, z1 in st:
                f = lambda X, Z: c * .375 + rt * (x + w / 2 + X * h) + up * Z * h
                marks.append(bar(f(x0, z0), f(x1, z1), .025))
            x += w
    else:
        marks.append(bar(c * .335, c * .435, .030, w2=.042))
put('chest', *on_dial(marks, .006))
put('chest', *on_dial([paint(hoop(.255, [(.248, 0), (.262, 0), (.262, .012), (.248, .012)], 'D', 40, .003).rot(90, 0, 0), 'D')], .010))


def hand_(L, w, tail, key='K', t=.02):
    """A leaf-shaped clock hand that points up."""
    return slab([(-w * .3, -tail), (w * .3, -tail), (w * .35, L * .25), (w, L * .62), (0, L), (-w, L * .62), (-w * .35, L * .25)], t, key, .005)


put('hour', *on_dial([hand_(.25, .042, .05)], .026))
put('minute', *on_dial([hand_(.40, .036, .07)], .052))
put('second', *on_dial([bar((0, -.12), (0, .20), .02, .014, 'D'), paint(turn([(.045, 0), (.045, .014)], 'D', 18, .004).rot(90, 0, 0).move(0, 0, -.13), 'D')], .080))
put('chest', paint(turn([(.05, 0), (.05, .10), (.035, .12), (.01, .125)], 'B', 20, .012).aim(*CA()), 'B'))

# ---------------------------------------------------------------- head: helmet, plough visor, chimney crown

hx, hy, hz = HD
AT = lambda g, z=0.0: g.move(hx, hy, hz + z)
put('chest', AT(turn([(.27, -.16), (.27, .0), (.235, .03)], 'I', 32, .015)))
put('head', AT(turn([(.20, -.04), (.20, .10)], 'I', 28, .01)))
put('head', paint(AT(turn(spline([(.245, .06), (.285, .10), (.305, .22), (.30, .36), (.255, .46), (.17, .515), (.13, .52)], 3), 'C', 40)), 'C'))
put('head', AT(band(.30, .045, .016, .385, 'B', 40)))
# eye slit
put('head', paint(AT(shell([(.306, .205), (.316, .25), (.314, .30), (.306, .335)], -90 - 74, -90 + 74, .03, 18, 'N')), 'N'))
for sd in (1, -1):
    a = math.radians(-90 + 27 * sd)
    p, n = A(math.cos(a) * .322, math.sin(a) * .322, .275), A(math.cos(a), math.sin(a), 0)
    # lamps cut by the brow: a lens whose top slopes down to the nose
    t = np.linspace(0, TAU, 24, endpoint=False)
    x, z = .086 * np.cos(t), .056 * np.sin(t)
    z = np.minimum(z, .024 + .30 * x * sd)
    ey = plate(np.stack([x, z], 1), .012, .014, rings=3, sharp=180)
    put('head', AT(paint(ey, 'H').aim(tuple(p), (0, 0, 1), tuple(n))))
# brow: a brass visor edge that dips to the middle
pts = []
for a in np.linspace(-82, 82, 13):
    t = math.radians(-90 + a)
    r = .322 + .024 * math.cos(math.radians(a))
    pts.append((r * math.cos(t), r * math.sin(t), .350 + .035 * (abs(a) / 82) ** 1.2 - .022 * math.exp(-(a / 14) ** 2)))
put('head', AT(pipe(pts, [(.024, .028)] * 13, 'B', 12, 2)))
for sd in (1, -1):
    put('head', paint(turn([(.085, 0), (.085, .035), (.06, .055), (.03, .06)], 'B', 22, .012).aim((hx + sd * .285, hy, hz + .30), (sd, 0, 0), (0, -1, 0)), 'B'))


def visor(u, t):
    """The plough, u across (-1..1), t from the eyes (0) to the lower rail (1)."""
    a = math.radians(-90 + 66 * u)
    top = A(.322 * math.cos(a), .322 * math.sin(a), .205)
    low = A(.40 * u, -.66 + .44 * abs(u) ** 1.35, -.10 + .05 * abs(u))
    p = top + (low - top) * t
    p[1] += .10 * math.sin(math.pi * t) * (1 - .5 * abs(u))   # hollow, like the cowcatcher of an engine
    p[2] -= .03 * math.sin(math.pi * t)
    return p


us = np.linspace(-1, 1, 21)
back = np.array([[visor(u * .97, t) * A(.93, .93, 1) for t in np.linspace(0, .97, 7)] for u in us])
g = Geo(back.reshape(-1, 3), [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(20) for j in range(6)], sharp=180).solidify(.02)
put('head', AT(paint(g, 'N')))
for i in range(-3, 4):
    u = i / 3 * .96
    big = i == 0
    w = .044 if big else .036
    put('head', AT(pipe([visor(u, t) for t in (0, .25, .5, .75, 1)], [(w, w * 1.1)] * 5, 'C', 10, 3, 'none')))
put('head', AT(pipe([visor(u, 1.0) for u in np.linspace(-1.03, 1.03, 15)], .036, 'I', 12, 2)))
put('head', AT(pipe([visor(u, 0.0) + A(0, -.004, 0) for u in np.linspace(-1.05, 1.05, 11)], .028, 'B', 12, 2)))
# chimney crown
put('head', AT(turn([(.165, .49), (.165, .535), (.135, .56)], 'I', 32, .012)))
wall = lambda prof, key: paint(forge._stitch([np.column_stack([q * np.cos(np.arange(32) * TAU / 32), q * np.sin(np.arange(32) * TAU / 32), np.full(32, z)]) for q, z in prof], False, 60), key)
g = wall(spline([(.128, .52), (.115, .60), (.122, .68), (.165, .77), (.215, .84), (.225, .865)], 3), 'C')
if np.sum(g.normals()[:, :2] * g.v[:, :2]) < 0:
    g.f = [q[::-1] for q in g.f]
put('head', AT(g))
g = wall([(.206, .885), (.196, .860), (.150, .790), (.105, .720), (.095, .690)], 'N')
if np.sum(g.normals()[:, :2] * g.v[:, :2]) > 0:
    g.f = [q[::-1] for q in g.f]
put('head', AT(g))
n = 8
a = np.linspace(0, TAU, n * 10, endpoint=False)
c = np.abs(np.cos(a * n / 2)) ** 1.6
rows = [(.195, .84 + 0 * c), (.245, .845 + 0 * c), (.252, .865 + 0 * c), (.250, .90 + .0 * c), (.262 + .012 * c, .915 + .075 * c), (.255 + .012 * c, .925 + .078 * c), (.232 + .012 * c, .920 + .075 * c), (.215, .89 + 0 * c), (.200, .86 + 0 * c)]
k = len(a)
v = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), z], 1) for r, z in rows])
g = Geo(v, [(i * k + j, i * k + (j + 1) % k, ((i + 1) % len(rows)) * k + (j + 1) % k, ((i + 1) % len(rows)) * k + j) for i in range(len(rows)) for j in range(k)], sharp=70)
put('head', AT(paint(g, 'B')))
put('head', AT(band(.235, .035, .02, .862, 'I', 44)))
for i in range(n):
    t = i * TAU / n
    put('head', AT(pebble((.262 * math.cos(t), .262 * math.sin(t), 1.012), .034, 'B', 14, 8)))
g = AT(lathe([(0, .708), (.05, .708), (.098, .708)], 24))
r_ = np.hypot(g.v[:, 0] - hx, g.v[:, 1] - hy)
g = paint(g, 'F')
g.col[:, :3] = mix('#ff8a2a', '#c22c06', smoothstep(r_, .0, .10))
put('head', g)

# ---------------------------------------------------------------- wheels, rods, arms (left side, copied to the right)

X = lambda x, y=0.0, z=0.0: ((SHO[0] + x, SHO[1] + y, SHO[2] + z), (1, 0, 0), (0, 0, 1))      # local z outwards, local -y up
XE = lambda x, y=0.0, z=0.0: ((ELB[0] + x, ELB[1] + y, ELB[2] + z), (1, 0, 0), (0, 0, 1))
WX, WR = .37, .60  # the wheel's plane and radius
put('shoulder.L', pebble(SHO, .235, 'D', 26, 14), mirror=True)
put('shoulder.L', rod((SHO[0] + .1, SHO[1], SHO[2]), (SHO[0] + WX - .02, SHO[1], SHO[2]), .13, 'I', 24), mirror=True)
# the fender over the wheel
fw = [(WR + .075, WX - .19), (WR + .085, WX - .10), (WR + .085, WX), (WR + .075, WX + .095)]
G0 = lambda g, x=0.0: g.aim(*X(x))
# in this frame angle 0 is local x = backwards or forwards; -90 is up
for a0, a1 in ((-90 - 84, -90 + 84),):
    put('shoulder.L', paint(G0(shell(fw, a0, a1, .035, 30, 'C')), 'C'), mirror=True)
    put('shoulder.L', paint(G0(shell([(WR + .055, WX + .078), (WR + .075, WX + .10), (WR + .105, WX + .118)], a0 - 1.5, a1 + 1.5, .034, 30, 'B')), 'B'), mirror=True)
    put('shoulder.L', paint(G0(rivets([(((WR + .102) * math.cos(t), (WR + .102) * math.sin(t), WX - .13), (math.cos(t), math.sin(t), 0)) for t in np.radians(np.linspace(a0 + 7, a1 - 7, 13))], .025)), 'B'), mirror=True)
for t in np.radians((-90 - 60, -90, -90 + 60)):  # brackets from the axle to the fender
    p = A(math.cos(t), math.sin(t))
    g = pipe([(p[0] * .15, p[1] * .15, WX - .20), (p[0] * .40, p[1] * .40, WX - .20), (p[0] * .66, p[1] * .66, WX - .15)], [(.05, .03), (.04, .025), (.05, .025)], 'I', 8, 2, 'none')
    put('shoulder.L', paint(G0(g), 'I'), mirror=True)


def wheel(R, w, spokes, crank, tyre=.06, weight=True):
    """A driving wheel about z: tyre with flange, rim, oval spokes, counterweight, hub and crank boss (towards local +x...)."""
    o = [hoop(R, [(R - tyre, -w), (R + .028, -w), (R + .028, -w + .022), (R, -w + .04), (R - .004, w), (R - tyre, w)], 'S', 56, .010),
         hoop(R - tyre - .02, [(R - tyre - .055, -w * .75), (R - tyre + .01, -w * .75), (R - tyre + .01, w * .85), (R - tyre - .055, w * .85)], 'C', 56, .014),
         turn([(R - tyre, -w * .95), (R - tyre, -w * .60)], 'I', 48, .004)]
    for i in range(spokes):
        t = (i + .5) * TAU / spokes
        p = A(math.cos(t), math.sin(t), 0)
        o.append(pipe([p * .10, p * (R * .5), p * (R - tyre - .03)], [(.038, .034), (.030, .027), (.036, .030)], 'C', 8, 2, 'none'))
    if weight:
        t = np.linspace(-46, 46, 15)
        ro, ri = R - tyre - .035, (R - tyre) * .60
        out_ = [(ro * math.cos(math.radians(q)), ro * math.sin(math.radians(q))) for q in t]
        in_ = [(ri + (ro - ri) * .0 + .0, y) for y in np.linspace(ro * math.sin(math.radians(46)), -ro * math.sin(math.radians(46)), 9)][1:-1]
        in_ = [(ri - .05 * math.cos(y / ro * 1.6) + .05, y) for _, y in in_]
        k = len(t)
        g = loft([[(x, y, w * .30) for x, y in out_], [(x, y, w * .92) for x, y in out_], [(ri + .02 + .0 * i, out_[i][1] * .94, w * .92) for i in range(k)], [(ri + .02, out_[i][1] * .94, w * .30) for i in range(k)]], closed=True)
        # close the two ends
        n_ = 4
        g.f += [tuple(i * k for i in range(n_)), tuple(i * k + k - 1 for i in reversed(range(n_)))]
        g.sharp = 50
        q = g.normals()
        if np.sum(q * (g.v - g.v.mean(0))) < 0:
            g.f = [x[::-1] for x in g.f]
        o.append(paint(g.bevel(.012, 2), 'D'))
    o.append(turn([(.125, -w * .8), (.125, w * 1.0), (.095, w * 1.25), (.05, w * 1.35)], 'C', 28, .014))
    return o


# crank pins point forward (-Y) at rest; the frame's local x is world y here, so the counterweight sits at the back
turned = lambda gs, o_: [g.aim(*o_) for g in gs]
W0 = wheel(WR, .062, 10, CR)
g0 = Geo([(1, 0, 0)], []).aim(*X(0))
flip = g0.v[0][1] < SHO[1]  # does local +x point forward?
if flip:
    W0 = [g.rot(0, 0, 180) for g in W0]
for g in W0:
    g.aim(*X(WX))
put('wheel.L', *[g for g in W0], mirror=True)
PX = WX + .085  # inner face of the crank pin
boss = lambda O, x0: [paint(turn([(.075, 0), (.075, .05), (.06, .06)], 'I', 22, .01).aim((O[0] + x0, O[1] - CR, O[2]), (1, 0, 0), (0, 0, 1)), 'I')]
put('wheel.L', *boss(SHO, WX + .05), mirror=True)
put('wheel.L', paint(box(.05, CR + .10, .13, 'I', .022, 3, (SHO[0] + WX + .075, SHO[1] - CR / 2, SHO[2])), 'I'), mirror=True)
put('wheel.L', paint(turn([(.075, 0), (.075, .035), (.05, .055), (.02, .06)], 'B', 22, .012).aim(*X(WX + .098)), 'B'), mirror=True)
ER = .275
E0 = [hoop(ER, [(ER - .05, -.045), (ER, -.045), (ER, .045), (ER - .05, .045)], 'S', 44, .012), hoop(ER - .07, [(ER - .10, -.04), (ER - .045, -.04), (ER - .045, .04), (ER - .10, .04)], 'C', 44, .012),
      turn([(ER - .05, -.04), (ER - .05, -.02)], 'I', 36, .004), turn([(.09, -.04), (.09, .055), (.07, .07)], 'C', 24, .012)]
for i in range(6):
    t = (i + .5) * TAU / 6
    p = A(math.cos(t), math.sin(t), 0)
    E0.append(pipe([p * .06, p * (ER - .08)], [(.030, .028), (.026, .026)], 'C', 8, 1, 'none'))
put('ewheel.L', *[g.aim(*XE(WX)) for g in E0], mirror=True)
put('ewheel.L', *boss(ELB, WX + .035), mirror=True)
put('ewheel.L', paint(box(.045, CR + .10, .12, 'I', .02, 3, (ELB[0] + WX + .065, ELB[1] - CR / 2, ELB[2])), 'I'), mirror=True)


def link(L, x0, r=.082, h=.062, t=.05, key='S'):
    """A connecting rod that hangs down from (0, 0, 0): round eyes at both ends, a slim waist, a brass bush in each eye."""
    k = 9
    out_ = [(r * math.sin(a), r * math.cos(a)) for a in np.radians(np.linspace(-130, 130, k))]
    low = [(r * math.sin(a), -L + r * math.cos(a)) for a in np.radians(np.linspace(50, 310, k))]
    mid = [(h * .5, -L * .30), (h * .5, -L * .70)]
    ol = out_ + mid + low + [(-x, z) for x, z in mid[::-1]]
    g = extrude([(x, z) for x, z in ol], t, .012, sharp=50)          # in XZ, front -Y
    gs = [paint(g, key)]
    for z in (0, -L):
        gs.append(paint(turn([(.052, t / 2 - .01), (.052, t / 2 + .018), (.03, t / 2 + .032)], 'B', 20, .008).rot(90, 0, 0).move(0, 0, z), 'B'))
    return [q.rot(0, 0, 90).move(x0 + t / 2, 0, 0) for q in gs]      # front towards +X


put('rod.L', *[g.move(SHO[0], SHO[1] - CR, SHO[2]) for g in link(L1, WX + .112)], mirror=True)
put('rod2.L', *[g.move(ELB[0], ELB[1] - CR, ELB[2]) for g in link(RL, WX + .188, .070, .054, .045)], mirror=True)
put('ewheel.L', rod((ELB[0] + WX + .05, ELB[1] - CR, ELB[2]), (ELB[0] + WX + .20, ELB[1] - CR, ELB[2]), .04, 'S', 16), mirror=True)
# upper arm
AZ = lambda g: g.move(SHO[0], SHO[1], SHO[2])
put('arm1.L', AZ(turn(spline([(.17, -.12), (.20, -.20), (.205, -.38), (.185, -.54), (.15, -.62)], 3), 'C', 32)), mirror=True)
put('arm1.L', AZ(band(.200, .06, .018, -.30, 'B', 32)), AZ(band(.182, .055, .018, -.55, 'B', 32)), mirror=True)
put('arm1.L', pebble(ELB, .165, 'I', 24, 12), mirror=True)
put('arm1.L', rod((ELB[0] + .05, ELB[1], ELB[2]), (ELB[0] + WX, ELB[1], ELB[2]), .075, 'I', 20), mirror=True)
# forearm: a steam cylinder with the crosshead's slide on its outside
EZ = lambda g: g.move(ELB[0], ELB[1], ELB[2])
put('arm2.L', EZ(turn(spline([(.13, -.08), (.17, -.13), (.215, -.20), (.235, -.32), (.235, -.50), (.225, -.60)], 3), 'C', 36)), mirror=True)
put('arm2.L', EZ(turn([(.20, -.60), (.262, -.60), (.262, -.685), (.20, -.70)], 'I', 36, .016)), mirror=True)
put('arm2.L', EZ(band(.216, .045, .022, -.205, 'B', 36)), mirror=True)
put('arm2.L', EZ(rivet_ring(.262, -.643, 14, .022)), mirror=True)
for y in (-.075, .075):
    put('arm2.L', rod((ELB[0] + .305, ELB[1] + y, ELB[2] - .13), (ELB[0] + .305, ELB[1] + y, ELB[2] - .64), .022, 'S', 12), mirror=True)
for z in (-.145, -.635):
    put('arm2.L', box(.16, .24, .055, 'I', .018, 2, (ELB[0] + .27, ELB[1], ELB[2] + z)), mirror=True)
put('cross.L', box(.10, .23, .12, 'B', .024, 3, (CROSS[0] + .325, CROSS[1], CROSS[2])), mirror=True)
put('cross.L', rod((CROSS[0] + .33, CROSS[1], CROSS[2]), (CROSS[0] + WX + .20, CROSS[1], CROSS[2]), .038, 'S', 16), mirror=True)
# fist: it closes round a bar along y
put('hand.L', pebble(WRI, .125, 'I', 22, 12), mirror=True)
gx, gy, gz = GRIP
put('hand.L', box(.20, .42, .15, 'I', .05, 2, (gx + .01, gy, gz + .115)), mirror=True)
g = paint(ball((.125, .235, .115), 20, 10).move(gx + .055, gy, gz + .115), 'C')
put('hand.L', g, mirror=True)
for i, y in enumerate((-.159, -.053, .053, .159)):
    for a0, a1, r0, r1, w, key in ((48, -28, .125, .118, .049, 'C'), (-52, -138, .112, .098, .043, 'C')):
        a = np.radians(np.linspace(a0, a1, 5))
        rr = np.linspace(r0, r1, 5)
        put('hand.L', paint(tube([(gx + r * math.cos(t), gy + y, gz + r * math.sin(t)) for r, t in zip(rr, a)], [(w * .82, w), (w * 1.0, w), (w * 1.03, w), (w, w), (w * .8, w)], sides=8, res=1, up=(0, 1, 0), sharp=180), key), mirror=True)
    t = math.radians(-40)
    put('hand.L', rod((gx + .113 * math.cos(t), gy + y - .040, gz + .113 * math.sin(t)), (gx + .113 * math.cos(t), gy + y + .040, gz + .113 * math.sin(t)), .036, 'B', 12), mirror=True)
put('hand.L', pipe([(gx - .09, gy - .13, gz + .12), (gx - .135, gy - .15, gz + .03), (gx - .10, gy - .13, gz - .06), (gx - .02, gy - .12, gz - .095)], [.055, .052, .046, .038], 'C', 12, 4), mirror=True)
put('hand.L', paint(turn([(.075, 0), (.075, .03), (.045, .045)], 'B', 22, .01).aim((gx + .155, gy, gz + .15), (1, 0, .35), (0, -1, 0)), 'B'), mirror=True)

# ---------------------------------------------------------------- hammer (right hand): shaft forward, it strikes down

hp = lambda y=0.0, z=0.0, x=0.0: (HX + x, HY - y, HZ + z)
put('hammer', rod(hp(-.62), hp(HAM - .15), .043, 'I', 18))
for y in (-.30, .30, .62, .94):
    put('hammer', paint(band(.045, .06, .018, 0, 'B', 20).aim(hp(y), (0, -1, 0), (0, 0, 1)), 'B'))
put('hammer', paint(turn([(.05, 0), (.085, .03), (.085, .10), (.05, .14)], 'B', 22, .016).aim(hp(-.60), (0, 1, 0), (0, 0, 1)), 'B'))
put('hammer', paint(turn([(.06, 0), (.10, .10), (.13, .16)], 'I', 24, .02).aim(hp(HAM - .38), (0, -1, 0), (0, 0, 1)), 'I'))
DN = lambda x=0.0, y=0.0, z=0.0: ((HX + x, HY - HAM + y, HZ + z), (0, 0, -1), (0, -1, 0))   # local z is the way it strikes
put('hammer', paint(turn(spline([(.225, -.25), (.245, -.18), (.25, 0), (.245, .18), (.225, .25)], 3), 'C', 40).aim(*DN()), 'C', lo=HZ - .5, hi=HZ + .3))
for s_ in (-1, 1):
    put('hammer', paint(hoop(.24, [(.18, s_ * .25), (.285, s_ * .25), (.285, s_ * .33), (.18, s_ * .33)], 'I', 40, .016).aim(*DN()), 'I'))
    put('hammer', paint(rivet_ring(.285, s_ * .29, 14, .022).aim(*DN()), 'B'))
put('hammer', paint(band(.245, .06, .02, 0, 'B', 40).aim(*DN()), 'B'))
for sd in (1, -1):
    put('hammer', paint(turn([(.082, -.27), (.09, -.25), (.09, .25), (.082, .27)], 'D', 22, .01).aim(*DN(sd * .27)), 'D'))
    put('ram', rod((HX + sd * .27, HY - HAM, HZ - .10), (HX + sd * .27, HY - HAM, HZ - .43), .045, 'S', 16))
    put('ram2', rod((HX + sd * .27, HY - HAM, HZ + .05), (HX + sd * .27, HY - HAM, HZ + .40), .040, 'S', 16))
put('hammer', paint(turn([(.15, 0), (.15, .05), (.12, .075)], 'B', 30, .014).aim((HX, HY - HAM - .20, HZ), (0, -1, 0), (0, 0, 1)), 'B'))
put('hammer', paint(turn([(.115, .06), (.115, .082)], 'E', 28, .006).aim((HX, HY - HAM - .20, HZ), (0, -1, 0), (0, 0, 1)), 'E'))
put('hammer', bar((-.05, -.05), (.05, .06), .024, .014).move(HX, HY - HAM - .282, HZ))
put('ram', rod((HX, HY - HAM, HZ - .05), (HX, HY - HAM, HZ - .43), .11, 'S', 24))
put('ram', paint(turn([(.30, .40), (.345, .43), (.345, .53), (.29, .585), (.20, .59)], 'I', 40, .022).aim(*DN()), 'I'))
put('ram', paint(band(.340, .05, .018, .48, 'B', 40).aim(*DN()), 'B'))
put('ram2', rod((HX, HY - HAM, HZ + .05), (HX, HY - HAM, HZ + .40), .10, 'S', 24))
put('ram2', paint(turn([(.28, -.37), (.315, -.40), (.315, -.47), (.25, -.52), (.12, -.54)], 'D', 40, .022).aim(*DN()), 'D'))
put('ram2', paint(band(.310, .04, .018, -.435, 'B', 40).aim(*DN()), 'B'))
RAM0 = .59  # the striking face, from the middle of the head

# ---------------------------------------------------------------- signal lamp (left hand): it hangs from a bar along y

LZ = -.50
lp = lambda g, z=0.0: g.move(gx, gy, gz + LZ + z)
put('lamp', rod((gx, gy - .24, gz), (gx, gy + .24, gz), .038, 'I', 16))
for q in (1, -1):
    put('lamp', pipe([(gx, gy + q * .23, gz), (gx, gy + q * .245, gz - .06), (gx, gy + q * .16, gz - .12), (gx, gy + q * .0, gz - .135)], .022, 'S', 10, 5))
put('lamp', lp(turn([(.045, .34), (.045, .40), (.03, .42)], 'B', 16, .008)))
put('lantern', lp(turn([(.17, -.22), (.19, -.20), (.19, -.15), (.165, -.13)], 'B', 32, .012)))
put('lantern', lp(turn([(.155, -.14), (.155, .14)], 'I', 32, .006)))
put('lantern', lp(turn([(.19, .12), (.205, .135), (.19, .165), (.13, .225), (.10, .235), (.10, .27), (.12, .28), (.09, .33), (.03, .345)], 'C', 32, .014)))
for d, key in (((-1, 0, 0), 'G'), ((1, 0, 0), 'R')):
    put('lantern', paint(hoop(.115, [(.095, .13), (.135, .13), (.135, .20), (.095, .20)], 'B', 32, .012).aim((gx, gy, gz + LZ), d, (0, 0, 1)), 'B'))
    g = lathe([(.105, .16), (.10, .19), (.075, .215), (.04, .230), (0, .235)], 28, sharp=180)
    r_ = np.hypot(g.v[:, 0], g.v[:, 1])
    g = paint(g.aim((gx, gy, gz + LZ), d, (0, 0, 1)), key)
    g.col[:, :3] = mix('#ffffff', PAL[key][1], smoothstep(r_, .01, .085))
    put('lantern', g)
for a in (0, 180):
    put('lantern', lp(box(.13, .05, .24, 'C', .015, 2).move(0, .150 * math.cos(math.radians(a)), 0)))

# ---------------------------------------------------------------- hips, buffer beam, plough, skirt

put('hips', turn(spline([(.22, 1.06), (.36, 1.12), (.43, 1.24), (.42, 1.36), (.35, 1.46)], 3), 'D', 40).move(0, .02, 0))
put('hips', box(1.08, .15, .19, 'I', .04, 3, (0, -.47, 1.25)))
put('hips', box(.50, .20, .14, 'I', .03, 3, (0, -.36, 1.25)))
put('hips', rivets([((x, -.545, 1.25 + z), (0, -1, 0)) for x in (-.23, 0, .23) for z in (0,)], .034))
for q in (1, -1):
    put('hips', paint(turn([(.10, 0), (.10, .04), (.07, .06), (.055, .07), (.055, .17)], 'C', 26, .01).aim((q * .40, -.53, 1.25), (0, -1, 0), (0, 0, 1)), 'C'))
    put('hips', paint(turn([(.10, .15), (.145, .165), (.150, .195), (.10, .225), (.04, .235)], 'D', 34, .012).aim((q * .40, -.53, 1.25), (0, -1, 0), (0, 0, 1)), 'D'))


def plough(u, t):
    top = A(.27 * u, -.50 + .03 * abs(u), 1.15)
    low = A(.36 * u, -.92 + .34 * abs(u) ** 1.25, .56)
    p = top + (low - top) * t
    p[1] += .10 * math.sin(math.pi * t)
    return p


for i in range(-3, 4):
    u = i / 3 * .94
    w = .036 if i == 0 else .030
    put('hips', pipe([plough(u, t) for t in (0, .25, .5, .75, 1)], [(w, w * 1.1)] * 5, 'C', 10, 3, 'none'))
put('hips', pipe([plough(u, 1.0) for u in np.linspace(-1.04, 1.04, 13)], .040, 'I', 12, 2))
put('hips', pipe([plough(u, .5) + A(0, .012, 0) for u in np.linspace(-.98, .98, 9)], .022, 'B', 10, 2))
sk = spline([(.455, 1.36), (.52, 1.22), (.585, 1.04), (.625, .84)], 3)
hem = [(.612, .90), (.625, .855), (.640, .815)]


def skirt(a0, a1):
    g = [shell(sk, a0, a1, .034, 12, 'C'), shell([(r + .012, z) for r, z in hem], a0 - .6, a1 + .6, .036, 12, 'B')]
    n = max(3, round((a1 - a0) / 11))
    g.append(rivets([((.606 * math.cos(t), .606 * math.sin(t), 1.0), (math.cos(t), math.sin(t), .3)) for t in np.radians(np.linspace(a0 + 6, a1 - 6, n))], .024))
    return [q.move(0, .02, 0) for q in g]


put('skirt.L', *skirt(-34, 32), mirror=True)
put('hips', *skirt(38, 70), mirror=True)
put('hips', *skirt(76, 104))

# ---------------------------------------------------------------- legs

hz_, kz_ = HIP, KNEE
d1, d2 = unit(np.subtract(KNEE, HIP)), unit(np.subtract(ANK, KNEE))
T1, T2 = np.linalg.norm(np.subtract(KNEE, HIP)), np.linalg.norm(np.subtract(ANK, KNEE))
on1, on2 = (lambda g: g.aim(HIP, d1)), (lambda g: g.aim(KNEE, d2))
re = lambda g, key: paint(g, key)
put('leg1.L', pebble(HIP, .20, 'D', 24, 12), mirror=True)
put('leg1.L', re(on1(turn(spline([(.15, .06), (.205, .14), (.215, .26), (.19, .38), (.15, .44)], 3), 'C', 32)), 'C'), mirror=True)
put('leg1.L', re(on1(band(.205, .055, .018, .32, 'B', 32)), 'B'), mirror=True)
put('leg2.L', pebble(KNEE, .17, 'I', 24, 12), mirror=True)
put('leg2.L', re(on2(turn(spline([(.15, .06), (.185, .12), (.19, .22), (.225, .34), (.29, .46), (.30, .49)], 3), 'C', 36)), 'C'), mirror=True)
put('leg2.L', re(on2(band(.288, .06, .022, .475, 'B', 36)), 'B'), mirror=True)
put('leg2.L', re(on2(band(.186, .05, .018, .16, 'I', 32)), 'I'), mirror=True)
kn = A(KNEE[0], KNEE[1] - .115, KNEE[2] + .02)
put('leg2.L', paint(turn([(.155, -.05), (.155, .035), (.13, .06), (.115, .045)], 'B', 32, .014).aim(kn, (0, -1, .12), (0, 0, 1)), 'B'), mirror=True)
put('leg2.L', paint(turn([(.12, .03), (.12, .052), (.06, .060)], 'E', 28, .006).aim(kn, (0, -1, .12), (0, 0, 1)), 'E'), mirror=True)
nd = [bar((-.012, -.075), (.036, .055), .030, .014, w2=.014), slab([(.026 * math.cos(t) - .010, .026 * math.sin(t) - .068) for t in np.linspace(0, TAU, 10, endpoint=False)], .020, 'B', .004)]
for t in np.radians((20, 55, 90, 125, 160)):
    nd.append(bar((.066 * math.cos(t), .066 * math.sin(t) - .010), (.094 * math.cos(t), .094 * math.sin(t) - .010), .018, .008))
put('leg2.L', *[g.aim(tuple(kn + unit((0, -1, .12)) * .056), (0, .12, 1), (0, -1, .12)) for g in nd], mirror=True)
# boots: a copper shoe on an iron sole, with a round buffer at the toe
ax_, ay_ = ANK[0], ANK[1]
put('foot.L', pebble((ax_, ay_, ANK[2] + .01), .17, 'I', 24, 12), mirror=True)
g = tube([(ax_, ay_ + .19, .13), (ax_, ay_ + .06, .17), (ax_, ay_ - .14, .155), (ax_, ay_ - .34, .115), (ax_, ay_ - .47, .10)], [(.15, .09), (.20, .16), (.205, .135), (.18, .085), (.13, .06)], sides=20, res=4, sharp=180)
g.v[:, 2] = np.maximum(g.v[:, 2], .06)
put('foot.L', paint(g, 'C'), mirror=True)
so = [(.0, -.60), (.13, -.575), (.205, -.46), (.225, -.20), (.21, .08), (.165, .235), (0, .29)]
so = so + [(-x, y) for x, y in so[-2:0:-1]]
so = spline(so + so[:1], 2)[:-1]
c = A(0, -.15)
rows = [(0, .092), (.55, .092), (.94, .092), (1.0, .076), (1.0, .018), (.95, 0), (.5, 0), (0, 0)]
rings_ = [np.array([[c[0], c[1], z]]) if q == 0 else np.column_stack([c + (so - c) * q, np.full(len(so), z)]) for q, z in rows]
g = forge._stitch(rings_, False, 55)
put('foot.L', paint(g.move(ax_, ay_, 0), 'I'), mirror=True)
put('foot.L', paint(pipe([(ax_ - .215, ay_ - .10, .09), (ax_ - .17, ay_ - .13, .22), (ax_, ay_ - .15, .30), (ax_ + .17, ay_ - .13, .22), (ax_ + .215, ay_ - .10, .09)], [(.034, .018)] * 5, 'B', 10, 5), 'B'), mirror=True)
put('foot.L', paint(turn([(.055, 0), (.055, .06), (.098, .07), (.102, .098), (.06, .115)], 'B', 26, .01).aim((ax_, ay_ - .50, .125), (0, -1, 0), (0, 0, 1)), 'B'), mirror=True)
# ---------------------------------------------------------------- PARTS END HERE
flush()

# ---------------------------------------------------------------- motion: every channel of the body, then the solver

SIDES = (('.L', 1), ('.R', -1))


def ready():
    """The stance. Hand targets are points of the resting chest, so they breathe with it (`gw`, `lw` = 1: fixed in the world)."""
    return dict(
        hips=[0, .05, -.10, 3, 0, 9], waist=[0, 0, -3], chest=[-7, 0, -4], head=[4, 0, -4],
        foot={'.L': [.60, -.34, 0, 0, 14], '.R': [-.62, .30, 0, 0, -26]}, skirt=[13, 13],
        # hammer: grip, the way the shaft points, the way it strikes
        grip=[-1.40, -.98, 1.45], gw=0.0, shaft=[-.24, -.20, 1.0], blow=[-.10, -1.0, -.12], ram=0.0, ram2=0.0,
        lamp=[1.42, -.92, 1.66], lw=0.0, bar=[1.0, -.30, .10], fist=.5, swing=[0, 0], turn=0.0,
        axis={'.L': [.90, 0, .43], '.R': [-.90, 0, .43]}, phase={'.L': 25.0, '.R': 205.0},
        door=0.0, heart=1.0, cog=0.0, clock=[-1.0, -6.0, 0.0], fx=[])


def apply(P, s):
    P.fk('hips', *s['hips'][3:], loc=s['hips'][:3])
    P.fk('waist', *s['waist'])
    P.fk('chest', *s['chest'])
    P.fk('head', *s['head'])
    P.hinge('door', (0, 0, 1), s['door'])
    P.fk('heart')
    P.scale['heart'] = s['heart']
    for n, a in (('hour', s['clock'][0]), ('minute', s['clock'][1]), ('second', s['clock'][2]), ('cogwheel', s['cog'])):
        P.hinge(n, tuple(CLD), -a)
    for i, (q, sd) in enumerate(SIDES):
        x, y, z, pitch, yaw = s['foot'][q]
        R = rot3(0, 0, yaw) @ rot3(pitch)
        P.leg('leg1' + q, 'leg2' + q, m.bones['foot' + q][0], V(x, y, z + ANK[2]), (P.d('hips').to_3x3() @ V(0, -1, 0)).lerp(rot3(0, 0, yaw) @ V(0, -1, 0), .75))
        P.world('foot' + q, V(x, y, z + ANK[2]), R)
        P.fk('skirt' + q, 0, -s['skirt'][i] * sd, 0)
    C = P.d('chest')
    c3 = C.to_3x3()
    # right hand and hammer
    w = s['gw']
    G = (C @ V(*s['grip'])).lerp(V(*s['grip']), w)
    d, b = [(c3 @ V(*s[k])).lerp(V(*s[k]), w).normalized() for k in ('shaft', 'blow')]
    b = (b - d * b.dot(d)).normalized()
    HM = Matrix((d.cross(b), -d, -b)).transposed()          # rest: shaft -Y, blow -Z
    ax = lambda q: c3 @ V(*s['axis'][q])

    def grasp(q, G, d, up, stiff):
        """The fist slides round the bar until the forearm runs straight into it. up: first guess, from the bar to the wrist."""
        up = (up - d * up.dot(d)).normalized()
        first = up.copy()
        for _ in range(6):
            RH = Matrix((d.cross(-up), -d, up)).transposed()
            W = G + RH @ V(0, 0, FIST)
            R2 = P.arm(q, W, ax(q), s['phase'][q])
            to = P.D['arm2' + q] @ P.h('arm2' + q) - W
            up = up.lerp((to.normalized() + first * stiff), .6)
            up = (up - d * up.dot(d)).normalized()
        P.world('hand' + q, P.D['arm2' + q] @ P.h('hand' + q), RH)
        return math.degrees((R2 @ V(0, 0, 1)).angle(RH @ V(0, 0, 1)))

    P.wr = grasp('.R', G, d, -b, .45)
    P.wrist['.R'] = max(P.wrist.get('.R', 0), P.wr)
    P.world('hammer', P.D['hand.R'] @ P.h('hammer'), HM)
    P.fk('ram', loc=(0, 0, -s['ram']))
    P.fk('ram2', loc=(0, 0, s['ram2']))
    # left hand and lamp: the bar lies across the forearm, the lantern hangs straight down and turns on its swivel
    w = s['lw']
    G = (C @ V(*s['lamp'])).lerp(V(*s['lamp']), w)
    b = (c3 @ V(*s['bar'])).lerp(V(*s['bar']), w).normalized()
    S = C @ P.h('shoulder.L')
    up = (S.lerp(C @ V(SHO[0] + .4, .3, 1.8), s['fist']) - G)
    up = (up - b * up.dot(b)).normalized()
    P.wl = grasp('.L', G, b, up, .45)
    P.wrist['.L'] = max(P.wrist.get('.L', 0), P.wl)
    P.world('lamp', P.D['hand.L'] @ V(*GRIP), rot3(0, 0, math.degrees(math.atan2(b.x, -b.y))) @ rot3(0, s['swing'][0], 0) @ rot3(s['swing'][1], 0, 0))
    P.fk('lantern', 0, 0, s['turn'] + 73.3 - math.degrees(math.atan2(b.x, -b.y)))  # its light looks ahead, whatever the hand does
    for e in s['fx']:
        n, pos, R, sc = e(P) if callable(e) else e
        P.world(n, V(*pos), R)
        P.scale[n] = sc if np.isscalar(sc) else (sc[0], sc[2], sc[1])  # given as (x, y, z); the bone itself points up

# ---------------------------------------------------------------- effects: flat shapes face -Y or lie on the ground, the clips place them

WHITE, HOT, AMB, ORG, RED = '#fffdf2', '#ffe58a', '#ffb23a', '#ff7a1a', '#d8330a'
FO = (0, .02, 1.36)  # hidden effects wait here, inside the hips
FXB = {}
B = m.bone


def fxb(name):
    B(name, FO, (FO[0], FO[1], FO[2] + .3), 'root')
    FXB[name] = []
    return FXB[name]


def fxgeo(v, f, c):
    return Geo(v, f, c, 'fx', 180)


def disc(rows, ang=None, k=48, flat='y', lift=0.0):
    """Flat rings about the origin. rows: (radius or radii, colour, alpha). flat='y' faces -Y, 'z' lies on the ground."""
    a = np.linspace(0, TAU, k, endpoint=False) if ang is None else ang
    k, v, c = len(a), [], []
    for r, col, al in rows:
        r = np.broadcast_to(r, k)
        x, z = r * np.cos(a), r * np.sin(a)
        v.append(np.stack([x, np.full(k, -lift), z], 1) if flat == 'y' else np.stack([x, z, np.full(k, lift)], 1))
        c.append(np.tile([*rgb(col), al], (k, 1)))
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k)]
    return fxgeo(np.vstack(v), f, np.vstack(c))


def lightcog(R, h, n, w, col=ORG, hot=HOT, flat='y', lift=0.0, fill=.16, spokes=0, hub=0.0):
    """A cog of light: a crisp bright rim that follows the teeth, a faint body, spokes and a hub ring."""
    a, u = teeth(n)
    ro = R + h * u
    g = [disc([(ro + w * .55, col, 0), (ro + w * .18, col, .95), (ro, WHITE, 1), (ro - w * .45, hot, 1), (ro - w * .9, col, .9), (ro - w * 1.1, col, fill), (R - w * 3, col, fill)], a, flat=flat, lift=lift)]
    if hub:
        g.append(disc([(hub + w * .8, col, 0), (hub + w * .4, col, .9), (hub, WHITE, 1), (hub - w * .4, hot, 1), (hub - w * .8, col, 0)], k=40, flat=flat, lift=lift))
    for i in range(spokes):
        t = i * TAU / spokes
        d, p = A(math.cos(t), math.sin(t)), A(-math.sin(t), math.cos(t))
        r0, r1 = hub + w * .4, R - w * 1.2
        v, c = [], []
        for r in (r0, (r0 + r1) / 2, r1):
            wide = w * (1.0 if r == (r0 + r1) / 2 else 1.5)
            for q, col_, al in ((-1, col, 0), (-.55, col, .9), (0, hot, 1), (.55, col, .9), (1, col, 0)):
                x, z = d * r + p * q * wide
                v.append((x, -lift, z) if flat == 'y' else (x, z, lift))
                c.append((*rgb(col_), al))
        g.append(fxgeo(v, [(5 * i_ + j, 5 * i_ + j + 1, 5 * i_ + j + 6, 5 * i_ + j + 5) for i_ in range(2) for j in range(4)], c))
    return g


def needle(p, d, w, c0, c1, a0=1.0, a1=.0, at_=.3):
    """Two crossed slim diamonds from p along the vector d."""
    p, d = A(*p), A(*d)
    n = np.cross(d, (.3, .2, .9))
    n = n / np.linalg.norm(n) * w / 2
    b = np.cross(d, n)
    b = b / np.linalg.norm(b) * w / 2
    v, c = [], []
    for q in (n, b):
        v += [p, p + d * at_ + q, p + d, p + d * at_ - q]
        c += [(*rgb(c0), a0 * .6), (*rgb(c0), a0), (*rgb(c1), a1), (*rgb(c0), a0)]
    return fxgeo(v, [(0, 1, 2, 3), (4, 5, 6, 7)], c)


def puff(p, r, top='#fffaf2', low='#d9c3c9', al=.96, seg=12, rings=7):
    g = ball(r, seg, rings).move(*p)
    g.grad(low, top, 'z', a0=al, a1=al)
    g.mat, g.surf = 'fx', None
    return g


# steam: clean round clouds that ride on their own bones
NST = 8


def cloud(parts, seg=14, rings=7):
    """Round puffs, lit from the upper left like the figure itself: warm white above, a soft violet shade below."""
    o = []
    for p, r in parts:
        g = ball(r, seg, rings)
        t = smoothstep(g.normals() @ unit((-.35, -.25, .9)), -.75, .55)
        g.col[:, :3] = mix('#76688f', '#dcd2d0', t)
        g.col[:, 3] = 1
        g.mat, g.surf = 'fx', None
        o.append(g.move(*p))
    return o


for q in range(NST):
    e = fxb(f'fx_steam{q + 1}')
    e += cloud([((.02, .0, .10), .10), ((-.10 + .04 * (q % 2), .05, .27), .145), ((.10, -.05, .42), .185)])
e = fxb('fx_cloud')  # a rolling ring of steam in one piece, with even round lobes
nu, nv, lobes = 108, 9, 18
v, f = [], []
for i in range(nu):
    t = i * TAU / nu
    b_ = abs(math.cos(t * lobes / 2)) ** .6
    r = .175 + .045 * b_ + .035 * math.sin(t * 5 + .6)
    for j in range(nv):
        u = math.radians(-12 + 204 * j / (nv - 1))
        q = 1 + r * math.cos(u) * 1.3
        v.append((q * math.cos(t), q * math.sin(t), max(.012, r * 1.15 * math.sin(u))))
f = [(i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + j + 1, i * nv + j + 1) for i in range(nu) for j in range(nv - 1)]
g = Geo(v, f, sharp=180)
if np.sum(g.normals()[:, 2]) < 0:
    g.f = [q[::-1] for q in g.f]
k = smoothstep(g.v[:, 2], .0, .25) * .6 + .4 * smoothstep(g.normals() @ unit((-.35, -.25, .9)), -.2, .8)
g.col[:, :3] = mix('#62547e', '#dcd2d0', k)
e.append(g)
# rails of light, laid sleeper by sleeper
RY, RS, NR = -1.15, 1.1, 4


def strip(p, q, w, col, hot, al=.95, z=.022):
    p, q = A(*p), A(*q)
    d = unit(q - p)
    n = A(-d[1], d[0])
    v, c = [], []
    for e_ in (p, q):
        for k_, col_, a_ in ((-1, col, 0), (-.72, col, al), (0, hot, 1), (.72, col, al), (1, col, 0)):
            v.append((*(e_ + n * k_ * w), z))
            c.append((*rgb(col_), a_))
    return fxgeo(v, [(i, i + 1, i + 6, i + 5) for i in range(4)], c)


for i in range(NR):
    e = fxb(f'fx_rail{i + 1}')
    for sd in (1, -1):
        e.append(strip((sd * .42, 0), (sd * .42, -RS), .085, ORG, WHITE, z=.036))
    for y in (-RS / 6, -RS / 2, -RS * 5 / 6):
        e.append(strip((-.64, y), (.64, y), .070, RED, ORG, .85, z=.018))
# blows: a cog of light on the ground, a star of sparks
for i in range(3):
    e = fxb(f'fx_shock{i + 1}')
    e += lightcog(1.0, .17, 12, .065, ORG, HOT, 'z', .035 + .012 * i, fill=.10)
    e = fxb(f'fx_burst{i + 1}')
    n = 16
    for k in range(n):
        z = 1 - .95 * (k + .5) / n
        t = k * 2.39996 + i
        d = A(math.sqrt(1 - z * z) * math.cos(t), math.sqrt(1 - z * z) * math.sin(t), z * .9)
        e.append(needle(d * .235, d * (.72 + .45 * (k % 3 == 0)), .13, HOT, ORG, 1, .75))
    e += [ball(.27, 16, 8).grad(HOT, WHITE, 'z', a0=1, a1=1)]
e = fxb('fx_fire')  # the furnace, when its door is open: smooth tongues of flame round the heart, towards -Y
for i in range(9):
    t = i * TAU / 9 + .2
    d = A(math.cos(t), 0, math.sin(t))
    for r, L, w, c0, c1 in ((.33, .50 + .14 * (i % 2), .085, ORG, RED), (.33, .34 + .10 * (i % 2), .055, HOT, AMB)):
        p = [d * r, d * r + A(0, -L * .30, 0) + d * .03, d * (r + .02) + A(0, -L * .65, .05), d * (r - .05) + A(0, -L, .14)]
        g = tube(p, [w * .7, w, w * .6, 0], sides=7, res=2, cap='none', sharp=180)
        u = smoothstep(-g.v[:, 1], 0, L)
        g.col[:, :3], g.col[:, 3] = mix(c0, c1, u), .95 - .5 * u
        e.append(g)
for q, sd in SIDES:  # speed lines on the rim of a spinning wheel; local x is the axle
    e = fxb('fx_spin' + q)
    for i in range(3):
        a = np.linspace(0, 1, 13)
        for r, w, col, hot in ((WR - .02, .045, ORG, HOT), (WR * .62, .028, AMB, WHITE)):
            t = (a * 88 + i * 120 + (30 if r < .5 else 0)) * math.pi / 180
            v, c = [], []
            for k_, col_, a_ in ((-1, col, 0), (0, hot, 1), (1, col, 0)):
                rr = r + k_ * w * np.sin(np.clip(a * 1.02, .02, 1) * math.pi) ** .5
                v.append(np.stack([np.zeros(13), rr * np.cos(t), rr * np.sin(t)], 1))
                c.append(np.column_stack([np.tile(rgb(col_), (13, 1)), a_ * a]))
            e.append(fxgeo(np.vstack(v), [(j * 13 + i_, j * 13 + i_ + 1, (j + 1) * 13 + i_ + 1, (j + 1) * 13 + i_) for j in range(2) for i_ in range(12)], np.vstack(c)))
# the guard: three cogs of light in mesh, and a dial in the middle
GN, GR, GH = 24, 1.30, .16
SN = 12
SR = GR * SN / GN
e = fxb('fx_cog')
e += lightcog(GR, GH, GN, .066, ORG, HOT, fill=.28, spokes=6, hub=.44)
e = fxb('fx_dial')
e += [disc([(.86, AMB, 0), (.835, AMB, .95), (.81, WHITE, 1), (.785, AMB, .95), (.76, AMB, 0)], k=56, lift=.03)]
for i in range(12):
    t = i * TAU / 12
    d, p = A(math.cos(t), math.sin(t)), A(-math.sin(t), math.cos(t))
    w = .038 if i % 3 == 0 else .024
    q = [d * .60 + p * w, d * .60 - p * w, d * .73 - p * w * 1.3, d * .73 + p * w * 1.3]
    e.append(fxgeo([(x, -.03, z) for x, z in q], [(0, 1, 2, 3)], [(*rgb(HOT), 1)] * 4))
for q, sd in SIDES:
    e = fxb('fx_small' + q)
    e += lightcog(SR, GH, SN, .058, ORG, HOT, fill=.28, spokes=4, hub=.20)
e = fxb('fx_ripple')
e += [disc([(1.0, HOT, 0), (.95, HOT, .95), (.90, WHITE, 1), (.84, AMB, .7), (.72, ORG, 0)], k=48)]
e = fxb('fx_flash')
for k in range(12):
    t = k * TAU / 12
    L = .9 if k % 2 else .55
    e.append(needle((0, 0, 0), (L * math.cos(t), -.12, L * math.sin(t)), .15, WHITE, AMB, 1, .1))
e.append(ball(.17, 14, 8).paint(WHITE, 1))

# ---------------------------------------------------------------- the clips


def add(s, k, *d):
    s[k] = [a + b for a, b in zip(s[k], d)]


def steam(s, n, at, f, t0, t1, size=1.0, lean=(0, 0, 0), rise=.6):
    """A cloud that leaves the point `at` (bone, point) along its leaning axis, swells, and shrinks away."""
    if t0 < f < t1:
        t = (f - t0) / (t1 - t0)
        w = float(smoothstep(t, 0, .35) * (1 - smoothstep(t, .5, 1))) * size * 1.25
        l_ = w * (1.15 - .25 * t)
        R = rot3(*lean)
        s['fx'].append(lambda P: (f'fx_steam{n}', P.pt(*at) + R @ V(0, 0, rise * t ** .8 * size), R @ rot3(0, 0, 50 * t), (max(w, .02), max(w, .02), max(l_, .02))))


CHIM = ('head', (hx, hy, hz + .98))
WHI = [('chest', (sd * WH[0], WH[1], wz + .44)) for sd in (1, -1)]
JET = [('hips', (sd * .52, -.30, 1.10)) for sd in (1, -1)]


def tick(f, n, size=60.0):
    """A hand that jumps n times in the clip, with a small bounce."""
    k = math.floor(f / n)
    u = f - k * n
    return size * (k + min(1.0, u / 2.0)) + (7 * math.exp(-(u - 2) / 1.6) * math.cos((u - 2) * 1.8) if u >= 2 else 0) * (1 if f < 1e9 else 0)


def idle(s, f, L):
    w = lambda n=1, p=0.0: math.sin(TAU * (n * f / L + p)) - math.sin(TAU * p)
    add(s, 'hips', .012 * w(1), .008 * w(2), .022 * w(2, .1), .6 * w(2, .2), 0, 1.2 * w(1, .1))
    add(s, 'chest', 1.4 * w(2, .3), .6 * w(1), 1.0 * w(1, .2))
    look = pchip(f, {0: 0, 14: 0, 26: 16, 40: 16, 54: -15, 68: -15, 82: 0, 90: 0})
    add(s, 'head', pchip(f, {0: 0, 26: 2, 40: 2, 47: -2, 56: 3, 68: 3, 90: 0}), 0, look)
    s['phase'] = {'.L': 25 + 16 * w(1, .05), '.R': 205 - 16 * w(1, .12)}
    s['cog'] = 36 * f / L
    s['clock'][2] = tick(f, 15) - tick(0, 15)
    beat = lambda g: math.exp(-((g - 3) / 2.2) ** 2) + .6 * math.exp(-((g - 9) / 2.4) ** 2)
    s['heart'] = 1 + .13 * (beat(f % 30) - beat(0))
    add(s, 'grip', .010 * w(1, .2), .014 * w(2, .1), .020 * w(2, .3))
    add(s, 'shaft', .020 * w(1, .1), .030 * w(1, .3), 0)
    add(s, 'lamp', .012 * w(1, .1), .012 * w(2, .2), .018 * w(2, .35))
    s['swing'] = [6 * w(2, .15), 4 * w(1, .3)]
    s['skirt'] = [13 + 1.2 * w(2, .2), 13 + 1.2 * w(2, .3)]
    s['ram2'] = .03 * (1 - math.cos(TAU * 2 * f / L))
    for i, t0 in enumerate((3, 32, 61)):
        steam(s, 1 + i, CHIM, f, t0, t0 + 26, .62, (-14, 6 - 6 * i, 0), .75)


HIT, S2, S3 = 32, 37, 42  # the three strokes


def stroke(f):
    """How far the piston is out."""
    k = lambda t0, a: a * pchip(f, {t0 - 1: 0, t0 + 1: 1, t0 + 2: .9, t0 + 4: 0})
    return k(HIT, .17) + k(S2, .22) + .33 * pchip(f, {S3 - 1: 0, S3 + 1: 1, S3 + 3: .95, S3 + 7: .80, 56: 0, 75: 0})


def attack(s, f, L):
    P_ = lambda **k: pchip(f, {int(a[1:]): b for a, b in k.items()})
    # wheels gather speed, lock at the blow, roll home
    roll = P_(f0=0, f5=0, f12=70, f20=330, f28=760, f32=900, f36=918, f50=918, f75=1080)
    s['phase'] = {'.L': 25 + roll, '.R': 205 + roll}
    s['cog'] = P_(f0=0, f6=0, f32=126, f42=144, f75=180)
    s['clock'] = [P_(f0=-1, f20=-1, f32=0, f56=0, f75=-1), P_(f0=-6, f20=-6, f32=0, f56=0, f75=-6), P_(f0=0, f8=0, f32=360, f75=360)]
    r = stroke(f)
    kick = jolt(f, HIT, 2.5, 5) + 1.2 * jolt(f, S2, 2.5, 5) + 1.8 * jolt(f, S3, 3.5, 6)
    # left foot steps in, the right one follows on its toes
    sl, bl = ramp(f, 22, 31), ramp(f, 57, 67)
    s['foot']['.L'] = [.60 + .06 * (sl - bl), -.34 - .72 * (sl - bl), .24 * math.sin(math.pi * sl) + .12 * math.sin(math.pi * bl), -8 * math.sin(math.pi * sl), 14 - 6 * (sl - bl)]
    sr, br = ramp(f, 24, 31), ramp(f, 63, 73)
    s['foot']['.R'] = [-.62, .30 - .34 * (sr - br), .08 * math.sin(math.pi * sr) + .10 * math.sin(math.pi * br), 10 * math.sin(math.pi * br), -26]
    s['hips'] = [P_(f0=0, f18=-.06, f32=.06, f52=.06, f75=0), P_(f0=.05, f8=.10, f20=.16, f25=.02, f32=-.56, f52=-.54, f62=-.26, f75=.05),
                 P_(f0=-.10, f8=-.20, f20=-.04, f25=-.10, f32=-.36, f52=-.34, f64=-.20, f75=-.10) + .05 * r + .010 * kick,
                 P_(f0=3, f8=6, f20=-6, f26=-2, f32=17, f52=16, f64=7, f75=3), 0, P_(f0=9, f20=-16, f25=-12, f32=22, f52=20, f75=9)]
    s['waist'] = [0, 0, P_(f0=-3, f20=-10, f25=-8, f32=8, f52=8, f75=-3)]
    s['chest'] = [P_(f0=-7, f8=-2, f20=-16, f25=-14, f32=8, f52=7, f64=-2, f75=-7) - 5 * r + .6 * kick, P_(f0=0, f20=6, f32=-4, f52=-4, f75=0), P_(f0=-4, f20=-12, f25=-9, f32=8, f52=8, f75=-4)]
    s['head'] = [P_(f0=4, f8=10, f20=10, f32=-2, f52=-2, f75=4) - kick, 0, P_(f0=-4, f20=34, f25=28, f32=-28, f52=-26, f75=-4)]
    # the hammer: back over the shoulder, then down
    s['gw'] = ramp(f, 2, 12) * (1 - ramp(f, 60, 74))
    s['grip'] = [P_(f0=-1.40, f10=-1.34, f20=-1.10, f25=-1.06, f29=-.90, f32=-.46, f52=-.46, f62=-1.0, f75=-1.40),
                 P_(f0=-.98, f8=-1.0, f14=-.60, f20=.32, f25=.30, f28=-.80, f30=-2.10, f32=-2.36, f52=-2.34, f62=-1.60, f75=-.98),
                 P_(f0=1.45, f8=1.55, f14=2.30, f20=2.85, f25=3.10, f28=3.42, f30=2.45, f32=1.02, f52=1.02, f62=1.35, f75=1.45) + .62 * r]
    s['shaft'] = [P_(f0=-.24, f14=-.20, f20=-.10, f25=-.10, f32=.12, f52=.12, f62=-.15, f75=-.24),
                  P_(f0=-.20, f8=-.25, f14=.05, f20=.72, f25=.80, f28=.62, f30=-.45, f32=-.95, f52=-.95, f62=-.70, f75=-.20),
                  P_(f0=1.0, f14=1.0, f20=.70, f25=.60, f28=.78, f30=.88, f32=-.27, f52=-.27, f62=.75, f75=1.0) + .28 * r]
    s['blow'] = [P_(f0=-.10, f20=0, f75=-.10), P_(f0=-1, f14=-1, f20=-.70, f25=-.60, f28=-.78, f30=-.88, f32=.27, f52=.27, f58=-.4, f62=-.75, f75=-1),
                 P_(f0=-.12, f14=0, f20=.72, f25=.80, f28=.62, f30=-.45, f32=-.95, f52=-.95, f58=-.9, f62=-.70, f75=-.12)]
    s['ram'] = r
    s['ram2'] = .16 * P_(f0=0, f10=0, f22=1, f29=1, f32=0, f75=0) + .10 * (spike(f, HIT, HIT + 2, HIT + 4) + spike(f, S2, S2 + 2, S2 + 4) + spike(f, S3, S3 + 3, S3 + 9))
    # the lamp gives the signal, then swings back for balance
    s['lamp'] = [P_(f0=1.42, f10=1.70, f18=1.80, f25=1.80, f32=1.78, f52=1.75, f75=1.42), P_(f0=-.92, f10=-1.00, f18=-.78, f25=-.78, f32=.10, f52=.05, f75=-.92),
                 P_(f0=1.66, f10=2.15, f18=3.00, f25=3.00, f32=2.02, f52=1.95, f75=1.66)]
    an = math.radians(P_(f0=73.3, f18=132, f25=136, f32=172, f52=172, f75=73.3))
    s['bar'] = [math.sin(an), -math.cos(an), .10]
    s['fist'] = P_(f0=.5, f14=.5, f18=.6, f25=.6, f34=.2, f52=.2, f75=.5)
    s['axis']['.L'] = [P_(f0=.90, f18=.40, f25=.40, f32=.70, f52=.70, f75=.90), 0, P_(f0=.43, f18=.92, f25=.92, f32=.71, f52=.71, f75=.43)]
    s['swing'] = [P_(f0=0, f8=-14, f16=20, f21=-8, f26=0, f33=-38, f39=26, f46=-14, f54=8, f64=-4, f75=0), 0]
    s['axis']['.R'] = [P_(f0=-.90, f20=-.95, f32=-.86, f52=-.86, f75=-.90), P_(f0=0, f20=-.25, f32=.20, f52=.20, f75=0), P_(f0=.43, f20=.30, f32=.45, f52=.45, f75=.43)]
    s['door'] = 105 * P_(f0=0, f9=0, f16=1.08, f19=1, f48=1, f56=0, f75=0)
    s['heart'] = 1 + .22 * P_(f0=0, f9=0, f16=1, f48=1, f60=0, f75=0) + .10 * kick
    fold = P_(f0=0, f20=0, f32=1, f52=1, f75=0)
    s['skirt'] = [13 + 6 * fold, 13 + 12 * fold]
    fx = s['fx'].append
    # rails of light
    for i in range(NR):
        on, off = 7 + 3.2 * i, 53 + 1.6 * i
        if on < f < off + 4:
            z = ramp(f, on, on + 4) * (1 - ramp(f, off, off + 4))
            w = 1 + .22 * (spike(f, HIT - 1, HIT + 1, HIT + 4) + spike(f, S2 - 1, S2 + 1, S2 + 4) + spike(f, S3 - 1, S3 + 1, S3 + 6))
            fx((f'fx_rail{i + 1}', (RX, RY - RS * i, 0), rot3(), (max(z * w, .02), 1, max(z, .02))))
    # speed on the wheels
    v = P_(f0=0, f8=0, f16=.8, f22=1, f30=1, f34=0, f75=0)
    if v > .03:
        for q, sd in SIDES:
            fx(lambda P, q=q, sd=sd: ('fx_spin' + q, P.pt('wheel' + q, (sd * (SHO[0] + WX + .075), SHO[1], SHO[2])), P.d('wheel' + q).to_3x3(), (1, max(v, .02), max(v, .02))))
    if 13 < f < 54:
        z = P_(f13=.05, f17=1.15, f20=.85, f31=.8, f33=1.35, f36=.9, f38=1.3, f41=.9, f43=1.6, f48=1.0, f54=.05) * (1.10 if f % 2 else .92)
        fx(lambda P: ('fx_fire', P.pt('chest', (0, -.74, BZ)), P.d('chest').to_3x3() @ rot3(0, 16 * (f % 4), 0), (min(z, 1.05), z, min(z, 1.05))))
    # steam: chimney beats time, the whistles call, the side cocks blow
    steam(s, 1, CHIM, f, 2, 18, .85, (-16, 0, 0), .8)
    steam(s, 2, CHIM, f, 11, 28, 1.05, (-20, 10, 0), .9)
    steam(s, 3, CHIM, f, S3 + 1, S3 + 21, 1.1, (-6, -8, 0), 1.0)
    for i, sd in enumerate((1, -1)):
        steam(s, 4 + i, WHI[i], f, 14, 31, .95, (-22, 34 * sd, 0), .7)
        steam(s, 6 + i, JET[i], f, 5, 21, .8, (8, 82 * sd, 0), .7)
        steam(s, 6 + i, JET[i], f, S3, S3 + 17, .85, (-8, 80 * sd, 0), .8)
    steam(s, 4, ('hammer', (HX, HY - HAM, HZ + .30)), f, S3 + 2, S3 + 22, .9, (-20, 0, 0), .8)
    steam(s, 1, CHIM, f, 55, 74, .7, (-14, 6, 0), .8)
    # the swing leaves a band of light, the strokes leave cogs
    for i in range(NT):
        a, b = TRF[i][1] - .2, TRF[i][1] + 4.5
        if a <= f < b:
            z = 1 - ramp(f, a + 1.5, b)
            fx((f'fx_trail{i + 1}', TRP[i], rot3(), (max(z, .02),) * 3))
    for i, (t0, size) in enumerate(((HIT, 1.0), (S2, 1.35), (S3, 2.0))):
        t = f - t0
        if 0 <= t < 7:
            z = size * .82 * pchip(t, {0: .5, 1: 1.0, 2: 1.12, 4: .75, 7: .03})
            fx((f'fx_burst{i + 1}', (*IMP[:2], .10), rot3(0, 0, 40 * i), (z, z, z)))
        d_ = 9 + 3 * (i == 2)
        if 0 <= t < d_:
            z = size * (.35 + .75 * (1 - (1 - t / d_) ** 2.4)) * (1 - ramp(t, d_ - 3, d_))
            fx((f'fx_shock{i + 1}', (*IMP[:2], 0), rot3(0, 0, (24 if i % 2 else -24) * t / d_ + 9 * i), (max(z, .02), max(z, .02), 1)))
    t = (f - S3) / 21
    if 0 < t < 1:
        r_ = .55 + 1.15 * (1 - (1 - t) ** 2.2)
        z = 1.25 * float(smoothstep(t, 0, .2) * (1 - smoothstep(t, .5, 1)))
        fx(('fx_cloud', (*IMP[:2], 0), rot3(0, 0, 14 * t), (max(r_ * (1 - ramp(t, .75, 1)), .02), max(r_ * (1 - ramp(t, .75, 1)), .02), max(z * (1 - ramp(t, .7, 1)), .02))))


BLOW = 31  # the rival's blow lands on the guard
GC = V(0, -2.42, 1.78)


def defend(s, f, L):
    P_ = lambda **k: pchip(f, {int(a[1:]): b for a, b in k.items()})
    k = P_(f0=0, f10=1.04, f13=1, f51=1, f64=0, f65=0)
    hit = spike(f, BLOW - 1, BLOW + 2, BLOW + 13)
    j = jolt(f, BLOW, 4.5, 6)
    push = .16 * P_(f0=0, f31=0, f36=1, f52=1, f64=0)
    sl, bl = ramp(f, 1, 9), ramp(f, 54, 63)
    s['foot']['.L'] = [.60 + .12 * (sl - bl), -.34 - .16 * (sl - bl) + push, .13 * math.sin(math.pi * sl) + .11 * math.sin(math.pi * bl), 0, 14]
    s['foot']['.R'] = [-.62 - .10 * k, .30 + .12 * k + push, .06 * math.sin(math.pi * ramp(f, 2, 9)) + .07 * math.sin(math.pi * ramp(f, 55, 64)), 0, -26]
    s['hips'] = [0, .05 + .02 * k + push + .06 * hit, -.10 - .19 * k - .04 * hit, 3 + 4 * k - 3 * hit, 0, 9 - 9 * k]
    s['waist'] = [0, 0, -3 + 3 * k]
    s['chest'] = [-7 + 9 * k - 5 * hit + 1.5 * j, 0, -4 + 4 * k]
    s['head'] = [4 + 4 * k + 5 * hit, 0, -4 + 4 * k]
    turn_ = P_(f0=0, f3=0, f14=200, f50=200, f64=360, f65=360)
    s['phase'] = {'.L': 25 + turn_, '.R': 205 + turn_}
    s['cog'] = 36 * f / L * 2 + 8 * hit
    s['clock'][2] = tick(f, 13, 72) - tick(0, 13, 72)
    # the hammer becomes the barrier of a level crossing
    g = lambda a, b, c=0.0: a + (b - a) * k + c * math.sin(math.pi * min(max(k, 0), 1))
    s['grip'] = [g(-1.40, -.74, -.05), g(-.98, -1.22, -.10) + .10 * hit, g(1.45, 2.02, .05)]
    s['shaft'] = [g(-.24, 1.0), g(-.20, -.06, -.35), g(1.0, .06, .25)]
    s['blow'] = [g(-.10, -.06), -1.0, g(-.12, .02)]
    s['ram'] = .20 * P_(f0=0, f12=0, f17=1, f30=1, f32=0, f38=1, f48=1, f54=0, f65=0)
    s['ram2'] = .12 * P_(f0=0, f12=0, f17=1, f48=1, f54=0, f65=0)
    s['lamp'] = [g(1.42, 1.55, .05), g(-.92, -.98, -.12) + .06 * hit, g(1.66, 2.98)]
    s['axis']['.L'] = [g(.90, .55), 0, g(.43, .83)]
    s['bar'] = [g(1.0, .92), g(-.30, .40), .10]
    s['fist'] = g(.5, .7)
    s['turn'] = 180 * P_(f0=0, f8=0, f16=1, f50=1, f60=0, f65=0)
    s['swing'] = [P_(f0=0, f5=12, f12=-16, f18=8, f24=-3, f30=0) + 16 * jolt(f, BLOW, 7, 9) * (f >= BLOW) * (1 - ramp(f, 50, 60)) - 8 * spike(f, 52, 57, 64), 0]
    s['heart'] = 1 + .12 * k + .12 * j
    s['skirt'] = [13 + 6 * k, 13 + 6 * k]
    fx = s['fx'].append
    on = pchip(f, {8: 0, 13: 1.10, 16: 1.0, BLOW: 1.0, BLOW + 2: .90, BLOW + 6: 1.03, BLOW + 10: 1.0, 49: 1.0, 51: 1.06, 56: 0})
    spin = 2.1 * (f - 8) + 26 * ramp(f, BLOW, BLOW + 9)
    c = GC + V(0, push + .16 * hit, 0)
    if 8 < f < 56:
        z = max(on, .02)
        fx(('fx_cog', c, rot3(0, spin, 0), (z, 1, z)))
        # rot3(0, a, 0) turns x towards -z, so angles in the plane run the other way
        z2 = max(pchip(f, {8: 0, 11: 0, 17: 1.10, 20: 1.0, BLOW + 2: .92, BLOW + 7: 1.0, 47: 1.0, 53: 0}), .02)
        for q, sd in SIDES:
            al = math.radians(-24 if sd > 0 else 204)
            D = GR + SR + GH * 1.12
            psi = math.degrees(al) + 180 + 15 - 2 * (-spin - math.degrees(al))
            if 11 < f < 53:
                fx(('fx_small' + q, c + V(D * math.cos(al), .0, D * math.sin(al)) * on, rot3(0, -psi, 0), (z2, 1, z2)))
        zd = max(pchip(f, {10: 0, 16: 1.08, 19: 1, 47: 1, 53: 0}), .02)
        if 10 < f < 53:
            fx(('fx_dial', c + V(0, -.02, 0), rot3(0, -spin * .5, 0), (zd, 1, zd)))
    p = c + V(.0, -.10, .10)
    if BLOW - 1 <= f < BLOW + 8:
        z = pchip(f, {BLOW - 1: .4, BLOW: 1.35, BLOW + 2: 1.1, BLOW + 8: .03})
        fx(('fx_flash', p, rot3(0, 23 * f, 0), (z, z, z)))
    if BLOW <= f < BLOW + 11:
        t = (f - BLOW) / 11
        z = (.3 + 1.25 * t ** .7) * (1 - ramp(t, .75, 1))
        fx(('fx_ripple', p, rot3(), (max(z, .02), 1, max(z, .02))))
    steam(s, 1, CHIM, f, 3, 22, .8, (-14, 0, 0), .8)
    steam(s, 2, CHIM, f, BLOW, BLOW + 21, .95, (-12, 6, 0), .9)
    for i, sd in enumerate((1, -1)):
        steam(s, 6 + i, JET[i], f, 8, 25, .75, (8, 82 * sd, 0), .7)
        steam(s, 4 + i, WHI[i], f, BLOW + 1, BLOW + 18, .7, (-20, 30 * sd, 0), .7)


def summon(s, f, L):
    """The engine wakes: cold and bowed over its planted hammer, then fire, wheels, whistle, and it stands."""
    P_ = lambda **k: pchip(f, {int(a[1:]): b for a, b in k.items()})
    k = P_(f0=1, f15=1, f20=1.06, f36=-.10, f46=.02, f60=0)              # 1 = bowed, 0 = the stance
    w = lambda a, b: b + (a - b) * k
    buzz = math.sin(f * 2.6) * spike(f, 6, 16, 26)
    roll = P_(f0=-900, f7=-900, f18=-720, f40=-60, f52=0, f60=0)
    s['phase'] = {'.L': 25 + roll, '.R': 205 + roll}
    s['cog'] = P_(f0=-108, f8=-108, f46=0, f60=0)
    s['clock'] = [P_(f0=-31, f10=-31, f42=-1, f60=-1), P_(f0=-366, f10=-366, f42=-6, f60=-6), 0.0]
    s['hips'] = [.006 * buzz, w(.16, .05), w(-.44, -.10) + .006 * buzz, w(13, 3), 0, w(4, 9)]
    s['chest'] = [w(13, -7) - 6 * spike(f, 22, 34, 48) + .6 * buzz, 0, w(0, -4)]
    s['head'] = [w(24, 4) - 10 * spike(f, 24, 35, 50), 0, -4]
    s['gw'] = 1 - ramp(f, 26, 46)
    s['grip'] = [P_(f0=-.86, f17=-.86, f28=-1.12, f40=-1.42, f60=-1.40), P_(f0=-1.24, f17=-1.24, f28=-1.24, f40=-1.02, f60=-.98), P_(f0=1.10, f17=1.10, f28=1.30, f40=1.52, f60=1.45)]
    s['shaft'] = [P_(f0=.02, f17=.02, f28=-.15, f40=-.22, f60=-.24), P_(f0=-.93, f17=-.93, f28=-.74, f40=-.12, f60=-.20), P_(f0=-.38, f17=-.38, f28=.55, f40=1.0, f60=1.0)]
    s['blow'] = [P_(f0=0, f60=-.10), P_(f0=.38, f17=.38, f28=-.55, f40=-1.0, f60=-1.0), P_(f0=-.93, f17=-.93, f28=-.74, f40=-.05, f60=-.12)]
    s['ram'] = .16 * spike(f, 36, 39, 48)
    s['ram2'] = .12 * spike(f, 10, 18, 34)
    s['lamp'] = [w(1.36, 1.42), w(-.86, -.92), w(1.44, 1.66) + .30 * spike(f, 24, 36, 52)]
    s['swing'] = [P_(f0=0, f20=0, f30=-20, f39=16, f48=-7, f60=0), 0]
    s['heart'] = P_(f0=.55, f7=.55, f13=1.30, f19=1.02, f25=1.24, f32=1.0, f60=1.0)
    s['skirt'] = [13 + 6 * max(k, 0), 13 + 6 * max(k, 0)]
    for i, sd in enumerate((1, -1)):
        steam(s, 6 + i, JET[i], f, 7, 25, .95, (8, 82 * sd, 0), .8)
        steam(s, 4 + i, WHI[i], f, 27, 46, 1.0, (-22, 34 * sd, 0), .8)
    steam(s, 1, CHIM, f, 11, 29, .95, (-14, 6, 0), .8)
    steam(s, 2, CHIM, f, 21, 41, 1.15, (-12, -8, 0), .9)
    steam(s, 3, CHIM, f, 33, 55, 1.2, (-14, 4, 0), 1.0)
    t = (f - 8) / 22
    if 0 < t < 1:
        q = (.7 + 1.0 * (1 - (1 - t) ** 2.2)) * (1 - ramp(t, .75, 1))
        s['fx'].append(('fx_cloud', (0, 0, 0), rot3(0, 0, 14 * t), (max(q, .02), max(q, .02), max(1.1 * float(smoothstep(t, 0, .2) * (1 - smoothstep(t, .5, 1))), .02))))


def poser(P, clip, f, L):
    s = ready()
    dict(idle=idle, attack=attack, defend=defend, summon=summon)[clip](s, f, L)
    apply(P, s)


# the band of light follows the path the hammer head really takes
NT, IMP = 4, V(-.2, -3.0, 0)
RX = 0.0
EMPTY = [(0, -9)] * NT
TRF, TRP = EMPTY, [V(0, 0, 0)] * NT


def head_at(f):
    P = Pose()
    s = ready()
    attack(s, f, 75)
    s['fx'] = []
    apply(P, s)
    return P.pt('hammer', (HX, HY - HAM, HZ)), P.d('hammer').to_3x3() @ V(1, 0, 0), P.d('hammer').to_3x3() @ V(0, 0, -1)


c_, _, n_ = head_at(HIT)
IMP = c_ + n_ * RAM0
RX = IMP.x
lo_ = IMP.z
fr_ = np.linspace(25.5, HIT, 4 * NT + 1)
path = [head_at(x) for x in fr_]
TRF = [(fr_[4 * i], fr_[4 * i + 4]) for i in range(NT)]
TRP = [path[4 * i + 4][0] for i in range(NT)]
for i in range(NT):
    e = fxb(f'fx_trail{i + 1}')
    v, c = [], []
    for k in range(4 * i, 4 * i + 5):
        p, side, _ = path[k]
        t = k / (4 * NT)
        for q, col, al in ((-1, ORG, 0), (-.86, ORG, .85), (-.5, AMB, .8), (0, WHITE, .95), (.5, AMB, .8), (.86, ORG, .85), (1, ORG, 0)):
            v.append(tuple(p + side * q * .36 * (.35 + .65 * t) - TRP[i]))
            c.append((*rgb(col), al * float(smoothstep(t, -.05, .75))))
    e.append(fxgeo(v, [(7 * a + j, 7 * a + j + 1, 7 * a + j + 8, 7 * a + j + 7) for a in range(4) for j in range(6)], c))
for name, gs in FXB.items():
    for g in gs:
        g.mat, g.surf, g.sharp = 'fx', None, 180
    m.add(join(gs).move(*FO), name)

m.poser = poser
m.clip('idle', 90, {}, loop=True)
m.clip('attack', 75, {}, hit=HIT)
m.clip('defend', 65, {}, guard=(12, 50))
m.clip('summon', 60, {})

if 'dbg' in sys.argv:
    for nm, L_ in (('idle', 90), ('attack', 75), ('defend', 65)):
        o = []
        for f in range(0, L_ + 1, 2 if nm == 'attack' else 5):
            P = Pose()
            poser(P, nm, f, L_)
            o.append((f, round(P.wr), round(P.wl), round(getattr(P, 'over', 0), 2)))
        print(nm, *o)
if __name__ == '__main__':
    n = {}
    for g in m.parts:
        k = g.w[1][0].split('.')[0].rstrip('123456789')
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print('tris by bone', sorted(n.items(), key=lambda kv: -kv[1]))
    print('blow lands at', [round(x, 2) for x in IMP], 'face height', round(lo_, 3))
    m.finish(ao=.16 if '--draft' not in sys.argv else 0, card=dict(clip='attack', frame=43, yaw=33, pitch=9, zoom=1.12, shift=(-.055, -.035)))
